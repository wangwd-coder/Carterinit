# Quick start — from crate to teleop (JetPack 5.1.2)

[English](QUICKSTART.md) | **简体中文**

This page is for the person standing in front of the robot. Engineering details, the stage table and the knowledge base are one level up in the [README](README.md).

Supported baseline: **JetPack 5.1.2** (L4T 35.4.1). Upgrading JetPack yourself is at your own risk.

## 0. What you need

| Item | Note |
|---|---|
| Nova Carter (or Nova Orin Developer Kit) | E-Stop released (twist the red button), red lidar shipping cover removed |
| Monitor + keyboard, or Ethernet + SSH | The install must run **on the robot** |
| Internet on the robot | Direct access to Ubuntu/NVIDIA/Docker Hub mirrors — no proxy needed and none supported |
| 60–90 minutes | Mostly apt and docker pull |
| A x86 Ubuntu PC (only if the robot is not yet on JetPack 5.1.2) | For reflashing, see [`docs/orin-flashing-guide/`](docs/orin-flashing-guide/README.md) |

Check the image before anything else:

```bash
cat /etc/nv_tegra_release      # must say R35 ... (JetPack 5.1.2)
lsb_release -cs                # jammy
whoami                          # nvidia
```

`R36` means someone already upgraded JetPack. Reflash to 5.1.2 to stay on the supported path.

## 1. Get Carterinit onto the robot

Either unpack the release tarball you were given:

```bash
tar xzf Carterinit-<VERSION>.tar.gz && cd Carterinit-<VERSION>
```

or clone from GitHub (needs `git`):

```bash
git clone https://github.com/wangwd-coder/Carterinit.git && cd Carterinit
```

## 2. Install (one command)

```bash
ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_CARTER_INIT=true ENABLE_DOCKER=true ./new.sh
```

| Flag | What it allows | You will be asked |
|---|---|---|
| `ENABLE_SSD_FORMAT` | Format the 2 TB NVMe SSD | Confirm the format (type `y`) |
| `ENABLE_RPLIDAR_IP` | Assign IPs to the two 2D lidars | **Unplug the front lidar cable, press Enter, plug it back in** — both lidars ship with the same IP, so this step is physical |
| `ENABLE_NOVA_CARTER_INIT` | Install the NVIDIA `nova-carter-init` package | Nothing; the installer may ask about 2D lidar / gyro setup → answer `yes` |
| `ENABLE_DOCKER` | Docker + the teleop image (~10 GB pull) | Nothing |

Log: `/tmp/carterinit-install.log`. If it stops on a network error just re-run the same command — every stage is safe to repeat.

Preview without changing anything: `python3 carterinit setup --dry-run`.

## 3. Reboot, then check

```bash
sudo reboot
# after login:
./test.sh
```

Expected: ROS 2 topics listed, cameras and joystick found, `nova_preflight_checker` with **0 failed**. Known-benign failures are printed with their fix.

## 4. Drive

```bash
python3 carterinit gamepad      # DualSense: hold Create + PS until the light bar blinks
python3 carterinit bringup      # teleop container
```

- The LED bar is **amber until teleop starts** — that is normal. Green = Jetson controls the base.
- Unplug the wall charger; the robot refuses motion commands while charging.
- Joystick: hold **button 6** to enable, **7** for turbo.

## 5. Optional

```bash
python3 carterinit lidar-route --hesai-setup    # 3D lidar (needs PTP); then bringup --with-3d-lidar
python3 carterinit view-2d / view-3d            # RViz
python3 carterinit cleanup --all-downloads      # remove downloaded archives
```

## Stuck?

Symptom → cause → fix table: [`docs/kb/nova-carter/troubleshooting.md`](docs/kb/nova-carter/troubleshooting.md). The three you will actually hit:

| You see | Do |
|---|---|
| Red LED + beep at power | E-Stop is pressed — twist it to release |
| Amber LED, robot won't move | Start `bringup`; it only turns green once teleop is running |
| `Couldn't open joystick /dev/input/js0` | Gamepad not paired, or the LED board USB occupies js0 — unplug it and reboot |
