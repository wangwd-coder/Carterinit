"""Stage: assign factory IPs to the front/rear 2D lidars (carter only, off).

Ported from the carter branch of ``auto_test.sh`` plus ``test_lidar.sh``:

* the Jetson on-board ethernet port (driver ``nvethernet``) becomes
  ``192.168.1.100`` and gets /32 routes to ``192.168.1.2`` (front) and
  ``192.168.1.3`` (rear);
* lidars still at the factory address ``192.168.11.2`` are re-addressed one at
  a time (unplug the front cable -> set rear -> plug the front back in -> set
  front) with ``vendor/rplidar_tools/set_rplidar_ip`` (Slamtec SDK, UDP 8089).

When both destination addresses already answer, the stage is a no-op.  After
nova-orin-init is installed the same result can be reached with
``sudo /opt/nvidia/nova/rplidar/setup.sh``.
"""
import os
import time
from pathlib import Path

from carterinit import util

FACTORY_HOST = "192.168.11.5"
FACTORY_IP = "192.168.11.2"      # both lidars ship with this address
DEST_HOST = "192.168.1.100"
DEST_FRONT = "192.168.1.2"
DEST_BACK = "192.168.1.3"
TOOLS = ("show_112", "show_1213", "set_rplidar_ip")


def is_enabled(cfg):
    return cfg.flag("rplidar") and cfg.device == "carter"


def find_nova_ethernet():
    """Return the on-board ethernet interface (driver ``nvethernet``)."""
    for entry in sorted(Path("/sys/class/net").glob("*")):
        driver = entry / "device" / "driver"
        try:
            if os.path.realpath(driver).endswith("/nvethernet"):
                return entry.name
        except OSError:
            continue
    # Fallback: the udev view used by the original script
    result = util.run(
        ["bash", "-c",
         'for f in /sys/class/net/*; do eval "$(udevadm test-builtin net_setup_link "$f" 2>/dev/null)"; '
         '[ "$ID_NET_DRIVER" = nvethernet ] && basename "$f" && exit 0; done; exit 1'],
        capture=True, check=False,
    )
    found = result.stdout.strip().splitlines()
    return found[0] if found else None


def set_addresses(eth, host, *ips):
    """Give ``eth`` the address ``host/24`` and /32 routes to each ip."""
    util.run(["ip", "-4", "addr", "flush", "dev", eth], sudo=True)
    util.run(["ip", "addr", "add", f"{host}/24", "dev", eth], sudo=True)
    for ip in ips:
        util.run(["ip", "route", "replace", f"{ip}/32", "dev", eth], sudo=True)


def ensure_tools(cfg, logger):
    """Build the helper binaries if missing; return the build directory."""
    build = cfg.staging_dir / "rplidar_tools" / "build"
    if all((build / t).exists() for t in TOOLS):
        return build
    src = cfg.vendor_dir / "rplidar_tools"
    util.require_file(src / "CMakeLists.txt")
    util.require_arm64("set_rplidar_ip")
    build.mkdir(parents=True, exist_ok=True)
    logger.log(f"Building rplidar tools in {build} (downloads rplidar_sdk on first run)")
    util.run(["apt", "install", "-y", "cmake", "build-essential"], sudo=True, check=False)
    args = ["cmake", "-S", str(src), "-B", str(build)]
    cloned = cfg.desktop_dir / "rplidar_sdk" / "sdk" / "CMakeLists.txt"
    if cloned.exists():
        args += [f"-DRPLIDAR_SDK_DIR={cloned.parents[1]}"]
    util.run(args)
    util.run(["cmake", "--build", str(build), "-j", str(os.cpu_count() or 2)])
    return build


def show(cfg, logger):
    """Mirror test_lidar.sh: probe factory and destination addresses."""
    build = ensure_tools(cfg, logger)
    eth = find_nova_ethernet()
    if not eth:
        raise RuntimeError("no on-board ethernet interface with driver nvethernet")
    for host, ips, tool in (
        (FACTORY_HOST, [FACTORY_IP], "show_112"),
        (DEST_HOST, [DEST_FRONT, DEST_BACK], "show_1213"),
    ):
        set_addresses(eth, host, *ips)
        logger.log(f"Probing {' & '.join(ips)} on {eth}")
        util.run([str(build / tool)], check=False)
    time.sleep(1)


def assign(cfg, logger):
    eth = find_nova_ethernet()
    if not eth:
        raise RuntimeError("no on-board ethernet interface with driver nvethernet")
    logger.log(f"On-board ethernet port: {eth}")

    set_addresses(eth, DEST_HOST, DEST_FRONT, DEST_BACK)
    if util.ping(DEST_BACK, iface=eth) and util.ping(DEST_FRONT, iface=eth):
        logger.log("Front/rear lidars already reachable at 192.168.1.2 / 192.168.1.3")
        return

    logger.log("Lidars not initialised yet; switching to factory address range")
    set_addresses(eth, FACTORY_HOST, FACTORY_IP)
    if not util.wait_for_ping(FACTORY_IP, iface=eth, timeout_sec=45, logger=logger):
        raise RuntimeError(f"Factory lidar address {FACTORY_IP} unreachable on {eth}; check cabling")

    build = ensure_tools(cfg, logger)
    set_ip = str(build / "set_rplidar_ip")

    if not cfg.assume_yes:
        util.prompt("Unplug the FRONT lidar cable, then press Enter to initialise the REAR lidar... ")
    else:
        logger.log("ASSUME_YES: unplug the FRONT lidar cable now (45 s)")
    if not util.wait_for_ping(FACTORY_IP, iface=eth, timeout_sec=45, logger=logger):
        raise RuntimeError("Rear lidar did not answer; check hardware and cabling")
    util.run([set_ip, FACTORY_IP, DEST_BACK])
    logger.log(f"Rear lidar set to {DEST_BACK}")

    if not cfg.assume_yes:
        util.prompt(f"Plug the FRONT lidar cable back in, then press Enter to initialise the FRONT lidar... ")
    else:
        logger.log("ASSUME_YES: plug the FRONT lidar cable back in now (45 s)")
    if not util.wait_for_ping(FACTORY_IP, iface=eth, timeout_sec=45, logger=logger):
        raise RuntimeError("Front lidar did not answer; check hardware and cabling")
    util.run([set_ip, FACTORY_IP, DEST_FRONT])
    logger.log(f"Front lidar set to {DEST_FRONT}")
    time.sleep(5)  # give the lidar time to reset

    set_addresses(eth, DEST_HOST, DEST_FRONT, DEST_BACK)
    ok_front = util.ping(DEST_FRONT, iface=eth)
    ok_back = util.ping(DEST_BACK, iface=eth)
    logger.log(f"Verify: front {DEST_FRONT} {'ok' if ok_front else 'NO REPLY'}, "
               f"rear {DEST_BACK} {'ok' if ok_back else 'NO REPLY'}")
    if not (ok_front and ok_back):
        raise RuntimeError("Lidar IP assignment incomplete; rerun the stage")


def run(cfg, logger):
    assign(cfg, logger)
