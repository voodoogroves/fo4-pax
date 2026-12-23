#!/usr/bin/env bash
# Build the Pharos torso beacon test and copy it into the MO2 mod "PAX Beacon Test". Close the game first.
# It replaces the T-51 power armor torso model with a copy that has the two sentry launcher tubes, the Fog Condenser pole
# between them, an amber flame in its cage and an always-on amber light node on the torso's own bone node. Nothing else is
# changed: no helmet light, so what you see is the torch alone. Third person only (no worn lights in first person).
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
BODY="Meshes/Actors/PowerArmor/CharacterAssets/Mods/PA_T51_Body.nif"
POLE="dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif"
rm -rf "$SRC" "$MOD"
mkdir -p "$SRC" "$MOD/$(dirname "$BODY")"
(cd "$SRC" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- actors/powerarmor/characterassets/mods/pa_t51_body.nif \
	actors/powerarmor/characterassets/skeleton.nif actors/robot/parts/sentryleftshoulderclustergrenadelauncher.nif \
	actors/robot/parts/sentryrightshoulderclustergrenadelauncher.nif > /dev/null
	"$BAUNPACK" "$FO4/Data/DLCCoast - Main.ba2" -- $POLE > /dev/null)
python3 -I "$REPO/models/writepharos.py" "$SRC" "$SRC/meshes/$POLE" "$MOD/$BODY" 3500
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
# an earlier version also wrote a first-person arm model with a light node; it did nothing
rm -f "$DEST/Meshes/Actors/PowerArmor/CharacterAssets/Mods/PA_T51_RArm_1st.nif" "$DEST/Meshes/Actors/PowerArmor/CharacterAssets/Mods/PA_T51_HeadLamp.nif"
diff -r -x meta.ini "$MOD" "$DEST"
echo "installed $DEST"
