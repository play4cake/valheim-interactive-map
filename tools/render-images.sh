#!/usr/bin/env bash
# Renders docs/*.svg to PNG and takes the screenshots docs/map-en.png and docs/map-ru.png of the demo
# with headless Chrome (no network, local fonts only).
# Usage: tools/render-images.sh   (needs python3 and google-chrome or chromium)
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="$(command -v google-chrome || command -v chromium || command -v chromium-browser)"
# Basic password store (no unlock prompts), no first-run dialogs, no scrollbars.
FLAGS=(--headless=new --disable-gpu --no-first-run --password-store=basic --use-mock-keychain --hide-scrollbars)
[ -n "${CI:-}" ] && FLAGS+=(--no-sandbox)
tmp="$(mktemp -d)"
port=$((20000 + RANDOM % 20000))
python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1 &
srv=$!
trap 'kill "$srv" 2>/dev/null; rm -rf "$tmp"' EXIT

for f in docs/*.svg; do
  w=$(grep -o 'width="[0-9]*"' "$f" | head -1 | tr -dc 0-9)
  h=$(grep -o 'height="[0-9]*"' "$f" | head -1 | tr -dc 0-9)
  printf '<html><body style="margin:0;background:transparent">%s</body></html>' "$(cat "$f")" > "$tmp/p.html"
  timeout 60 "$CHROME" "${FLAGS[@]}" --default-background-color=00000000 \
    --user-data-dir="$tmp/profile" --screenshot="$PWD/${f%.svg}.png" --window-size="$w,$h" "file://$tmp/p.html" >/dev/null 2>&1
  echo "${f%.svg}.png ${w}x${h}"
done

for _ in $(seq 50); do curl -fs "http://127.0.0.1:$port/index.html" >/dev/null 2>&1 && break; sleep 0.1; done
for lang in en ru; do
  timeout 60 "$CHROME" "${FLAGS[@]}" --force-device-scale-factor=1 --user-data-dir="$tmp/profile" \
    --virtual-time-budget=8000 --screenshot="$PWD/docs/map-$lang.png" --window-size=1600,1250 \
    "http://127.0.0.1:$port/index.html?lang=$lang" >/dev/null 2>&1
  echo "docs/map-$lang.png 1600x1250"
done
