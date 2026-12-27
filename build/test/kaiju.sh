#!/usr/bin/env bash
# Build Kaiju's test suit and copy it into the MO2 mod "PAX Kaiju Test". Close the game first.
# Needs a finished build.sh run (the T-45 models) and the parts in work/kaiju/src (docs/kaiju/notes.md, "Test suit").
# Usage: build/test/kaiju.sh [--no-install] [knob=value ...]      knobs go to the mockup, e.g. tires=0
#        build/test/kaiju.sh --quick      plugin and script only, on top of the last full build: seconds instead of minutes
# Environment overrides: PAX_BUILD, MO2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
SRC="${REPO%%/work/wt-*}/work/kaiju/src"                      # a worktree has no work/ of its own
OUT="${PAX_BUILD:-$HOME/Games/pax-build}"
MOD="$OUT/PAXKaiju"
DEST="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}/mods/PAX Kaiju Test"
INSTALL=1
QUICK=0
[ "${1:-}" = "--quick" ] && { QUICK=1; shift; }
[ "${1:-}" = "--no-install" ] && { INSTALL=0; shift; }
NEW="$(mktemp -d)"
trap 'rm -rf "$NEW"' EXIT
if [ $QUICK = 1 ]; then
	[ $# = 0 ] || { echo "FAIL: --quick takes nothing else" >&2; exit 1; }
	[ -d "$MOD/Meshes" ] || { echo "FAIL: no full build to add to" >&2; exit 1; }
	cp -r "$MOD" "$NEW/mod"
	rm -f "$NEW/mod/PAXKaijuTest.esp"
	A= B=
else
mkdir -p "$NEW/mod/Meshes/PAX/Armor"
python3 -I "$REPO/models/writekaiju.py" "$OUT/extracted/meshes/actors/powerarmor/characterassets/mods" "$NEW/mod/Meshes/PAX/Armor" "$@" > "$NEW/models.log" 2>&1 & A=$!
python3 -I "$REPO/models/makekaiju.py" "$SRC" "$NEW/mod" > "$NEW/paint.log" 2>&1 & B=$!
fi
python3 -I "$REPO/build/test/build_kaiju.py" "$NEW/mod/PAXKaijuTest.esp" > "$NEW/plugin.log" 2>&1 & C=$!
"$REPO/build/compile.sh" PAX:KaijuGuns > "$NEW/script.log" 2>&1 & E=$!
failed=0
for job in "$A:models" "$B:paint" "$C:plugin" "$E:script"; do
	[ -n "${job%%:*}" ] || continue                      # skipped by --quick
	wait "${job%%:*}" || { echo "FAIL: ${job#*:}" >&2; tail -8 "$NEW/${job#*:}.log" >&2; failed=1; }
done
[ $failed = 0 ] || exit 1
mkdir -p "$NEW/mod/Scripts/PAX"
cp "${PAPYRUS_HOME:-$HOME/Games/papyrus}/out/PAX/KaijuGuns.pex" "$NEW/mod/Scripts/PAX/"
rm -rf "$MOD"
mv "$NEW/mod" "$MOD"
echo "built $MOD"
[ $INSTALL = 1 ] || exit 0
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$DEST"
cp -r "$MOD/." "$DEST/"
diff -r -x meta.ini "$MOD" "$DEST"
echo "installed $DEST"
