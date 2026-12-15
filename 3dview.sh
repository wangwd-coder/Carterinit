#!/bin/bash
# 3D lidar RViz view -> carterinit view-3d
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/carterinit" view-3d "$@"
