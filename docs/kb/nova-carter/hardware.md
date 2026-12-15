# Hardware

## Compute and storage

- Jetson AGX Orin, 64 GB LPDDR5. [S1][S2]
- 2 TB NVMe SSD (PCIe). Docker data-root and ROS workspaces live on it (`/mnt/nova_ssd`). Isaac ROS docs: USB-attached SSD is discouraged; NVMe preferred. [S1][S11]
- 10 GbE port (PCIe) in addition to the on-board NVIDIA ethernet port used for sensors. [S1]
- Rear IO panel (connected directly to the Jetson): USB-C, DisplayPort, Ethernet — usable for development, data transfer or reflashing the AGX Orin. [S3]

## Sensors

| Sensor | Count | Driver / node (teleop log) | Notes |
|---|---|---|---|
| Hesai XT 3D lidar | 1 | Hesai ROS2 driver (`enable_3d_lidar`) | Preflight test regex `3d|hesai|xt16`; IP 192.168.1.201; needs PTP lock. [S5][S8][S12] |
| Slamtec RPLIDAR S2E 2D lidar | 2 (front, rear) | `sllidar_node` (`SLLidar ROS2 SDK 1.0.1, SLLIDAR SDK 2.1.0`) | Front 192.168.1.2, rear 192.168.1.3; both ship as 192.168.11.2. [S12][S13] |
| Leopard Hawk stereo camera (AR0234) | 3 | `hawk driver` `front_stereo_camera`, `left_stereo_camera`, `right_stereo_camera` | Some documents list 4 Hawk units — verify on the unit. [S8][S12] |
| Front fisheye camera | 1 | `owl driver` `front_fisheye_camera` | [S12] |
| Wheel odometry + IMU (Segway base) | — | `enable_wheel_odometry`, `nova_preflight_checker` segway/IMU tests | gyro reconfiguration script `/opt/nova/nova/segway/reconfigure.sh`. [S12][project knowledge] |

- A red protective lidar cover must be removed after unboxing (2.5 mm hex driver), bolts re-installed. [S3]
- Camera extrinsics: calibrated URDF at `/etc/nova/calibration/isaac_calibration.urdf`; nominals fallback `nova_carter.urdf.xacro` (devkit: `nova_developer_kit_macro.urdf.xacro`); `isaac_nominals.urdf` is recorded into `/tf_static` for calibration bags. [S14]

## Sensor driver sources (where the drivers come from)

| Sensor | Connection | Driver package | Upstream source | Used by Carterinit |
|---|---|---|---|---|
| Hesai XT-32 (3D lidar) | Ethernet on the sensor NIC, `192.168.1.201`; PTP over the same link | `hesai_ros_driver` (Hesai ROS2 driver, built on HesaiLidar SDK 2.0) | <https://github.com/HesaiTechnology/HesaiLidar_ROS_2.0> (release branch `branch2.6.x` for Humble; Isaac ROS docs reference this repo) · SDK <https://github.com/HesaiTechnology/HesaiLidar_General_SDK> · Hesai SDK/driver index <https://hesaitechnology.github.io/dev/> [S28][S29] | `lidar` stage clones the SDK + an offline zip in `packages/`; `lidar-route --hesai-setup` builds it into the 2D-Lidar workspace |
| Slamtec RPLIDAR S2E (2D lidar ×2) | Ethernet, front `192.168.1.2` / rear `192.168.1.3` (factory both `192.168.11.2`) | `sllidar_node` (SLLidar ROS2 SDK 1.0.1 on SLLIDAR SDK 2.1.0) | <https://github.com/Slamtec/sllidar_ros2> · <https://github.com/Slamtec/rplidar_sdk> · product/factory-IP page <https://www.slamtec.com/en/Lidar/S2E> [S12][S13][S30] | `lidar` stage clones both repos; `rplidar` stage builds `vendor/rplidar_tools` to re-assign IPs |
| Leopard Imaging Hawk stereo (LI-AR0234CS-STEREO-GMSL2-30, AR0234 CS global shutter 1920×1200, with IMU) | GMSL2 deserializer board → CSI (NVCSI/Argus) | `isaac_ros_hawk` (NVIDIA ROS2 driver for this exact camera; topic names `front_stereo_camera`, `left_stereo_camera`, `right_stereo_camera`) + kernel `.ko` from Leopard | <https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_nova> (packages `isaac_ros_hawk`, `isaac_ros_owl`) · docs <https://nvidia-isaac-ros.github.io/v/release-3.1/repositories_and_packages/isaac_ros_nova/isaac_ros_hawk/index.html> · Leopard JetPack 5 driver guide (R35.5.0, AGX Orin, max96712.ko) <https://leopardimaging.com/wp-content/uploads/2024/04/AR0234CS-GMSL2-STEREO-R35.5.0-AGX-ORIN_20240329_Driver_Guide.pdf> [S31][S32] | Installed by `nova-carter-init` (JetPack 5.1.2 path, `carter-init` stage); runs inside the `nova_carter_bringup` container |
| Leopard Imaging Owl fisheye (`front_fisheye_camera`) | GMSL/CSI like the Hawks | `isaac_ros_owl` | same `isaac_ros_nova` repository [S31] | same |

Notes:
- On JetPack 5 the Hawk/Owl stack is the `isaac_ros_nova` drivers (Argus-based). The newer `isaac_ros_sipl_camera` (<https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_sipl_camera>) is the SIPL/NITROS driver validated on JetPack 7 — reference only, not the supported baseline here. [S33]
- `vendor/rplidar_tools` is a vendored copy of Slamtec's IP-assignment utilities (`set_rplidar_ip`, `show_112`, `show_1213`); keep it as is — it is what performs the physical front/rear IP split.
- Sensor NIC is the on-board NVIDIA ethernet (`eno1`, host `192.168.1.100`); the PCIe 10 GbE port is for the host network, not sensors. [S12]

## Wheelbase (Segway RMP220)

- Differential drive with caster wheels; tow handle above the casters; red **E-Stop** below the tow handle — press to engage (cuts motor power, robot can still coast / roll on slopes), twist clockwise to release. [S3]
- Firmware updates via RMP220 SDK (`vendor/RMP220-SDK`, Carterinit `chassis` stage).
- The host talks to the base over USB-serial; teleop logs `Failed to enable host control at startup` when this link fails → Segway support (hardware/firmware). [S6]

## Power and physical

- Weight ≈ 49.6 kg; payload up to 50 kg; battery 1033 Wh; charger 42 V / 5 A; can be charged powered on or off. [S1][S2]
- Wi-Fi 5, Bluetooth 5.0. [S1]
- Corner LED panels flash white during boot, then green. [S3]
- **No movement commands are accepted while the charger is plugged in.** [S3]

## Indicators

| State | Meaning |
|---|---|
| Yellow/amber | Boot / idle: host not in control mode (default). [S3][S6] |
| Green | Jetson actively communicating with the wheelbase (after teleop). [S3] |
| Red | Error or E-Stop pressed. [S3] |
| Red + continuous beep at power-up | E-Stop engaged. [S7] |

## Safety notes from the official guide

- Learn controls in an open area; hard stops while moving forward can make the robot overshoot backwards.
- After any impact inspect chassis and IR-emitting sensor windows; if damaged do not power on — use the tow handle and contact Segway.
- Never open panels or loosen sensors. [S3]
