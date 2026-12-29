#!/bin/bash
# The ten tapes' hazard orange and bone look (models/maketape.py) and pulsing light (models/tapeled.py): unpacks the vanilla tape and writes our model and texture into the mod. Used by build.sh.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
DATA="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}/Data"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
SRC="$(mktemp -d)"
trap 'rm -rf "$SRC"' EXIT
cd "$SRC"
"$BAUNPACK" "$DATA/Fallout4 - Meshes.ba2" -- meshes/props/holotape_prop.nif > /dev/null
for tex in "$DATA"/Fallout4\ -\ Textures*.ba2; do
	"$BAUNPACK" "$tex" -- textures/animobjects/pipboy/holotape01_d.dds > /dev/null || true
done
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
python3 -I "$REPO/models/maketape.py" "$SRC" "$MOD"
TAPE="$MOD/Meshes/PAX/Tapes/Tape.nif"
python3 -I "$REPO/models/tapeled.py" "$TAPE" "$SRC/lit.nif"
cp "$SRC/lit.nif" "$TAPE"
