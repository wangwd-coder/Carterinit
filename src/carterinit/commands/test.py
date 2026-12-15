"""``carterinit test`` — post-install hardware/ROS2 checks (best effort).

Runs every check even when an earlier one fails, mirroring scripts/test.sh
plus the field SOP's verification steps (nova_preflight_checker and the
hints for its known failure signatures).
"""
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

from carterinit import util
from carterinit.config import detect_installed_ros2

PREFLIGHT_HINTS = {
    "wallpaper": "run: sudo bash /opt/nvidia/nova/wallpaper/setup.sh",
    "phc2sys": "test_phc2sys_offsets: wait a minute for PTP to lock and rerun",
    "ptp": "ptp_lock: usually the 3D lidar link — check the cable, then "
           "`carterinit lidar-route` (after /opt/nvidia/nova/hesai/setup.sh)",
    "3d lidar": "3D lidar check: if added after nova-init, run "
                "sudo bash /opt/nvidia/nova/hesai/setup.sh && carterinit lidar-route",
    "2d lidar": "2D lidar: front must be 192.168.1.2, rear 192.168.1.3 — "
                "run `carterinit rplidar` or sudo /opt/nvidia/nova/rplidar/setup.sh",
    "segway": "segway/IMU: rerun sudo /opt/nvidia/nova/segway/reconfigure.sh",
    "hawk": "hawk camera: swap the cable first, then the camera",
}


def _log(message):
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {message}", flush=True)


def _run_best_effort(label, cmd, *, cwd=None, shell=False, sudo=False):
    """Run a command, streaming its output; never raise on failure."""
    try:
        result = util.run(cmd, cwd=cwd, check=False, capture=True, shell=shell, sudo=sudo)
    except FileNotFoundError:
        _log(f"{label} could not be started (command not found)")
        return 0
    text = (result.stdout or "") + (result.stderr or "")
    print(text.rstrip())
    if result.returncode != 0:
        _log(f"{label} failed (exit {result.returncode})")
    return result.returncode


def _preflight():
    exe = shutil.which("nova_preflight_checker") or next(
        (str(p) for p in (Path("/opt/nvidia/nova/tools/nova_preflight_checker"),
                          Path("/usr/bin/nova_preflight_checker")) if p.exists()),
        None,
    )
    if not exe:
        _log("nova_preflight_checker was not found; is nova-orin-init installed?")
        return
    _log(f"Running {exe}")
    rc = _run_best_effort("nova_preflight_checker", [exe])
    if rc == 0:
        return
    _log("Preflight hints:")
    _log("  " + PREFLIGHT_HINTS["wallpaper"])
    _log("  " + PREFLIGHT_HINTS["phc2sys"])
    _log("  " + PREFLIGHT_HINTS["ptp"])
    _log("  " + PREFLIGHT_HINTS["2d lidar"])
    _log("  " + PREFLIGHT_HINTS["3d lidar"])


def main(args):
    version = detect_installed_ros2()
    setup = f"/opt/ros/{version}/setup.bash"
    if Path(setup).exists():
        _log("ROS2 topic list")
        _run_best_effort("ros2 topic list", f"source {setup} && ros2 topic list", shell=True)
    else:
        _log(f"{setup} was not found; skipping ROS2 test")

    nova = Path("/opt/nvidia/nova/tools/run_nova_tests.sh")
    if nova.is_file() and os.access(nova, os.X_OK):
        _log("Running Nova tests")
        _run_best_effort("Nova tests", ["bash", str(nova)], cwd=nova.parent)
    else:
        _log("/opt/nvidia/nova/tools/run_nova_tests.sh was not found; skipping Nova tests")

    _preflight()

    _log("Checking video devices")
    video = sorted(Path("/dev").glob("video*"))
    media = sorted(Path("/dev").glob("media*"))
    for dev in video + media:
        print(dev)
    if not video:
        _log("No /dev/video* devices found")
    if not media:
        _log("No /dev/media* devices found")

    argus = shutil.which("argus_camera")
    if argus:
        _log("Running argus_camera --module=3")
        _run_best_effort("argus_camera", [argus, "--module=3"])
    elif Path("/opt/nvidia/nova/tools/argus_camera").exists():
        _log("Running /opt/nvidia/nova/tools/argus_camera --module=3")
        _run_best_effort("argus_camera", ["/opt/nvidia/nova/tools/argus_camera", "--module=3"])
    else:
        _log("argus_camera was not found; skipping Argus camera test")

    if shutil.which("media-ctl"):
        _log("media-ctl camera topology summary")
        result = util.run(["media-ctl", "-p"], check=False, capture=True)
        pattern = re.compile(r"ar0234|owl|hawk|video|entity", re.IGNORECASE)
        for line in result.stdout.splitlines():
            if pattern.search(line):
                print(line)
    else:
        _log("media-ctl was not found; skipping camera topology summary")

    _log("Joysticks")
    for js in sorted(Path("/dev/input").glob("js*")):
        print(" ", js, Path(f"/sys/class/input/{js.name}/device/name").read_text().strip()
              if Path(f"/sys/class/input/{js.name}/device/name").exists() else "")
    if len(list(Path("/dev/input").glob("js*"))) > 1:
        _log("More than one joystick: the bringup reads /dev/input/js0, which must be the "
             "gamepad — unplug the LED board USB and reboot if js0 is the LED board")

    _log("Network information")
    util.run(["ip", "a"], check=False)
    return 0
