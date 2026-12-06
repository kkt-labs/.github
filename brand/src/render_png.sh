#!/usr/bin/env bash
# svg/ の各ファイルから png/ を書き出す。macOS の Google Chrome を使う。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

render() {
  local svg="$1" png="$2" w="$3" h="$4"
  printf '<!doctype html><html><body style="margin:0;background:transparent"><img src="file://%s" width="%s" height="%s" style="display:block"></body></html>' \
    "$ROOT/svg/$svg" "$w" "$h" > "$WORK/page.html"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
    --default-background-color=00000000 --user-data-dir="$WORK/profile" --allow-file-access-from-files \
    --window-size="$w,$h" --screenshot="$ROOT/png/$png" "file://$WORK/page.html" >/dev/null 2>&1
}

width_at() {
  local svg="$1" h="$2"
  python3 -c "import re,sys; w,hh=map(float,re.search(r'viewBox=\"0 0 ([\d.]+) ([\d.]+)\"',open(sys.argv[1]).read()).groups()); print(round(w*float(sys.argv[2])/hh))" "$ROOT/svg/$svg" "$h"
}

mkdir -p "$ROOT/png"
render symbol.svg avatar-1000.png 1000 1000
render symbol.svg avatar-400.png 400 400
render symbol-rounded.svg symbol-rounded-512.png 512 512
render logo-on-light.svg logo-on-light.png "$(width_at logo-on-light.svg 240)" 240
render logo-on-dark.svg logo-on-dark.png "$(width_at logo-on-dark.svg 240)" 240
