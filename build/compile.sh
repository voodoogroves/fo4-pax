#!/usr/bin/env bash
# Compile our Papyrus scripts with the Creation Kit's PapyrusCompiler.exe under Proton's Wine.
# Usage: build/compile.sh PAX:Hello [more script names]
# Environment overrides: FO4, PROTON, PAPYRUS_HOME
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
PROTON="${PROTON:-$HOME/.local/share/Steam/steamapps/common/Proton 11.0}"
HOME_DIR="${PAPYRUS_HOME:-$HOME/Games/papyrus}"   # base sources, Wine prefix, output
BASE="$HOME_DIR/base"
OUT="$HOME_DIR/out"

[ $# -gt 0 ] || { echo "usage: $0 Namespace:Script ..." >&2; exit 2; }

# One-time: unzip the game's base sources outside the game folder and outside git.
if [ ! -f "$BASE/Institute_Papyrus_Flags.flg" ]; then
	mkdir -p "$BASE"
	python3 -I -c 'import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' \
		"$FO4/Data/Scripts/Source/Base/Base.zip" "$BASE"
fi
mkdir -p "$HOME_DIR/prefix" "$OUT"

win() { printf 'Z:%s' "${1//\//\\}"; }

# From the VS Code Flatpak shell, Wine has to run on the host.
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)

failed=0
for name in "$@"; do
	pex="$OUT/${name//://}.pex"
	[ ! -d "$(dirname "$pex")" ] || find "$(dirname "$pex")" -maxdepth 1 -iname "$(basename "$pex")" -delete      # any case, so an old one is never taken for new
	"${HOST[@]}" env WINEPREFIX="$HOME_DIR/prefix" WINEDEBUG=-all \
		"$PROTON/files/bin/wine" "$FO4/Papyrus Compiler/PapyrusCompiler.exe" "$name" \
		-f="Institute_Papyrus_Flags.flg" \
		-i="$(win "$REPO/papyrus");$(win "$BASE")" \
		-o="$(win "$OUT")" || true
	# The compiler may write the name in another case ("training.pex"): put ours back.
	made="$(find "$(dirname "$pex")" -maxdepth 1 -iname "$(basename "$pex")" -print -quit 2> /dev/null || true)"
	[ -z "$made" ] || [ "$made" = "$pex" ] || mv -f "$made" "$pex"
	# Trust the output file, not the exit code.
	if [ -f "$pex" ]; then echo "OK   $pex"; else echo "FAIL $name"; failed=1; fi
done
exit $failed
