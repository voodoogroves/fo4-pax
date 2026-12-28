#!/usr/bin/env bash
# Build the hat model test and copy it into the MO2 mod "PAX Hat Test". Close the game first.
# Environment overrides: FO4, BAUNPACK, PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAXHatTest"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Hat Test"
rm -rf "$MOD"
mkdir -p "$MOD"
"$REPO/build/hat-models.sh" "$MOD"
python3 -I "$REPO/build/test/build_hat.py" "$MOD/PAXHatTest.esp"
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
