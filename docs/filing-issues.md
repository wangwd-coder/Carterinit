# How to file an issue / 如何提 Issue

[English](#english) | [中文](#中文)

---

## English

### Before you open one

1. **Search** closed issues — most first-week problems (red LED + beep, amber LED, `/dev/input/js0`, preflight failures) are already answered.
2. **Read the [troubleshooting table](kb/nova-carter/troubleshooting.md)** and the [Quick start "Stuck?"](../QUICKSTART.md) section.
3. **Confirm the baseline.** JetPack 5.1.2 (`R35` in `/etc/nv_tegra_release`) is the only supported image. On JetPack 6.x say so in the title — we still look, but it is not a bug in this tool.

### Pick the right template

| Template | Use when |
|---|---|
| **Bug report** | A stage, `./test.sh`, `bringup`, a lidar, the gamepad or RViz failed or behaves wrongly |
| **Question** | "How do I …", "Can it …", "Should I …" |

### What makes a report fixable

A maintainer — human or AI agent — can only work from what is in the report. The bug form asks for exactly these; here is why each matters:

| Field | Why it is needed |
|---|---|
| Robot, JetPack, Carterinit version | The same symptom has different causes on L4T 35 vs 36, Carter vs Devkit, old vs new tarball |
| Stage + exact command with every `ENABLE_*` flag | Tells us which code path ran and which destructive steps were allowed |
| Last ~40 lines of `/tmp/carterinit-install.log` | Contains the real error; "it failed" does not |
| LED colour / charger / E-Stop | Red = E-Stop, amber = teleop not running, plugged-in charger blocks motion — three non-bugs that look like bugs |
| Network: stock overseas or proxy/mirror | Proxy and apt-mirror setups are unsupported; knowing this up front avoids a long chase |
| The one or two diagnostic commands for your area (lidar: `ip addr show eno1` + pings; cameras: `ros2 topic list`; gamepad: `ls /dev/input/js*`) | Turns a guess into a diagnosis |

**Do** paste terminal output as text in a fenced block. **Don't** attach screenshots when text exists, and never include passwords, Wi-Fi keys, tokens or proxy configs.

### For AI agents filing on behalf of a user

1. Run the diagnostic commands from the form's "Context" section yourself (they are read-only) and paste the output.
2. Quote the log lines verbatim — do not paraphrase errors.
3. State the Carterinit commit (`git rev-parse --short HEAD`) and the device (`--device`) explicitly.
4. If the troubleshooting table already has a matching row, say which row and why its fix did not apply; otherwise close the issue instead of filing.
5. One problem per issue. Split unrelated failures.

### What happens next

Triage labels: `bug`, `question`, `unsupported-image` (JetPack 6.x), `needs-info` (form incomplete). `needs-info` issues are closed after 14 days without a reply.

---

## 中文

### 提之前

1. **先搜已关闭的 issue**——第一周常见问题（红灯+蜂鸣、琥珀灯、`/dev/input/js0`、preflight 失败）基本都有答案。
2. **看[故障排查表](kb/nova-carter/troubleshooting.md)**和[快速开始的"卡住了？"](../QUICKSTART.zh-CN.md)。
3. **确认基线。** 只有 JetPack 5.1.2（`/etc/nv_tegra_release` 里是 `R35`）受支持。JetPack 6.x 请在标题里写明——我们会看，但这不算本工具的 bug。

### 选对模板

| 模板 | 什么时候用 |
|---|---|
| **Bug report / 问题反馈** | 某个阶段、`./test.sh`、`bringup`、雷达、手柄或 RViz 出错或行为不对 |
| **Question / 使用咨询** | "怎么……"、"能不能……"、"要不要……" |

### 什么样的报告能被修

维护者——人或 AI agent——只能根据报告里的内容工作。Bug 表单要的就是下面这些，每项的用途：

| 字段 | 为什么需要 |
|---|---|
| 机型、JetPack、Carterinit 版本 | 同一现象在 L4T 35 和 36、Carter 和 Devkit、新旧包上原因不同 |
| 阶段 + 带 `ENABLE_*` 开关的完整命令 | 说明跑了哪条代码路径、放开了哪些破坏性步骤 |
| `/tmp/carterinit-install.log` 最后 ~40 行 | 真正的报错在这里；"失败了"三个字没有 |
| 灯条颜色 / 充电器 / 急停 | 红 = 急停，琥珀 = teleop 没起来，插着充电器不动——三个最像 bug 的非 bug |
| 网络：海外直连还是代理/换源 | 代理和换源不受支持；先说清楚省得来回猜 |
| 对应领域的两条诊断命令（雷达：`ip addr show eno1` + ping；相机：`ros2 topic list`；手柄：`ls /dev/input/js*`） | 把猜测变成诊断 |

**要**把终端输出以文本贴在代码块里。**不要**在能复制文本时发截图；不要贴密码、Wi-Fi 密码、token 或代理配置。

### 给代用户提 issue 的 AI agent

1. 表单"Context"里的诊断命令自己跑一遍（都是只读），把输出贴上。
2. 日志原样引用，不要转述报错。
3. 明确写出 Carterinit 提交号（`git rev-parse --short HEAD`）和设备（`--device`）。
4. 排查表里已有对应行的话，说明是哪一行、为什么它的修复不适用；否则不要提 issue。
5. 一个 issue 一个问题，不相关的失败拆开提。

### 后续处理

标签：`bug`、`question`、`unsupported-image`（JetPack 6.x）、`needs-info`（表单没填全）。`needs-info` 14 天无回复自动关闭。
