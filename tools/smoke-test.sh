#!/usr/bin/env bash
# Opens the page with the demo data in headless Chrome and checks that it really draws the world:
# English and Russian, and a clear error for a missing data file. Needs python3 and google-chrome or chromium.
# Usage: tools/smoke-test.sh
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="$(command -v google-chrome || command -v chromium || command -v chromium-browser)"
# Basic password store (no unlock prompts), no first-run dialogs; on CI runners the sandbox may be unavailable.
FLAGS=(--headless=new --disable-gpu --no-first-run --password-store=basic --use-mock-keychain)
[ -n "${CI:-}" ] && FLAGS+=(--no-sandbox)
tmp="$(mktemp -d)"
port=$((20000 + RANDOM % 20000))
python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1 &
srv=$!
trap 'kill "$srv" 2>/dev/null; rm -rf "$tmp"' EXIT
for _ in $(seq 50); do curl -fs "http://127.0.0.1:$port/index.html" >/dev/null 2>&1 && break; sleep 0.1; done

dom() {  # URL -> DOM after the page has run
  timeout 60 "$CHROME" "${FLAGS[@]}" --user-data-dir="$tmp/profile" \
    --virtual-time-budget=8000 --dump-dom "http://127.0.0.1:$port/$1" 2>/dev/null || true
}
fail=0
expect() {  # NAME DOM REGEX
  if grep -qE "$3" <<<"$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi
}

en="$(dom 'index.html?lang=en')"
expect "demo loads"                 "$en" 'data-ready="1"'
expect "5 Queen entrances"          "$en" 'data-queens="5"'
expect "English texts"              "$en" 'Where is the Queen'
expect "list of entrances"          "$en" 'class="row near"'
expect "boss chips"                 "$en" 'Eikthyr · defeated'
expect "world keys shown as is"     "$en" '>killedtroll<'
ru="$(dom 'index.html?lang=ru')"
expect "Russian texts"              "$ru" 'Где Королева'
expect "Russian boss names"         "$ru" 'Эйктюр · убит'
missing="$(dom 'index.html?lang=en&data=missing.json')"
expect "missing data -> error"      "$missing" 'data-ready="error"'
expect "error text"                 "$missing" 'Could not load the map data'
evil="$(dom 'index.html?lang=en&data=https://example.com/x.json')"
expect "other sites are not loaded" "$evil" 'data-ready="1"'
exit "$fail"
