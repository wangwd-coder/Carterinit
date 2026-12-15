# Official setup order and Carterinit stage mapping

## Official order (NVIDIA / Segway documentation)

1. **Compute setup** — flash JetPack (Jetson Platforms) on the AGX Orin. [S23][S25]
2. **Jetson setup** — SSD: either flash L4T directly onto the NVMe, or keep the eMMC root and add the SSD as extra storage, then move the Docker data directory onto it. [S25]
3. **Developer environment setup** — Isaac ROS Docker development environment (`run_dev.sh`), Isaac apt repository, core ROS 2 packages. [S18][S19]
4. **Nova Carter getting started** — network, nova-orin-init (`curl … | sudo bash` one-liner in the docs, which points at an NVIDIA-internal repo; use the public apt source in [`software-stack.md`](software-stack.md)), reboot, run the preflight checker, pair the gamepad, teleop. [S3][S23]
5. **Isaac ROS samples / demos** — teleop, navigation (Isaac Perceptor + AMCL + Nav2), visual SLAM, Nvblox. [S4][S22]

Segway's Quick Start Guide (PDF) and the Nova Carter Product Manual cover the same order plus hardware preparation (lidar cover, E-Stop, charger). [S3][S7]

## Carterinit stages

```
project → tools → ros2 → led → chassis → lidar-clone → lidar-build → ssd → rplidar → carter-init → nova-init → docker → tests
```

| Stage | Official step | What it does | Gate |
|---|---|---|---|
| `project` | — | Copies the repository to the staging directory (`DESKTOP_DIR/NV`, default `$HOME/NV`) and makes `*.sh` executable; refuses dangerous target paths. | always |
| `tools` | Developer env | `apt install` build-essential, cmake, git, boost/pcap/pcl/protobuf/yaml-cpp headers, pip/venv, parted, rsync, gnupg. | `RUN_INSTALL_TOOLS` |
| `ros2` | Developer env | ROS 2 Humble base + colcon metadata. | `RUN_INSTALL_ROS2` |
| `led` | — | Flashes the LED bar firmware (bossac). Carter only. | `ENABLE_LED_FIRMWARE` |
| `chassis` | — | Flashes the Segway RMP220 chassis firmware. Carter only. | `ENABLE_CHASSIS_FIRMWARE` |
| `lidar-clone` | — | Clones Hesai / SLLidar ROS 2 driver sources. | `ENABLE_LIDAR` |
| `lidar-build` | — | colcon-build the lidar workspace on the SSD. | `ENABLE_LIDAR` |
| `ssd` | Jetson setup | Formats `/dev/nvme0n1` (confirm), mounts at `/mnt/nova_ssd`, moves Docker data-root. | `ENABLE_SSD_FORMAT` |
| `rplidar` | Nova Carter getting started | Builds `rplidar_tools`, assigns front `.2` / rear `.3` (physical unplug/plug). | `ENABLE_RPLIDAR_IP` |
| `carter-init` | Nova Carter getting started (JetPack 5) | **Supported path.** Installs `packages/nova-carter-init_1.1.0-1_arm64.deb`; refuses on L4T 36. Same step as `install-novainit --install`. | `ENABLE_NOVA_CARTER_INIT` |
| `nova-init` | Nova Carter getting started | Writes `/etc/nova/manager_selection` (`nova-carter` / `nova-devkit`), the public apt source + key, installs `nova-orin-init`. JetPack 6 only, unsupported. | `ENABLE_NOVA_INIT` |
| `docker` | Developer env | Installs Docker + nvidia-container-toolkit, installs `configs/docker/daemon.json` (nvidia runtime, data-root on SSD), pulls the Nova bring-up image (`NOVA_IMAGE_TAG`). | `ENABLE_DOCKER` |
| `tests` | Preflight | Runs `nova_preflight_checker` after a reboot. | `RUN_TEST_AFTER_INSTALL` |

Off-by-default stages are gated by env flags (`config.flag`), so `./new.sh` alone is non-destructive. `--dry-run` prints the plan.

## Reboots

- After `nova-init` (services and device trees from nova-orin-init are loaded at boot; the wallpaper script runs on login).
- After `docker` if the nvidia runtime was newly installed — `daemon.json` is re-read on Docker restart, a reboot is the safe option.
- After `lidar-route --hesai-setup` so `nova-ptp4l@eno1` picks up the new link configuration.

## Post-install helpers

| Command | Purpose |
|---|---|
| `python3 carterinit test` / `./test.sh` | Preflight checker + hint mapping (`commands/test.py::PREFLIGHT_HINTS`) |
| `python3 carterinit lidar-route [--hesai-setup]` | Routes for the 2D lidars, optional Hesai setup script |
| `python3 carterinit bringup [--with-3d-lidar]` | Pull and run the teleop container |
| `python3 carterinit gamepad` | DualSense pairing |
| `python3 carterinit view-2d` / `view-3d` | RViz with the lidar configs from `configs/rviz` |
| `python3 carterinit cleanup --all-downloads` | Remove downloaded archives |
