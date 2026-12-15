"""Stage: install base development tools."""
from carterinit import util

_TOOLS = [
    "build-essential", "cmake", "curl", "git", "make", "openssh-client", "unzip",
    "libboost-dev", "libpcap-dev", "libpcl-dev", "libprotobuf-dev",
    "libyaml-cpp-dev", "protobuf-compiler",
    "python3-pip", "python3-setuptools", "python3-venv",
    # used by the field-kit stages: ssd (parted), docker (rsync), nova-init (gnupg)
    "parted", "rsync", "gnupg",
]


def is_enabled(cfg):
    return cfg.flag("tools")


def run(cfg, logger):
    logger.log("Installing base tools")
    util.run(["apt", "update"], sudo=True)
    util.run(["apt", "install", "-y", *_TOOLS], sudo=True)
    logger.log("Base tools installed")
