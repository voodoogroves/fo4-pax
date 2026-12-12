#!/usr/bin/env bash
# Build the Bear-Owl arm test and copy it into the MO2 mod "PAX BearOwl Test". Close the game first.
# Environment overrides: PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAXBearOwl"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX BearOwl Test"
rm -rf "$MOD"
mkdir -p "$MOD/Meshes/PAX/Armor"
python3 -I "$REPO/build/test/build_bearowl.py" "$MOD/PAXBearOwlTest.esp"
EXTRACTED="${PAX_BUILD:-$HOME/Games/pax-build}/extracted"
python3 -I "$REPO/models/writebearowl.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/BearOwlRightArm.nif" --piece rarm
python3 -I "$REPO/models/writebearowl.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/BearOwlLeftArm.nif" --piece larm
python3 -I "$REPO/models/writebearowl.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/BearOwlLeftLeg.nif" --piece lleg
python3 -I "$REPO/models/writebearowl.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/BearOwlRightLeg.nif" --piece rleg
python3 -I "$REPO/models/writebearowl.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/BearOwlTorso.nif" --piece body
python3 -I "$REPO/models/writebearowl.py" "$EXTRACTED" "$MOD/Meshes/PAX/Armor/BearOwlHelmet.nif" --piece helmet
A="$EXTRACTED/meshes/actors/powerarmor/characterassets/mods"
cp "$A/pa_x1_rarm_1st.nif" "$MOD/Meshes/PAX/Armor/BearOwlRightArm_1st.nif"     # first person: unchanged
cp "$A/pa_x1_larm_1st.nif" "$MOD/Meshes/PAX/Armor/BearOwlLeftArm_1st.nif"
cp "$A/pa_x1_body_1st.nif" "$MOD/Meshes/PAX/Armor/BearOwlTorso_1st.nif" 2>/dev/null || true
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
