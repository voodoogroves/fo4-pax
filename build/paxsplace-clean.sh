#!/usr/bin/env bash
# Pax's Place's cleaner stove, chemistry station, cabinets and power armor stand (models/makeclean.py): unpacks the vanilla files and writes ours into the mod. Used by build.sh.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
SRC="$(mktemp -d)"
trap 'rm -rf "$SRC"' EXIT
cd "$SRC"
W=setdressing/workstations/workstation
LOOKS=(setdressing/garage/garagecabinet01 ${W}cookinga01 ${W}cookingb01 ${W}chemistrya01 ${W}chemistrya02)
"$BAUNPACK" "$DATA/Fallout4 - Materials.ba2" -- $(printf 'materials/%s.bgsm ' "${LOOKS[@]}") > /dev/null
for tex in "$DATA"/Fallout4\ -\ Textures?.ba2; do
	"$BAUNPACK" "$tex" -- $(printf 'textures/%s_d.dds ' "${LOOKS[@]}") > /dev/null || true
done
"$BAUNPACK" "$DATA/DLCworkshop02 - Main.ba2" -- materials/dlc05/setdressing/padisplay/dlc05_padisplay0{1,2}.bgsm > /dev/null
"$BAUNPACK" "$DATA/DLCworkshop02 - Textures.ba2" -- textures/dlc05/setdressing/padisplay/dlc05padisplay0{1,2}_d.dds > /dev/null
python3 -I -B "$REPO/models/makeclean.py" "$SRC" "$MOD"
