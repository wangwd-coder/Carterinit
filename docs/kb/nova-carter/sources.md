# Sources

Consulted 2026-12-15 unless noted. `[project]` marks facts that come from this repository's code or the owner's hardware experience (no public URL).

| ID | URL | Used for |
|---|---|---|
| S1 | https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/nova-carter/ | Product overview, compute, sensors |
| S2 | https://robotics.segway.com/wp-content/uploads/2023/11/Nova-Carter-Product-Manual-v1.0.pdf | Specs: 49.6 kg, payload 50 kg, 1033 Wh, 42 V 5 A charger, Wi-Fi 5 / BT 5.0, 10 GbE |
| S3 | https://nvidia-isaac-ros.github.io/v/release-3.2/robots/nova_carter/getting_started.html | Quick start, safety notes, LED bar semantics, charger rule, IO panel, lidar cover |
| S4 | https://nvidia-isaac-ros.github.io/v/release-3.2/robots/nova_carter/demo_teleop.html | Teleop docker command, foxglove_bridge, container mounts |
| S5 | https://nvidia-isaac-ros.github.io/v/release-3.2/robots/nova_carter/index.html | Robot overview |
| S6 | https://forums.developer.nvidia.com/t/topic/346571 | Amber LED = default state; host control via Segway APIs; "Failed to enable host control" |
| S7 | https://robotics.segway.com/download/ (Nova Carter Quick Start Guide) | E-Stop beep, hardware preparation |
| S8 | https://forums.developer.nvidia.com/t/topic/346940 | Preflight checker analysis (Ahung, NVIDIA): PFC vs host lock, NVMe poll_queues, Hesai/RPLIDAR ping |
| S9 | https://nvidia-isaac-ros.github.io/v/release-3.2/ | Isaac ROS 3.2 release index, JetPack 6.2.x |
| S10 | https://nvidia-isaac-ros.github.io/v/release-3.2/robots/nova_developer_kit/getting_started.html | Devkit getting started, nova-orin-init vs nova-carter-init |
| S11 | https://nvidia-isaac-ros.github.io/v/release-3.2/getting_started/hardware_setup/compute/jetson_storage.html | NVMe vs USB SSD, Docker data-root migration |
| S12 | https://forums.developer.nvidia.com/t/topic/348499 | Teleop start-up log: nodes, drivers, twist_mux priorities, joystick mapping |
| S13 | https://www.slamtec.com/en/Lidar/S2E | RPLIDAR S2E factory IP 192.168.11.2, host 192.168.11.5 |
| S14 | https://nvidia-isaac-ros.github.io/v/release-3.2/getting_started/hardware_setup/sensors/amr_extrinsic_calibration.html | Nominals/calibration URDF paths, `/tf_static` |
| S15 | https://github.com/NVIDIA-ISAAC-ROS/nova_carter | Package list |
| S16 | https://isaac.download.nvidia.com/nova-init/ | Public Nova Orin Init apt repo and key |
| S17 | https://nvidia-isaac-ros.github.io/v/release-3.2/robots/nova_developer_kit/sensors.html | Devkit cameras |
| S18 | https://nvidia-isaac-ros.github.io/v/release-3.2/getting_started/isaac_apt_repository.html | Isaac apt repository setup, core ROS 2 packages |
| S19 | https://nvidia-isaac-ros.github.io/v/release-3.2/concepts/docker_devenv/index.html | Isaac ROS development containers |
| S20 | https://github.com/NVIDIA-ISAAC-ROS/nova_carter/blob/main/README.md | Meta-repo layout, Mission Dispatcher link |
| S21 | https://github.com/NVIDIA-ISAAC-ROS/nova_carter/tree/main/nova_carter_bringup | bringup package, launch files |
| S22 | https://nvidia-isaac-ros.github.io/v/release-3.2/reference_workflows/isaac_perceptor/tutorials_on_carter/demo_navigation.html | Navigation tutorial container mounts |
| S23 | https://forums.developer.nvidia.com/t/topic/346420 | JP6.0 ↔ Isaac ROS 3.1, nova-carter-init deprecated, official setup order, 1.3.1 pin |
| S24 | https://forums.developer.nvidia.com/t/topic/369911 | nova-orin-init dependency ranges on L4T 36.5, downgrade to JP 6.2.1 |
| S25 | https://developer.nvidia.com/embedded/jetpack | JetPack archive / SDK Manager |
| S26 | https://docs.nvidia.com/jetpack/jetpack-render-sdk-manager/index.html | SDK Manager flashing (JP6) |
| S27 | https://marketplace.nvidia.com/jetson/ | Orin module documentation |
| S28 | https://hesaitechnology.github.io/dev/ | Hesai SDK & ROS driver index (XT support) |
| S29 | https://github.com/HesaiTechnology/HesaiLidar_ROS_2.0 | Hesai ROS2 driver (`hesai_ros_driver`) for XT/OT/AT/Pandar |
| S30 | https://github.com/Slamtec/sllidar_ros2 | SLLidar ROS2 driver (`sllidar_node`) for RPLIDAR S2E |
| S31 | https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_nova | NVIDIA Nova Orin sensor drivers: `isaac_ros_hawk`, `isaac_ros_owl` |
| S32 | https://nvidia-isaac-ros.github.io/v/release-3.1/repositories_and_packages/isaac_ros_nova/isaac_ros_hawk/index.html | isaac_ros_hawk — LI-AR0234CS-STEREO-GMSL2-30 driver overview |
| S33 | https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_sipl_camera | SIPL camera driver (JetPack 7 path, reference only) |
| S34 | https://leopardimaging.com/wp-content/uploads/2024/04/AR0234CS-GMSL2-STEREO-R35.5.0-AGX-ORIN_20240329_Driver_Guide.pdf | Leopard Hawk AR0234CS GMSL2 stereo driver guide, R35.5.0 / AGX Orin |

Notes

- URLs under `nvidia-isaac-ros.github.io/v/release-3.2/robots/nova_carter/setup.html` and `…/nova_developer_kit/setup_sensors.html` return 404; the Nova Orin Init documentation page is not publicly reachable — the public apt repo [S16] is the authoritative source.
- `urm.nvidia.com` (appears in the getting-started page) is an NVIDIA-internal host and unreachable outside NVIDIA; see [S23].
