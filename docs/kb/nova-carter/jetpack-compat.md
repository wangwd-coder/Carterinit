# JetPack ↔ Isaac ROS ↔ Nova Orin Init compatibility

**Owner's position: JetPack 5.1.2 is the recommended, supported baseline.** Anything below the first row is reference material collected from NVIDIA's docs and forums; users who upgrade on their own are on their own and should not file issues about it.

Isaac ROS 3.2 targets JetPack **6.2.x** (L4T 36.4.x). Nova Orin Init is published with hard `nvidia-l4t-core` / `nvidia-jetpack` dependency ranges, so the L4T version decides whether `apt install nova-orin-init` even resolves. [S9][S10][S23]

| JetPack | L4T | Isaac ROS | nova-orin-init | Status |
|---|---|---|---|---|
| **5.1.2** | **35.x** | **2.1** | **`nova-carter-init` 1.1.0** (deb in `packages/`, `docs/orin-flashing-guide`) | **Recommended and supported by this project.** [S10][S23] |
| 6.0 | 36.3 | 3.1 | `nova-orin-init` **1.3.1** (pin: `sudo apt install -y nova-orin-init=1.3.1`) | Works with the pin; newer package versions refuse to install. [S23] |
| 6.1 | 36.4.0 | 3.1 | `nova-orin-init` ≥ 1.3.3 | OK per dependency range. [S24] |
| 6.2.1 | 36.4.3 | 3.2 | latest `nova-orin-init` | Reported working (Segway's advice on the forum); unsupported here. [S23][S24] |
| 6.2.2 | 36.5.0 | 3.2 | — | `nova-orin-init` unmet dependencies (`nvidia-l4t-core (>= 36.4.0) (< 36.5.0)`). Not installable. [S24] |

## How to read the version on the robot

```bash
cat /etc/nv_tegra_release          # L4T, e.g. "# R36 (release), REVISION: 4.3, ..."
dpkg -l | grep -E 'nvidia-jetpack|nvidia-l4t-core|nova-orin-init'
cat /etc/nova/manager_selection 2>/dev/null
```

The `nova-init` stage does not check the JetPack version itself — `apt` fails on the dependency ranges above, which is the signal to reflash. `commands/install_novainit.py` is the separate JetPack 5 path using the legacy deb in `packages/`.

## Dependency declaration (apt output on an unsupported image)

```
nova-orin-init : Depends: nvidia-l4t-core (>= 36.4.0-20240912212859) (< 36.5.0-0) but 36.5.0-20250102020513 is to be installed
                 Depends: nvidia-jetpack (>= 6.1+b0) (< 6.3-b0)
                 Depends: ntp but it is not installable
```
The `ntp` line is a consequence of the unresolved l4t/jetpack ranges, not a separate problem. [S24]

## Isaac ROS release pages

- 3.2: `https://nvidia-isaac-ros.github.io/v/release-3.2/` — Jetson JetPack 6.2.x. [S9]
- 3.1: `release-3.1` — JetPack 6.0 (the teleop log in [`software-stack.md`](software-stack.md) was captured on this). [S12]
- 2.1: JetPack 5.1.2 — the `packages/` legacy deb and `docs/orin-flashing-guide` belong here.

## Choosing the bring-up image tag

`NOVA_IMAGE_TAG` must match the Isaac ROS version on the robot (Carterinit default `release_3.2-aarch64`). A 3.1 image on a JetPack 6.2 system (or vice versa) produces many errors at container start-up and an immediate shutdown. [S4][project]
