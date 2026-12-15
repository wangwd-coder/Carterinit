#!/bin/bash
# Build a customer release tarball from HEAD (git archive).
# Usage: scripts/make_release.sh [VERSION]     (default: git short SHA)
# Output: dist/Carterinit-<VERSION>.tar.gz — unpack on the robot and run ./new.sh
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="${1:-$(git rev-parse --short HEAD 2>/dev/null || echo dev)}"
NAME="Carterinit-${VERSION}"
OUT="dist/${NAME}.tar.gz"

if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "warning: tracked files have uncommitted changes; archive uses HEAD" >&2
fi

mkdir -p dist
git archive --format=tar --prefix="${NAME}/" HEAD | gzip -9 > "$OUT"

# sanity: the archive must carry the entry point and the offline payload
for f in new.sh packages/nova-carter-init_1.1.0-1_arm64.deb vendor/rplidar_tools QUICKSTART.md; do
  tar -tzf "$OUT" | grep -q "^${NAME}/${f}" || { echo "FAIL: $f missing from archive"; exit 1; }
done

echo "built $OUT ($(du -h "$OUT" | cut -f1))"
echo "robot side:  tar xzf ${NAME}.tar.gz && cd ${NAME} && ENABLE_SSD_FORMAT=true ENABLE_RPLIDAR_IP=true ENABLE_NOVA_CARTER_INIT=true ENABLE_DOCKER=true ./new.sh"
