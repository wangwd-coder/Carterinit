"""Stage: flash LED firmware with bossac (off by default)."""
from carterinit import util


def is_enabled(cfg):
    return cfg.flag("led")


def run(cfg, logger):
    base = cfg.vendor_dir / "LED" / "carter-v2.4-led-main"
    bossac = base / "bossac_armv8"
    firmware = cfg.vendor_dir / "LED" / "firmware.bin"
    util.require_file(bossac)
    util.require_file(firmware)

    logger.log("Flashing LED firmware")
    util.run(["chmod", "+x", str(bossac)], sudo=True, cwd=base)
    util.run([str(bossac), "-a", "-p", "/dev/ttyACM0"], sudo=True, cwd=base)
    util.run(
        [str(bossac), "-p", "/dev/ttyACM0", "-w", "-v", "-R", "-o", "0x2000",
         str(firmware)],
        sudo=True, cwd=base,
    )
    logger.log("LED firmware flashed")
