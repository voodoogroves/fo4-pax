#!/usr/bin/env bash
# Build the discovery test and copy it into the MO2 mod "PAX Discovery Test". Close the game first.
# Environment overrides: PAX_BUILD, MO2, PAPYRUS_HOME
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAXDiscovery"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Discovery Test"
rm -rf "$MOD"
mkdir -p "$MOD/Scripts/PAX"
python3 -I "$REPO/build/test/build_discovery.py" "$MOD/PAXDiscovery.esp"
"$REPO/build/compile.sh" PAX:DiscoveryTape PAX:DiscoveryTest
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"Discovery{Tape,Test}.pex "$MOD/Scripts/PAX/"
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
