#!/bin/bash
# Import the ROS2 archive keyring -> carterinit import-ros-key
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/carterinit" import-ros-key "$@"
