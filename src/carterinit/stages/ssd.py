"""Stage: format the NVMe SSD (off by default, destructive).

Ported from ``auto_test.sh``: ``/dev/nvme0n1`` is partitioned as a single
GPT / ext4 partition *only when it has no partitions yet*.  nova-orin-init then
mounts it at ``/mnt/nova_ssd`` (recordings, docker data-root).
"""
from pathlib import Path

from carterinit import util

SSD = Path("/dev/nvme0n1")


def is_enabled(cfg):
    return cfg.flag("ssd")


def _has_partition(disk):
    result = util.run(["lsblk", "-n", "-o", "TYPE", str(disk)], capture=True, check=False)
    return "part" in result.stdout.split()


def run(cfg, logger):
    if not SSD.exists():
        raise RuntimeError(
            f"{SSD} not found; connect the NVMe SSD or disable ENABLE_SSD_FORMAT"
        )
    if _has_partition(SSD):
        logger.log(f"{SSD} already partitioned; skipping format")
        return
    if not util.confirm(
        f"Format {SSD}? ALL data on it will be erased", assume_yes=cfg.assume_yes
    ):
        logger.log("SSD format cancelled")
        return

    logger.log(f"Formatting {SSD}: GPT label, one ext4 partition")
    util.run(["parted", "-s", str(SSD), "mklabel", "gpt"], sudo=True)
    util.run(
        ["parted", "-a", "opt", str(SSD), "mkpart", "primary", "ext4", "0%", "100%"],
        sudo=True,
    )
    util.run(["mkfs.ext4", "-F", f"{SSD}p1"], sudo=True)
    logger.log("SSD formatted")
