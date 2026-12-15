"""Stages: clone and build lidar drivers (off by default).

Two stages share this module:

* ``lidar-clone`` — clone/update the SDK and ROS2 repositories under DESKTOP_DIR
* ``lidar-build`` — build rplidar_sdk and the ROS2 packages (2D, plus 3D Hesai
  when ENABLE_HESAI_3D=true)
"""
import shutil
from pathlib import Path

from carterinit import util

_REPOS = [
    ("https://github.com/HesaiTechnology/HesaiLidar_General_SDK.git", None,
     "HesaiLidar_General_SDK"),
    ("https://github.com/Slamtec/rplidar_sdk.git", None, "rplidar_sdk"),
    ("https://github.com/Slamtec/sllidar_ros2.git", "2D-Lidar/src", "sllidar_ros2"),
]

_HESAI_ZIP = "HesaiLidar_General_ROS-ROS2.zip"


def is_enabled_clone(cfg):
    return cfg.flag("lidar-clone")


def is_enabled_build(cfg):
    return cfg.flag("lidar-build")


def _clone_or_update(url, dest):
    if (dest / ".git").is_dir():
        util.run(["git", "-C", str(dest), "pull", "--ff-only"])
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        util.run(["git", "clone", url, str(dest)])


def run_clone(cfg, logger):
    logger.log("Cloning lidar repositories")
    for url, subdir, name in _REPOS:
        dest = cfg.desktop_dir / subdir / name if subdir else cfg.desktop_dir / name
        _clone_or_update(url, dest)
    logger.log("Lidar repositories cloned/updated")


def run_build(cfg, logger):
    version = cfg.ros2_version
    setup = Path(f"/opt/ros/{version}/setup.bash")
    util.require_file(setup)
    source_cmd = f"source {setup}"

    logger.log("Building 2D lidar rplidar_sdk")
    util.run(f"{source_cmd} && make -C {cfg.desktop_dir / 'rplidar_sdk'}", shell=True)

    sllidar = cfg.desktop_dir / "2D-Lidar" / "src" / "sllidar_ros2"
    (sllidar / "rviz").mkdir(parents=True, exist_ok=True)
    (sllidar / "launch").mkdir(parents=True, exist_ok=True)
    shutil.copy(cfg.config_dir / "rviz" / "sllidar_ros2_dual.rviz", sllidar / "rviz")
    shutil.copy(
        cfg.config_dir / "launch" / "view_sllidar_s2e_launch.py", sllidar / "launch"
    )

    logger.log("Building 2D lidar ROS2 package")
    util.run(
        f"{source_cmd} && cd {cfg.desktop_dir / '2D-Lidar'} "
        "&& colcon build --symlink-install",
        shell=True,
    )

    if cfg.flag("hesai-3d"):
        _build_hesai(cfg, logger, source_cmd)


def _build_hesai(cfg, logger, source_cmd):
    logger.log("Building 3D lidar SDK")
    build_dir = cfg.desktop_dir / "HesaiLidar_General_SDK" / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    util.run(f"cd {build_dir} && cmake .. && make -j$(nproc)", shell=True)

    logger.log("Configuring and building 3D lidar ROS2 package")
    src_dir = cfg.desktop_dir / "3D-Lidar" / "src"
    src_dir.mkdir(parents=True, exist_ok=True)

    zip_path = cfg.package_dir / _HESAI_ZIP
    util.require_file(zip_path)
    util.run(["cp", str(zip_path), str(src_dir / _HESAI_ZIP)])
    util.run(
        f"cd {src_dir} && rm -rf HesaiLidar_General_ROS-ROS2 "
        f"&& unzip -q {_HESAI_ZIP} && rm -f {_HESAI_ZIP}",
        shell=True,
    )

    pkg = src_dir / "HesaiLidar_General_ROS-ROS2"
    (pkg / "rviz2").mkdir(parents=True, exist_ok=True)
    (pkg / "launch").mkdir(parents=True, exist_ok=True)
    shutil.copy(cfg.config_dir / "rviz" / "default.rviz", pkg / "rviz2")
    shutil.copy(cfg.config_dir / "launch" / "hesai_lidar_launch.py", pkg / "launch")

    util.run(
        f"{source_cmd} && cd {cfg.desktop_dir / '3D-Lidar'} "
        "&& colcon build --symlink-install",
        shell=True,
    )
    logger.log("3D lidar driver built")
