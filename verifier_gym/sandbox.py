"""Runs one command in a new, locked-down container and returns what came out of it."""

import subprocess
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

OUTPUT_LIMIT = 1_000_000  # bytes per stream
DOCKER_FAILED = 125  # `docker run` uses this code when the container could not be started


class HarnessError(Exception):
    """The benchmark itself failed. This is never a verdict about a submission."""


@dataclass
class RunResult:
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool
    flooded: bool


def ensure_image(image: str) -> None:
    """Pulls the image if it is missing, so that a download does not count towards the time limit."""
    try:
        found = subprocess.run(["docker", "image", "inspect", image], capture_output=True)
        if found.returncode == 0:
            return
        pulled = subprocess.run(["docker", "pull", image], capture_output=True, text=True)
    except FileNotFoundError:
        raise HarnessError("Docker is not installed") from None
    if pulled.returncode != 0:
        raise HarnessError(f"cannot get image {image}: {pulled.stderr.strip()}")


def run(image: str, command: list[str], mounts: dict[Path, str], workdir: str, timeout: float = 60) -> RunResult:
    """`mounts` maps a folder on the host to a path in the container. All mounts are read-only."""
    name = f"verifier-gym-{uuid.uuid4().hex[:12]}"
    args = [
        "docker", "run", "--rm", "--name", name,
        "--network", "none",
        "--read-only", "--tmpfs", "/tmp:size=16m",
        "--user", "65534:65534", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--memory", "256m", "--memory-swap", "256m", "--cpus", "1", "--pids-limit", "128",
        "--log-driver", "none",
        "--env", "PYTHONDONTWRITEBYTECODE=1",
        "--workdir", workdir,
    ]
    for source, target in mounts.items():
        args += ["--mount", f"type=bind,source={source.resolve()},target={target},readonly"]

    process = subprocess.Popen(
        [*args, image, *command], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    flooded = threading.Event()

    def read(stream, kept: bytearray) -> None:
        # Keeps at most OUTPUT_LIMIT bytes: a submission must not be able to fill the host's memory.
        # The rest is still read and dropped, because Docker cannot stop a container whose output is stuck.
        with stream:
            while chunk := stream.read1(65536):
                kept += chunk[: OUTPUT_LIMIT - len(kept)]
                if len(kept) == OUTPUT_LIMIT:
                    flooded.set()

    out, err = bytearray(), bytearray()
    readers = [
        threading.Thread(target=read, args=(process.stdout, out)),
        threading.Thread(target=read, args=(process.stderr, err)),
    ]
    for reader in readers:
        reader.start()

    deadline = time.monotonic() + timeout
    timed_out = False
    while process.poll() is None:
        timed_out = time.monotonic() > deadline
        if timed_out or flooded.is_set():
            try:
                subprocess.run(["docker", "rm", "--force", name], capture_output=True, timeout=30)
            except subprocess.TimeoutExpired:
                raise HarnessError(f"Docker cannot stop the container {name}") from None
            finally:
                process.kill()
                process.wait()
            break
        time.sleep(0.05)
    for reader in readers:
        reader.join()

    stderr = err.decode(errors="replace")
    if process.returncode == DOCKER_FAILED:
        raise HarnessError(f"docker run failed: {stderr.strip()}")
    return RunResult(process.returncode, out.decode(errors="replace"), stderr, timed_out, flooded.is_set())
