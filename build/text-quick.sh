#!/bin/bash
# Words only: rebuild the plugin from every docs/<set>/text.md and install it (about 10 seconds). Models and scripts are left as they are.
# Needs a finished build.sh run first. Usage: build/text-quick.sh [--no-install]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MOD="${PAX_BUILD:-$HOME/Games/pax-build}/PAX"
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/build/build_plugin.py" "$NEW/PAX.esp" > /dev/null      # a mistake in a text file stops here, and the old plugin stays
mv -f "$NEW/PAX.esp" "$MOD/PAX.esp"
echo "built $MOD/PAX.esp"
[ "${1:-}" = "--no-install" ] || "$REPO/build/install-mo2.sh"
