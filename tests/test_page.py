"""EN: index.html: static rules (no other sites, CSP, one inline script) and the texts of both languages.
RU: index.html: статические правила (никаких других сайтов, CSP, один встроенный скрипт) и тексты обоих языков.
"""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import ROOT, load_tool  # noqa: E402

check = load_tool("check-page")
with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as _f:
    HTML = _f.read()


class Page(unittest.TestCase):
    def test_no_problems(self):
        self.assertEqual(check.problems(HTML), [])

    def test_checker_catches_bad_pages(self):
        bad = HTML.replace("</head>", '<script src="https://cdn.example.com/x.js"></script></head>')
        found = check.problems(bad)
        self.assertTrue(any("script src" in p for p in found))
        self.assertTrue(any("cdn.example.com" in p for p in found))
        self.assertTrue(check.problems(HTML.replace("Content-Security-Policy", "X-Nothing")))

    def test_csp_blocks_other_sites(self):
        csp = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', HTML).group(1)
        self.assertIn("default-src 'none'", csp)
        self.assertIn("connect-src 'self'", csp)
        self.assertNotIn("http", csp)

    def test_not_indexed(self):
        self.assertIn('<meta name="robots" content="noindex">', HTML)

    def test_no_raw_html_from_data(self):
        js = check.scripts(HTML)[0]
        # EN: every innerHTML gets text only through esc(); no eval-like calls
        # RU: каждый innerHTML получает текст только через esc(); вызовов вроде eval нет
        self.assertNotRegex(js, r"\beval\(|new Function\(|document\.write\(")
        self.assertIn("const esc = ", js)

    def test_both_languages_have_the_same_texts(self):
        js = check.scripts(HTML)[0]
        en = re.search(r"\n  en: \{(.*?)\n  \}", js, re.S)
        ru = re.search(r"\n  ru: \{(.*?)\n  \}", js, re.S)
        self.assertIsNotNone(en)
        self.assertIsNotNone(ru)

        def keys(block):
            code = re.sub(r"'(?:[^'\\]|\\.)*'", "''", block.group(1))     # drop the texts themselves · убираем сами тексты
            return re.findall(r"([A-Za-z_]\w*)\s*:", code)

        self.assertGreater(len(keys(en)), 40)
        self.assertEqual(keys(en), keys(ru))


if __name__ == "__main__":
    unittest.main()
