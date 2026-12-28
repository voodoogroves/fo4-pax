#!/bin/bash
# The advanced training and the suit tapes: their scripts, then the plugin, then install (game closed). Needs a finished build.sh run first.
# Usage: build/training-quick.sh [--no-install]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
OUT="${PAPYRUS_HOME:-$HOME/Games/papyrus}/out"
"$REPO/build/compile.sh" PAX:Training PAX:Tapes PAX:SuitTape PAX:TrainingHelmet Fragments:Terminals:PAXTraining Fragments:Terminals:PAXTapes
mkdir -p "$MOD/Scripts/PAX" "$MOD/Scripts/Fragments/Terminals"
cp "$OUT/PAX/"{Training,Tapes,SuitTape,TrainingHelmet}.pex "$MOD/Scripts/PAX/"
cp "$OUT/Fragments/Terminals/"{PAXTraining,PAXTapes}.pex "$MOD/Scripts/Fragments/Terminals/"
[ -f "$MOD/Meshes/PAX/Hats/TrainingHelmetF.nif" ] || "$REPO/build/hat-models.sh" "$MOD"      # the training helmet, once
"$REPO/build/text-quick.sh" "$@"
