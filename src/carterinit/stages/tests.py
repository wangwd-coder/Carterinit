"""Stage: run post-install tests (off by default)."""
import sys

from carterinit import util


def is_enabled(cfg):
    return cfg.flag("tests")


def run(cfg, logger):
    logger.log("Running post-install tests")
    entry = cfg.repo_root / "carterinit"
    result = util.run([sys.executable, str(entry), "test"], check=False)
    if result.returncode != 0:
        logger.log("Post-install tests reported failures; check the output above")
    else:
        logger.log("Post-install tests finished")
