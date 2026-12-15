"""Stage: install the legacy ``nova-carter-init`` deb (JetPack 5.1.2 only).

This is the supported path for the project's baseline image. The deb in
``packages/`` depends on JetPack 5.x and fails on JetPack 6.x, so the stage
refuses to run on L4T 36 and points at the ``nova-init`` stage instead.

Gated by ``ENABLE_NOVA_CARTER_INIT`` (off by default). The
``carterinit install-novainit`` command is the stand-alone form of the same
step and calls :func:`install` here.
"""
import re
from pathlib import Path

from carterinit import util

DEB_NAME = "nova-carter-init_1.1.0-1_arm64.deb"
TEGRA_RELEASE = Path("/etc/nv_tegra_release")


def is_enabled(cfg):
    return cfg.flag("carter-init")


def l4t_major():
    """Return the L4T major (35 for JetPack 5, 36 for JetPack 6) or None."""
    try:
        text = TEGRA_RELEASE.read_text()
    except OSError:
        return None
    match = re.search(r"R(\d+)", text)
    return int(match.group(1)) if match else None


def install(cfg, logger):
    major = l4t_major()
    if major is not None and major >= 36:
        raise RuntimeError(
            f"nova-carter-init needs JetPack 5 (L4T 35); this system is L4T {major}. "
            "Reflash with docs/orin-flashing-guide, or use the nova-init stage "
            "(ENABLE_NOVA_INIT=true) at your own risk."
        )
    if major is None and logger:
        logger.log("Could not read /etc/nv_tegra_release; skipping the JetPack check")

    deb = cfg.package_dir / DEB_NAME
    util.require_file(deb)

    # The legacy installer misbehaves with IPv6 enabled on some networks.
    for scope in ("all", "default", "lo"):
        util.run(["sysctl", "-w", f"net.ipv6.conf.{scope}.disable_ipv6=1"], sudo=True)

    if logger:
        logger.log(f"Installing {deb}")
    util.run(["apt", "install", str(deb)], sudo=True)
    if logger:
        logger.log("nova-carter-init installed; reboot required")


def run(cfg, logger):
    util.require_arm64("nova-carter-init")
    install(cfg, logger)
