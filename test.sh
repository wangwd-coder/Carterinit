#!/bin/bash
# Post-install tests -> carterinit test
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/carterinit" test "$@"
