# Network plan

## Interfaces

| Interface | Role | Address |
|---|---|---|
| `eno1` (NVIDIA on-board ethernet, driver `nvethernet`) | Sensor bus: Hesai 3D lidar, both RPLIDARs, PTP | `192.168.1.100/24` [S5][S6][project] |
| 10 GbE PCIe port | High-speed data / development link | DHCP or static (site specific) [S1] |
| `docker0` | Docker bridge (default) | 172.17.0.1/16 (docker default) |
| Wi-Fi | Operator network | DHCP [S3] |

Carterinit locates the sensor port by driver name: `/sys/class/net/*/device/driver` resolving to `.../nvethernet` (`stages/rplidar.py::find_nova_ethernet`).

## Device addresses on the sensor bus

| Device | IP | Verification |
|---|---|---|
| Jetson (host) | `192.168.1.100` | `ifconfig eno1` [S5] |
| RPLIDAR S2E front | `192.168.1.2` | `ping 192.168.1.2` [S5] |
| RPLIDAR S2E rear | `192.168.1.3` | `ping 192.168.1.3` [project] |
| Hesai 3D lidar | `192.168.1.201` | `ping 192.168.1.201 -I eno1` [S5] |

Because the host is `/24` on `192.168.1.0`, the RPLIDARs are reachable directly; Carterinit additionally installs `/32` routes (`ip route replace 192.168.1.2/32 dev IF`, `.3/32`) so the configuration survives a different netmask (`lidar-route`). [project]

## RPLIDAR factory configuration and IP assignment

- Factory: lidar `192.168.11.2`, host adapter `192.168.11.5`. Both units are identical, which is why the assignment is physical: unplug the **front** lidar → set the remaining (rear) one to `.3` → plug front back in → set it to `.2`. [S13][project]
- Tools: `set_rplidar_ip` (from `rplidar_tools`, built with cmake), also `sudo /opt/nvidia/nova/rplidar/setup.sh`. [project]
- Diagnostic utilities: `show_112` / `show_1213` probes in `vendor/rplidar_tools`.

## PTP (time sync)

- `nova-ptp4l@eno1` service and `nova-ptp-pre` are part of nova-orin-init; PTP lock (`ptp_lock`) tracks the Hesai link. `test_phc2sys_offsets` fails until the link is up and locked. [S8][S12]
- Hesai setup script: `/opt/nvidia/nova/hesai/setup.sh` (Carterinit `lidar-route --hesai-setup`). [project]

## Connectivity checks on the robot

```bash
ip -4 addr show eno1                     # expect 192.168.1.100/24
ip route | grep 192.168.1                # .2/.32 and .3/.32 routes
ping -c2 192.168.1.2 && ping -c2 192.168.1.3
ping -c2 -I eno1 192.168.1.201
systemctl status nova-ptp4l@eno1
```
