"""``carterinit view-2d`` / ``carterinit view-3d`` — launch RViz lidar views."""
from carterinit import util
from carterinit.config import detect_installed_ros2, load_config


def _launch(work_subdir, setup_source, launch_cmd):
    cfg = load_config()
    version = detect_installed_ros2()
    workdir = cfg.desktop_dir / work_subdir
    script = (
        f"source /opt/ros/{version}/setup.bash && "
        f"cd {workdir} && "
        f"source {setup_source} && "
        f"{launch_cmd}"
    )
    util.run(script, shell=True, check=True)


def main_2d(args):
    _launch(
        "2D-Lidar",
        "./install/setup.bash",
        "ros2 launch sllidar_ros2 view_sllidar_s2e_launch.py",
    )
    return 0


def main_3d(args):
    _launch(
        "3D-Lidar",
        "install/local_setup.bash",
        "ros2 launch hesai_lidar hesai_lidar_launch.py",
    )
    return 0
