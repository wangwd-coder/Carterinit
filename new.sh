#!/bin/bash
# One-command setup entrypoint -> carterinit setup
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/carterinit" setup "$@"
