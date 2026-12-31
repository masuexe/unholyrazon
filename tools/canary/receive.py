"""Forced SSH command for uhdrop. No shell, file paths or arguments from the client."""
import fcntl
import hashlib
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time

INBOX = Path("/var/lib/uhdrop/inbox")
STATE = Path("/var/lib/uh-canary-state")
REQUEST = re.compile(r"([1-9][0-9]{0,17}) ([0-9a-f]{40}) ([0-9a-f]{64})")


def chunks(stream, delta):
    if not delta:
        yield from iter(lambda: stream.read(1024 * 1024), b"")
        return
    # The decoder reads the SSH pipe directly. Check its exit before publishing
    # a marker, even when a truncated frame happened to output the right bytes.
    with subprocess.Popen(["/opt/unholy-canary/zstd", "-dc", "-M128MB",
                           "--patch-from=/opt/unholy-canary/v4.2.0.pk3", "-"],
                          stdin=stream, stdout=subprocess.PIPE) as decoder:
        try:
            yield from iter(lambda: decoder.stdout.read(1024 * 1024), b"")
            if decoder.wait():
                raise ValueError("Invalid Canary delta")
        finally:
            if decoder.poll() is None:
                decoder.kill()


def receive(inbox, command, stream, delta=False):
    match = REQUEST.fullmatch(command)
    if not match:
        raise ValueError("Expected run number, commit and SHA-256")
    number, commit, digest = match.groups()
    with (inbox / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ready = inbox / "ready"
        if ready.exists():
            previous = ready.read_text()
            if int(number) < int(previous.split()[0]):
                raise ValueError("Superseded build")
            if int(number) == int(previous.split()[0]) and command != previous:
                raise ValueError("Conflicting build")
        destination = inbox / f"unholyrazon-canary.{commit[:8]}.pk3"
        with tempfile.TemporaryDirectory(dir=inbox) as tmp:
            data = Path(tmp) / "package"
            with data.open("wb") as target:
                checksum = hashlib.sha256()
                for chunk in chunks(stream, delta):
                    if target.tell() + len(chunk) > 128 * 1024**2:
                        raise ValueError("Package too large")
                    target.write(chunk)
                    checksum.update(chunk)
            if checksum.hexdigest() != digest or data.stat().st_size == 0:
                raise ValueError("Incomplete package")
            if destination.exists() and hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
                raise ValueError("Immutable filename already in use")
            data.chmod(0o640)
            data.replace(destination)
            marker = Path(tmp) / "ready"
            marker.write_text(command)
            marker.chmod(0o640)
            marker.replace(ready)
        print("Queued", destination.name, flush=True)


def wait_for_host(command):
    for _ in range(150):
        for state in ("active", "failed", "waiting"):
            marker = STATE / state
            if marker.exists() and marker.read_text() == command:
                print(state)
                return state != "failed"
        time.sleep(2)
    raise TimeoutError("No Canary host acknowledgment")


if __name__ == "__main__":
    signal.alarm(1200)
    command = os.environ.get("SSH_ORIGINAL_COMMAND", "")
    delta = command.startswith("delta-v420 ")
    command = command.removeprefix("delta-v420 ")
    receive(INBOX, command, sys.stdin.buffer, delta)
    if not wait_for_host(command):
        sys.exit(1)
    # Keep the active build even during a long match or a series of bad builds.
    current = STATE / "active"
    if current.exists():
        keep = set()
        for marker in (current, STATE / "waiting", INBOX / "ready"):
            value = marker.read_text()
            if value:
                keep.add(value.split()[1][:8])
        files = sorted(INBOX.glob("unholyrazon-canary.*.pk3"), key=lambda p: p.stat().st_mtime_ns)
        for path in files[:-10]:
            if path.stem.split(".")[-1] not in keep:
                path.unlink(missing_ok=True)
