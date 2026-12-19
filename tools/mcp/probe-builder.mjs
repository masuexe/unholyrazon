import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

function resolveAccIncludeDir(root) {
  const localCfgPath = join(root, "tools/paths.local.json");
  if (existsSync(localCfgPath)) {
    const cfg = JSON.parse(readFileSync(localCfgPath, "utf8"));
    const refCfg = cfg.references || {};
    if (refCfg.acc_src) {
      const candidate = resolve(root, refCfg.acc_src);
      if (existsSync(candidate)) return candidate;
    }
    if (refCfg.root) {
      const candidate = resolve(root, refCfg.root, "zandronum/acc-branch-zandronum");
      if (existsSync(candidate)) return candidate;
    }
  }
  if (process.env.MM8BDM_REFERENCES_DIR) {
    const candidate = resolve(process.env.MM8BDM_REFERENCES_DIR, "zandronum/acc-branch-zandronum");
    if (existsSync(candidate)) return candidate;
  }
  const defaultDir = resolve(root, "../references/zandronum/acc-branch-zandronum");
  if (existsSync(defaultDir)) return defaultDir;
  throw new Error(
    "Cannot find Zandronum ACC headers (acc-branch-zandronum). Configure tools/paths.local.json or MM8BDM_REFERENCES_DIR."
  );
}

/**
 * Compile fixture ACS sources and package a temporary diagnostic probe PK3.
 *
 * spec = {
 *   name: string,
 *   acs: Array<{ src: string, lump: string, includes?: string[] }>,
 *   files?: Array<{ src: string, dest: string }>,
 * }
 */
export function buildProbePk3(root, spec, outPath = "") {
  const acc = process.env.ACC || "acc";
  const accInc = resolveAccIncludeDir(root);
  const workDir = mkdtempSync(join(tmpdir(), `uh-probe-${spec.name}-`));
  const cleanupWork = () => rmSync(workDir, { recursive: true, force: true });

  try {
    const entries = [];
    for (const unit of spec.acs) {
      const srcPath = resolve(root, unit.src);
      const objPath = join(workDir, `${unit.lump}.o`);
      const includeDirs = [accInc, ...(unit.includes || []).map(p => resolve(root, p))];
      const accArgs = [];
      for (const dir of includeDirs) accArgs.push("-i", dir);
      accArgs.push(srcPath, objPath);
      execFileSync(acc, accArgs, { stdio: "pipe" });
      entries.push([objPath, `acs/${unit.lump}.o`]);
    }

    let hasLoadacs = false;
    for (const file of spec.files || []) {
      const dest = file.dest;
      if (dest === "LOADACS") hasLoadacs = true;
      entries.push([resolve(root, file.src), dest]);
    }
    if (!hasLoadacs) {
      const loadacsPath = join(workDir, "LOADACS");
      writeFileSync(loadacsPath, `${spec.acs.map(u => u.lump).join("\n")}\n`, "utf8");
      entries.push([loadacsPath, "LOADACS"]);
    }

    const pk3Path = outPath ? resolve(outPath) : join(workDir, `${spec.name}.pk3`);
    const manifestPath = join(workDir, "manifest.json");
    writeFileSync(manifestPath, JSON.stringify({ pk3Path, entries }), "utf8");
    execFileSync(
      "python3",
      [
        "-c",
        "import json, sys, zipfile; m=json.load(open(sys.argv[1])); " +
          "z=zipfile.ZipFile(m['pk3Path'], 'w', zipfile.ZIP_DEFLATED); " +
          "[z.write(src, dst) for src, dst in m['entries']]; z.close()",
        manifestPath,
      ],
      { stdio: "pipe" }
    );

    if (outPath) {
      cleanupWork();
      return { path: pk3Path, lumps: entries.map(([, dst]) => dst), cleanup: () => {} };
    }

    process.once("exit", cleanupWork);
    return { path: pk3Path, lumps: entries.map(([, dst]) => dst), cleanup: cleanupWork };
  } catch (err) {
    cleanupWork();
    const detail = err?.stderr ? `\n${err.stderr.toString("utf8")}` : "";
    throw new Error(`Failed to build diagnostic probe "${spec.name}": ${err.message}${detail}`);
  }
}

/**
 * Parse standard [--probe PATH] [--build-probe-only] [--help] arguments for single-purpose MCP probes.
 */
export function resolveProbeArg(root, args, { scriptName, description, spec, extraEnv = [] }) {
  const usage = [
    `Usage: node tools/mcp/${scriptName} [--probe PATH] [--build-probe-only] [--help]`,
    "",
    description,
    "",
    "Options:",
    "  --probe PATH        Use a pre-built probe PK3 (or output path with --build-probe-only).",
    "                      When omitted, builds the fixture PK3 automatically with ACC.",
    "  --build-probe-only  Compile and pack the fixture PK3, print summary JSON, and exit.",
    "  -h, --help          Show this help.",
    "",
    "Environment:",
    "  ZANDRONUM_EXE, ZANDRONUM_MCP_DIR (required to run engine)",
    "  ACC, ZANDRONUM_LAUNCH_PROFILES, MM8BDM_REFERENCES_DIR (optional)",
    ...extraEnv.map(line => `  ${line}`),
  ].join("\n");

  let probePath = "";
  let buildOnly = false;
  for (let i = 0; i < args.length; i += 1) {
    const arg = args[i];
    if (arg === "-h" || arg === "--help") {
      console.log(usage);
      process.exit(0);
    }
    if (arg === "--build-probe-only") {
      buildOnly = true;
      continue;
    }
    if (arg === "--probe") {
      if (i + 1 >= args.length) throw new Error("--probe requires a path");
      probePath = resolve(args[++i]);
      continue;
    }
    throw new Error(`Unknown option: ${arg}\n\n${usage}`);
  }

  if (buildOnly) {
    const built = buildProbePk3(root, spec, probePath);
    console.log(JSON.stringify({ status: "ok", probe: spec.name, path: probePath || "(temp)", lumps: built.lumps }));
    built.cleanup();
    process.exit(0);
  }

  if (probePath) {
    if (!existsSync(probePath)) throw new Error(`Probe PK3 not found: ${probePath}`);
    return { path: probePath, cleanup: () => {} };
  }

  return buildProbePk3(root, spec);
}
