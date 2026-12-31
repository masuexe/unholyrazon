"""Exercise the SSH inbox and the server handover without an engine or credentials."""
import asyncio
import hashlib
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

import host
from receive import receive


def request(n, data=b"pk3"):
    return f"{n} {n:040d} {hashlib.sha256(data).hexdigest()}"


class InboxTest(unittest.TestCase):
    def test_immutable_and_ordered(self):
        with tempfile.TemporaryDirectory() as tmp:
            inbox = Path(tmp)
            receive(inbox, request(2), BytesIO(b"pk3"))
            receive(inbox, request(2), BytesIO(b"pk3"))
            for command, data in [(request(1), b"pk3"), (request(3), b"partial"),
                                  (request(4, b"other"), b"other"), ("../x", b"")]:
                with self.assertRaises(ValueError):
                    receive(inbox, command, BytesIO(data))
            self.assertEqual((inbox / "ready").read_text(), request(2))
            self.assertEqual(next(inbox.glob("*.pk3")).read_bytes(), b"pk3")


class SwitchTest(unittest.IsolatedAsyncioTestCase):
    async def test_port_and_chat(self):
        server = host.Server()
        server.port = host.PORT
        server.proc = AsyncMock()
        reader = server.proc.stdout.readline
        reader.return_value = b"NETWORK_Construct: Couldn't bind to 10666. Binding to 10667 instead..."
        with self.assertRaises(RuntimeError):
            await server.first_map()
        reader.side_effect = [b"*** MM2DW1: SKULL CASTLE ***", b"CHAT *** MM2DW1: hello ***",
                              b"CHAT Server using alternate port"]
        await server.first_map()
        await server.line()
        await server.line()
        self.assertEqual(server.maps, 1)
        self.assertIn("sv_markchatlines true", Path(__file__).with_name("server.cfg").read_text().splitlines())

    async def exercise(self, busy=False, newer=False, failures=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            host.LIVE, host.WAITING, host.FAILED = root / "active", root / "waiting", root / "failed"
            host.INBOX = root
            host.record(host.LIVE, request(1))
            host.record(root / "ready", request(2))
            started = []

            async def start(server, build, probe=False):
                server.proc = True
                started.append((build, probe))
                if (build, probe) in failures:
                    raise RuntimeError("simulated failure")

            async def stop(server):
                server.proc = None

            async def wait(server, boundary):
                await asyncio.sleep(0)
                waiting = host.read(host.WAITING)
                if waiting:
                    self.assertTrue(busy)
                    if newer and waiting == request(2):
                        host.record(root / "ready", request(3))
                        if host.read(host.FAILED) != request(3):
                            return
                    server.maps += 1
                elif host.read(host.FAILED) or host.read(host.LIVE) in (request(2), request(3)):
                    raise EOFError

            with patch.object(host.Server, "start", start), patch.object(host.Server, "stop", stop), \
                    patch.object(host.Server, "console", AsyncMock(return_value=busy)), patch.object(host.Server, "wait", wait):
                with self.assertRaises(EOFError):
                    await asyncio.wait_for(host.serve(), 2)
            self.assertEqual(host.read(host.WAITING), "")
            return host.read(host.LIVE), started

    async def test_empty(self):
        self.assertEqual((await self.exercise())[0], request(2))

    async def test_updates_during_match(self):
        active, started = await self.exercise(True, True)
        self.assertEqual(active, request(3))
        self.assertNotIn((request(2), False), started)
        active, _ = await self.exercise(True, True, [(request(3), True)])
        self.assertEqual(active, request(2))

    async def test_rejected_and_rolled_back(self):
        for probe in (True, False):
            active, started = await self.exercise(True, failures=[(request(2), probe)])
            self.assertEqual(active, request(1))
            self.assertEqual(started[-1], (request(2), True) if probe else (request(1), False))

    async def test_repair(self):
        active, _ = await self.exercise(failures=[(request(1), False)])
        self.assertEqual(active, request(2))


if __name__ == "__main__":
    unittest.main()
