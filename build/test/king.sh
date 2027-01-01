#!/usr/bin/env bash
# Build the King in Yellow's rough suit (models/writeking.py, build_king.py) and copy it into the MO2 mod "PAX3". Needs a finished build.sh, and the crown's sources in
# work/king-crown/src (docs/king/crown.md). build/test/king.sh [--build-only | --install-only]; the install stops if the game is running.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
export TMPDIR="$REPO/work/tmp"      # the textures are too big for /tmp, which is memory on the Deck
mkdir -p "$TMPDIR"
if [ "${1:-}" != "--install-only" ]; then
	NEW="$(mktemp -d)"
	trap 'rm -rf "$NEW"' EXIT
	python3 -I -B "$REPO/build/test/build_king.py" "$NEW/PAX3.esp" &
	PLUGIN=$!
	python3 -I "$REPO/models/writeking.py" "$NEW"
	wait "$PLUGIN"
	mkdir -p "$OUT/PAX3"
	cp -r "$NEW/." "$OUT/PAX3/"      # everything is made: only now touch the build
fi
[ "${1:-}" = "--build-only" ] || "$REPO/build/install-mo2.sh" PAX3
