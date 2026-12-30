"""EN: tools/make-demo.py and the demo data.json made by it.
RU: tools/make-demo.py и сделанный им демо-файл data.json.
"""
import json
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import ROOT, load_tool, schema_errors  # noqa: E402

demo = load_tool("make-demo")
vh = load_tool("vh-export")


def points(d, name):
    for t in d["types"]:
        if t["n"] == name:
            p = t["p"]
            return [(p[i], p[i + 1], p[i + 2]) for i in range(0, len(p), 3)]
    return []


class Demo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = demo.make(2026)

    def test_schema(self):
        self.assertEqual(schema_errors(self.d), [])

    def test_same_seed_same_world(self):
        self.assertEqual(json.dumps(demo.make(2026)), json.dumps(self.d))

    def test_other_seed_other_world(self):
        self.assertNotEqual(points(demo.make(7), "Bonemass"), points(self.d, "Bonemass"))

    def test_committed_data_json_is_the_demo(self):
        with open(os.path.join(ROOT, "data.json"), encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), json.dumps(self.d, separators=(",", ":")))

    def test_key_places(self):
        self.assertEqual(points(self.d, "StartTemple"), [(12, -8, 1)])
        self.assertEqual(len(points(self.d, "Mistlands_DvergrBossEntrance1")), 5)
        self.assertEqual(len(points(self.d, "Hildir_crypt")), 3)
        # EN: one entrance and one tomb were "visited", most were not
        # RU: один вход и одна гробница «посещены», остальные в основном нет
        self.assertEqual(sum(p[2] for p in points(self.d, "Mistlands_DvergrBossEntrance1")), 1)
        self.assertGreaterEqual(sum(p[2] for p in points(self.d, "Hildir_crypt")), 1)

    def test_inside_the_world(self):
        for t in self.d["types"]:
            for x, z, _ in points(self.d, t["n"]):
                self.assertLessEqual(math.hypot(x, z), demo.WORLD_R, t["n"])

    def test_far_biomes(self):
        for x, z, _ in points(self.d, "FaderLocation") + points(self.d, "VoltureNest"):
            self.assertGreater(math.hypot(x, z - 4000), 12000)       # Ashlands: far south · Пепельные земли: дальний юг
        for x, z, _ in points(self.d, "NorthVillage"):
            self.assertGreater(math.hypot(x, z + 4000), 12000)       # Deep North: far north · Глубокий Север: дальний север

    def test_biome_names_match_the_exporter(self):
        # EN: the demo uses the same biome as vh-export.py would give for real names
        # RU: в демо тот же биом, который vh-export.py дал бы для настоящих имён
        for t in self.d["types"]:
            with self.subTest(t["n"]):
                self.assertEqual(vh.biome(t["n"]), t["b"])

    def test_explored_part(self):
        n = vh.explored_zones(self.d)
        world_zones = math.pi * demo.WORLD_R ** 2 / demo.ZONE ** 2
        self.assertTrue(0.03 < n / world_zones < 0.3, n)

    def test_keys_are_plain_strings(self):
        self.assertEqual(self.d["keys"], sorted(self.d["keys"]))
        self.assertIn("defeated_eikthyr", self.d["keys"])


if __name__ == "__main__":
    unittest.main()
