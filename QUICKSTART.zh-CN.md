# 快速开始 — 从开箱到遥控（JetPack 5.1.2）

**English** | [简体中文]

这一页给站在机器人前面的人看。工程细节、阶段表和知识库在上一级 [README](README.zh-CN.md)。

受支持基线：**JetPack 5.1.2**（L4T 35.4.1）。自行升级 JetPack 后果自负。

## 0. 需要准备

| 项目 | 说明 |
|---|---|
| Nova Carter（或 Nova Orin Developer Kit） | 急停已释放（拧起红色按钮），雷达红色运输保护盖已拆 |
| 显示器 + 键盘，或网线 + SSH | 安装必须**在机器人上**跑 |
| 机器人能上网 | 直连 Ubuntu / NVIDIA / Docker Hub 源——不需要代理，也不支持代理 |
| 60–90 分钟 | 大部分是 apt 和 docker pull |
| 一台 x86 Ubuntu PC（仅当机器人还不是 5.1.2） | 刷机用，见 [`docs/orin-flashing-guide/`](docs/orin-flashing-guide/README.md) |

动手前先看镜像：

```bash
cat /etc/nv_tegra_release      # 必须是 R35 ...（JetPack 5.1.2）
lsb_release -cs                # jammy
whoami                         # nvidia
```

显示 `R36` 说明有人升过 JetPack。想走受支持路线就刷回 5.1.2。

## 1. 把 Carterinit 放到机器人上

拿到发布包的话解压：

```bash
tar xzf Carterinit-<版本>.tar.gz && cd Carterinit-<版本>
```

或者从 GitHub 拉（需要 `git`）：

```bash
git clone https://github.com/wangwd-coder/Carterinit.git && cd Carterinit
```

## 2. 安装（一条命令）

```bash
ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_CARTER_INIT=true ENABLE_DOCKER=true ./new.sh
```

| 开关 | 放开什么 | 会问你什么 |
|---|---|---|
| `ENABLE_SSD_FORMAT` | 格式化 2 TB NVMe SSD | 确认格式化（输 `y`） |
| `ENABLE_RPLIDAR_IP` | 给两个 2D 雷达配 IP | **拔掉前雷达网线 → 回车 → 插回去**——两台出厂 IP 相同，这步只能手动 |
| `ENABLE_NOVA_CARTER_INIT` | 安装 NVIDIA `nova-carter-init` 包 | 无；安装器若问 2D 雷达 / 陀螺仪配置，答 `yes` |
| `ENABLE_DOCKER` | Docker + 遥控镜像（约 10 GB） | 无 |

日志在 `/tmp/carterinit-install.log`。网络断了就重跑同一条命令——每个阶段都可以重复执行。

只想看计划不动手：`python3 carterinit setup --dry-run`。

## 3. 重启，检查

```bash
sudo reboot
# 重新登录后：
./test.sh
```

预期：列出 ROS 2 topic、摄像头和手柄可见、`nova_preflight_checker` **0 failed**。已知的无害失败会连带修复提示一起打印。

## 4. 开起来

```bash
python3 carterinit gamepad      # DualSense：长按 Create + PS 到灯条闪
python3 carterinit bringup      # 遥控容器
```

- 灯条在 teleop 启动前**一直是琥珀色**——正常。绿色 = Jetson 已接管底盘。
- 拔掉充电器；插着充电器时机器人拒绝一切运动指令。
- 手柄：按住 **6** 使能，**7** 加速。

## 5. 可选

```bash
python3 carterinit lidar-route --hesai-setup    # 3D 雷达（需要 PTP）；之后 bringup --with-3d-lidar
python3 carterinit view-2d / view-3d            # RViz
python3 carterinit cleanup --all-downloads      # 删掉下载的压缩包
```

## 卡住了？

完整症状表：[`docs/kb/nova-carter/troubleshooting.md`](docs/kb/nova-carter/troubleshooting.md)。最常碰到的三个：

| 现象 | 处理 |
|---|---|
| 上电红灯 + 蜂鸣 | 急停被按下——拧起来 |
| 琥珀灯、不动 | 先跑 `bringup`；teleop 起来才会变绿 |
| `Couldn't open joystick /dev/input/js0` | 手柄没配对，或 LED 板 USB 占了 js0——拔掉 LED 板 USB 重启 |
