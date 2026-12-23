#!/usr/bin/env bash
# Build the light test and copy it into the MO2 mod "PAX Light Test". Close the game first.
# Environment overrides: PAX_BUILD, MO2, PAPYRUS_HOME
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAXLight"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Light Test"
rm -rf "$MOD"
mkdir -p "$MOD/Scripts/PAX"
python3 -I "$REPO/build/test/build_light.py" "$MOD/PAXLightTest.esp"
"$REPO/build/compile.sh" PAX:LightTest PAX:LightTestHelper
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"Light{Test,TestHelper}.pex "$MOD/Scripts/PAX/"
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
