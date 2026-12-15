"""Carterinit command-line interface."""
import argparse
import sys

from carterinit import __version__, config, util
from carterinit.log import Logger
from carterinit.stages import STAGES, STAGE_NAMES, get_stage


def _build_parser():
    parser = argparse.ArgumentParser(
        prog="carterinit",
        description="Field setup helper for Nova Carter / Devkit "
                    "(ROS2 install, lidar drivers, firmware, nova-orin-init, docker, checks).",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    setup = sub.add_parser(
        "setup", help="Run the one-command setup flow (stage-based)."
    )
    setup.add_argument(
        "--stage", action="append", metavar="NAME",
        help="Run only this stage (repeatable); overrides env defaults.",
    )
    setup.add_argument(
        "--skip", action="append", metavar="NAME",
        help="Skip this stage even if enabled (repeatable).",
    )
    setup.add_argument(
        "--list-stages", action="store_true",
        help="List stages with defaults and exit.",
    )
    setup.add_argument(
        "--dry-run", action="store_true",
        help="Print the execution plan and exit without running anything.",
    )
    setup.add_argument(
        "--device", choices=config.DEVICES,
        help="Override NOVA_DEVICE (carter|devkit).",
    )
    setup.add_argument(
        "--retries", type=int, metavar="N",
        help="Override RETRIES for nova-init / docker pull (default 5).",
    )
    setup.add_argument(
        "-y", "--yes", action="store_true",
        help="ASSUME_YES: cable prompts become 45 s waits, destructive steps are confirmed.",
    )
    setup.add_argument(
        "--log-file", default=None,
        help="Override the log file (default: $LOG_FILE or /tmp/carterinit-install.log).",
    )

    sub.add_parser("test", help="Run post-install hardware/ROS2 checks (best effort).")
    sub.add_parser("view-2d", help="Launch the 2D lidar RViz view.")
    sub.add_parser("view-3d", help="Launch the 3D lidar (Hesai) RViz view.")
    sub.add_parser(
        "import-ros-key", help="Install the ROS2 archive keyring and signed-by apt source."
    )

    novainit = sub.add_parser(
        "install-novainit",
        help="Install the legacy nova-carter-init package (JetPack 5 only).",
    )
    novainit.add_argument(
        "--install", action="store_true",
        help="Force installation even if ENABLE_NOVA_CARTER_INIT is not set.",
    )

    from carterinit.commands import bringup, cleanup, gamepad, lidar_route, rplidar
    bringup.build_parser(sub)
    lidar_route.build_parser(sub)
    rplidar.build_parser(sub)
    gamepad.build_parser(sub)
    cleanup.build_parser(sub)
    return parser


def _print_stages(cfg):
    print(f"{'STAGE':<14} DEFAULT  DESCRIPTION")
    for stage in STAGES:
        state = "on " if stage.is_enabled(cfg) else "off"
        print(f"{stage.name:<14} {state:<7} {stage.description}")
    print()
    print(f"NOVA_DEVICE={cfg.device} NOVA_CDN={cfg.nova_cdn} "
          f"NOVA_IMAGE_TAG={cfg.nova_image_tag} RETRIES={cfg.retries}")
    print("Enable a disabled stage by setting its env var, e.g. "
          "ENABLE_NOVA_INIT=true, or run only a stage with --stage NAME.")


def _validate_names(names, option):
    unknown = [n for n in names if n not in STAGE_NAMES]
    if unknown:
        raise SystemExit(
            f"error: unknown {option} stage(s): {', '.join(unknown)}\n"
            f"valid stages: {', '.join(STAGE_NAMES)}"
        )


def cmd_setup(args):
    cfg = config.load_config()
    if args.device:
        cfg.device = args.device
    if args.retries:
        cfg.retries = max(1, args.retries)
    if args.yes:
        cfg.assume_yes = True

    if args.list_stages:
        _print_stages(cfg)
        return 0

    if args.stage:
        _validate_names(args.stage, "--stage")
        selected = [s.name for s in STAGES if s.name in args.stage]  # registry order
    else:
        selected = [s.name for s in STAGES if s.is_enabled(cfg)]

    if args.skip:
        _validate_names(args.skip, "--skip")
        selected = [name for name in selected if name not in args.skip]

    if not selected:
        print("No stages selected; nothing to do "
              "(run 'carterinit setup --list-stages' for options).")
        return 0

    plan = "\n".join(f"  - {name}: {get_stage(name).description}" for name in selected)
    if args.dry_run:
        print("Execution plan:")
        print(plan)
        return 0

    logger = Logger(args.log_file or cfg.log_file, truncate=True)
    status = 0
    try:
        logger.log("Starting Carterinit one-command setup")
        logger.log(
            f"Config: NOVA_DEVICE={cfg.device} UBUNTU_CODENAME={cfg.ubuntu_codename} "
            f"ROS2_VERSION={cfg.ros2_version} "
            f"DESKTOP_DIR={cfg.desktop_dir} STAGING_DIR={cfg.staging_dir}"
        )

        util.run(["sudo", "-v"])
        for scope in ("all", "default", "lo"):
            util.run(
                ["sysctl", "-w", f"net.ipv6.conf.{scope}.disable_ipv6=1"], sudo=True
            )

        for name in selected:
            stage = get_stage(name)
            logger.log(f"=== Stage {name}: {stage.description}")
            stage.run(cfg, logger)

        if "nova-init" in selected:
            logger.log("nova-orin-init was installed: run `sudo reboot`, then "
                       "`carterinit test` and `carterinit bringup`")
        logger.log("Carterinit setup completed")
    except (FileNotFoundError, RuntimeError, OSError) as exc:
        logger.log(f"ERROR: {exc}")
        status = 1
    except util.subprocess.CalledProcessError as exc:
        logger.log(f"ERROR: command failed: {exc}")
        status = 1
    finally:
        logger.close()
    return status


def main(argv=None):
    from carterinit.commands import (
        bringup, cleanup, gamepad, import_ros_key, install_novainit, lidar_route,
        rplidar, test as cmd_test, view,
    )

    args = _build_parser().parse_args(argv)
    handlers = {
        "setup": cmd_setup,
        "test": cmd_test.main,
        "view-2d": view.main_2d,
        "view-3d": view.main_3d,
        "import-ros-key": import_ros_key.main,
        "install-novainit": install_novainit.main,
        "bringup": bringup.main,
        "lidar-route": lidar_route.main,
        "rplidar": rplidar.main,
        "gamepad": gamepad.main,
        "cleanup": cleanup.main,
    }
    try:
        return handlers[args.command](args)
    except KeyboardInterrupt:
        print("Interrupted", file=sys.stderr)
        return 130
