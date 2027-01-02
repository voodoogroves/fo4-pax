#!/bin/bash
# Quick Berserker rebuild: the six Berserker models and the plugin, then install. For when only the Berserker changed; build.sh does everything.
# Needs a finished build.sh run first (the extracted assets and the other suits' models sit in ~/Games/pax-build) and the plates in work/berserker/src.
# Usage: build/berserker-quick.sh [--no-install]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MESHES="$OUT/extracted"
MOD="$OUT/PAX"
SN="$MOD/Meshes/PAX/Armor"
python3 -I "$REPO/models/writeberserker.py" "$MESHES" "$SN" | grep -v "^   "
TA="$MESHES/meshes/actors/powerarmor/characterassets/mods"
for pair in larm:LeftArm rarm:RightArm body:Torso; do
	cp -f "$TA/pa_t60_${pair%%:*}_1st.nif" "$SN/Berserker${pair##*:}_1st.nif" 2>/dev/null || true
done
"$REPO/build/compile.sh" PAX:BerserkerRoar PAX:BerserkerLust
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{BerserkerRoar,BerserkerLust}.pex "$MOD/Scripts/PAX/"
rm -f "$MOD/PAX.esp"
python3 -I "$REPO/build/build_plugin.py" "$MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"
