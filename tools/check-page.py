#!/usr/bin/env python3
"""EN: Static checks of index.html: the script parses (node --check), and the page loads nothing from
   other sites. Usage: python3 tools/check-page.py [index.html]   (node is needed for the syntax check)
RU: Статические проверки index.html: скрипт разбирается (node --check), и страница ничего не загружает
   с других сайтов. Запуск: python3 tools/check-page.py [index.html]   (для проверки синтаксиса нужен node)
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWED_LINKS = {"https://github.com/play4cake/valheim-interactive-map"}


def scripts(html):
    return re.findall(r"<script>(.*?)</script>", html, re.S)


def problems(html):
    out = []
    if re.search(r"<script[^>]+src=", html, re.I):
        out.append("external <script src>")
    if re.search(r"<link[^>]+href=", html, re.I):
        out.append("<link href> (fonts or styles from another site)")
    for url in re.findall(r"https?://[^\s\"'<>)]+", html):
        if url not in ALLOWED_LINKS:
            out.append("address of another site: %s" % url)
    if "Content-Security-Policy" not in html:
        out.append("no Content-Security-Policy")
    if len(scripts(html)) != 1:
        out.append("expected exactly one inline <script>")
    return out


def main(argv):
    path = argv[1] if len(argv) > 1 else os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as f:
        html = f.read()
    bad = problems(html)
    for p in bad:
        print("FAIL: " + p)
    node = shutil.which("node")
    if not node:
        print("FAIL: node not found, the syntax of the script was not checked")
        return 1
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "page.js")
        with open(js, "w", encoding="utf-8") as f:
            f.write("\n".join(scripts(html)))
        r = subprocess.run([node, "--check", js], capture_output=True, text=True)
        if r.returncode:
            print("FAIL: node --check\n" + r.stderr)
            bad.append("syntax")
    if bad:
        return 1
    print("index.html ok: script parses, nothing is loaded from other sites")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
