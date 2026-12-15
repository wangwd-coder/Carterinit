# AGENTS.zh-CN.md — AI 编码代理工作指南

[English](AGENTS.md) | **简体中文**

你在维护 **Carterinit**：NVIDIA **Nova Carter** / **Nova Orin Developer Kit** 机器人的出厂装机助手（Jetson AGX Orin、Ubuntu 22.04、ROS 2 Humble、Isaac ROS 3.x）。
先读这个文件，它是地图。机器人领域事实（硬件、网络规划、LED 语义、JetPack 兼容、故障排查）在 [`docs/kb/nova-carter/`](docs/kb/nova-carter/README.md)——别猜，先查。

## 这个工具是什么

一个纯标准库的 Python 3 CLI（`src/carterinit/`）加几个薄 shell 包装。它**在机器人上**以 `nvidia` 用户 + sudo 运行，把 NVIDIA/Segway 多份文档的装机流程收成一条分阶段命令：

```
project → tools → ros2 → led → chassis → lidar-clone → lidar-build → ssd → rplidar → carter-init → nova-init → docker → tests
```

Owner 已经拍板的产品决策（不要重新讨论）：

- 目标网络是**海外/原生**环境：**无代理、不换 apt 源、无 Clash**。所有代理相关代码是刻意删掉的。
- nova-init apt 源默认 `NOVA_CDN=com`（`isaac.download.nvidia.com`）；`cn` 只是兜底开关。
- 默认设备 `carter`；`devkit`（Nova Orin Developer Kit）是一等公民，通过 `--device` / `NOVA_DEVICE` 切换。
- **JetPack 5.1.2 是推荐且受支持的基线**（`nova-carter-init` 旧版 deb）。JetPack 6 / `nova-orin-init` 路线仅作参考——自行升级者后果自负。文档和回答里不要"推荐"6.x。
- 默认关闭的阶段由环境变量门控（见 `config.flag`），所以直接 `./new.sh` 不具破坏性。

## Agent 应该跑的命令

| 用途 | 命令 |
|---|---|
| 全量语法检查 | `python3 -m compileall -q src carterinit` |
| Lint（必须干净） | `python3 -m pyflakes src carterinit`（缺就 `pip3 install pyflakes`） |
| CLI 冒烟 | `for c in setup test bringup lidar-route rplidar gamepad cleanup import-ros-key install-novainit view-2d view-3d; do python3 carterinit $c --help >/dev/null \|\| echo FAIL $c; done` |
| 阶段列表 / 演练 | `python3 carterinit setup --list-stages` · `python3 carterinit setup --dry-run` |
| 真实运行（仅机器人） | `ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_INIT=true ENABLE_DOCKER=true RUN_TEST_AFTER_INSTALL=true ./new.sh` |

JetPack 5.1.2（受支持）运行：`ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_CARTER_INIT=true ENABLE_DOCKER=true ./new.sh`。客户文档：`QUICKSTART.md` / `QUICKSTART.zh-CN.md`；发布包：`scripts/make_release.sh`。

没有单元测试套件；CLI 在真机上验证。Owner 不要求就保持这样。**任何碰磁盘、网卡、apt 源、固件的操作都只在真机做——绝不在开发 Mac 上执行。** `--dry-run` 在哪都安全。

## 仓库地图

```
carterinit                      CLI 入口（把 src/ 加进 sys.path，调 cli.main）
new.sh test.sh 2dview.sh 3dview.sh import_ros_key.sh install_novainit.sh   包装脚本
src/carterinit/
  cli.py            argparse；`setup` + 每个助手一个子命令；阶段选择按 STAGES 顺序
  config.py         Config dataclass，环境变量解析（env_bool/env_int），device/cdn/image 解析，detect_* 辅助
  log.py            Logger.log / close（stdout + 可选文件）
  util.py           run(cmd, sudo=…), retry(), confirm(), prompt(), ping()/wait_for_ping(), which(), require_arm64()
  stages/__init__.py   Stage dataclass + STAGES 注册表（顺序和描述都在这里）
  stages/<name>.py     每阶段一个模块：is_enabled(cfg) + run(cfg, logger)
  commands/<name>.py   每子命令一个模块：run(args)（加辅助函数）
scripts/make_release.sh        客户发布包（HEAD 的 git archive）
.github/workflows/release.yml  推 `v*` tag → 自动发 GitHub Release（tarball + SHA256SUMS，无需密钥）
QUICKSTART.md / .zh-CN.md      面向客户的 10 步指南（EN / 中文）
configs/docker/daemon.json     nvidia runtime + data-root 在 SSD
configs/launch, configs/rviz   拷进雷达工作空间的文件
vendor/LED, vendor/RMP220-SDK  固件 + 烧录工具（bossac）
vendor/rplidar_tools           set_rplidar_ip / show_112 / show_1213 源码（运行时 cmake 编译）
packages/                      离线 deb/zip（JetPack 5 时代 nova-carter-init，Hesai ROS2 zip）
docs/orin-flashing-guide/      JetPack 5.1.2 刷机笔记
docs/kb/nova-carter/           知识库（硬件、网络、软件、故障排查、来源）
docs/filing-issues.md          如何提 Issue（EN/中文）；表单在 .github/ISSUE_TEMPLATE/——替 owner 提 issue 前先读
.claude/skills/                给 agent 的任务技能（见下）
AGENTS.md / AGENTS.zh-CN.md    本指南，英文 + 中文（保持同步）
CLAUDE.md                      Claude Code 指向本指南的入口
```

