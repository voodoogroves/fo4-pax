#!/usr/bin/env bash
# Build the +100 Looming Presence test and make it the whole content of the MO2 mod "PAX Training Test". Close the game first.
# It holds a PAX.esp and nothing else, so it needs the real PAX mod ticked too. After a change to PAX, run this again or untick the test mod.
# Environment override: MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
DEST="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}/mods/PAX Training Test"
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/build/test/build_looming.py" "$NEW/PAX.esp"
[ "${1:-}" = "--build-only" ] && { cp "$NEW/PAX.esp" "${2:?where to}"; exit 0; }
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
# the old test tape (build/test/training.sh makes it again)
rm -f "$DEST/PAXTraining.esp" "$DEST/Scripts/PAX/TrainingTest.pex" "$DEST/Scripts/Fragments/Terminals/PAXTrainingTest.pex"
find "$DEST/Scripts" -type d -empty -delete 2>/dev/null || true
cp "$NEW/PAX.esp" "$DEST/PAX.esp"
echo "installed $DEST"
