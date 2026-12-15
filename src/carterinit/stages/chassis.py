"""Stage: update RMP220 chassis firmware (off by default)."""
from carterinit import util


def is_enabled(cfg):
    return cfg.flag("chassis")


def run(cfg, logger):
    sdk = cfg.vendor_dir / "RMP220-SDK-2.0.0"
    exec_dir = sdk / "LibAPI" / "exec"
    firmware_dir = sdk / "Firmware" / "V1"
    ctrl = exec_dir / "ctrl_arm64-v8a"
    init_script = exec_dir / "Segway_RMP_Init.sh"
    util.require_file(ctrl)
    util.require_file(init_script)

    logger.log("Updating chassis firmware")
    util.run(["mkdir", "-p", "/sdcard/firmware"], sudo=True)
    util.run(
        ["cp", str(firmware_dir / "central.bin"), str(firmware_dir / "motor.bin"),
         "/sdcard/firmware/"],
        sudo=True,
    )
    util.run(["chmod", "+x", str(ctrl), str(init_script)], sudo=True)
    util.run(["bash", str(init_script)], sudo=True)

    central = util.run(
        [str(ctrl), "c", "-iap", "central"], cwd=exec_dir, capture=True, check=False
    )
    if "Iap_success!" in central.stdout:
        logger.log("Central controller firmware update succeeded")
    else:
        logger.log("Central controller firmware update failed")

    motor = util.run(
        [str(ctrl), "c", "-iap", "motor"], cwd=exec_dir, capture=True, check=False
    )
    if "100" in motor.stdout:
        logger.log("Motor firmware update succeeded")
    else:
        logger.log("Motor firmware update failed")
