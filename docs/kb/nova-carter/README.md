# Nova Carter — knowledge base

Collected facts for AI agents and engineers working on **NVIDIA Nova Carter** (by Segway Robotics) and the **Nova Orin Developer Kit**. Every file cites `[S#]` entries from [`sources.md`](sources.md) (consulted 2026-12-15 unless noted). Facts marked *unverified* come from forum posts or third-party summaries and should be checked on the real robot before relying on them.

| File | Covers |
|---|---|
| [`hardware.md`](hardware.md) | Compute, sensors, wheelbase, power, LEDs, E-Stop, IO panel |
| [`network.md`](network.md) | Interfaces, device IPs, PTP, RPLIDAR factory IPs |
| [`software-stack.md`](software-stack.md) | JetPack/L4T, nova-orin-init, Isaac ROS, `nova_carter` repo, bring-up image, launch arguments, topics |
| [`jetpack-compat.md`](jetpack-compat.md) | JetPack ↔ Isaac ROS ↔ nova-orin-init version matrix |
| [`setup-order.md`](setup-order.md) | Official step order and the mapping to Carterinit stages |
| [`troubleshooting.md`](troubleshooting.md) | Symptom → cause → fix |
| [`sources.md`](sources.md) | All URLs used |

## Quick facts

- **Robot**: Nova Carter, Segway RMP220 wheelbase, differential drive with casters, tow handle, rear E-Stop. Jetson AGX Orin 64 GB, 2 TB NVMe SSD, 10 GbE. Weight ≈ 50 kg, payload up to 50 kg (≈ 100 kg fully loaded). Battery 1033 Wh, charger 42 V / 5 A. Wi-Fi 5, Bluetooth 5.0. [S1][S2][S3]
- **Sensors**: Hesai XT 3D lidar (preflight test names it `xt16`), 2 × Slamtec RPLIDAR S2E 2D lidars (front/rear), 3 × Leopard Hawk AR0234 stereo cameras (front/left/right) + front fisheye camera via the `owl` driver, wheel odometry + IMU. [S4][S8][S12]
- **LED bar (front)**: yellow on boot → **green when the Jetson is actively communicating with the wheelbase** → red on error or E-Stop. Amber is the default idle state; only an application (teleop) switches the base into control mode. [S3][S6]
- **Network**: on-board NVIDIA ethernet port (`nvethernet`, shows as `eno1`) is `192.168.1.100/24`; RPLIDAR front `192.168.1.2`, rear `192.168.1.3`; Hesai `192.168.1.201`; PTP4l runs on that port (`nova-ptp4l@eno1`). RPLIDAR factory defaults: host `192.168.11.5`, lidar `192.168.11.2`. [S5][S6][S13]
- **Software**: Ubuntu 22.04 (`jammy`), ROS 2 Humble. **Supported baseline: JetPack 5.1.2 + Isaac ROS 2.1 + `nova-carter-init` 1.1.0** (deb in `packages/`). JetPack 6.x + Isaac ROS 3.x + `nova-orin-init` is documented here for reference only — upgrading is at the user's own risk (see [`jetpack-compat.md`](jetpack-compat.md)). [S5][S9][S10]
- **Teleop**: `ros2 launch nova_carter_bringup teleop.launch.py` inside the bring-up container; DualSense joystick over Bluetooth; `twist_mux` priorities joy 100 > virtual_joy 60 > nav2 50. [S4][S12]
- **Robot does not move while on the wall charger.** [S3]
