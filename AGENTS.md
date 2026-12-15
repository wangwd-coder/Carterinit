# AGENTS.md — working guide for AI coding agents

**English** | [简体中文](AGENTS.zh-CN.md)

You are working on **Carterinit**, a factory-setup helper for NVIDIA **Nova Carter** / **Nova Orin Developer Kit** robots (Jetson AGX Orin, Ubuntu 22.04, ROS 2 Humble, Isaac ROS 3.x).
Read this file first; it is the map. Domain facts (hardware, network plan, LED semantics, JetPack compatibility, troubleshooting) live in [`docs/kb/nova-carter/`](docs/kb/nova-carter/README.md) — consult it before guessing.

## What this tool is

A stdlib-only Python 3 CLI (`src/carterinit/`) plus thin shell wrappers. It runs **on the robot** as the `nvidia` user with sudo, and turns the multi-document NVIDIA/Segway setup into one staged command:

```
project → tools → ros2 → led → chassis → lidar-clone → lidar-build → ssd → rplidar → carter-init → nova-init → docker → tests
```

Hard product decisions already made by the owner (do not re-litigate):

- Target network is the **overseas/stock** one: **no proxy, no apt mirror swap, no Clash**. Anything proxy-related was removed on purpose.
- The nova-init apt repo defaults to `NOVA_CDN=com` (`isaac.download.nvidia.com`); `cn` is only a fallback switch.
- Default device is `carter`; `devkit` (Nova Orin Developer Kit) is a first-class alternative selected by `--device` / `NOVA_DEVICE`.
- **JetPack 5.1.2 is the recommended, supported baseline** (`nova-carter-init` legacy deb). The JetPack 6 / `nova-orin-init` path is kept for reference only — users who upgrade on their own are on their own. Do not "recommend" 6.x in docs or answers.
- Off-by-default stages are gated by env flags (see `config.flag`), so a plain `./new.sh` is non-destructive.

## Commands an agent should run

| Purpose | Command |
|---|---|
| Syntax check everything | `python3 -m compileall -q src carterinit` |
| Lint (must be clean) | `python3 -m pyflakes src carterinit` (install with `pip3 install pyflakes` if missing) |
| CLI smoke test | `for c in setup test bringup lidar-route rplidar gamepad cleanup import-ros-key install-novainit view-2d view-3d; do python3 carterinit $c --help >/dev/null || echo FAIL $c; done` |
| Stage list / dry run | `python3 carterinit setup --list-stages` · `python3 carterinit setup --dry-run` |
| Real run (on the robot only) | `ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_INIT=true ENABLE_DOCKER=true RUN_TEST_AFTER_INSTALL=true ./new.sh` |

JetPack 5.1.2 (supported) run: `ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_CARTER_INIT=true ENABLE_DOCKER=true ./new.sh`. Customer docs: `QUICKSTART.md` / `QUICKSTART.zh-CN.md`; release tarball: `scripts/make_release.sh`.

There is no unit-test suite; the CLI is exercised on hardware. Keep it that way unless the owner asks for tests. **Anything that touches disks, network interfaces, apt sources or firmware is hardware-only — never execute it on the dev Mac.** `--dry-run` is safe everywhere.

## Repository map

```
carterinit                      CLI entry (sets sys.path to src/, calls cli.main)
new.sh test.sh 2dview.sh 3dview.sh import_ros_key.sh install_novainit.sh   wrappers
src/carterinit/
  cli.py            argparse; `setup` + one subcommand per helper; stage selection follows STAGES order
  config.py         Config dataclass, env parsing (env_bool/env_int), device/cdn/image resolution, detect_* helpers
  log.py            Logger.log / close (stdout + optional file)
  util.py           run(cmd, sudo=…), retry(), confirm(), prompt(), ping()/wait_for_ping(), which(), require_arm64()
  stages/__init__.py   Stage dataclass + STAGES registry (ordering + descriptions live HERE)
  stages/<name>.py     one module per stage: is_enabled(cfg) + run(cfg, logger)
  commands/<name>.py   one module per subcommand: run(args) (plus helper functions)
scripts/make_release.sh        customer tarball (git archive of HEAD)
.github/workflows/release.yml  tag `v*` → GitHub Release with the tarball + SHA256SUMS (no secrets)
QUICKSTART.md / .zh-CN.md      customer-facing 10-step guide (EN / 中文)
configs/docker/daemon.json     nvidia runtime + data-root on the SSD
configs/launch, configs/rviz   files copied into the lidar workspaces
vendor/LED, vendor/RMP220-SDK  firmware + flashing tools (bossac)
vendor/rplidar_tools           set_rplidar_ip / show_112 / show_1213 sources (built with cmake at run time)
packages/                      offline debs/zips (legacy JetPack 5 nova-carter-init, Hesai ROS2 zip)
docs/orin-flashing-guide/      JetPack 5.1.2 flashing notes
docs/kb/nova-carter/           knowledge base (hardware, network, software, troubleshooting, sources)
docs/filing-issues.md          how to file an issue (EN/中文); forms in .github/ISSUE_TEMPLATE/ — read before opening one for the owner
.claude/skills/                task skills for agents (see below)
AGENTS.md / AGENTS.zh-CN.md    this guide, English + Chinese (keep in sync)
CLAUDE.md                      Claude Code pointer to this guide
```

