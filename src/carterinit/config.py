"""Configuration resolution.

All settings are read from environment variables with defaults identical to
the original bash scripts, so existing field workflows keep working:

  RUN_STAGE_PROJECT / RUN_INSTALL_TOOLS / RUN_INSTALL_ROS2 / RUN_TEST_AFTER_INSTALL
  ENABLE_LIDAR / ENABLE_HESAI_3D
  ENABLE_LED_FIRMWARE / ENABLE_CHASSIS_FIRMWARE
  DESKTOP_DIR / STAGING_DIR / LOG_FILE / ROS2_VERSION / UBUNTU_CODENAME

Field kit stages (all opt-in):
  NOVA_DEVICE / NOVA_CDN / NOVA_IMAGE_TAG / RETRIES / ASSUME_YES
  ENABLE_SSD_FORMAT / ENABLE_RPLIDAR_IP / ENABLE_NOVA_INIT / ENABLE_DOCKER

Legacy (JetPack 5) package: ENABLE_NOVA_CARTER_INIT
"""
import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

_TRUE = {"true", "1", "yes", "on", "y"}
DEVICES = ("carter", "devkit")
CDNS = {"cn": "https://isaac.download.nvidia.cn/nova-init",
        "com": "https://isaac.download.nvidia.com/nova-init"}


def env_bool(name, default=False):
    """Parse a boolean environment variable (case-insensitive)."""
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in _TRUE


def env_int(name, default):
    raw = os.environ.get(name)
    try:
        return int(raw) if raw not in (None, "") else default
    except ValueError:
        return default


def real_home():
    """Return the invoking user's home, honoring sudo (SUDO_USER)."""
    sudo_user = os.environ.get("SUDO_USER")
    if sudo_user:
        return Path(f"~{sudo_user}").expanduser()
    return Path.home()


def ubuntu_codename():
    """Return the Ubuntu codename (env override, /etc/os-release, lsb_release)."""
    env = os.environ.get("UBUNTU_CODENAME")
    if env:
        return env
    try:
        with open("/etc/os-release", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("VERSION_CODENAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    try:
        out = subprocess.run(
            ["lsb_release", "-sc"], capture_output=True, text=True, timeout=10
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return ""


def detect_ros2_version(codename):
    """Pick the ROS2 distro for an Ubuntu codename (foxy/humble)."""
    env = os.environ.get("ROS2_VERSION")
    if env:
        return env
    return {"focal": "foxy", "jammy": "humble"}.get(codename, "humble")


def detect_installed_ros2():
    """Detect an already-installed ROS2 by probing /opt/ros (for view/test)."""
    for candidate in ("humble", "foxy"):
        if Path(f"/opt/ros/{candidate}/setup.bash").exists():
            return candidate
    return "humble"


@dataclass
class Config:
    """Resolved paths and toggles shared by every command."""

    repo_root: Path
    config_dir: Path
    package_dir: Path
    vendor_dir: Path
    home: Path
    desktop_dir: Path
    staging_dir: Path
    log_file: Path
    ubuntu_codename: str
    ros2_version: str
    device: str
    nova_cdn: str
    nova_image_tag: str
    retries: int
    assume_yes: bool
    flags: dict = field(default_factory=dict)

    def flag(self, name, default=False):
        return self.flags.get(name, default)

    def nova_repo_base(self):
        """Base URL of the nova-init apt repository for the selected CDN."""
        return CDNS.get(self.nova_cdn, CDNS["com"])

    def nova_image(self):
        """Bring-up docker image for the selected device."""
        name = ("nova_carter_bringup" if self.device == "carter"
                else "nova_developer_kit_bringup")
        return f"nvcr.io/nvidia/isaac/{name}:{self.nova_image_tag}"


def load_config():
    """Build a Config from the environment."""
    repo_root = Path(__file__).resolve().parents[2]
    home = real_home()
    desktop_dir = Path(os.environ.get("DESKTOP_DIR", str(home / "Desktop")))
    staging_dir = Path(os.environ.get("STAGING_DIR", str(desktop_dir / "NV")))
    codename = ubuntu_codename()
    device = os.environ.get("NOVA_DEVICE", "carter").strip().lower() or "carter"
    if device not in DEVICES:
        raise SystemExit(f"NOVA_DEVICE must be one of {', '.join(DEVICES)}; got {device!r}")

    flags = {
        # Stage -> default-enabled when the corresponding env var is set.
        "project": env_bool("RUN_STAGE_PROJECT", True),
        "tools": env_bool("RUN_INSTALL_TOOLS", True),
        "ros2": env_bool("RUN_INSTALL_ROS2", True),
        "led": env_bool("ENABLE_LED_FIRMWARE", False),
        "chassis": env_bool("ENABLE_CHASSIS_FIRMWARE", False),
        "lidar-clone": env_bool("ENABLE_LIDAR", False),
        "lidar-build": env_bool("ENABLE_LIDAR", False),
        "hesai-3d": env_bool("ENABLE_HESAI_3D", False),
        "tests": env_bool("RUN_TEST_AFTER_INSTALL", False),
        # Field kit stages (all opt-in).
        "ssd": env_bool("ENABLE_SSD_FORMAT", False),
        "rplidar": env_bool("ENABLE_RPLIDAR_IP", False),
        "carter-init": env_bool("ENABLE_NOVA_CARTER_INIT", False),
        "nova-init": env_bool("ENABLE_NOVA_INIT", False),
        "docker": env_bool("ENABLE_DOCKER", False),
    }
    return Config(
        repo_root=repo_root,
        config_dir=repo_root / "configs",
        package_dir=repo_root / "packages",
        vendor_dir=repo_root / "vendor",
        home=home,
        desktop_dir=desktop_dir,
        staging_dir=staging_dir,
        log_file=Path(os.environ.get("LOG_FILE", "/tmp/carterinit-install.log")),
        ubuntu_codename=codename,
        ros2_version=detect_ros2_version(codename),
        device=device,
        nova_cdn=os.environ.get("NOVA_CDN", "com").strip().lower() or "com",
        nova_image_tag=os.environ.get("NOVA_IMAGE_TAG", "release_3.2-aarch64"),
        retries=max(1, env_int("RETRIES", 5)),
        assume_yes=env_bool("ASSUME_YES", False),
        flags=flags,
    )
