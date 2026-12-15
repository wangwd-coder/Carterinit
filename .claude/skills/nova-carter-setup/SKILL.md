---
name: nova-carter-setup
description: Run, resume or repair the end-to-end Nova Carter / Nova Orin Developer Kit setup with Carterinit — correct order of steps, which flags to set, when to reboot, how to verify. Use when the user is bringing up a robot (fresh or half-configured) and asks what to run next.
---

# Nova Carter setup playbook

Domain background: `docs/kb/nova-carter/` (hardware.md, network.md, software-stack.md, jetpack-compat.md).

## Preconditions to confirm before anything else

| Check | Command on the robot | Expected |
|---|---|---|
| Right machine | `uname -m`, `cat /etc/nv_tegra_release` | `aarch64`, L4T **35.x** (JetPack 5.1.2 — the supported baseline). L4T 36.x means the user upgraded JetPack themselves: help only if asked, state that it is unsupported |
| Ubuntu / user | `lsb_release -cs`, `whoami` | `jammy`, `nvidia` with sudo |
| SSD present | `lsblk /dev/nvme0n1` | disk exists (formatting is a gated stage) |
| Robot powered, E-Stop released | LED bar | yellow on boot is normal; red + beep = E-Stop engaged (twist to release) |
| Internet | `curl -sI https://isaac.download.nvidia.com/nova-init/repos.key` | HTTP 200 |

If JetPack is not 5.1.2 and the user wants the supported path, reflash with `docs/orin-flashing-guide`. Do not talk them into 6.x.

## Order (the installer already encodes it)

```
project → tools → ros2 → [led] → [chassis] → [lidar-clone] → [lidar-build] → ssd → rplidar → nova-init → docker → tests
```

1. **Full run (JetPack 5.1.2, supported)**: `ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_CARTER_INIT=true ENABLE_DOCKER=true ./new.sh` (the `carter-init` stage installs the legacy `nova-carter-init` 1.1.0 deb from `packages/`; stand-alone form: `python3 carterinit install-novainit --install`), reboot, `./test.sh`. Do **not** enable the `nova-init` stage on 5.1.2 — it installs `nova-orin-init`, which needs JetPack 6.
   - JetPack 6.x users (unsupported, at their own risk): add `ENABLE_NOVA_INIT=true RUN_TEST_AFTER_INSTALL=true` to the `./new.sh` line instead of `install-novainit`.
   - Devkit: add `NOVA_DEVICE=devkit` (skips rplidar, pulls `nova_developer_kit_bringup`).
2. **Reboot immediately after nova-init** (the CLI prints the hint). Wallpaper script runs on boot.
3. `./test.sh` → `nova_preflight_checker` + topic/camera/joystick checks. Compare against `docs/kb/nova-carter/troubleshooting.md`.
4. `python3 carterinit lidar-route --hesai-setup` if the 3D lidar is used, then `python3 carterinit bringup` (teleop on Carter). LED turns **green** once teleop puts the base into control mode.
5. `python3 carterinit gamepad` → pair DualSense (hold Create+PS until the bar blinks); teleop enable button 6, turbo 7.
6. Ship-clean: `python3 carterinit cleanup --all-downloads`.

## Resuming a half-done robot

Pick only what is missing — stages are idempotent:

```
python3 carterinit setup --stage ssd --stage rplidar --stage nova-init --stage docker   # explicit
python3 carterinit setup --skip led --skip chassis --skip lidar-clone --skip lidar-build  # everything else
python3 carterinit setup --list-stages ; python3 carterinit setup --dry-run               # inspect first
```

Individual helpers: `rplidar`, `lidar-route`, `import-ros-key`, `install-novainit` (legacy JP5 deb only), `bringup`.

## Verification matrix after setup

- `nova_preflight_checker -v` → 0 failed. Known benign failures: NVMe threaded IRQ (camera perf only), Hesai unreachable until `lidar-route --hesai-setup` + PTP lock. Hints are printed by `test.sh`.
- `docker info | grep "Docker Root Dir"` → `/mnt/nova_ssd/docker`.
- `docker images | grep nova_carter_bringup` → `release_3.2-aarch64`.
- `ip -4 addr show eno1` (or the `nvethernet` port) → `192.168.1.100/24`; `ping 192.168.1.2`, `192.168.1.3`, `192.168.1.201`.
- `cat /etc/nova/manager_selection` exists; `systemctl status nova-ptp4l@eno1` active.

## Never

- Run stages on a workstation; only `--dry-run` is safe off-robot.
- Format the SSD without a confirmed backup (`ssd` stage checks for existing partitions, still confirm).
- Add proxy/mirror logic; the stock overseas network is the target.
