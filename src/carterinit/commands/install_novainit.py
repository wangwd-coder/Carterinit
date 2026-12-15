"""``carterinit install-novainit`` — legacy nova-carter-init package (JetPack 5 only).

The deb depends on JetPack 5.x and fails on JetPack 6.2, so installation is
skipped unless ENABLE_NOVA_CARTER_INIT=true or --install is given.
"""
from carterinit import util
from carterinit.config import env_bool, load_config

_NOVA_DEB = "nova-carter-init_1.1.0-1_arm64.deb"


def main(args):
    cfg = load_config()

    for scope in ("all", "default", "lo"):
        util.run(["sysctl", "-w", f"net.ipv6.conf.{scope}.disable_ipv6=1"], sudo=True)

    deb = cfg.package_dir / _NOVA_DEB
    if args.install or env_bool("ENABLE_NOVA_CARTER_INIT", False):
        util.require_file(deb)
        util.run(["apt", "install", str(deb)], sudo=True)
        print("nova-carter-init installed")
    else:
        print(
            "Skipping legacy nova-carter-init package installation "
            "(JetPack 5 only; enable with ENABLE_NOVA_CARTER_INIT=true or --install)"
        )
    return 0
