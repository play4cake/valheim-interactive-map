"""EN: tools/vh-export.py: the hash of location names and the reader of a synthetic _main.*.db2.
RU: tools/vh-export.py: хэш имён локаций и чтение искусственного _main.*.db2.
"""
import base64
import gzip
import io
import json
import os
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import load_tool, schema_errors  # noqa: E402

vh = load_tool("vh-export")

NAMES = ["StartTemple", "Eikthyrnir", "Hildir_crypt", "Mistlands_DvergrBossEntrance1"] + \
        ["Filler%03d" % i for i in range(120)]


def string7(s):
    """EN: C# BinaryWriter string: 7-bit encoded length + UTF-8.
    RU: Строка C# BinaryWriter: длина по 7 бит + UTF-8.
    """
    b = s.encode()
    n, out = len(b), bytearray()
    while True:
        out.append((n & 0x7F) | (0x80 if n > 0x7F else 0))
        n >>= 7
        if not n:
            return bytes(out) + b


def make_payload(zones, keys, locs):
    body = struct.pack("<i", len(zones)) + b"".join(struct.pack("<hh", x, z) for x, z in zones)
    body += struct.pack("<i", 1)                                    # version of the next block · версия следующего блока
    body += struct.pack("<i", len(keys)) + b"".join(string7(k) for k in keys)
    body += b"\x01" + struct.pack("<i", len(locs))                  # generated + count · признак generated + число
    body += b"".join(struct.pack("<ifffB", h, x, 30.0, z, p) for h, x, z, p in locs)
    return body


def make_db2(zones, keys, locs, nettime=1800.0 * 42, payload=None):
    gz = gzip.compress(payload if payload is not None else make_payload(zones, keys, locs))
    return struct.pack("<idi", 42, nettime, len(gz)) + gz


SAMPLE_LOCS = [
    (vh.stable_hash("StartTemple"), 12.4, -8.6, 1),
    (vh.stable_hash("Mistlands_DvergrBossEntrance1"), 3000.0, -6000.0, 0),
    (vh.stable_hash("Hildir_crypt"), -1500.0, 2500.0, 1),
    (123456789, 5.0, 5.0, 0),   # a name not in the manifest · имя, которого нет в манифесте
]
SAMPLE_ZONES = [(0, 0), (-1, 0), (164, -165), (0x3d01, 7)]   # the last one is a service entry · последняя запись служебная
SAMPLE_KEYS = ["killedtroll", "defeated_eikthyr", "Some key with spaces"]


class StableHash(unittest.TestCase):
    def test_known_names(self):
        # EN: Values the game uses (checked against the names in a real world save).
        # RU: Значения, которые использует игра (сверены с именами в настоящем сохранении мира).
        self.assertEqual(vh.stable_hash("StartTemple"), -1544986047)
        self.assertEqual(vh.stable_hash("Mistlands_DvergrBossEntrance1"), 1558543418)
        self.assertEqual(vh.stable_hash("Hildir_crypt"), 1138437209)
        self.assertEqual(vh.stable_hash("Eikthyrnir"), -316818231)

    def test_short_strings(self):
        self.assertEqual(vh.stable_hash(""), 371857150)
        self.assertEqual(vh.stable_hash("a"), 372029373)
        self.assertEqual(vh.stable_hash("ab"), 1093630535)

    def test_signed_32_bit(self):
        for s in NAMES:
            self.assertTrue(-2 ** 31 <= vh.stable_hash(s) < 2 ** 31)


class ParseWorld(unittest.TestCase):
    def test_reads_everything(self):
        nettime, zones, keys, locs = vh.parse_world(make_db2(SAMPLE_ZONES, SAMPLE_KEYS, SAMPLE_LOCS))
        self.assertEqual(nettime, 1800.0 * 42)
        self.assertEqual(zones, SAMPLE_ZONES)
        self.assertEqual(keys, SAMPLE_KEYS)
        self.assertEqual(len(locs), 4)
        h, x, z, placed = locs[0]
        self.assertEqual(h, vh.stable_hash("StartTemple"))
        self.assertAlmostEqual(x, 12.4, places=3)
        self.assertAlmostEqual(z, -8.6, places=3)
        self.assertEqual(placed, 1)
        self.assertEqual(locs[1][3], 0)

    def test_long_key_uses_two_length_bytes(self):
        key = "k" * 300
        _, _, keys, _ = vh.parse_world(make_db2([], [key], []))
        self.assertEqual(keys, [key])

    def test_empty_world(self):
        _, zones, keys, locs = vh.parse_world(make_db2([], [], []))
        self.assertEqual((zones, keys, locs), ([], [], []))

    def test_errors_are_clear(self):
        good = make_db2(SAMPLE_ZONES, SAMPLE_KEYS, SAMPLE_LOCS)
        bad = {
            "too short": b"\x00" * 10,
            "no gzip": struct.pack("<idi", 42, 1.0, 20) + b"\x00" * 20,
            "truncated gzip": good[:-30],
            "extra bytes in the payload": make_db2([], [], [], payload=make_payload([], [], SAMPLE_LOCS) + b"\x00"),
            "location list cut": make_db2([], [], [], payload=make_payload([], [], SAMPLE_LOCS)[:-5]),
            "negative zone count": make_db2([], [], [], payload=struct.pack("<i", -1) + b"\x00" * 16),
            "garbage": b"PK\x03\x04" + bytes(range(200)),
        }
        for what, raw in bad.items():
            with self.subTest(what):
                with self.assertRaises(vh.ExportError):
                    vh.parse_world(raw)


