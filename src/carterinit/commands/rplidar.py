"""``carterinit rplidar`` — set the 2D lidar IPs without the whole setup.

Runs the rplidar stage's assign() on demand (same as the installer's
interactive prompt / /opt/nvidia/nova/rplidar/setup.sh). ``--show`` only probes.
"""
from carterinit import config
from carterinit.log import Logger
from carterinit.stages import rplidar


def build_parser(sub):
    p = sub.add_parser("rplidar", help="Assign 192.168.1.2/.3 to the front/rear 2D lidars.")
    p.add_argument("--show", action="store_true", help="Only probe factory/destination addresses.")
    p.add_argument("--yes", action="store_true", help="ASSUME_YES: cable prompts become 45 s waits.")
    return p


def main(args):
    cfg = config.load_config()
    cfg.assume_yes = cfg.assume_yes or args.yes
    logger = Logger()
    try:
        rplidar.show(cfg, logger) if args.show else rplidar.assign(cfg, logger)
    finally:
        logger.close()
    return 0
