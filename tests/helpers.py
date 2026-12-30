"""EN: Shared helpers for the tests: load the tools (their file names have dashes) and check data.json.
RU: Общие помощники для тестов: загрузить инструменты (в именах их файлов есть дефисы) и проверить data.json.
"""
import base64
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_tool(name):
    path = os.path.join(ROOT, "tools", name + ".py")
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def schema_errors(d):
    """EN: Problems of a data.json structure (the same rules as valid() in index.html, plus a bit more).
    RU: Ошибки в структуре data.json (те же правила, что в valid() в index.html, и немного больше).
    """
    err = []
    if not isinstance(d, dict):
        return ["not an object"]
    if d.get("format") != 1:
        err.append("format is not 1")
    if not isinstance(d.get("day"), (int, float)) or d["day"] < 0:
        err.append("day is not a number >= 0")
    if not isinstance(d.get("keys"), list) or not all(isinstance(k, str) for k in d["keys"]):
        err.append("keys is not a list of strings")
    r = d.get("zoneR")
    if not isinstance(r, int) or not 0 < r <= 400:
        err.append("zoneR is not an integer 1..400")
        return err
    try:
        bits = base64.b64decode(d.get("zones", ""), validate=True)
    except (ValueError, TypeError):
        return err + ["zones is not base64"]
    if len(bits) != (4 * r * r + 7) // 8:
        err.append("zones has %d bytes, expected %d" % (len(bits), (4 * r * r + 7) // 8))
    if "world" in d and not isinstance(d["world"], str):
        err.append("world is not a string")
    types = d.get("types")
    if not isinstance(types, list):
        return err + ["types is not a list"]
    for t in types:
        if not isinstance(t, dict) or not isinstance(t.get("n"), str) or not isinstance(t.get("b"), str):
            err.append("bad type entry")
            continue
        p = t.get("p")
        if not isinstance(p, list) or len(p) % 3 or not all(isinstance(v, int) for v in p):
            err.append("%s: p is not a list of integer triples" % t["n"])
        elif any(v not in (0, 1) for v in p[2::3]):
            err.append("%s: placed flag is not 0 or 1" % t["n"])
    return err
