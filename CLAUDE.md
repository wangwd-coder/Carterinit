@AGENTS.md

# Claude Code notes

- Follow `AGENTS.md` ([中文版](AGENTS.zh-CN.md)) for architecture, rules and the verification commands.
- Skills are in `.claude/skills/`; the Nova Carter knowledge base is in `docs/kb/nova-carter/`.
- Never run setup stages, `bringup`, `rplidar` or `lidar-route` on the workstation — robot only. `--dry-run` is fine.
- Never commit or push without an explicit request in the current conversation.
- Reply in the user's language (default Simplified Chinese); code, identifiers and commit messages stay in English.