class FilesAndOutput(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.world = os.path.join(self.dir, "worlds_local", "MyWorld")
        os.makedirs(self.world)
        with open(os.path.join(self.world, "_main.0001.db2"), "wb") as f:
            f.write(make_db2(SAMPLE_ZONES, SAMPLE_KEYS, SAMPLE_LOCS))
        with open(os.path.join(self.world, "0_0.chunk"), "wb") as f:    # must be ignored · должен пропускаться
            f.write(b"CHUNK-ONLY-PLAYER-ID PlayerName")
        self.manifest = os.path.join(self.dir, "manifest")
        with open(self.manifest, "w") as f:
            f.write("\n".join("Assets/Prefabs/%s.prefab" % n for n in NAMES))

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = vh.main(list(args))
        return rc, out.getvalue(), err.getvalue()

    def test_load_names(self):
        names = vh.load_names(self.manifest)
        self.assertEqual(names[vh.stable_hash("StartTemple")], "StartTemple")
        self.assertEqual(names[vh.stable_hash("Filler007")], "Filler007")

    def test_short_manifest_is_rejected(self):
        with open(self.manifest, "w") as f:
            f.write("just some text\n")
        with self.assertRaises(vh.ExportError):
            vh.load_names(self.manifest)

    def test_export_to_file(self):
        out = os.path.join(self.dir, "data.json")
        rc, stdout, stderr = self.run_main(self.world, "--manifest", self.manifest, "-o", out)
        self.assertEqual(rc, 0, stderr)
        self.assertEqual(stdout, "")
        with open(out) as f:
            text = f.read()
        d = json.loads(text)
        self.assertEqual(schema_errors(d), [])
        self.assertNotIn("world", d)   # the world name is only added on request · имя мира добавляется только по запросу
        self.assertEqual(d["day"], 42.0)
        self.assertEqual(d["keys"], sorted(SAMPLE_KEYS))
        by = {t["n"]: t for t in d["types"]}
        self.assertEqual(by["StartTemple"]["p"], [12, -9, 1])
        self.assertEqual(by["StartTemple"]["b"], "meadows")
        self.assertEqual(by["Mistlands_DvergrBossEntrance1"]["b"], "mist")
        self.assertEqual(by["Hildir_crypt"]["b"], "forest")
        self.assertEqual(by["hash123456789"]["b"], "other")
        self.assertIn("1 without a name", stderr)
        self.assertNotIn("CHUNK-ONLY-PLAYER-ID", text)
        self.assertNotIn("PlayerName", text)

    def test_zone_bitmap(self):
        rc, stdout, _ = self.run_main(self.world, "--manifest", self.manifest, "--name", "Demo")
        self.assertEqual(rc, 0)
        d = json.loads(stdout)
        self.assertEqual(d["world"], "Demo")
        r = d["zoneR"]
        size = 2 * r
        bits = base64.b64decode(d["zones"])
        on = [k for k in range(size * size) if bits[k >> 3] >> (k & 7) & 1]
        want = sorted((zz + r) * size + (zx + r) for zx, zz in SAMPLE_ZONES[:3])
        self.assertEqual(on, want)                        # the service entry is skipped · служебная запись пропущена

    def test_server_dir_and_db2_path(self):
        manifest_dir = os.path.join(self.dir, "srv", "valheim_server_Data", "StreamingAssets", "SoftRef")
        os.makedirs(manifest_dir)
        os.rename(self.manifest, os.path.join(manifest_dir, "manifest"))
        db2 = os.path.join(self.world, "_main.0001.db2")
        rc, stdout, _ = self.run_main(db2, "--server-dir", os.path.join(self.dir, "srv"))
        self.assertEqual(rc, 0)
        self.assertEqual(len(json.loads(stdout)["types"]), 4)

    def test_newest_db2_wins(self):
        newer = os.path.join(self.world, "_main.0002.db2")
        with open(newer, "wb") as f:
            f.write(make_db2([], ["newest"], []))
        old = os.path.join(self.world, "_main.0001.db2")
        os.utime(old, (1000, 1000))
        self.assertEqual(vh.find_world_file(self.world), newer)

    def test_old_format_and_missing_folder(self):
        old = os.path.join(self.dir, "worlds_local", "OldWorld")
        os.makedirs(old)
        open(os.path.join(old, "OldWorld.db"), "wb").close()
        open(os.path.join(old, "OldWorld.fwl"), "wb").close()
        for path, words in ((old, "old single-file"), (os.path.join(self.dir, "nope"), "not found"),
                            (os.path.join(old, "OldWorld.db"), "old single-file")):
            with self.subTest(path):
                rc, stdout, stderr = self.run_main(path, "--manifest", self.manifest)
                self.assertEqual(rc, 2)
                self.assertEqual(stdout, "")
                self.assertIn(words, stderr)

    def test_broken_world_gives_exit_code_2(self):
        with open(os.path.join(self.world, "_main.0001.db2"), "wb") as f:
            f.write(b"not a world")
        rc, stdout, stderr = self.run_main(self.world, "--manifest", self.manifest)
        self.assertEqual(rc, 2)
        self.assertEqual(stdout, "")
        self.assertIn("error: ", stderr)

    def test_biome_rules(self):
        cases = {"Dragonqueen": "mountain", "GoblinKing": "plains", "FaderLocation": "ashlands",
                 "ShipWreck01_DN": "north", "SunkenCrypt4": "swamp", "Crypt3": "forest", "Ruin1": "other"}
        for name, b in cases.items():
            with self.subTest(name):
                self.assertEqual(vh.biome(name), b)


if __name__ == "__main__":
    unittest.main()
