#!/usr/bin/env bash
# The training helmet's two models, male and female, into OUT/Meshes/PAX/Hats. For the test mod only (build/test/hat.sh): the helmet is not in PAX. Usage: build/hat-models.sh OUT
# Environment overrides: FO4, BAUNPACK, PAX_BUILD
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
MESHES="${PAX_BUILD:-$HOME/Games/pax-build}/extracted-hat"
HATS="${1:?where to}/Meshes/PAX/Hats"
rm -rf "$MESHES"
mkdir -p "$MESHES" "$HATS"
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
ulimit -v 2500000
timeout 300 python3 -I "$REPO/models/writehat.py" "$MESHES" "$HATS/TrainingHelmet.nif"
timeout 300 python3 -I "$REPO/models/writehat.py" "$MESHES" "$HATS/TrainingHelmetF.nif" --female
