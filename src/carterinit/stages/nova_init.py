"""Stage: install NVIDIA ``nova-orin-init`` from the official apt repo (off).

Ported from ``auto_test.sh`` and the manual SOP:

* ``/etc/nova/manager_selection`` <- ``nova-carter`` | ``nova-devkit``
* keyring + ``/etc/apt/sources.list.d/nvidia-nova.list`` (``NOVA_CDN=com`` by
  default, ``cn`` inside mainland China; the CN CDN may lag a minor version)
* ``apt remove nova-orin-init`` then ``apt install nova-orin-init``, retried up
  to ``RETRIES`` times (a re-run therefore always reinstalls from scratch)
* ``/opt/nvidia/nova/wallpaper/setup.sh`` — nova_preflight_checker fails
  without it
* ``chown nvidia:nvidia /mnt/nova_ssd/recordings``

The installer asks on the console whether to configure the 2D lidar and
calibrate the gyro; answer "yes".  If a prompt is missed, run later:
``sudo /opt/nvidia/nova/rplidar/setup.sh`` /
``sudo /opt/nvidia/nova/segway/reconfigure.sh``.
"""
import subprocess
from pathlib import Path

from carterinit import util

KEYRING = "/usr/share/keyrings/nvidia-nova.gpg"
SOURCES = "/etc/apt/sources.list.d/nvidia-nova.list"
SELECTION = "/etc/nova/manager_selection"
WALLPAPER_SETUP = "/opt/nvidia/nova/wallpaper/setup.sh"
RECORDINGS = Path("/mnt/nova_ssd/recordings")


def is_enabled(cfg):
    return cfg.flag("nova-init")


def write_selection(cfg, logger):
    """Record the device model so the installer picks the right variant."""
    util.run(["mkdir", "-p", "/etc/nova"], sudo=True)
    subprocess.run(
        ["sudo", "tee", SELECTION], input=f"nova-{cfg.device}\n", text=True, check=True,
        stdout=subprocess.DEVNULL,
    )
    logger.log(f"{SELECTION} <- nova-{cfg.device}")


def configure_repo(cfg, logger):
    base = cfg.nova_repo_base()
    util.run(["apt", "update"], sudo=True, check=False)
    util.run(["apt", "install", "-y", "curl", "gnupg", "lsb-release"], sudo=True)
    util.run(["curl", "-fsSL", f"{base}/repos.key", "-o", "/tmp/carterinit-nova-init.key"])
    dearmored = subprocess.run(
        ["gpg", "--dearmor"], input=Path("/tmp/carterinit-nova-init.key").read_bytes(),
        capture_output=True, check=True,
    ).stdout
    subprocess.run(["sudo", "tee", KEYRING], input=dearmored, check=True,
                   stdout=subprocess.DEVNULL)
    util.run(["chmod", "644", KEYRING], sudo=True)

    line = f"deb [signed-by={KEYRING}] {base} {cfg.ubuntu_codename} main\n"
    subprocess.run(["sudo", "tee", SOURCES], input=line, text=True, check=True)
    util.run(["apt", "update"], sudo=True)
    logger.log(f"nova-init apt repo configured ({cfg.nova_cdn} CDN)")


def install(cfg, logger):
    logger.log("Installing nova-orin-init (interactive prompts appear on the console)")

    def attempt():
        util.run(["apt", "update"], sudo=True, check=False)
        util.run(["apt", "remove", "nova-orin-init", "-y"], sudo=True, check=False)
        return util.run(["apt", "install", "nova-orin-init", "-y"], sudo=True, check=False).returncode

    used = util.retry(attempt, attempts=cfg.retries, logger=logger, label="nova-orin-init install")
    logger.log(f"nova-orin-init installed (attempt {used}/{cfg.retries}); reboot required")


def post_install(cfg, logger):
    if Path(WALLPAPER_SETUP).is_file():
        util.run(["bash", WALLPAPER_SETUP], sudo=True)
        logger.log("Wallpaper configured")
    else:
        logger.log(f"{WALLPAPER_SETUP} not found; skipping wallpaper setup")
    if RECORDINGS.is_dir():
        util.run(["chown", "nvidia:nvidia", str(RECORDINGS)], sudo=True, check=False)


def uninstall(logger=None):
    """Full removal used by the SOP before a clean reinstall (needs a reboot)."""
    util.run(["apt", "remove", "nova-orin-init", "-y"], sudo=True, check=False)
    util.run(["rm", "-rf", "/etc/nova/"], sudo=True, check=False)
    util.run(["apt", "autoremove", "nova-orin-init", "-y"], sudo=True, check=False)
    msg = "nova-orin-init removed; reboot before installing again"
    logger.log(msg) if logger else print(msg)


def run(cfg, logger):
    util.require_arm64("nova-orin-init")
    write_selection(cfg, logger)
    configure_repo(cfg, logger)
    install(cfg, logger)
    post_install(cfg, logger)
