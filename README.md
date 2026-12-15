# Carterinit

Factory setup helper for **NVIDIA Nova Carter / Nova Developer Kit** (Jetson Orin, Ubuntu 22.04).
One command runs: base tools → ROS2 → firmware → lidar drivers → SSD format → 2D lidar IPs → `nova-orin-init` → Docker + bring-up image → self-test.

> 中文说明：[README.zh-CN.md](README.zh-CN.md)
> Standing in front of a robot? → [QUICKSTART.md](QUICKSTART.md) (10 steps, JetPack 5.1.2)

```bash
# on the Jetson, as the nvidia user with sudo
ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_INIT=true ENABLE_DOCKER=true \
RUN_TEST_AFTER_INSTALL=true ./new.sh
sudo reboot
./test.sh                                   # nova_preflight_checker + hardware checks
python3 carterinit bringup                  # teleop / sensors
python3 carterinit cleanup --all-downloads  # ship-clean ~/Downloads
```

That is the JetPack 6 flow (`nova-orin-init`, unsupported). On the supported **JetPack 5.1.2** baseline use `ENABLE_NOVA_CARTER_INIT=true` instead of `ENABLE_NOVA_INIT=true RUN_TEST_AFTER_INSTALL=true` — see [QUICKSTART.md](QUICKSTART.md).

The project targets the stock overseas network: no apt mirror swap, no proxy. The nova-init apt repo defaults to `NOVA_CDN=com`.

Customer tarball: push a tag (`git tag -a v1.0.0 -m "..." && git push origin v1.0.0`) — [`.github/workflows/release.yml`](.github/workflows/release.yml) builds `Carterinit-<tag>.tar.gz` + `SHA256SUMS` and publishes them as a GitHub Release. Local build of the same artefact: `scripts/make_release.sh` → `dist/`.

## Requirements

| Item | Expected | Check |
|---|---|---|
| JetPack | **5.1.2** (L4T 35.x) — the supported baseline (`nova-carter-init` 1.1.0 from `packages/`, see `docs/orin-flashing-guide`). JetPack 6.x is **at your own risk**: 6.0 needs `nova-orin-init=1.3.1`, 6.2.1 is reported working, 6.2.2 does not install | `cat /etc/nv_tegra_release` |
| OS / user | Ubuntu 22.04, user `nvidia` with sudo | `lsb_release -cs` → `jammy` |
| Internet | direct access to `isaac.download.nvidia.com` and Docker Hub | `curl -sI https://isaac.download.nvidia.com/nova-init/repos.key` |
| Hardware | SSD visible, E-Stop released, charger unplugged for teleop | `lsblk /dev/nvme0n1` |

Version details: [`docs/kb/nova-carter/jetpack-compat.md`](docs/kb/nova-carter/jetpack-compat.md). Upgrading beyond 5.1.2 yourself is unsupported — do not open issues for it.

## Commands

| Command | What it does |
|---|---|
| `./new.sh` / `setup` | Stage-based setup flow; `--list-stages`, `--dry-run`, `--stage NAME`, `--skip NAME`, `--device`, `--retries N`, `-y` |
| `./test.sh` / `test` | ROS2 topics, Nova tests, `nova_preflight_checker` (prints the matching fix for known failures), cameras, joysticks, network |
| `bringup` | Run the bring-up image: carter → `teleop.launch.py enable_3d_lidar:=False`, devkit → `sensors.launch.py`; `--with-3d-lidar` |
| `rplidar` | Assign 192.168.1.2 / 192.168.1.3 to the front/rear 2D lidars (interactive cable unplug/plug); `--show` probes only, `--yes` turns prompts into 45 s waits |
| `lidar-route` | Point /32 routes for 192.168.1.2/.3 at a NIC (default: the on-board `nvethernet` port); `--hesai-setup` runs the 3D lidar setup first |
| `gamepad` | Pair a controller over Bluetooth (DualSense: hold Create+PS until the light bar blinks) |
| `cleanup` | Clean `~/Downloads` (`--downloads` removes only the kit, `--all-downloads` everything) |
| `import-ros-key` / `install-novainit` / `view-2d` / `view-3d` | ROS2 apt key, legacy JetPack 5 `nova-carter-init` deb, RViz lidar views |

### Resuming a half-configured robot

Stages are idempotent; pick only what is missing:

```bash
python3 carterinit setup --list-stages                      # what would run with the current env
python3 carterinit setup --dry-run                          # execution plan, no changes
python3 carterinit setup --stage ssd --stage nova-init      # only these
python3 carterinit setup --skip led --skip chassis          # everything else
NOVA_DEVICE=devkit python3 carterinit setup --stage docker  # devkit variant
```

## Stages (`setup --list-stages`)

