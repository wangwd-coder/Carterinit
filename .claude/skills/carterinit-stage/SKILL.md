---
name: carterinit-stage
description: Add, change or review a setup stage or CLI subcommand in Carterinit so it follows the registry, util and safety conventions. Use when the user asks to add a step to the installer, change what a stage does, or add a new `python3 carterinit <cmd>` helper.
---

# Add / modify a Carterinit stage or command

Read `AGENTS.md` first (architecture rules). Facts about the robot the step touches are in `docs/kb/nova-carter/`.

## Checklist for a new stage

1. Create `src/carterinit/stages/<name>.py`:
   ```python
   from carterinit import util
   def is_enabled(cfg): return cfg.flag("<flag>")
   def run(cfg, logger):
       util.run(["apt-get", "install", "-y", "pkg"], sudo=True, logger=logger)
   ```
   - shell only via `util.run(...)`; network steps wrapped in `util.retry(..., attempts=cfg.retries)`;
   - destructive steps guarded by `util.confirm(..., assume_yes=cfg.assume_yes)`;
   - Carter-only: `return cfg.device == "carter" and cfg.flag(...)`.
2. Register in `src/carterinit/stages/__init__.py`: import the module, add `Stage("<name>", "<description incl. default>", mod.is_enabled, mod.run)` at the correct position in `STAGES`. Order is the installer order.
3. Add the env flag row to **both** `README.md` and `README.zh-CN.md` stage tables; mention it in the top one-liner if it changes the default flow.
4. New subcommand instead: put behaviour in `src/carterinit/commands/<name>.py::run(args)`, add the subparser in `cli.py`, import the module at the top of `cli.py`, add a wrapper `*.sh` only if the owner wants one, document in both READMEs.

## Verify (workstation-safe)

```bash
python3 -m compileall -q src carterinit
python3 -m pyflakes src carterinit
for c in setup test bringup lidar-route rplidar gamepad cleanup import-ros-key install-novainit view-2d view-3d; do python3 carterinit $c --help >/dev/null || echo FAIL $c; done
python3 carterinit setup --list-stages
python3 carterinit setup --dry-run
```

All must pass before presenting the change. Never execute a real stage on the dev machine.

## Reviewing an existing stage

- Does it log every command it runs (util.run does this automatically)?
- Does it fail loudly (`check=True`) on steps whose failure makes later stages meaningless, and tolerate cosmetic ones?
- Does it work when re-run (idempotent: `grep -qxF || append`, "already installed" is success)?
- Does it respect `cfg.device` where hardware differs between Carter and Devkit?
- Are constants (IPs, paths, versions) justified by the KB? If the KB lacks them, add a cited entry.

## Do not

- Re-introduce proxy or apt-mirror logic (owner removed it on purpose).
- Add pip dependencies; the robot side is stdlib only.
- Commit or push without an explicit request in the current conversation.
