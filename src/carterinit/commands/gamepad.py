"""``carterinit gamepad`` — pair a DualSense controller over bluetooth.

From the SOP: GUI or bluetoothctl; on a DualSense hold Create+PS until the
light bar blinks blue, run this near the robot.
"""
import re
import shutil
import subprocess
import time


def build_parser(sub):
    p = sub.add_parser("gamepad", help="Pair a gamepad (DualSense) over Bluetooth.")
    p.add_argument("--timeout", type=int, default=20, help="Scan seconds (default 20).")
    p.add_argument("--mac", help="Skip scanning and pair this address (AA:BB:CC:DD:EE:FF).")
    p.add_argument("--name", default="DualSense|Wireless Controller|Xbox|Pro Controller",
                   help="Regex the discovered name must match.")
    return p


def _btctl(script):
    return subprocess.run(["bluetoothctl"], input="\n".join(script) + "\n",
                          capture_output=True, text=True, timeout=120)


def find_device(timeout, pattern):
    """Stream `bluetoothctl scan on` until a matching device shows up."""
    deadline = time.monotonic() + timeout
    found = {}
    try:
        proc = subprocess.Popen(
            ["bluetoothctl"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True,
        )
        proc.stdin.write("power on\nscan on\n")
        proc.stdin.flush()
        while time.monotonic() < deadline:
            line = proc.stdout.readline()
            if not line:
                break
            m = re.search(r"Device ([0-9A-F:]{17}) (.+)", line)
            if m and re.search(pattern, m.group(2), re.I):
                found[m.group(1)] = m.group(2).strip()
                break
        proc.stdin.write("scan off\nexit\n")
        proc.stdin.flush()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
    except (OSError, subprocess.SubprocessError):
        pass
    return found


def main(args):
    if not shutil.which("bluetoothctl"):
        raise SystemExit("bluetoothctl not found (install bluez or use the desktop Bluetooth GUI)")
    print("Put the controller in pairing mode (DualSense: hold Create+PS until blue blinking).")
    mac = args.mac
    if not mac:
        found = find_device(args.timeout, args.name)
        if not found:
            raise SystemExit("No gamepad found; retry next to the robot or pass --mac")
        mac, name = next(iter(found.items()))
        print(f"Found {name} ({mac})")
    _btctl(["power on", f"pair {mac}", f"trust {mac}", f"connect {mac}", "info {mac}", "exit"])
    print("Paired. Verify /dev/input/js* and run `jstest /dev/input/js0`.")
    return 0
