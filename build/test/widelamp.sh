#!/usr/bin/env bash
# Build the Pharos lamp test and copy it into the MO2 mod "PAX Wide Lamp Test". Close the game first.
# One mod holds everything: PAXWideLampTest.esp (every headlamp light made omnidirectional amber, radius 1800), the
# T-51 torso with the Fog Condenser pole and the sentry tubes (the pole is only a model), and the T-51 headlamp model
# with the lamp's own light node moved up and back to the pole's top (LAMP_MOVE, in the lamp's frame: +Y forward).
# Environment overrides: FO4, BAUNPACK, PAX_BUILD, MO2, LAMP_MOVE, HOUSE_SCALE
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
SRC="$OUT/extracted-widelamp"
MOD="$OUT/PAXWideLamp"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Wide Lamp Test"
LAMP_MOVE="${LAMP_MOVE:-0,-30,58}"
MODS="Meshes/Actors/PowerArmor/CharacterAssets/Mods"
POLE="dlc03/setdressing/quest/fogcondensor/fogcondensor01.nif"
HOUSE="architecture/unique/lighthouse/lighthouse01.nif"
rm -rf "$SRC" "$MOD"
mkdir -p "$SRC" "$MOD/$MODS"
(cd "$SRC" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- actors/powerarmor/characterassets/mods/pa_t51_body.nif \
	actors/powerarmor/characterassets/skeleton.nif actors/powerarmor/characterassets/mods/pa_t51_headlamp.nif \
	actors/robot/parts/sentryleftshoulderclustergrenadelauncher.nif actors/robot/parts/sentryrightshoulderclustergrenadelauncher.nif $HOUSE > /dev/null
	"$BAUNPACK" "$FO4/Data/DLCCoast - Main.ba2" -- $POLE > /dev/null)
python3 -I "$REPO/models/writepharos.py" "$SRC" "$SRC/meshes/$POLE" "$MOD/$MODS/PA_T51_Body.nif" 0 \
	--housing "$SRC/meshes/$HOUSE" --housing-scale "${HOUSE_SCALE:-0.038}" --flame 1.0 --halo 8
python3 -I "$REPO/models/writebeacon.py" "$SRC/meshes/actors/powerarmor/characterassets/mods/pa_t51_headlamp.nif" "$MOD/$MODS/PA_T51_HeadLamp.nif" 0 --move "$LAMP_MOVE"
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
