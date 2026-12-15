"""``carterinit import-ros-key`` — modern ROS2 keyring + signed-by apt source.

Replaces the legacy scripts/import_ros_key.sh which used the deprecated
``apt-key add`` path and an inline, outdated PGP block.
"""
import subprocess
from pathlib import Path

from carterinit import util
from carterinit.config import ubuntu_codename
from carterinit.stages.ros2 import KEYRING, ROS_KEY_URL, SOURCES_LIST


def main(args):
    if Path(KEYRING).exists():
        print(f"{KEYRING} already exists; skipping key import")
    else:
        util.run(["curl", "-sSL", ROS_KEY_URL, "-o", "/tmp/carterinit-ros.key"])
        util.run(
            ["install", "-o", "root", "-g", "root", "-m", "644",
             "/tmp/carterinit-ros.key", KEYRING],
            sudo=True,
        )
        print("ROS2 archive keyring installed")

    codename = ubuntu_codename()
    arch = util.run(["dpkg", "--print-architecture"], capture=True).stdout.strip()
    line = (
        f"deb [arch={arch} signed-by={KEYRING}] "
        f"http://packages.ros.org/ros2/ubuntu {codename} main\n"
    )
    subprocess.run(["sudo", "tee", SOURCES_LIST], input=line, text=True, check=True)
    util.run(["apt", "update"], sudo=True)
    print("ROS2 apt source configured and package index updated")
    return 0
