---
name: nova-carter-troubleshoot
description: Diagnose Nova Carter symptoms — LED colours, amber "locked" host, nova_preflight_checker failures, Segway/teleop errors, 2D/3D lidar and camera problems, JetPack/nova-orin-init dependency errors. Use when the user reports a robot that does not move, a red/amber LED, failing tests, or install errors.
---

# Nova Carter troubleshooting

> Symptom not in the KB table and it looks like a Carterinit bug? Follow `docs/filing-issues.md` ("For AI agents filing on behalf of a user"): run the read-only diagnostics yourself, quote log lines verbatim, name the commit and device, say which troubleshooting row you checked and why its fix did not apply, one problem per issue.

Full detail with sources: `docs/kb/nova-carter/troubleshooting.md`. Work top-down: the first matching symptom decides the branch.

## 1. LED bar / beeper

| Symptom | Meaning | Action |
|---|---|---|
| Red + continuous beep on power | E-Stop engaged | Twist the red E-Stop (rear, above caster wheels) clockwise to release |
| Yellow/amber after boot | **Normal idle.** Base not yet in control mode. PFC results are unrelated | Start `python3 carterinit bringup` (teleop). Turns green when the Jetson talks to the wheelbase |
| Stays amber and teleop logs `Failed to enable host control at startup` | Host cannot talk to Segway base | Serial/udev check (`ls /dev/ttyACM* /dev/ttyUSB*`), then Segway support (hardware/firmware) |
| Flashing red while running | Error or E-Stop | Release E-Stop, re-run bringup, read `/home/nvidia/.ros/log/latest/` |

Robot ignores movement commands while on the wall charger — unplug before teleop tests.

## 2. nova_preflight_checker (`./test.sh`)

- Runs 97 pytest items under `/opt/nvidia/nova` with `/opt/nvidia/nova/python/venv`. `test.sh` maps failing test names to hints (`commands/test.py::PREFLIGHT_HINTS`).
- `test_phc2sys_offsets` / `ptp_lock` → PTP not locked yet; wait, then rerun. PTP tracks the Hesai link: `python3 carterinit lidar-route --hesai-setup`.
- `test_nvme_parameters` / threaded IRQ → `cat /sys/module/nvme/parameters/poll_queues`; non-empty means configured. Failure only lowers camera throughput.
- Hesai / `xt16` unreachable → `ifconfig eno1` must be `192.168.1.100`; `ping 192.168.1.201 -I eno1`. If only Hesai fails: ethernet or power cable at the lidar.
- `testhawkeeprom` → camera cable/camera swap (devkit) — hardware.
- Wallpaper test → `sudo bash /opt/nvidia/nova/wallpaper/setup.sh`.
- 15 failed / 44 errors right after install on a wrong JetPack → see §5.
- `nova_preflight_checker` not found → nova-orin-init is not installed.

## 3. Teleop / bringup container

- Standard run (what `bringup` does):
  ```
  docker run --privileged --network host -v /dev/*:/dev/* -v /tmp/argus_socket:/tmp/argus_socket \
    -v /etc/nova:/etc/nova nvcr.io/nvidia/isaac/nova_carter_bringup:release_3.2-aarch64 \
    ros2 launch nova_carter_bringup teleop.launch.py enable_3d_lidar:=False
  ```
- `joy_linux_node: Couldn't open joystick /dev/input/js0` → gamepad not paired (`gamepad`) or the LED board occupies js0: unplug the LED board USB and reboot.
- Gamepad paired but no motion → hold enable (button 6); twist_mux priorities: joy 100 > virtual_joy 60 > nav2 50; a stale Nav2 goal can be out-prioritised only by joy.
- Many errors then shutdown on start → usually the wrong Isaac ROS image for the JetPack (3.1 ↔ JP6.0, 3.2 ↔ JP6.2). Check `docker pull` tag vs L4T.
- Docker `permission denied` → user not in docker group; log out/in or `sudo usermod -aG docker $USER`.
- Devkit camera errors → swap the cable first, then the camera.

## 4. 2D lidars (RPLIDAR S2E)

- Both ship with `192.168.11.2`; `python3 carterinit rplidar --show` probes. If neither is visible, the cables are on the wrong port or the interface has no route: `lidar-route`.
- Missed the unplug/plug prompt: `sudo /opt/nvidia/nova/rplidar/setup.sh` or rerun `rplidar`.
- Gyro/IMU misconfigured after lidar work: `sudo /opt/nvidia/nova/segway/reconfigure.sh`.

## 5. nova-orin-init installation

- `Could not resolve host: urm.nvidia.com` → the docs point to an NVIDIA-internal repo. Use the public one (what the `nova-init` stage writes):
  ```
  curl -fsSL https://isaac.download.nvidia.com/nova-init/repos.key | sudo gpg --dearmor | sudo tee /usr/share/keyrings/nvidia-nova.gpg >/dev/null
  echo "deb [signed-by=/usr/share/keyrings/nvidia-nova.gpg] https://isaac.download.nvidia.com/nova-init jammy main" | sudo tee /etc/apt/sources.list.d/nvidia-nova.list
  sudo apt update && sudo apt install -y nova-orin-init
  ```
- `Depends: nvidia-l4t-core (>= 36.4.0) (< 36.5.0) … nvidia-jetpack (>= 6.1) (< 6.3) … ntp` → user is on JetPack 6.2.2 (unsupported). Supported fix: reflash to **JetPack 5.1.2** and use the legacy `install-novainit` path; forum reports 6.2.1 also works, at their own risk.
- JP 6.0 (L4T 36.3) → pin `sudo apt install -y nova-orin-init=1.3.1`.
- `nova-carter-init` → deprecated name; use `nova-orin-init` (the legacy deb in `packages/` is JetPack 5 only).

## Output format for the user

Give: (1) the symptom → cause in one line, (2) exact commands, (3) what to observe after. Cite the KB page for anything non-obvious.
