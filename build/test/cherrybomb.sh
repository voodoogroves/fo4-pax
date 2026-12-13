#!/usr/bin/env bash
# Build the Cherry Bomb test and copy it into the MO2 mod "PAX CherryBomb Test". Close the game first.
# Environment overrides: PAX_BUILD, MO2, FO4
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
BUILD="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$BUILD/PAXCherryBomb"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX CherryBomb Test"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
EXTRACTED="$BUILD/extracted"
# Source meshes: the T-51 (from build.sh's extract), the sentry's shoulder launchers and the sports car (its tail fin).
if [ ! -f "$EXTRACTED/meshes/actors/powerarmor/characterassets/mods/pa_t51_body.nif" ]; then
	echo "run build/build.sh first (it extracts the power armor meshes)" >&2
	exit 1
fi
(cd "$EXTRACTED" && "${BAUNPACK:-$HOME/.local/bin/baunpack}" "$FO4/Data/Fallout4 - Meshes.ba2" -- \
	meshes/actors/robot/parts/sentryleftshoulderclustergrenadelauncher.nif \
	meshes/actors/robot/parts/sentryrightshoulderclustergrenadelauncher.nif \
	meshes/vehicles/automotive/sportscar01.nif > /dev/null)
(cd "$EXTRACTED" && "${BAUNPACK:-$HOME/.local/bin/baunpack}" "$FO4/Data/DLCNukaWorld - Main.ba2" -- \
	meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_helmetglass.nif \
	meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_body.nif > /dev/null)
rm -rf "$MOD"
mkdir -p "$MOD/Meshes/PAX/Armor"
python3 -I "$REPO/build/test/build_cherrybomb.py" "$MOD/PAXCherryBombTest.esp"
python3 -I "$REPO/models/writecherrybomb.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/CherryBombTorso.nif"
python3 -I "$REPO/models/writecherrybomb.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/CherryBombLeftArm.nif" --piece larm
python3 -I "$REPO/models/writecherrybomb.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/CherryBombRightArm.nif" --piece rarm
python3 -I "$REPO/models/writecherrybomb.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/CherryBombLeftLeg.nif" --piece lleg
python3 -I "$REPO/models/writecherrybomb.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/CherryBombRightLeg.nif" --piece rleg
python3 -I "$REPO/models/writebowl.py" "$EXTRACTED" "$EXTRACTED/meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_helmetglass.nif" "$MOD/Meshes/PAX/Armor/CherryBombHelmet.nif" --cowl "$EXTRACTED/meshes/dlc04/clothes/nukaspacesuit/nukaspacesuitf_body.nif" --lamps "$MOD/Meshes/PAX/Armor/CherryBombHeadlamps.nif" ${LAMP_TURN:+--turn $LAMP_TURN}
A="$EXTRACTED/meshes/actors/powerarmor/characterassets/mods"
for pair in larm:LeftArm rarm:RightArm lleg:LeftLeg rleg:RightLeg; do      # first person: unchanged
	cp "$A/pa_t51_${pair%%:*}_1st.nif" "$MOD/Meshes/PAX/Armor/CherryBomb${pair##*:}_1st.nif" 2>/dev/null || true
done
cp "$EXTRACTED/meshes/actors/powerarmor/characterassets/mods/pa_t51_body_1st.nif" "$MOD/Meshes/PAX/Armor/CherryBombTorso_1st.nif" 2>/dev/null || true
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
rm -rf "$DEST/Meshes"
mkdir -p "$DEST"
cp -r "$MOD/." "$DEST/"
diff -r -x meta.ini "$MOD" "$DEST"
echo "installed $DEST"
