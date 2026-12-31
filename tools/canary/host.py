"""Run the dedicated Canary server and switch builds only at a safe boundary."""
import asyncio
import hashlib
from pathlib import Path
import re
import secrets

from receive import INBOX, REQUEST, STATE

ROOT = Path("/opt/unholy-canary")
LIVE = STATE / "active"
WAITING = STATE / "waiting"
FAILED = STATE / "failed"
PORT = 10666
URL = "https://github.com/masuexe/unholyrazon/releases/download/canary/"


def read(path):
    return path.read_text() if path.exists() else ""


def record(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(value)
    temp.replace(path)


def package(request):
    _, commit, digest = REQUEST.fullmatch(request).groups()
    path = INBOX / f"unholyrazon-canary.{commit[:8]}.pk3"
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Package checksum mismatch")
    return path


class Server:
    def __init__(self):
        self.proc = None
        self.maps = 0

    async def line(self):
        raw = await self.proc.stdout.readline()
        if not raw:
            raise RuntimeError("Server exited")
        line = raw.decode(errors="replace").strip()
        if re.fullmatch(r"\*\*\* [A-Za-z0-9_]+: .* \*\*\*", line):
            self.maps += 1
            print(line)
        return line

    async def first_map(self):
        # The startup banner only echoes the requested port. A fallback bind
        # is reported separately, before the first map loads.
        while not self.maps:
            if (await self.line()).startswith("NETWORK_Construct: Couldn't bind"):
                raise RuntimeError(f"Cannot bind UDP {self.port}")

    async def console(self, command):
        # A pipe can merge consecutive console writes. Frame one command per line.
        start, end = secrets.token_hex(12), secrets.token_hex(12)
        self.proc.stdin.write(f"echo {start}; {command}; echo {end}\n".encode())
        await self.proc.stdin.drain()
        result = None
        while True:
            line = await self.line()
            if line == start:
                result = []
            elif result is not None:
                if line == end:
                    return result
                if line:
                    result.append(line)

    async def start(self, request, probe=False):
        path = package(request)
        self.port = PORT + int(probe)
        self.maps = 0
        label = request.split()[1][:8]
        print("Checking" if probe else "Starting", path.name)
        self.proc = await asyncio.create_subprocess_exec(
            ROOT / "zandronum-server", "-stdout", "-host", "32", "-lastmanstanding",
            "-port", str(self.port), "-nobroadcast", "-config", "probe.ini" if probe else "live.ini",
            "-iwad", ROOT / "megagame.wad", "-file", ROOT / "mm8bdm-v6c.pk3", path,
            "+exec", ROOT / "server.cfg", "+sv_updatemaster", "0" if probe else "1",
            "+sv_hostname", f"[CN] Unholy Razon 4 | Canary ({label})",
            "+sv_website", URL + path.name, "+map", "MM2DW1",
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT)
        async with asyncio.timeout(100):
            await self.first_map()
            await asyncio.sleep(2)
            if label not in "".join(await self.console("sv_hostname")):
                raise RuntimeError("Missing Canary hostname")

    async def stop(self):
        if self.proc and self.proc.returncode is None:
            self.proc.terminate()
            try:
                await asyncio.wait_for(self.proc.communicate(), 8)
            except TimeoutError:
                self.proc.kill()
                await self.proc.communicate()
        self.proc = None

    async def occupied(self):
        async with asyncio.timeout(10):
            return bool(await self.console("playerinfo"))

    async def wait(self, boundary):
        if not self.proc:
            await asyncio.sleep(3)
            return
        try:
            async with asyncio.timeout(3):
                while boundary is None or boundary == self.maps:
                    await self.line()
        except TimeoutError:
            pass


async def preflight(candidate):
    probe = Server()
    try:
        await probe.start(candidate, probe=True)
        return candidate
    except Exception as exc:
        print("Preflight rejected", candidate, repr(exc))
        record(FAILED, candidate)
        return ""
    finally:
        await probe.stop()


async def serve():
    live = Server()
    record(WAITING, "")
    active = read(LIVE)
    if active:
        try:
            await live.start(active)
        except Exception as exc:
            await live.stop()
            # Allow an incoming repair even if the last good copy was lost.
            if read(INBOX / "ready") in ("", active, read(FAILED)):
                raise
            print("Previous build unavailable", repr(exc))
            active = ""
            record(LIVE, "")

    checking = None
    pending = ""
    boundary = None
    while True:
        # Keep consuming live output throughout a probe. A newer package
        # replaces the announced one only after it passes its own preflight.
        if checking and checking.done():
            verified = checking.result()
            checking = None
            if verified:
                pending = verified
                if live.proc and boundary is None and await live.occupied():
                    async with asyncio.timeout(10):
                        await live.console('say "Canary update after this map. Download the new PK3 before rejoining."')
                    boundary = live.maps
                if boundary is not None:
                    record(WAITING, pending)

        candidate = read(INBOX / "ready")
        if not checking and candidate and candidate not in (active, pending, read(FAILED)):
            if active and candidate.split()[1:] == active.split()[1:]:
                record(LIVE, candidate)
                active = candidate
                pending, boundary = "", None
                record(WAITING, "")
            else:
                checking = asyncio.create_task(preflight(candidate))

        if pending and (boundary != live.maps or not await live.occupied()):
            record(WAITING, "")
            await live.stop()
            try:
                await live.start(pending)
            except Exception as exc:
                print("Rolling back", pending, repr(exc))
                await live.stop()
                record(FAILED, pending)
                if active:
                    await live.start(active)
            else:
                record(LIVE, pending)
                active = pending
                print("Active", active)
            pending, boundary = "", None
        await live.wait(boundary)


if __name__ == "__main__":
    asyncio.run(serve())
