"""Stage: install ROS2 matching the Ubuntu release."""
import subprocess
from pathlib import Path

from carterinit import util

ROS_KEY_URL = "https://raw.githubusercontent.com/ros/rosdistro/master/ros.key"
KEYRING = "/usr/share/keyrings/ros-archive-keyring.gpg"
SOURCES_LIST = "/etc/apt/sources.list.d/ros2.list"


def is_enabled(cfg):
    return cfg.flag("ros2")


def _install_key_and_source(cfg, logger):
    """Install the ROS2 archive keyring and signed-by apt source (idempotent)."""
    if Path(KEYRING).exists():
        logger.log("ROS2 archive keyring already present; skipping key import")
        return

    util.run(["apt", "install", "-y", "curl", "gnupg", "lsb-release"], sudo=True)
    util.run(["curl", "-sSL", ROS_KEY_URL, "-o", "/tmp/carterinit-ros.key"])
    util.run(
        ["install", "-o", "root", "-g", "root", "-m", "644",
         "/tmp/carterinit-ros.key", KEYRING],
        sudo=True,
    )

    arch = util.run(["dpkg", "--print-architecture"], capture=True).stdout.strip()
    codename = cfg.ubuntu_codename
    line = (
        f"deb [arch={arch} signed-by={KEYRING}] "
        f"http://packages.ros.org/ros2/ubuntu {codename} main\n"
    )
    subprocess.run(["sudo", "tee", SOURCES_LIST], input=line, text=True, check=True)
    logger.log("ROS2 archive keyring and apt source configured")


def run(cfg, logger):
    version = cfg.ros2_version
    if Path(f"/opt/ros/{version}/setup.bash").exists():
        logger.log(f"ROS2 {version} is already installed; skipping")
        return

    logger.log(f"Installing ROS2 {version}")
    util.run(["apt", "update"], sudo=True)

    _install_key_and_source(cfg, logger)

    util.run(["apt", "update"], sudo=True)
    util.run(
        ["apt", "install", "-y",
         f"ros-{version}-desktop",
         "python3-argcomplete", "python3-colcon-common-extensions",
         "python3-lark", "python3-vcstool"],
        sudo=True,
    )
    pip = util.run(["pip3", "install", "-U", "argcomplete"], check=False)
    if pip.returncode != 0:
        logger.log("pip argcomplete update failed; continuing")
    logger.log(f"ROS2 {version} installed")
