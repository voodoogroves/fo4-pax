#!/usr/bin/env bash
# Build the training menu test and copy it into the MO2 mod "PAX Training Test". Close the game first.
# Environment overrides: PAX_BUILD, MO2, PAPYRUS_HOME
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAXTraining"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Training Test"
OUT="${PAPYRUS_HOME:-$HOME/Games/papyrus}/out"
rm -rf "$MOD"
mkdir -p "$MOD/Scripts/PAX" "$MOD/Scripts/Fragments/Terminals"
python3 -I "$REPO/build/test/build_training.py" "$MOD/PAXTraining.esp"
"$REPO/build/compile.sh" PAX:TrainingTest Fragments:Terminals:PAXTrainingTest
cp "$OUT/PAX/TrainingTest.pex" "$MOD/Scripts/PAX/"
cp "$OUT/Fragments/Terminals/PAXTrainingTest.pex" "$MOD/Scripts/Fragments/Terminals/"
[ "${1:-}" = "--build-only" ] && { echo "built $MOD"; exit 0; }
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
rm -f "$DEST/PAX.esp"                                    # the +100 Looming Presence test (looming.sh) shares this mod
cp -r "$MOD/." "$DEST/"
diff -r -x meta.ini "$MOD" "$DEST"
echo "installed $DEST"
