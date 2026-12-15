"""``carterinit cleanup`` — ship-clean reset after a successful install.

Mirrors the SOP's last step: remove the kit and extracted folders from
~/Downloads so the device leaves the factory clean.
"""
import shutil

from carterinit import config


def build_parser(sub):
    p = sub.add_parser("cleanup", help="Remove kit files from ~/Downloads.")
    p.add_argument("--downloads", action="store_true",
                   help="Delete ~/Downloads/autotest_withproxy*, test_rplidar* and carterinit*.")
    p.add_argument("--all-downloads", action="store_true",
                   help="Delete EVERYTHING in ~/Downloads (the SOP's `rm -r ~/Downloads/*`).")
    return p


def main(args):
    cfg = config.load_config()
    downloads = cfg.home / "Downloads"
    targets = []
    if args.downloads:
        for pattern in ("autotest_withproxy*", "test_rplidar*", "carterinit*"):
            targets += list(downloads.glob(pattern))
    if args.all_downloads:
        targets += [p for p in downloads.glob("*") if p not in targets]
    if not targets:
        print("Nothing to remove" if (args.downloads or args.all_downloads)
              else "Nothing selected; pass --downloads or --all-downloads")
        return 0
    for path in targets:
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        else:
            path.unlink(missing_ok=True)
        print(f"removed {path}")
    return 0
