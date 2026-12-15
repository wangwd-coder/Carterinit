"""Stage: sync the project into the staging directory (DESKTOP_DIR/NV)."""
import os
import shutil
from pathlib import Path

_HOME_LIKE = {Path("/"), Path("/root"), Path("/home"), Path("/tmp"), Path("/opt"), Path("/sdcard")}


def is_enabled(cfg):
    return cfg.flag("project")


def _protect_staging_dir(staging: Path, home: Path):
    """Refuse to wipe directories that could destroy user data."""
    resolved = Path(os.path.realpath(staging))
    if resolved in _HOME_LIKE:
        raise RuntimeError(f"Refusing to wipe a dangerous staging directory: {resolved}")
    home_resolved = Path(os.path.realpath(home))
    if resolved == home_resolved or resolved in home_resolved.parents:
        raise RuntimeError(
            f"Refusing to wipe {resolved}: it is the home directory or one of its ancestors"
        )


def run(cfg, logger):
    staging = Path(os.path.realpath(cfg.staging_dir))
    repo_root = Path(os.path.realpath(cfg.repo_root))

    if staging == repo_root:
        logger.log("Current directory is already the staging directory; skipping project sync")
        return

    _protect_staging_dir(staging, cfg.home)

    # Refuse to copy the repository into one of its own ancestors.
    try:
        repo_root.relative_to(staging)
    except ValueError:
        pass
    else:
        raise RuntimeError(
            f"Refusing to sync into {staging}: it contains the repository itself"
        )

    logger.log(f"Syncing project to {staging}")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        repo_root, staging, dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(".git"),
    )
    _chmod_sh(staging)
    logger.log(f"Project synced to {staging}")


def _chmod_sh(root: Path):
    """chmod +x every *.sh within two levels of root (like ``find -maxdepth 2``)."""
    for dirpath, dirnames, filenames in os.walk(root):
        depth = len(Path(dirpath).relative_to(root).parts)
        if depth >= 2:
            dirnames[:] = []
            continue
        for name in filenames:
            if name.endswith(".sh"):
                os.chmod(Path(dirpath) / name, 0o755)
