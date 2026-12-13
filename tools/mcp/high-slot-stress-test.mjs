#!/usr/bin/env node
//
// high-slot-stress-test.mjs - high-slot player load and map reload on v6c.
//
// Starts one dedicated LMS server with sv_maxclients/sv_maxplayers 64 and one
// real connected client, adds 63 bots, then reloads the map. It asserts that:
//   - the server accepts a full 64-player roster without an ACS VM fault;
//   - UH role bookkeeping covers the high slots (playerlifestatusarr max id);
//   - a console map reload rebuilds the round state and keeps the server alive.
// It does not run a full round; combat scheduling is not asserted.
//
// The client spectates in slot 0. Wait for its snapshot on each map before
// filling the remaining slots during the 60 s LMS countdown.
//
// Usage:
//   node tools/mcp/high-slot-stress-test.mjs [--json] [--map NAME] [--port N]
//
// Env: ZANDRONUM_EXE, ZANDRONUM_LAUNCH_PROFILES (default v6c smoke profile).
import { spawn } from "node:child_process";
import { appendFileSync, cpSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { loadResolvedProfile } from "../resolve-launch-profile.mjs";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const PROFILES = resolve(ROOT, process.env.ZANDRONUM_LAUNCH_PROFILES || "tools/mm8bdm-v6c.launch.json");
const ENGINE = process.env.ZANDRONUM_EXE;
if (!ENGINE) throw new Error("set ZANDRONUM_EXE to the bridge-patched Zandronum binary");

const options = { json: false, map: "MMCTF26", port: 10990, bots: 63 };
for (let i = 2; i < process.argv.length; i += 1) {
  const arg = process.argv[i];
  if (arg === "--json") { options.json = true; continue; }
  if (arg === "--map") { options.map = process.argv[++i] || ""; continue; }
  if (arg === "--port") { options.port = Number.parseInt(process.argv[++i], 10); continue; }
  if (arg === "--bots") { options.bots = Number.parseInt(process.argv[++i], 10); continue; }
  if (arg === "--help" || arg === "-h") {
    console.log("Usage: high-slot-stress-test.mjs [--json] [--map NAME] [--port N] [--bots N]");
    process.exit(0);
  }
  throw new Error("unknown option " + arg);
}
if (!options.map || !Number.isInteger(options.port) || !Number.isInteger(options.bots) || options.bots < 2 || options.bots > 63) {
  throw new Error("expected a map, port and 2 to 63 bots");
}

const { profile } = loadResolvedProfile(ROOT, PROFILES, "mm8bdm-v6c-smoke");
const common = ["-nosound", "+set", "vid_renderer", "0", "+set", "fullscreen", "0"];
const isolatedRoot = mkdtempSync(join(tmpdir(), "uh-highslot-"));
const serverDir = join(isolatedRoot, "server");
const clientDir = join(isolatedRoot, "client");
const serverLogPath = join(isolatedRoot, "server.log");
cpSync(dirname(ENGINE), serverDir, { recursive: true });
cpSync(dirname(ENGINE), clientDir, { recursive: true });
appendFileSync(serverLogPath, "");

const assertions = [];
function check(name, pass, detail) {
  assertions.push({ name, pass: !!pass, detail });
  if (!options.json) console.error("[" + (pass ? "PASS" : "FAIL") + "] " + name + (detail === undefined ? "" : " :: " + JSON.stringify(detail)));
}
const delay = (ms) => new Promise((resolveDelay) => setTimeout(resolveDelay, ms));
const readServerLog = () => { try { return readFileSync(serverLogPath, "utf8"); } catch { return ""; } };

let dedicated = null;
let client = null;
let clientLog = "";
const SENTINEL = "__HS_BLOCK_DONE__";

function sendServer(line) {
  if (!dedicated || !dedicated.stdin || !dedicated.stdin.writable) throw new Error("server stdin not writable");
  dedicated.stdin.write(line + "\n");
}
async function serverOutput(command, timeoutMs = 20_000) {
  const start = readServerLog().length;
  sendServer(command + "; echo " + SENTINEL);
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    await delay(100);
    if (dedicated.exitCode !== null || dedicated.signalCode !== null) throw new Error("server exited while running: " + command);
    const out = readServerLog().slice(start);
    const end = out.indexOf(SENTINEL);
    if (end >= 0) return out.slice(0, end);
  }
  throw new Error("server console timed out: " + command);
}
async function waitForLog(pattern, timeoutMs, label, start = 0) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (pattern.test(readServerLog().slice(start))) return true;
    await delay(200);
  }
  throw new Error(label + " timed out after " + timeoutMs + "ms");
}
const VM_ERROR = /out of bounds access|ACS VM|script error|invalid array|array index|Execution could not continue|runaway script|bad script definition|unknown p-code/i;

function assigned({ survivors, bosses, gameover }) {
  return gameover === 0 && survivors > 0 && bosses > 0 && survivors + bosses === options.bots;
}

