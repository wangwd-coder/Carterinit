#!/bin/bash
# Legacy nova-carter-init package (JetPack 5 only) -> carterinit install-novainit
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/carterinit" install-novainit "$@"
