#!/bin/bash
# The advanced training and the suit tapes: their scripts, then the plugin, then install (game closed). Needs a finished build.sh run first.
# Usage: build/training-quick.sh [--no-install]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
OUT="${PAPYRUS_HOME:-$HOME/Games/papyrus}/out"
"$REPO/build/compile.sh" PAX:Training PAX:Furnished PAX:AtEase PAX:FineManipulation PAX:ForceEntry Fragments:Perks:PAXForceEntry PAX:Tapes PAX:Hunt PAX:SuitTape Fragments:Terminals:PAXTraining Fragments:Terminals:PAXDividends Fragments:Terminals:PAXTapes
mkdir -p "$MOD/Scripts/PAX" "$MOD/Scripts/Fragments/Terminals" "$MOD/Scripts/Fragments/Perks"
cp "$OUT/Fragments/Perks/PAXForceEntry.pex" "$MOD/Scripts/Fragments/Perks/"
cp "$OUT/PAX/"{Training,Furnished,AtEase,FineManipulation,ForceEntry,Tapes,Hunt,SuitTape}.pex "$MOD/Scripts/PAX/"
cp "$OUT/Fragments/Terminals/"{PAXTraining,PAXDividends,PAXTapes}.pex "$MOD/Scripts/Fragments/Terminals/"
"$REPO/build/text-quick.sh" "$@"
