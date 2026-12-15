# Carterinit（中文）

> English: [README.md](README.md)
> 站在机器人前面？→ [QUICKSTART.zh-CN.md](QUICKSTART.zh-CN.md)（10 步，JetPack 5.1.2）

Nova Carter / Nova Developer Kit (Jetson Orin, Ubuntu 22.04) 出厂装机助手。
一条命令完成：基础工具 → ROS2 → 固件 → 雷达驱动 → SSD 格式化 → 2D 雷达 IP → `nova-orin-init` → Docker + bring-up 镜像 → 自检。

```bash
# 在 Jetson 上（nvidia 用户，sudo 权限）
ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_INIT=true ENABLE_DOCKER=true \
RUN_TEST_AFTER_INSTALL=true ./new.sh
sudo reboot
./test.sh                      # nova_preflight_checker + 硬件检查
python3 carterinit bringup     # 跑 teleop / sensors
python3 carterinit cleanup --all-downloads   # 出厂清理 ~/Downloads
```

上面是 JetPack 6 流程（`nova-orin-init`，不受支持）。受支持的 **JetPack 5.1.2** 基线把 `ENABLE_NOVA_INIT=true RUN_TEST_AFTER_INSTALL=true` 换成 `ENABLE_NOVA_CARTER_INIT=true`——见 [QUICKSTART.zh-CN.md](QUICKSTART.zh-CN.md)。

> 仓库面向海外网络：不换 apt 源、不走代理，nova-init 仓库默认 `NOVA_CDN=com`。

客户发布包：打 tag 即发布（`git tag -a v1.0.0 -m "..." && git push origin v1.0.0`）——[`.github/workflows/release.yml`](.github/workflows/release.yml) 自动构建 `Carterinit-<tag>.tar.gz` + `SHA256SUMS` 并发成 GitHub Release。本地构建同样的产物：`scripts/make_release.sh` → `dist/`。

## 环境要求

| 项目 | 要求 | 检查 |
|---|---|---|
| JetPack | **5.1.2**（L4T 35.x）——支持的基线（`packages/` 里的 `nova-carter-init` 1.1.0，刷机见 `docs/orin-flashing-guide`）。JetPack 6.x **后果自负**：6.0 需 `nova-orin-init=1.3.1`，6.2.2 装不上，6.2.1 据反馈可用 | `cat /etc/nv_tegra_release` |
| 系统 / 用户 | Ubuntu 22.04，`nvidia` 用户且有 sudo | `lsb_release -cs` → `jammy` |
| 网络 | 能直连 `isaac.download.nvidia.com` 和 Docker Hub | `curl -sI https://isaac.download.nvidia.com/nova-init/repos.key` |
| 硬件 | SSD 可见、急停已释放、遥控前拔掉充电器 | `lsblk /dev/nvme0n1` |

版本细节见 [`docs/kb/nova-carter/jetpack-compat.md`](docs/kb/nova-carter/jetpack-compat.md)。自行升级到 5.1.2 之后的版本概不负责，勿提 issue。

## 命令

| 命令 | 说明 |
|---|---|
| `./new.sh` / `setup` | 按阶段执行装机；`--list-stages`、`--dry-run`、`--stage NAME`、`--skip NAME`、`--device`、`--retries N`、`-y` |
| `./test.sh` / `test` | ROS2 topic、Nova tests、`nova_preflight_checker`（失败时给出对应修复提示）、摄像头、手柄、网络 |
| `bringup` | 拉起 bring-up 镜像：carter → `teleop.launch.py enable_3d_lidar:=False`，devkit → `sensors.launch.py`；`--with-3d-lidar` |
| `rplidar` | 给前/后 2D 雷达配 192.168.1.2 / 192.168.1.3（交互拔插网线）；`--show` 仅探测，`--yes` 用 45 s 等待代替回车 |
| `lidar-route` | 把 192.168.1.2/.3 的 /32 路由指到网卡（默认板载 `nvethernet` 口）；`--hesai-setup` 先跑 3D 雷达 setup |
| `gamepad` | 蓝牙配对手柄（DualSense：长按 Create+PS 到蓝灯闪） |
| `cleanup` | 清理 `~/Downloads`（`--downloads` 只删套件，`--all-downloads` 全清） |
| `import-ros-key` / `install-novainit` / `view-2d` / `view-3d` | ROS2 apt key、JetPack 5 时代的 `nova-carter-init` deb、RViz 雷达视图 |

### 半成品续装

阶段都是幂等的，缺什么补什么：

```bash
python3 carterinit setup --list-stages                      # 当前环境下会跑哪些
python3 carterinit setup --dry-run                          # 只打印执行计划
python3 carterinit setup --stage ssd --stage nova-init      # 只跑这两个
python3 carterinit setup --skip led --skip chassis          # 跳过这两个跑其余
NOVA_DEVICE=devkit python3 carterinit setup --stage docker  # devkit 变体
```

## 阶段（`setup --list-stages`）