## 架构规则

1. **阶段是声明式条目。** 新增阶段：建 `stages/<name>.py`，实现 `is_enabled(cfg)` 和 `run(cfg, logger)`，在 `stages/__init__.py` 里 import，把 `Stage(...)` 按正确位置追加到 `STAGES`，在 `README.md` + `README.zh-CN.md` 阶段表里补文档。CLI 自动识别（`--stage`、`--skip`、`--list-stages`）。
2. **命令是 `commands/` 下的模块。** 每个暴露 `run(args)`。在 `cli.py` 注册（顶部 import，加 subparser）。参数解析留在 `cli.py`，行为放模块里。
3. **所有 shell 调用走 `util.run()`**（提供 `sudo`、`check`、`capture`、日志）。阶段/命令里绝不直接调 `subprocess`。
4. **凡依赖网络的重试**：`util.retry(..., attempts=cfg.retries)`（apt、curl、docker pull）。机器人网络不稳是常态。
5. **破坏性操作先问**：`util.confirm(question, assume_yes=cfg.assume_yes)`；`-y`/`ASSUME_YES` 只是把提示变成固定等待，绝不等于静默 yes。
6. **Carter 专属阶段在 `is_enabled` 里检查设备**（`cfg.device == "carter"`）；devkit 专属逻辑同样分支。
7. 机器人端只用标准库。运行时无 pip 依赖。
8. 代码和 `README.md` 用英文；`README.zh-CN.md` 用中文。两个 README——以及 `AGENTS.md` / `AGENTS.zh-CN.md`——内容变了就一起同步。
9. 属于机器人事实的设备路径 / IP / 版本放知识库；只有代码真正需要的值才作为模块常量存在（例如 `stages/rplidar.py::DEST_FRONT = "192.168.1.2"`）。

## 已知的坑（踩过才知道）

- 任何命令模块里的 `IndentationError` 会让**整个 CLI** 挂掉（`cli.py` 顶部 import 了所有模块）。每次改完都跑一遍上面的冒烟循环。
- `bringup` 在 Carter 上默认 `teleop.launch.py enable_3d_lidar:=False`；3D 雷达要先 PTP 锁定并配好路由（`lidar-route --hesai-setup`），所以 `--with-3d-lidar` 是可选项。
- 2D 雷达 IP 分配是**物理的**：工具会让操作员拔插前雷达，因为两台出厂 IP 相同（`192.168.11.2`）。别"优化"掉这一步。
- Preflight 失败靠 **pytest 用例名的正则**映射成提示，在 `commands/test.py::PREFLIGHT_HINTS`；新提示加在那里，模式保持小写。
- LED 灯条**在有应用把 Segway 底盘切到控制模式之前一直是琥珀色**——这是正常状态，不是故障。`nova_preflight_checker` 结果与 LED 无关（见知识库）。
- 不要提交密钥、代理配置或大二进制。仓库在 GitHub 公开（`wangwd-coder/Carterinit`）。

## 提交策略

- Owner 在当前对话里明确要求之前，**不要** commit 或 push。准备好改动、跑完上面的检查、给出总结即可。
- 提交信息是简短的英文祈使句（"Add SSD stage"、"Repo-wide cleanup"）。

## Skills

任务手册在 `.claude/skills/*/SKILL.md`。动手前先读匹配请求的那一个：

- `carterinit-stage` — 正确地新增或修改装机阶段 / 子命令。
- `nova-carter-setup` — 端到端跑通或修复机器人装机（顺序、开关、重启、验证）。
- `nova-carter-troubleshoot` — LED 颜色、preflight 失败、teleop/Segway 报错、雷达和相机问题。
- `nova-carter-kb` — 如何使用和扩展 `docs/kb/nova-carter/` 知识库。