| Stage | Env var | Default | Action |
|---|---|---|---|
| project | `RUN_STAGE_PROJECT` | on | Sync the repo into `STAGING_DIR` |
| tools | `RUN_INSTALL_TOOLS` | on | Build tools + parted/rsync/gnupg |
| ros2 | `RUN_INSTALL_ROS2` | on | ROS2 matched to the Ubuntu release |
| led | `ENABLE_LED_FIRMWARE` | off | LED board firmware (bossac) |
| chassis | `ENABLE_CHASSIS_FIRMWARE` | off | RMP220 chassis firmware |
| lidar-clone / lidar-build | `ENABLE_LIDAR` (+`ENABLE_HESAI_3D`) | off | Lidar SDK / ROS2 drivers |
| ssd | `ENABLE_SSD_FORMAT` | off | GPT + ext4 on `/dev/nvme0n1` when it has no partitions (asks first; `-y` skips) |
| rplidar | `ENABLE_RPLIDAR_IP` | off | Carter only: front lidar .2 / rear .3 |
| carter-init | `ENABLE_NOVA_CARTER_INIT` | off | **JetPack 5.1.2 path**: `packages/nova-carter-init_1.1.0-1_arm64.deb`; refuses on L4T 36 |
| nova-init | `ENABLE_NOVA_INIT` | off | `/etc/nova/manager_selection`, official NVIDIA apt repo, retried install, wallpaper script |
| docker | `ENABLE_DOCKER` | off | docker.io, data-root → `/mnt/nova_ssd/docker`, pull the bring-up image |
| tests | `RUN_TEST_AFTER_INSTALL` | off | Same as `test` |

## Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `NOVA_DEVICE` | `carter` | `carter` / `devkit` |
| `NOVA_CDN` | `com` | `com` (isaac.download.nvidia.com) or `cn` |
| `NOVA_IMAGE_TAG` | `release_3.2-aarch64` | bring-up image tag |
| `RETRIES` | `5` | attempts for nova-init / docker pull |
| `ASSUME_YES` | off | cable prompts become 45 s waits, format is auto-confirmed |
| `DESKTOP_DIR` / `STAGING_DIR` / `LOG_FILE` / `ROS2_VERSION` / `UBUNTU_CODENAME` | as before | path and version overrides |

## Layout

```
carterinit                      CLI entry point (python3, stdlib only)
new.sh / test.sh / *.sh         thin wrappers around the CLI
src/carterinit/stages/          one module per setup stage
src/carterinit/commands/        subcommands
configs/docker/daemon.json      docker: nvidia runtime, data-root on the SSD
configs/launch, configs/rviz    launch / rviz files copied into the lidar workspaces
vendor/LED, vendor/RMP220-SDK   firmware + flashing tools
vendor/rplidar_tools            set_rplidar_ip / show_112 / show_1213 sources + CMakeLists
packages/                       offline debs / zips (JetPack 5 nova-carter-init, Hesai ROS2)
docs/orin-flashing-guide        JetPack 5.1.2 flashing notes
docs/kb/nova-carter/            knowledge base (hardware, network, software stack, troubleshooting)
AGENTS.md / AGENTS.zh-CN.md    engineering guide for AI agents (EN / 中文)
```

## AI agents

Agents working on this repository should read [`AGENTS.md`](AGENTS.md) ([中文版](AGENTS.zh-CN.md)) first (architecture rules, verification commands, known traps). Task playbooks live in [`.claude/skills/`](.claude/skills/):

| Skill | Use for |
|---|---|
| `carterinit-stage` | adding or changing a setup stage / subcommand |
| `nova-carter-setup` | running or resuming the robot setup end-to-end |
| `nova-carter-troubleshoot` | LED, preflight, teleop, lidar, install errors |
| `nova-carter-kb` | using and extending the knowledge base |

Collected facts about the robot (hardware, network plan, software stack, JetPack compatibility, troubleshooting, sources) are in [`docs/kb/nova-carter/`](docs/kb/nova-carter/README.md).

## After install

- Found a real bug or stuck after the table below? [How to file an issue](docs/filing-issues.md) — the bug form asks for the log tail, LED colour and the two diagnostic commands for your area, so read it before posting.
- Something not working? Symptom → cause → fix: [`docs/kb/nova-carter/troubleshooting.md`](docs/kb/nova-carter/troubleshooting.md) (LED colours, preflight failures, teleop, lidar, install errors).
- Reboot right after `nova-init`. The wallpaper script runs automatically; if preflight still reports a wallpaper error run `sudo bash /opt/nvidia/nova/wallpaper/setup.sh`.
- Missed the 2D lidar prompt: `sudo /opt/nvidia/nova/rplidar/setup.sh` or `python3 carterinit rplidar`; gyro: `sudo /opt/nvidia/nova/segway/reconfigure.sh`.
- `test_phc2sys_offsets` fails: wait for PTP lock and rerun. `ptp_lock` usually tracks the 3D lidar link → `lidar-route --hesai-setup`.
- Gamepad does nothing in teleop: bringup reads `/dev/input/js0`; if the LED board occupies it, unplug the LED board USB and reboot.
- Devkit camera errors: swap the cable first, then the camera.
