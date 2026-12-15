#!/bin/bash
# 2D lidar RViz view -> carterinit view-2d
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/carterinit" view-2d "$@"
