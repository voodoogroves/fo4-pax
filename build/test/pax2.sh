#!/usr/bin/env bash
# Build the test plugin PAX2 (build_pax2.py; empty and free since 2026-12-29) and copy it into the MO2 mod "PAX2", which is ticked beside PAX. Close the game first.
# build/test/pax2.sh --build-only stops before the install. Environment overrides: PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX2"
# Scripts: compile them with build/compile.sh and copy them to "$MOD/Scripts/PAX/".
mkdir -p "$MOD"
rm -f "$MOD/PAX2.esp"
python3 -I -B "$REPO/build/test/build_pax2.py" "$MOD/PAX2.esp"
[ "${1:-}" = "--build-only" ] && { echo "built $MOD"; exit 0; }
"$REPO/build/install-mo2.sh" PAX2
