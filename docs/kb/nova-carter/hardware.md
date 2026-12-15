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
