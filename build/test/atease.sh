#!/usr/bin/env bash
# Build the At Ease test (beds, chairs and benches in power armor) and make it the content of the MO2 mod "PAX Training Test". Close the game first.
# What another test left there is moved to pax-build/backups, not deleted. Environment overrides: PAX_BUILD, MO2, PAPYRUS_HOME
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
BUILDS="${PAX_BUILD:-$HOME/Games/pax-build}"
DEST="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}/mods/PAX Training Test"
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
python3 -I "$REPO/build/test/build_atease.py" "$NEW/PAXAtEase.esp"
"$REPO/build/compile.sh" PAX:AtEaseTest PAX:AtEaseEye PAX:AtEaseCamera
mkdir -p "$NEW/Scripts/PAX"
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/"{AtEaseTest,AtEaseEye,AtEaseCamera}.pex "$NEW/Scripts/PAX/"
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
if [ -n "$(find "$DEST" -mindepth 1 -maxdepth 1 ! -name meta.ini ! -name PAXAtEase.esp ! -name Scripts -print -quit)" ]; then
	OLD="$BUILDS/backups/training-test-$(date +%m%d-%H%M%S)"
	mkdir -p "$OLD"
	find "$DEST" -mindepth 1 -maxdepth 1 ! -name meta.ini -exec mv -t "$OLD" {} +
	echo "moved the old test to $OLD"
fi
cp -r "$NEW/." "$DEST/"
diff -r -x meta.ini "$NEW" "$DEST"
echo "installed $DEST"
