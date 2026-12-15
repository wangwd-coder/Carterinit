# Troubleshooting

Read top-down; the first matching symptom decides the branch. Agent-orientated condensed version: `.claude/skills/nova-carter-troubleshoot/SKILL.md`.

## LED bar / beeper

| Symptom | Cause | Fix |
|---|---|---|
| Red + continuous beep on power-up | E-Stop engaged | Twist the red E-Stop (rear, above the casters, below the tow handle) clockwise to release. [S7] |
| Yellow/amber after boot | **Normal idle.** Host not yet in control mode. `nova_preflight_checker` results are unrelated. | Start teleop (`python3 carterinit bringup`). Bar turns green once the Jetson communicates with the wheelbase. [S3][S6] |
| Stays amber, teleop logs `Failed to enable host control at startup` | Segway RMP node cannot enable host control (serial/firmware) | Check `/dev/ttyACM*` / `/dev/ttyUSB*`; if present → Segway support (hardware/firmware). [S6] |
| Flashing red while running | Error or E-Stop | Release E-Stop, re-run bringup, read `~/.ros/log/latest/`. [S3] |

The robot ignores movement commands while on the wall charger — unplug before teleop tests. [S3]

## nova_preflight_checker (`./test.sh`)

- 97 pytest items, 30 s per test, run from `/opt/nvidia/nova/python/venv`. [S8]
- `test_phc2sys_offsets` / `test_ptp_lock` → PTP not locked. Wait for `nova-ptp4l@eno1`, confirm the Hesai link (`python3 carterinit lidar-route --hesai-setup`), rerun. [S8][project]
- `test_nvme_parameters` → `cat /sys/module/nvme/parameters/poll_queues`; non-empty means threaded IRQs are configured. Only camera throughput is affected. [S8]
- Hesai / `xt16` unreachable → `ifconfig eno1` must be `192.168.1.100`; `ping 192.168.1.201 -I eno1`. If only Hesai fails: ethernet or power cable at the lidar. [S8]
- `test_hawkeeprom` → camera cable / camera (devkit) — hardware. [project]
- wallpaper test → `sudo bash /opt/nvidia/nova/wallpaper/setup.sh`. [project]
- `nova_preflight_checker: command not found` → nova-orin-init is not installed. [project]
- Large numbers of failures right after install (e.g. 15 failed / 44 errors) → check the JetPack version first (§Installation). [S24]

## Teleop / bring-up container

- Standard invocation in [`software-stack.md`](software-stack.md). Missing `--privileged`, `/dev/*` or `/tmp/argus_socket` → camera and base driver failures. [S4]
- `joy_linux_node: Couldn't open joystick /dev/input/js0. Will retry every second.` → no controller paired (`python3 carterinit gamepad`). If a DualSense is paired and `js0` is still busy, unplug the LED board USB and reboot (it enumerates as a joystick). [S12][project]
- Gamepad paired but robot does not move → hold the enable button (6); turbo 7. `twist_mux`: joy 100 > virtual_joy 60 > nav2 50, so a stale Nav2 goal is overridden only by joy. [S12]
- Many errors and an immediate shutdown at start-up → image tag does not match the JetPack / Isaac ROS version (`NOVA_IMAGE_TAG`); see [`jetpack-compat.md`](jetpack-compat.md). [S4]
- `permission denied … /var/run/docker.sock` → `sudo usermod -aG docker $USER`, log out/in. [project]
- Devkit: camera errors → swap the camera cable first, then the camera. [S17]

## 2D lidars (RPLIDAR S2E)

- Both ship with `192.168.11.2`; `python3 carterinit rplidar --show` lists what is visible. [S13]
- Missed the unplug/plug prompt → `sudo /opt/nvidia/nova/rplidar/setup.sh` or rerun `python3 carterinit rplidar`. [project]
- Neither lidar visible → cables on the wrong port or no route: `python3 carterinit lidar-route`. [project]
- IMU / gyro misconfigured after lidar work → `sudo /opt/nova/nova/segway/reconfigure.sh`. [project]

## Installation

- `Could not resolve host: urm.nvidia.com` → the docs point at an NVIDIA-internal repo. Use the public source in [`software-stack.md`](software-stack.md). [S23]
- `gpg: no valid OpenPGP data found` → download the key manually and dearmor it (public repo command). [S23]
- `nova-orin-init : Depends: nvidia-l4t-core (>= 36.4.0) (< 36.5.0) …` → JetPack 6.2.2 (unsupported). Supported fix: reflash to **JetPack 5.1.2** and use `install-novainit` (legacy deb). Forum reports 6.2.1 works too — at the user's own risk. [S24]
- JetPack 6.0 → `sudo apt install -y nova-orin-init=1.3.1`. [S23]
- `nova-carter-init` is the deprecated JetPack 5 name; use `nova-orin-init`. [S23]

## Hardware checklist before blaming software

E-Stop released · lidar cover removed · charger unplugged · SSD visible in `lsblk` · `cat /etc/nv_tegra_release` is R35.x (JetPack 5.1.2, supported) · ethernet cables on the correct ports. [S3][S25]
