"""Subprocess and filesystem helpers."""
import os
import shlex
import shutil
import socket
import subprocess
import time
import sys
from pathlib import Path
from typing import Callable


def run(cmd, *, sudo=False, cwd=None, check=True, shell=False, capture=False):
    """Run a command and return the CompletedProcess.

    ``cmd`` is either an argument list or (with ``shell=True``) a shell
    string.  With ``sudo=True`` the command is wrapped in ``sudo``.  When
    ``capture=True`` stdout/stderr are captured as text.
    """
    if shell:
        argv = (["sudo"] if sudo else []) + ["bash", "-c", cmd]
    else:
        parts = cmd if isinstance(cmd, (list, tuple)) else shlex.split(cmd)
        argv = (["sudo"] if sudo else []) + list(parts)

    kwargs = {}
    if capture:
        kwargs["capture_output"] = True
        kwargs["text"] = True
    return subprocess.run(
        argv, cwd=str(cwd) if cwd else None, check=check, **kwargs
    )


def require_file(path):
    """Raise FileNotFoundError unless ``path`` exists (mirrors require_file)."""
    if not Path(path).exists():
        raise FileNotFoundError(f"Missing required file: {path}")


def which(name):
    """Return the absolute path of an executable on PATH, or None."""
    return shutil.which(name)


def retry(action: Callable[[], int], *, attempts, logger=None, label="command", delay=3):
    """Call ``action`` until it returns 0; return the number of attempts used.

    Mirrors the autotest kit's "reinstall up to 5 times" loop.  ``action`` must
    return the exit status (use ``util.run(..., check=False).returncode``).
    Raises RuntimeError once ``attempts`` failures have been seen.
    """
    for attempt in range(1, attempts + 1):
        if action() == 0:
            return attempt
        if logger:
            logger.log(f"{label} failed (attempt {attempt}/{attempts})")
        if attempt < attempts:
            time.sleep(delay)
    raise RuntimeError(
        f"{label} failed {attempts} times; check hardware connections and network, "
        "then rerun (RETRIES raises the attempt count)"
    )


def confirm(question, *, assume_yes=False, default=False):
    """Ask a yes/no question; ``assume_yes`` short-circuits to True."""
    if assume_yes:
        print(f"{question} -> yes (ASSUME_YES)")
        return True
    suffix = " [Y/n] " if default else " [y/N] "
    try:
        answer = input(question + suffix).strip().lower()
    except EOFError:
        answer = ""
    if not answer:
        return default
    return answer in ("y", "yes")


def prompt(message):
    """Block until the operator presses Enter (used for cable plug/unplug steps)."""
    try:
        input(message)
    except EOFError:
        print()


def tcp_port_open(host, port, timeout=1.0):
    """True when something listens on host:port."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def ping(ip, *, iface=None, timeout_sec=1):
    """Single-packet ping; ``-W`` is in seconds, matching ``ping -w N -c 1``."""
    cmd = ["ping"]
    if iface:
        cmd += ["-I", str(iface)]
    cmd += ["-c", "1", "-W", str(timeout_sec), ip]
    return subprocess.run(cmd, capture_output=True, text=True).returncode == 0


def wait_for_ping(ip, *, iface=None, timeout_sec=45, poll=1.0, logger=None):
    """Poll ``ping`` until it answers or the timeout elapses."""
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        if ping(ip, iface=iface, timeout_sec=poll):
            return True
    if logger:
        logger.log(f"{ip} did not answer within {timeout_sec}s")
    return False


def is_arm64():
    """True on an aarch64 host (the kit's bundled binaries are arm64 only)."""
    machine = os.uname().machine
    return machine in ("aarch64", "arm64")


def require_arm64(what):
    """Refuse to run arm64-only steps on a development laptop."""
    if not is_arm64():
        raise RuntimeError(
            f"{what} targets the Jetson (aarch64); this host is {os.uname().machine}"
        )
