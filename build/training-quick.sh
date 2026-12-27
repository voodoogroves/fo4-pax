#!/bin/bash
# The advanced training only: its two scripts, then the plugin, then install (game closed). Needs a finished build.sh run first.
# Usage: build/training-quick.sh [--no-install]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
OUT="${PAPYRUS_HOME:-$HOME/Games/papyrus}/out"
"$REPO/build/compile.sh" PAX:Training Fragments:Terminals:PAXTraining
mkdir -p "$MOD/Scripts/PAX" "$MOD/Scripts/Fragments/Terminals"
cp "$OUT/PAX/Training.pex" "$MOD/Scripts/PAX/"
cp "$OUT/Fragments/Terminals/PAXTraining.pex" "$MOD/Scripts/Fragments/Terminals/"
"$REPO/build/text-quick.sh" "$@"