async function runRound(timeoutMs) {
  const clientDeadline = Date.now() + 120_000;
  while (Date.now() < clientDeadline && !/Snapshot received\./.test(clientLog)) {
    if (client.exitCode !== null || client.signalCode !== null) throw new Error("client exited during connect: " + clientLog.slice(-2000));
    await delay(250);
  }
  if (!/Snapshot received\./.test(clientLog)) throw new Error("client did not receive a snapshot");

  // The dedicated console can merge consecutive lines into "addbot addbot".
  // Wait for each spawn and its trailing echo, including during map reload.
  for (let bot = 1; bot <= options.bots; bot += 1) {
    const out = await serverOutput("addbot");
    if (!out.includes("entered the game.")) throw new Error("bot " + bot + " failed to enter: " + out);
  }
  // Read the starting sides together. Live totals can fall between console
  // polls when several bots die before the server processes the next line.
  const deadline = Date.now() + timeoutMs;
  for (;;) {
    const out = await serverOutput(
      "getmaparray playerlifestatusarr 64; getmapvar roundstartsurvivors; getmapvar multibosscheck; getmapvar gameover",
      timeoutMs);
    const maxSlot = Number(out.match(/maparray playerlifestatusarr\[64\] = (-?\d+)/)?.[1]);
    const survivors = Number(out.match(/mapvar roundstartsurvivors = (-?\d+)/)?.[1]);
    const bosses = Number(out.match(/mapvar multibosscheck = (-?\d+)/)?.[1]);
    const gameover = Number(out.match(/mapvar gameover = (-?\d+)/)?.[1]);
    if (![maxSlot, survivors, bosses, gameover].every(Number.isInteger)) throw new Error("incomplete roster snapshot: " + out);
    if (survivors > 0 || Date.now() >= deadline) return { maxSlot, survivors, bosses, gameover };
    await delay(500);
  }
}

let result;
let finalServerLog = "";
let finalClientLog = "";
let reloadLogText = "";
try {
  const serverArgs = ["-stdout", "-iwad", profile.iwad, "-file", ...(profile.files || []),
    "-host", "-port", String(options.port), "-lastmanstanding",
    "+set", "sv_updatemaster", "0", "+set", "sv_noplayertimeout", "1",
    "+set", "sv_cheats", "1", "+set", "sv_limitcommands", "0",
    "+set", "sv_maxclients", "64", "+set", "sv_maxplayers", "64",
    // A long LMS countdown keeps side selection open while the bot roster joins.
    "+set", "sv_lmscountdowntime", "60",
    "+set", "uh_sv_gametimer", "0",
    "+map", options.map, ...common];
  dedicated = spawn(join(serverDir, "zandronum"), serverArgs, {
    cwd: serverDir,
    env: { ...process.env, SDL_VIDEODRIVER: "offscreen" },
    stdio: ["pipe", "pipe", "pipe"],
  });
  for (const stream of [dedicated.stdout, dedicated.stderr]) stream.on("data", (chunk) => appendFileSync(serverLogPath, chunk));
  await waitForLog(new RegExp("\\*\\*\\* " + options.map), 120_000, "server map load");

  client = spawn(join(clientDir, "zandronum"), ["-stdout", "-iwad", profile.iwad, "-file", ...(profile.files || []),
    ...common, "-port", String(options.port + 1), "+name", "StressClient", "+connect", "127.0.0.1:" + options.port], {
    cwd: clientDir,
    env: { ...process.env, SDL_VIDEODRIVER: "offscreen" },
    stdio: ["ignore", "pipe", "pipe"],
  });
  for (const stream of [client.stdout, client.stderr]) stream.on("data", (chunk) => { clientLog = (clientLog + chunk).slice(-200000); });
  const first = await runRound(120_000);
  check("a real client connects to the server", true);
  check("the server survives the requested roster",
    dedicated.exitCode === null && dedicated.signalCode === null && !VM_ERROR.test(readServerLog()),
    { exitCode: dedicated.exitCode, bots: options.bots });
  check("UH role bookkeeping reaches the highest occupied slot", first.maxSlot === options.bots, first);
  check("the roster is assigned to round sides", assigned(first), first);

  const reloadStart = readServerLog().length;
  clientLog = "";
  sendServer("map MMDOM01");
  await waitForLog(/\*\*\* MMDOM01/, 120_000, "map reload", reloadStart);
  const next = await runRound(150_000);
  reloadLogText = readServerLog().slice(reloadStart);
  check("a console map reload keeps the server alive",
    dedicated.exitCode === null && dedicated.signalCode === null && !VM_ERROR.test(reloadLogText),
    { exitCode: dedicated.exitCode });
  check("the reloaded map starts a fresh round with the full roster",
    next.maxSlot === options.bots && assigned(next), next);
} catch (error) {
  result = { status: "error", ok: false, error: error instanceof Error ? error.message : String(error) };
} finally {
  try {
    if (client && client.exitCode === null) {
      client.kill("SIGTERM");
      await Promise.race([new Promise((r) => client.once("exit", r)), delay(3000)]);
      if (client.exitCode === null) client.kill("SIGKILL");
    }
  } catch { /* best effort */ }
  try {
    if (dedicated && dedicated.exitCode === null) {
      sendServer("quit");
      await Promise.race([new Promise((r) => dedicated.once("exit", r)), delay(5000)]);
      if (dedicated.exitCode === null) dedicated.kill("SIGKILL");
    }
  } catch { /* best effort */ }
  finalServerLog = readServerLog();
  finalClientLog = clientLog;
  try { rmSync(isolatedRoot, { recursive: true, force: true }); } catch { /* best effort */ }
}

const passed = assertions.filter((a) => a.pass).length;
const failed = assertions.length - passed;
result ??= { status: failed === 0 ? "pass" : "fail" };
Object.assign(result, {
  profile: "mm8bdm-v6c-smoke", map: options.map, bots: options.bots, passed, failed, assertions,
  serverLogTail: finalServerLog.split(/\r?\n/).slice(-120),
  clientLogTail: finalClientLog.split(/\r?\n/).slice(-30),
  reloadLog: reloadLogText.split(/\r?\n/).filter((line) => !/^(map(array|var)|__HS_BLOCK)/.test(line)).slice(0, 120),
});
console.log(options.json ? JSON.stringify(result) : JSON.stringify(result, null, 2));
process.exitCode = result.ok === false || failed ? 1 : 0;
