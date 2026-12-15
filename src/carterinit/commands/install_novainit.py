"""``carterinit install-novainit`` — legacy nova-carter-init package (JetPack 5 only).

The deb depends on JetPack 5.x and fails on JetPack 6, so installation is
skipped unless ENABLE_NOVA_CARTER_INIT=true or --install is given. The same
step is available as the ``carter-init`` setup stage.
"""
from carterinit.config import load_config
from carterinit.stages import carter_init


def main(args):
    cfg = load_config()
    if args.install or cfg.flag("carter-init"):
        carter_init.install(cfg, logger=None)
        print("nova-carter-init installed")
    else:
        print(
            "Skipping legacy nova-carter-init package installation "
            "(JetPack 5 only; enable with ENABLE_NOVA_CARTER_INIT=true or --install)"
        )
    return 0
