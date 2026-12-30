#!/usr/bin/env bash
set -euo pipefail
src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/larptuber"
if [ "${1:-}" = "--host" ]; then
  host="${2:?Specify the built native host binary}"
elif [ -x "$src/larptuber-host" ]; then
  host="$src/larptuber-host"
else
  cmake -S "$src" -B "$src/build" -DCMAKE_BUILD_TYPE=Release
  cmake --build "$src/build" --parallel
  host="$src/build/larptuber-host"
fi
mkdir -p "$dest" "$HOME/.local/bin" "${XDG_DATA_HOME:-$HOME/.local/share}/applications"
install -m 755 "$host" "$dest/larptuber-host"
install -m 755 "$src/launch.py" "$dest/launch.py"
install -m 644 "$src/settings.py" "$src/overlay.qml.in" "$dest/"
ln -sfn "$dest/launch.py" "$HOME/.local/bin/larptuber"
python3 - "$HOME/.local/bin/larptuber" "${XDG_DATA_HOME:-$HOME/.local/share}/applications/larptuber.desktop" <<'PY'
from pathlib import Path
import sys
exe=sys.argv[1].replace('\\','\\\\').replace('"','\\"').replace('%','%%')
Path(sys.argv[2]).write_text('[Desktop Entry]\nType=Application\nName=Larptuber\nComment=Click-through Fugi desktop overlay\nExec="'+exe+'"\nIcon=video-display\nTerminal=false\nCategories=Utility;\n')
PY
echo "Installed Larptuber. Start it from your application menu."

