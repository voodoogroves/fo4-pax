#!/usr/bin/env bash
# Build the test plugin PAX2 (build_pax2.py: the scavenger hunt's marker test) with its script, and copy it into the MO2 mod "PAX2", which is ticked beside PAX. Close the game first.
# build/test/pax2.sh --build-only stops before the install. Environment overrides: PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX2"
mkdir -p "$MOD/Scripts/PAX"
rm -f "$MOD/PAX2.esp"
python3 -I -B "$REPO/build/test/build_pax2.py" "$MOD/PAX2.esp"
"$REPO/build/compile.sh" PAX:HuntTest
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/HuntTest.pex" "$MOD/Scripts/PAX/"
[ "${1:-}" = "--build-only" ] && { echo "built $MOD"; exit 0; }
"$REPO/build/install-mo2.sh" PAX2
