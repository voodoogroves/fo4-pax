#!/usr/bin/env bash
# Build Mercury's test (models/writemercury.py, build_mercury.py, and the scripts of its two Recall items) and copy it into the MO2 mod "PAX2". Needs a finished build.sh, and the sources that
# docs/x01/notes.md names in work/x01/src. build/test/mercury.sh [--build-only | --install-only]; the install stops if the game is running.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
if [ "${1:-}" != "--install-only" ]; then
	NEW="$(mktemp -d)"
	trap 'rm -rf "$NEW"' EXIT
	python3 -I -B "$REPO/build/test/build_mercury.py" "$NEW/PAX2.esp" &
	PLUGIN=$!
	python3 -I "$REPO/models/makemercury.py" "${REPO%%/work/wt-*}/work/x01/src" "$NEW" &
	PAINT=$!
	"$REPO/build/compile.sh" PAX:MercuryTest PAX:MercuryBeaconItem PAX:MercuryRecallItem &
	SCRIPTS=$!
	python3 -I "$REPO/models/writemercury.py" "$OUT/extracted" "$NEW"
	wait "$SCRIPTS"
	mkdir -p "$NEW/Scripts/PAX"
	cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"Mercury{Test,BeaconItem,RecallItem}.pex "$NEW/Scripts/PAX/"
	wait "$PLUGIN"
	wait "$PAINT"
	mkdir -p "$OUT/PAX2"
	cp -r "$NEW/." "$OUT/PAX2/"      # everything is made: only now touch the build
fi
[ "${1:-}" = "--build-only" ] || "$REPO/build/install-mo2.sh" PAX2
