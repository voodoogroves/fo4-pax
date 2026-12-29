#!/usr/bin/env bash
# Build the interior test (a ladder in the Back Bay garage up to a copied room, build_pax2.py) and copy it into the MO2 mod "PAX2". Close the game first.
# Only a plugin: every model is the base game's. build/test/pax2.sh --build-only stops before the install. Environment overrides: PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX2"
mkdir -p "$MOD"
rm -f "$MOD/PAX2.esp"
python3 -I -B "$REPO/build/test/build_pax2.py" "$MOD/PAX2.esp"
[ "${1:-}" = "--build-only" ] && { echo "built $MOD"; exit 0; }
"$REPO/build/install-mo2.sh" PAX2
