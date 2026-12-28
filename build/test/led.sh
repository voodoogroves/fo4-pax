#!/usr/bin/env bash
# Build the pulsing light test (build_led.py) and make it the whole content of the MO2 mod "PAX Training Test". Close the game first; tick the real PAX too.
# In game: cgf "PAX:Tapes.Drop" 0 is the pinpoint, cgf "PAX:Tapes.Drop" 1 the halo. After a change to PAX, run this again or untick the test mod.
# Usage: build/test/led.sh [--build-only]          Environment overrides: MO2, PAX_BUILD
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
DEST="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}/mods/PAX Training Test"
BUILD="${PAX_BUILD:-$HOME/Games/pax-build}"
NEW="$BUILD/led"
rm -rf "$NEW"
mkdir -p "$NEW/Meshes/PAX/Tapes"
python3 -I "$REPO/models/tapeled.py" "$BUILD/PAX/Meshes/PAX/Tapes/Tape.nif" "$NEW/Meshes/PAX/Tapes/TapeLedPin.nif" pin
python3 -I "$REPO/models/tapeled.py" "$BUILD/PAX/Meshes/PAX/Tapes/Tape.nif" "$NEW/Meshes/PAX/Tapes/TapeLedHalo.nif" halo
python3 -I "$REPO/build/test/build_led.py" "$NEW/PAX.esp"
[ "${1:-}" = "--build-only" ] && exit 0
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
# what the other tests that share this mod leave in it (build/test/training.sh, looming.sh)
rm -f "$DEST/PAXTraining.esp" "$DEST/Scripts/PAX/TrainingTest.pex" "$DEST/Scripts/Fragments/Terminals/PAXTrainingTest.pex"
find "$DEST/Scripts" -type d -empty -delete 2>/dev/null || true
cp -r "$NEW/." "$DEST/"
diff -r -x meta.ini "$NEW" "$DEST"
echo "installed $DEST"
