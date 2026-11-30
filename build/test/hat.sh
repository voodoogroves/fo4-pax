#!/usr/bin/env bash
# Build the hat model test and copy it into the MO2 mod "PAX Hat Test". Close the game first.
# Environment overrides: FO4, BAUNPACK, PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MESHES="$OUT/extracted-hat"
MOD="$OUT/PAXHatTest"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
DEST="$MO2/mods/PAX Hat Test"
rm -rf "$MESHES" "$MOD"
mkdir -p "$MESHES" "$MOD/Meshes/PAX/Hats"
(cd "$MESHES" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- \
	actors/powerarmor/characterassets/mods/pa_t45_helmet.nif \
	actors/character/characterassets/basemalehead.nif \
	actors/character/characterassets/basefemalehead.nif \
	actors/character/characterassets/faceparts/maleheadrear.nif \
	actors/character/characterassets/faceparts/femaleheadrear.nif \
	props/ms11powerrelaycoil.nif props/bosreflexcapacitor/bosreflexcapacitor.nif \
	props/vacuumtube01.nif \
	actors/robot/parts/headprotectron.nif \
	setdressing/signage/signbiohazard02.nif actors/powerarmor/characterassets/skeleton.nif > /dev/null)
(
ulimit -v 2500000
timeout 300 python3 -I "$REPO/models/writehat.py" "$MESHES" "$MOD/Meshes/PAX/Hats/TrainingHelmet.nif"
timeout 300 python3 -I "$REPO/models/writehat.py" "$MESHES" "$MOD/Meshes/PAX/Hats/TrainingHelmetF.nif" --female
)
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
