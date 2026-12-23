#!/usr/bin/env bash
# Build the beacon light test and copy it into the MO2 mod "PAX Beacon Test". Close the game first.
# It replaces the T-51 power armor headlamp model with one that also carries an always-on amber light.
# Environment overrides: FO4, BAUNPACK, PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
SRC="$OUT/extracted-beacon"
MOD="$OUT/PAXBeacon"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Beacon Test"
LAMP="Meshes/Actors/PowerArmor/CharacterAssets/Mods/PA_T51_HeadLamp.nif"
rm -rf "$SRC" "$MOD"
mkdir -p "$SRC" "$MOD/$(dirname "$LAMP")"
(cd "$SRC" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- actors/powerarmor/characterassets/mods/pa_t51_headlamp.nif > /dev/null)
python3 -I "$REPO/models/writebeacon.py" "$SRC/meshes/actors/powerarmor/characterassets/mods/pa_t51_headlamp.nif" "$MOD/$LAMP" 3500
python3 -I "$REPO/build/test/build_beacon.py" "$MOD/PAXBeaconTest.esp"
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
