"""Setup stages.

Each stage module exposes ``is_enabled(cfg) -> bool`` and ``run(cfg, logger)``.
The registry below defines ordering and CLI-facing names.
"""
from dataclasses import dataclass
from typing import Callable

from carterinit.stages import (
    carter_init, chassis, docker, led, lidar, nova_init, project, rplidar, ros2, ssd,
    tests, tools,
)


@dataclass(frozen=True)
class Stage:
    name: str
    description: str
    is_enabled: Callable
    run: Callable


STAGES = [
    Stage(
        "project",
        "Sync the project into the staging directory (default: on)",
        project.is_enabled, project.run,
    ),
    Stage(
        "tools",
        "Install base development tools (default: on)",
        tools.is_enabled, tools.run,
    ),
    Stage(
        "ros2",
        "Install ROS2 matched to the Ubuntu release (default: on)",
        ros2.is_enabled, ros2.run,
    ),
    Stage(
        "led",
        "Flash LED firmware over /dev/ttyACM0 (default: off)",
        led.is_enabled, led.run,
    ),
    Stage(
        "chassis",
        "Update RMP220 chassis firmware (default: off)",
        chassis.is_enabled, chassis.run,
    ),
    Stage(
        "lidar-clone",
        "Clone/update lidar SDK and ROS2 sources (default: off)",
        lidar.is_enabled_clone, lidar.run_clone,
    ),
    Stage(
        "lidar-build",
        "Build 2D lidar and optional 3D Hesai drivers (default: off)",
        lidar.is_enabled_build, lidar.run_build,
    ),
    Stage(
        "ssd",
        "Format /dev/nvme0n1 as GPT/ext4 when it has no partitions (default: off)",
        ssd.is_enabled, ssd.run,
    ),
    Stage(
        "rplidar",
        "Assign 192.168.1.2/.3 to the front/rear 2D lidars via the on-board port (carter, default: off)",
        rplidar.is_enabled, rplidar.run,
    ),
    Stage(
        "carter-init",
        "Install the legacy nova-carter-init deb from packages/ (JetPack 5.1.2 only, default: off)",
        carter_init.is_enabled, carter_init.run,
    ),
    Stage(
        "nova-init",
        "Install nova-orin-init from the NVIDIA apt repo (NOVA_CDN=com), retried, + wallpaper (default: off)",
        nova_init.is_enabled, nova_init.run,
    ),
    Stage(
        "docker",
        "Install docker.io, move data-root to /mnt/nova_ssd, pull the Nova bring-up image (default: off)",
        docker.is_enabled, docker.run,
    ),
    Stage(
        "tests",
        "Run post-install hardware/ROS2 checks incl. nova_preflight_checker (default: off)",
        tests.is_enabled, tests.run,
    ),
]

STAGE_NAMES = [stage.name for stage in STAGES]


def get_stage(name):
    for stage in STAGES:
        if stage.name == name:
            return stage
    raise KeyError(name)
