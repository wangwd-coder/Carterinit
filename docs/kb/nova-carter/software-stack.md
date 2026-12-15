# Software stack

## OS and JetPack

- Ubuntu 22.04 Jammy, ROS 2 Humble, JetPack 6.2.x (L4T 36.4.x) for Isaac ROS 3.2. Details and the full matrix: [`jetpack-compat.md`](jetpack-compat.md). [S9][S10]

## Nova Orin Init (`nova-orin-init`)

- Debian package with drivers, device trees, system services, configurations and tools for robotics on Jetson Orin. Includes the Nova Preflight Checker, PTP services, wallpaper script, rplidar/segway/hesai setup scripts. [S15][project]
- Public apt repo (the docs may still show an NVIDIA-internal `urm.nvidia.com` source — use the public one):
  ```bash
  curl -fsSL https://isaac.download.nvidia.com/nova-init/repos.key | sudo gpg --dearmor | sudo tee /usr/share/keyrings/nvidia-nova.gpg >/dev/null
  echo "deb [signed-by=/usr/share/keyrings/nvidia-nova.gpg] https://isaac.download.nvidia.com/nova-init jammy main" | sudo tee /etc/apt/sources.list.d/nvidia-nova.list
  sudo apt update && sudo apt install -y nova-orin-init
  ```
  CDN alternative: `isaac.download.nvidia.cn` (Carterinit `NOVA_CDN=cn`). [S10][S16][project]
- Predecessor `nova-carter-init` (JetPack 5.1.2 only) is deprecated; the legacy deb is kept in `packages/` for old images. [S10]
- Layout after install: `/opt/nvidia/nova/` (`tools/nova_preflight_checker`, `wallpaper/setup.sh`, `rplidar/setup.sh`, `segway/reconfigure.sh`, `hesai/setup.sh`, python venv at `/opt/nvidia/nova/python/venv`), config under `/etc/nova/` (`manager_selection`, `calibration/`). [S8][project]
- Preflight checker: `nova_preflight_checker -v` → pytest, 97 items (`compute/pfc/tests.py`, `ptp/pfc/tests.py`, …), 30 s per-test timeout. [S8]

## Isaac ROS

- Documentation root for 3.2: `https://nvidia-isaac-ros.github.io/v/release-3.2/`. Robot pages: `robots/nova_carter/` (getting_started, demo_teleop, …), `robots/nova_developer_kit/` (getting_started, sensors, …). [S3][S4][S17]
- Isaac apt repository setup + core ROS 2 packages: `getting_started/isaac_apt_repository.html`. [S18]
- Development happens inside the Isaac ROS Docker containers (`isaac_ros_common/scripts/run_dev.sh`). [S19]

## `NVIDIA-ISAAC-ROS/nova_carter` meta-repository

Packages: control of motors/wheelbase, Mission Dispatcher client, Nav2 navigation, Isaac ROS Visual SLAM localisation, Nvblox 3D reconstruction. [S20]

| Directory | Purpose |
|---|---|
| `nova_carter_bringup` | `teleop.launch.py`, `sensors.launch.py`, `navigation.launch.py`, configs; also shipped as `ros-humble-nova-carter-bringup` (apt) and as the Docker image `nvcr.io/nvidia/isaac/nova_carter_bringup:release_3.2-aarch64` [S20][S21] |
| `isaac_ros_segway_rmp` | Segway RMP base driver (host control, odometry, IMU) [S20] |
| `nova_carter_description` | URDF/xacro (nominals) [S20] |
| `nova_carter_navigation` | Nav2 + visual SLAM configuration [S20] |
| `nova_carter_docking` | Docking behaviour [S20] |
| `docker/`, `nova_carter.repos` | Image build and vcstool import file [S20] |

Mission Dispatcher: `github.com/nvidia-isaac/isaac_mission_dispatch`. [S20]

## Bring-up container (what `python3 carterinit bringup` runs)

```bash
docker pull nvcr.io/nvidia/isaac/nova_carter_bringup:release_3.2-aarch64
docker run --privileged --network host \
  -v /dev/*:/dev/* -v /tmp/argus_socket:/tmp/argus_socket -v /etc/nova:/etc/nova \
  nvcr.io/nvidia/isaac/nova_carter_bringup:release_3.2-aarch64 \
  ros2 launch nova_carter_bringup teleop.launch.py enable_3d_lidar:=False
```
- `--privileged`, `/dev`, `/tmp/argus_socket` (Argus camera daemon) and `/etc/nova` (device configuration) are mandatory. [S4][S6]
- Devkit image: `nvcr.io/nvidia/isaac/nova_developer_kit_bringup:release_3.2-aarch64` → `ros2 launch nova_developer_kit_bringup sensors.launch.py`. [project]
- Navigation tutorial additionally mounts `-v $MAPS_FOLDER:$MAPS_FOLDER` and uses Isaac Perceptor + AMCL + Nav2. [S22]

## `teleop.launch.py` — observed start-up sequence and arguments

Log excerpt (Isaac ROS 3.1, JP 6.0): [S12]

```
Using container type: component_container_mt
Using nominals URDF
Enabling correlated timestamp driver.
Enabling 2D lidars: 'front_2d_lidar,back_2d_lidar'
Enabling 3D lidar.
Adding hawk driver 'front_stereo_camera' / 'left_stereo_camera' / 'right_stereo_camera'
Adding owl driver 'front_fisheye_camera'
Enabling wheel odometry: True
Enabling joystick.
nodes: robot_state_publisher, joint_state_publisher, sllidar_node ×2, nice, joy_linux_node, teleop_node ×2, twist_mux, foxglove_bridge, component_container_mt
```

| Launch argument | Effect |
|---|---|
| `enable_3d_lidar` | Start the Hesai driver (needs PTP + route; Carterinit defaults to `False`) |
| `enable_wheel_odometry` | Publish wheel odometry from the Segway base |
| `enabled_stereo_cameras`, `enabled_fisheye_cameras`, `enabled_2d_lidars` | Select sensors (comma-separated names as printed above) |

Twist multiplexing: `twist_mux` topics `/joy/cmd_vel` (priority 100, timeout 0.5 s), `/virtual_joy/cmd_vel` (60), `/cmd_vel` from Nav2 (50). Teleop buttons: enable 6 / turbo 7 (second mapping 4 / 5); linear x scale 0.7 (turbo 1.5), angular z 0.4 (turbo 1.0). [S12]

Joystick device: `/dev/input/js0` via `joy_linux_node`; `Couldn't open joystick /dev/input/js0. Will retry every second.` until a controller is paired. [S12]

## Visualisation

- `foxglove_bridge` runs inside the bring-up container (Foxglove Studio connects over ws). [S4][S12]
- RViz configs for lidar-only views are in `configs/rviz` (`view-2d`, `view-3d`). [project]

## Carterinit ↔ stack mapping

See [`setup-order.md`](setup-order.md).