| 阶段 | 环境变量 | 默认 | 内容 |
|---|---|---|---|
| project | `RUN_STAGE_PROJECT` | on | 同步工程到 `STAGING_DIR` |
| tools | `RUN_INSTALL_TOOLS` | on | 编译工具 + parted/rsync/gnupg |
| ros2 | `RUN_INSTALL_ROS2` | on | Ubuntu 版本匹配的 ROS2 |
| led | `ENABLE_LED_FIRMWARE` | off | LED 板固件 |
| chassis | `ENABLE_CHASSIS_FIRMWARE` | off | RMP220 底盘固件 |
| lidar-clone / lidar-build | `ENABLE_LIDAR` (+`ENABLE_HESAI_3D`) | off | 雷达 SDK/ROS2 驱动 |
| ssd | `ENABLE_SSD_FORMAT` | off | `/dev/nvme0n1` 无分区时 GPT + ext4（需确认，`-y` 跳过） |
| rplidar | `ENABLE_RPLIDAR_IP` | off | 仅 carter；前雷达 .2 / 后雷达 .3 |
| carter-init | `ENABLE_NOVA_CARTER_INIT` | off | **JetPack 5.1.2 路线**：装 `packages/nova-carter-init_1.1.0-1_arm64.deb`；L4T 36 上直接拒绝 |
| nova-init | `ENABLE_NOVA_INIT` | off | 写 `/etc/nova/manager_selection`，官方 apt 源，重试安装，壁纸脚本 |
| docker | `ENABLE_DOCKER` | off | docker.io，data-root → `/mnt/nova_ssd/docker`，拉取 bring-up 镜像 |
| tests | `RUN_TEST_AFTER_INSTALL` | off | 同 `test` |

## 环境变量

| 变量 | 默认 | 说明 |
|---|---|---|
| `NOVA_DEVICE` | `carter` | `carter` / `devkit` |
| `NOVA_CDN` | `com` | `com`（isaac.download.nvidia.com）或 `cn` |
| `NOVA_IMAGE_TAG` | `release_3.2-aarch64` | bring-up 镜像 tag |
| `RETRIES` | `5` | nova-init / docker pull 重试次数 |
| `ASSUME_YES` | 关 | 拔线提示改为 45 s 等待，格式化自动确认 |
| `DESKTOP_DIR` / `STAGING_DIR` / `LOG_FILE` / `ROS2_VERSION` / `UBUNTU_CODENAME` | 原值 | 路径与版本覆盖 |

## 目录

```
configs/docker/daemon.json      docker 配置（nvidia runtime，data-root 在 SSD）
vendor/rplidar_tools/           set_rplidar_ip / show_112 / show_1213 源码 + CMakeLists
src/carterinit/stages/          各阶段实现
src/carterinit/commands/        子命令
docs/kb/nova-carter/            知识库（硬件、网络、软件栈、故障排查）
AGENTS.md / AGENTS.zh-CN.md    面向 AI Agent 的工程说明（EN / 中文）
```

## AI Agent

Agent 改这个仓库前先读 [`AGENTS.zh-CN.md`](AGENTS.zh-CN.md)（[English](AGENTS.md)；架构规则、验证命令、已知坑）。任务手册在 [`.claude/skills/`](.claude/skills/)：

| Skill | 用途 |
|---|---|
| `carterinit-stage` | 新增 / 修改阶段或子命令 |
| `nova-carter-setup` | 从头或半成品跑完整装机 |
| `nova-carter-troubleshoot` | LED、preflight、遥控、雷达、安装报错 |
| `nova-carter-kb` | 使用与扩展知识库 |

机器人事实（硬件、网络规划、软件栈、JetPack 兼容、故障排查、来源）收录在 [`docs/kb/nova-carter/`](docs/kb/nova-carter/README.md)。

## 装机后提示

- 有问题先查症状表：[`docs/kb/nova-carter/troubleshooting.md`](docs/kb/nova-carter/troubleshooting.md)（LED 颜色、preflight 失败、遥控、雷达、安装报错）。
- 查完还有 bug？看[如何提 Issue](docs/filing-issues.md)——bug 表单要日志尾部、灯条颜色和对应领域的两条诊断命令，发之前先读。
- `nova-init` 之后必须 `sudo reboot`；壁纸脚本已自动执行，若 preflight 仍报 wallpaper 错误重跑 `sudo bash /opt/nvidia/nova/wallpaper/setup.sh`。
- 2D 雷达配置提示错过：`sudo /opt/nvidia/nova/rplidar/setup.sh` 或 `python3 carterinit rplidar`；陀螺仪：`sudo /opt/nvidia/nova/segway/reconfigure.sh`。
- `test_phc2sys_offsets` 失败：等 PTP 锁定后重跑；`ptp_lock` 失败通常和 3D 雷达相关，走 `lidar-route --hesai-setup`。
- 遥控时手柄无响应：bringup 读 `/dev/input/js0`，LED 板 USB 占用 js0 时拔掉 LED 板 USB 再重启。
- devkit 相机报错：先换线再换相机。
