"""Stage: docker + Nova bring-up image on the SSD (off).

Ported from ``auto_test.sh`` / ``pfc_docker.sh``:

* ``apt install docker.io``; add the invoking user to the ``docker`` group
* move docker's data-root to ``/mnt/nova_ssd/docker`` via
  ``configs/docker/daemon.json`` (default-runtime nvidia); the old directory
  is kept as ``/var/lib/docker.old``
* ``docker pull`` the bring-up image for the device (``NOVA_IMAGE_TAG``, default
  ``release_3.2-aarch64``), retried ``RETRIES`` times

Requires nova-orin-init (or at least a mounted ``/mnt/nova_ssd``) first.
"""
import os
from pathlib import Path

from carterinit import util

DAEMON_JSON = "/etc/docker/daemon.json"
DATA_ROOT = Path("/mnt/nova_ssd/docker")
OLD_LIB = Path("/var/lib/docker.old")
LIVE_LIB = Path("/var/lib/docker")


def is_enabled(cfg):
    return cfg.flag("docker")


def invoking_user(cfg):
    return os.environ.get("SUDO_USER") or cfg.home.name


def install_docker(cfg, logger):
    if util.which("docker"):
        logger.log("docker already installed; skipping apt install")
    else:
        util.run(["apt", "update"], sudo=True, check=False)
        util.run(["apt", "install", "-y", "docker.io"], sudo=True)
        logger.log("docker.io installed")
    user = invoking_user(cfg)
    util.run(["usermod", "-aG", "docker", user], sudo=True, check=False)
    util.run(["systemctl", "enable", "--now", "docker"], sudo=True, check=False)
    logger.log(f"User {user} added to the docker group (takes effect on next login)")


def relocate_data_root(cfg, logger):
    if OLD_LIB.exists() or DATA_ROOT.is_dir():
        logger.log("docker data-root already on the SSD; skipping")
        return
    if not LIVE_LIB.is_dir():
        logger.log(f"{LIVE_LIB} does not exist yet; skipping data-root move")
        return
    if not Path("/mnt/nova_ssd").is_dir():
        raise RuntimeError(
            "/mnt/nova_ssd is missing; run the nova-init stage (ENABLE_NOVA_INIT=true) first"
        )
    logger.log("Moving docker data-root to /mnt/nova_ssd/docker")
    util.run(["systemctl", "stop", "docker"], sudo=True, check=False)
    util.run(["mkdir", "-p", str(DATA_ROOT)], sudo=True)
    util.run(["rsync", "-aXPS", f"{LIVE_LIB}/", f"{DATA_ROOT}/"], sudo=True)
    if Path(DAEMON_JSON).exists():
        util.run(["cp", DAEMON_JSON, f"{DAEMON_JSON}.bak"], sudo=True)
    daemon = cfg.config_dir / "docker" / "daemon.json"
    util.require_file(daemon)
    util.run(["cp", str(daemon), DAEMON_JSON], sudo=True)
    util.run(["mv", str(LIVE_LIB), str(OLD_LIB)], sudo=True)
    util.run(["systemctl", "daemon-reload"], sudo=True)
    util.run(["systemctl", "restart", "docker"], sudo=True)
    logger.log(f"docker data-root moved (previous copy kept at {OLD_LIB})")


def pull_image(cfg, logger):
    image = cfg.nova_image()
    logger.log(f"Pulling {image}")
    util.retry(
        lambda: util.run(["docker", "pull", image], sudo=True, check=False).returncode,
        attempts=cfg.retries, logger=logger, label=f"docker pull {image}", delay=5,
    )
    logger.log("docker and bring-up image installed")
    util.run(["docker", "images", "--format", "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"],
             sudo=True, check=False)


def run(cfg, logger):
    install_docker(cfg, logger)
    relocate_data_root(cfg, logger)
    pull_image(cfg, logger)
