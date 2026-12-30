#!/usr/bin/env bash
# EN: Renders docs/*.svg to PNG and takes the screenshots docs/map-en.png and docs/map-ru.png of the demo
#   with headless Chrome (no network, local fonts only). Also docs/map-queen-*.png, docs/map-details-*.png and
#   docs/map-phone.png: the same page after a few clicks. Animated SVGs (docs/terminal-export.svg) are rendered
#   with prefers-reduced-motion: the PNG shows the last frame. docs/badges/*.svg are used as SVG.
#   Usage: tools/render-images.sh   (needs python3 and google-chrome or chromium)
# RU: Рисует PNG из docs/*.svg и делает снимки экрана docs/map-en.png и docs/map-ru.png для демо
#   в Chrome без окна (без сети, только местные шрифты). А также docs/map-queen-*.png, docs/map-details-*.png и
#   docs/map-phone.png: та же страница после нескольких нажатий. Анимированные SVG (docs/terminal-export.svg) рисуются
#   с prefers-reduced-motion: в PNG попадает последний кадр. docs/badges/*.svg используются как SVG.
#   Запуск: tools/render-images.sh   (нужны python3 и google-chrome или chromium)
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="$(command -v google-chrome || command -v chromium || command -v chromium-browser)"
# EN: Basic password store (no unlock prompts), no first-run dialogs, no scrollbars.
# RU: Простое хранилище паролей (без запросов на разблокировку), без окон первого запуска и полос прокрутки.
FLAGS=(--headless=new --disable-gpu --no-first-run --password-store=basic --use-mock-keychain --hide-scrollbars --force-prefers-reduced-motion)
[ -n "${CI:-}" ] && FLAGS+=(--no-sandbox)
tmp="$(mktemp -d)"
port=$((20000 + RANDOM % 20000))
python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1 &
srv=$!
srv2=""
trap 'kill "$srv" ${srv2:+"$srv2"} 2>/dev/null; rm -rf "$tmp"' EXIT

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

# EN: A temporary copy of the page that clicks the buttons from ?do=SELECTOR|SELECTOR after the map is drawn,
#   and a page with three "phones" (the same page in frames, light and dark). Nothing of this gets into the repo.
# RU: Временная копия страницы, которая нажимает кнопки из ?do=SELECTOR|SELECTOR после отрисовки карты,
#   и страница с тремя «телефонами» (та же страница во фреймах, светлая и тёмная). В репозиторий это не попадает.
mkdir "$tmp/www"
cp data.json "$tmp/www/"
python3 - "$tmp/www" <<'PAGES'
import sys
click = """(function go(){if(document.documentElement.dataset.ready!=='1')return setTimeout(go,50);
const q=new URLSearchParams(location.search);
for(const s of (q.get('do')||'').split('|'))if(s)document.querySelector(s).click();
if(q.get('to'))document.querySelector(q.get('to')).scrollIntoView();})();
</script>"""
page = open("index.html", encoding="utf-8").read()
assert page.count("</script>") == 1
open(sys.argv[1] + "/shot.html", "w", encoding="utf-8").write(page.replace("</script>", click))
frames = [("light", "lang=en"), ("dark", "lang=en&do=%23v-queen"), ("dark", "lang=ru&to=%23qH")]
html = ("<!DOCTYPE html><style>body{margin:0;background:linear-gradient(135deg,#0f1714,#16302a 60%,#234a3c);display:flex;"
        "justify-content:center;gap:50px;padding-top:42px;height:900px;box-sizing:border-box}iframe{width:390px;height:796px;"
        "border:9px solid #0b1210;border-radius:34px;outline:2px solid #356653}</style>")
for scheme, q in frames:
    html += '<iframe style="color-scheme:%s" src="shot.html?%s"></iframe>' % (scheme, q)
open(sys.argv[1] + "/phones.html", "w", encoding="utf-8").write(html)
# EN: the lower half of the page: a frame can be scrolled before the screenshot, the main window can't
# RU: нижняя половина страницы: фрейм можно прокрутить перед снимком, а главное окно нельзя
for lang in ("en", "ru"):
    open("%s/details-%s.html" % (sys.argv[1], lang), "w", encoding="utf-8").write(
        "<!DOCTYPE html><style>body{margin:0;overflow:hidden;background:#0e1d1f}iframe{display:block;width:100vw;height:100vh;border:0;color-scheme:dark}</style>"
        '<iframe src="shot.html?lang=%s&do=%%23anchors%%20button:nth-child(4)&to=%%23qH"></iframe>' % lang)
PAGES
port2=$((port + 1))
python3 -m http.server "$port2" --bind 127.0.0.1 --directory "$tmp/www" >/dev/null 2>&1 &
srv2=$!
for _ in $(seq 50); do curl -fs "http://127.0.0.1:$port2/shot.html" >/dev/null 2>&1 && break; sleep 0.1; done
shot() {  # arguments: NAME WIDTH HEIGHT PAGE · аргументы: ИМЯ ШИРИНА ВЫСОТА СТРАНИЦА
  timeout 60 "$CHROME" "${FLAGS[@]}" --force-device-scale-factor=1 --user-data-dir="$tmp/profile" \
    --virtual-time-budget=8000 --screenshot="$PWD/docs/$1.png" --window-size="$2,$3" \
    "http://127.0.0.1:$port2/$4" >/dev/null 2>&1
  echo "docs/$1.png $2x$3"
}
for lang in en ru; do
  shot "map-queen-$lang" 1400 900 "shot.html?lang=$lang&do=%23anchors%20button:nth-child(4)|%23v-queen"
  shot "map-details-$lang" 1400 985 "details-$lang.html"
done
shot map-phone 1400 900 phones.html
