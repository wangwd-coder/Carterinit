"""``carterinit lidar-route`` — /32 routes to the 2D lidars (and 3D setup).

Ported from the SOP fix for a 3D lidar added after nova-orin-init:
find the NIC name, run hesai/setup.sh, then
``sudo ip route replace 192.168.1.2/32 dev eth0`` (and .3).
"""
import argparse
from pathlib import Path

from carterinit import util
from carterinit.stages.rplidar import DEST_BACK, DEST_FRONT, find_nova_ethernet

HESAI_SETUP = Path("/opt/nvidia/nova/hesai/setup.sh")


def build_parser(sub):
    p = sub.add_parser(
        "lidar-route",
        help="Point 192.168.1.2/.3 routes at a NIC (default: the on-board nvethernet port).",
    )
    p.add_argument("--iface", help="Interface name (e.g. eth0); auto-detected when omitted.")
    p.add_argument("--hesai-setup", action="store_true",
                   help="Also run /opt/nvidia/nova/hesai/setup.sh first (3D lidar added later).")
    return p


def main(args):
    iface = args.iface or find_nova_ethernet()
    if not iface:
        raise SystemExit("No interface given and no nvethernet port found; pass --iface eth0")
    if not Path(f"/sys/class/net/{iface}").exists():
        raise SystemExit(f"Interface {iface} does not exist (see `ip a`)")

    if args.hesai_setup:
        if HESAI_SETUP.is_file():
            util.run(["bash", str(HESAI_SETUP)], sudo=True)
        else:
            print(f"{HESAI_SETUP} not found; skipping hesai setup (devkit or no 3D lidar)")

    for ip in (DEST_FRONT, DEST_BACK):
        util.run(["ip", "route", "replace", f"{ip}/32", "dev", iface], sudo=True)
        print(f"route {ip}/32 -> {iface}")
    for ip in (DEST_FRONT, DEST_BACK):
        print(f"{ip}: {'ok' if util.ping(ip, iface=iface, timeout_sec=2) else 'NO REPLY'}")
    return 0