## Architecture rules

1. **Stages are declarative entries.** To add a stage: create `stages/<name>.py` with `is_enabled(cfg)` and `run(cfg, logger)`, import it in `stages/__init__.py`, append a `Stage(...)` to `STAGES` at the right position, document it in `README.md` + `README.zh-CN.md` stage tables. The CLI picks it up automatically (`--stage`, `--skip`, `--list-stages`).
2. **Commands are modules under `commands/`.** Each exposes `run(args)`. Register in `cli.py` (import at top, add the subparser). Keep argument parsing in `cli.py`, behaviour in the module.
3. **All shell goes through `util.run()`** (gives `sudo`, `check`, `capture`, logging). Never call `subprocess` directly from a stage/command.
4. **Retry anything network-bound** with `util.retry(..., attempts=cfg.retries)` (apt, curl, docker pull). Robots on flaky links are the norm.
5. **Destructive actions ask first** via `util.confirm(question, assume_yes=cfg.assume_yes)`; `-y`/`ASSUME_YES` turns prompts into fixed waits, never into silent yes.
6. **Carter-only stages check the device** (`cfg.device == "carter"`) in `is_enabled`; devkit-only logic branches the same way.
7. Stdlib only on the robot side. No pip dependencies at run time.
8. English in code and `README.md`; Chinese in `README.zh-CN.md`. Keep both READMEs — and both `AGENTS.md` / `AGENTS.zh-CN.md` — in sync when their content changes.
9. Device paths / IPs / versions that are facts about the robot belong in the KB; only the values the code needs live as module constants (e.g. `stages/rplidar.py::DEST_FRONT = "192.168.1.2"`).

## Known traps (learned the hard way)

- An `IndentationError` in any command module breaks the **whole CLI** (every module is imported at top of `cli.py`). Run the smoke loop above after every change.
- `bringup` runs `teleop.launch.py enable_3d_lidar:=False` on Carter by default; the 3D lidar needs PTP lock and its route first (`lidar-route --hesai-setup`), hence `--with-3d-lidar` is opt-in.
- The 2D lidar IP assignment is **physical**: the tool asks the operator to unplug/plug the front lidar because both units ship with the same factory IP (`192.168.11.2`). Do not "optimise" this away.
- Preflight failures are mapped to hints by **regex on the pytest test name** in `commands/test.py::PREFLIGHT_HINTS`; add new hints there, keep patterns lowercase.
- The LED bar stays **amber until an app puts the Segway base into control mode** — that is normal, not a fault. `nova_preflight_checker` results have no relation to the LED (see KB).
- Do not commit secrets, proxy configs or large binaries. The repo is public on GitHub (`wangwd-coder/Carterinit`).

## Commit policy

- Do **not** commit or push unless the owner explicitly asks in the current conversation. Prepare changes, run the checks above, and present a summary instead.
- Commit messages are short English imperatives ("Add SSD stage", "Repo-wide cleanup").

## Skills

Task-specific playbooks live in `.claude/skills/*/SKILL.md`. Read the one that matches the request before acting:

- `carterinit-stage` — add or modify a setup stage / subcommand correctly.
- `nova-carter-setup` — run or repair the robot setup end-to-end (order, flags, reboots, verification).
- `nova-carter-troubleshoot` — LED colours, preflight failures, teleop/Segway errors, lidar and camera issues.
- `nova-carter-kb` — how to use and extend the knowledge base under `docs/kb/nova-carter/`.
