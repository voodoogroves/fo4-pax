#!/usr/bin/env bash
# Build the wide helmet lamp test and copy it into the MO2 mod "PAX Wide Lamp Test". Close the game first.
# Environment overrides: PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAXWideLamp"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Wide Lamp Test"
rm -rf "$MOD"
mkdir -p "$MOD"
python3 -I "$REPO/build/test/build_widelamp.py" "$MOD/PAXWideLampTest.esp"
[ "${1:-}" = "--build-only" ] && { echo "built $MOD"; exit 0; }
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
cp -r "$MOD/." "$DEST/"
diff -r -x meta.ini "$MOD" "$DEST"
echo "installed $DEST"
