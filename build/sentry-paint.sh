#!/bin/bash
# The Sentry's fixed hazard-orange paint: writes the palette and materials into the mod and swaps the T-60 material names in the
# Sentry nifs (all of Sentry*.nif, first person too). Run after the Sentry nifs exist. Used by build.sh and sentry-quick.sh.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MESHES="$OUT/extracted"
MOD="$OUT/PAX"
python3 -I "$REPO/models/makesentrypaint.py" "$MESHES" "$MESHES/textures/actors/powerarmor/pa_palette_d.dds" "$MOD" hazard
for f in "$MOD"/Meshes/PAX/Armor/Sentry*.nif; do
	python3 -I "$REPO/models/makesentrypaint.py" --nif "$f" "$f.new" | tail -1 && mv "$f.new" "$f"
done
