#!/usr/bin/env python3
"""EN: Make data.json for an invented demo world (no real save is used).

   Biomes come from smooth noise plus the known layout of a Valheim world: meadows around the
   start, harder biomes farther out, the Ashlands in the far south and the Deep North in the far
   north. Location types and their numbers are close to a real world. The players "explored" the
   start area and walked to a few bosses, one Smouldering Tomb and one entrance to the Queen.

   The output depends only on --seed, so CI can check that data.json was made by this script:
     python3 tools/make-demo.py > data.json
     python3 tools/make-demo.py --check data.json
RU: Делает data.json для придуманного демо-мира (настоящее сохранение не используется).

   Биомы берутся из плавного шума и известного устройства мира Valheim: луга вокруг
   старта, дальше биомы сложнее, Пепельные земли на дальнем юге и Глубокий Север на дальнем
   севере. Типы локаций и их количество близки к настоящему миру. Игроки «разведали»
   область старта и дошли до нескольких боссов, одной тлеющей гробницы и одного входа к Королеве.

   Результат зависит только от --seed, поэтому CI может проверить, что data.json сделан этим скриптом:
     python3 tools/make-demo.py > data.json
     python3 tools/make-demo.py --check data.json
"""
import argparse
import base64
import json
import math
import sys

WORLD_R = 10000
ZONE = 64
ZONE_R = 165

# EN: (name, biome on the map, where it is placed, how many). Numbers are rounded from a real world.
# RU: (имя, биом на карте, где размещается, сколько). Числа округлены от настоящего мира.
TYPES = [
    ("StartTemple", "meadows", "start", 1),
    ("Eikthyrnir", "meadows", "meadows", 3), ("GDKing", "forest", "forest", 4), ("Bonemass", "swamp", "swamp", 5),
    ("Dragonqueen", "mountain", "mountain", 3), ("GoblinKing", "plains", "plains", 4),
    ("Mistlands_DvergrBossEntrance1", "mist", "mist", 5), ("FaderLocation", "ashlands", "ashlands", 3),
    ("Hildir_camp", "meadows", "meadows", 1), ("Hildir_crypt", "forest", "forest", 3),
    ("Hildir_cave", "mountain", "mountain", 3), ("Hildir_plainsfortress", "plains", "plains", 3),
    ("Vendor_BlackForest", "forest", "forest", 1), ("BogWitch_Camp", "swamp", "swamp", 1),
    ("Mistlands_DvergrTownEntrance1", "mist", "mist", 120), ("Mistlands_DvergrTownEntrance2", "mist", "mist", 120),
    # meadows · луга
    ("Dolmen01", "meadows", "meadows", 100), ("Dolmen02", "meadows", "meadows", 100), ("Dolmen03", "meadows", "meadows", 50),
    ("Runestone_Meadows", "meadows", "meadows", 100), ("Runestone_Boars", "meadows", "meadows", 50),
    ("ShipSetting01", "meadows", "meadows", 100), ("ShipSetting02", "meadows", "meadows", 100),
    ("WoodHouse1", "meadows", "meadows", 120), ("WoodHouse2", "meadows", "meadows", 120),
    ("WoodVillage1", "meadows", "meadows", 15), ("WoodFarm1", "meadows", "meadows", 10),
    # black forest · Чёрный лес
    ("Crypt2", "forest", "forest", 200), ("Crypt3", "forest", "forest", 200), ("Crypt4", "forest", "forest", 166),
    ("TrollCave02", "forest", "forest", 200), ("Greydwarf_camp1", "forest", "forest", 300),
    ("StoneHouse3", "forest", "forest", 200), ("StoneHouse4", "forest", "forest", 200),
    ("StoneTower1", "forest", "forest", 50), ("StoneTower3", "forest", "forest", 50), ("BearCave", "forest", "forest", 50),
    ("Runestone_BlackForest", "forest", "forest", 50), ("Runestone_Greydwarfs", "forest", "forest", 25),
    # swamp · болото
    ("SunkenCrypt4", "swamp", "swamp", 175), ("InfestedTree01", "swamp", "swamp", 700), ("Grave1", "swamp", "swamp", 180),
    ("SwampHut1", "swamp", "swamp", 50), ("SwampHut2", "swamp", "swamp", 50), ("SwampHut3", "swamp", "swamp", 50),
    ("SwampRuin1", "swamp", "swamp", 20), ("FireHole", "swamp", "swamp", 32), ("Runestone_Swamps", "swamp", "swamp", 100),
    ("Runestone_Draugr", "swamp", "swamp", 50),
    # mountains · горы
    ("DrakeNest01", "mountain", "mountain", 200), ("MountainCave02", "mountain", "mountain", 118),
    ("MountainGrave01", "mountain", "mountain", 100), ("AbandonedLogCabin04", "mountain", "mountain", 50),
    ("DrakeLorestone", "mountain", "mountain", 50), ("Runestone_Mountains", "mountain", "mountain", 64),
    # plains · равнины
    ("GoblinCamp2", "plains", "plains", 200), ("TarPit1", "plains", "plains", 85), ("TarPit3", "plains", "plains", 91),
    ("StoneHenge5", "plains", "plains", 20), ("StoneHenge6", "plains", "plains", 20), ("Runestone_Plains", "plains", "plains", 100),
    # mistlands · Туманные земли
    ("Mistlands_RoadPost1", "mist", "mist", 500), ("Mistlands_Giant1", "mist", "mist", 250),
    ("Mistlands_Statue1", "mist", "mist", 200), ("Mistlands_Statue2", "mist", "mist", 200),
    ("Mistlands_RockSpire1", "mist", "mist", 200), ("Mistlands_Harbour1", "mist", "mist", 100),
    ("Mistlands_Viaduct1", "mist", "mist", 100), ("Mistlands_GuardTower1_new", "mist", "mist", 75),
    ("Mistlands_Excavation1", "mist", "mist", 40), ("Runestone_Mistlands", "mist", "mist", 50),
    # ashlands and deep north · Пепельные земли и Глубокий Север
    ("CharredStone_Spawner", "ashlands", "ashlands", 300), ("VoltureNest", "ashlands", "ashlands", 350),
    ("CharredRuins1", "ashlands", "ashlands", 75), ("FortressRuins", "ashlands", "ashlands", 100),
    ("SulfurArch", "ashlands", "ashlands", 100), ("AshlandRuins", "ashlands", "ashlands", 100),
    ("CharredFortress", "ashlands", "ashlands", 17), ("Runestone_Ashlands", "ashlands", "ashlands", 70),
    ("ShipWreck01_DN", "north", "north", 170), ("NorthVillage", "north", "north", 53), ("FrozenShip01_DN", "north", "north", 50),
    ("IcePond1", "north", "north", 40), ("Runestone_DeepNorth", "north", "north", 70),
    # everywhere · везде
    ("Ruin1", "other", "meadows forest", 200), ("Ruin2", "other", "meadows forest", 200),
    ("StoneTowerRuins03", "other", "forest plains", 80), ("StoneTowerRuins07", "other", "forest plains", 80),
    ("StoneCircle", "other", "meadows plains", 25), ("Waymarker01", "other", "forest mountain", 50),
    ("ShipWreck01", "other", "coast", 25), ("ShipWreck02", "other", "coast", 25), ("TheHole01", "other", "plains", 40),
]
KEYS = ["defeated_bonemass", "defeated_dragon", "defeated_eikthyr", "defeated_gdking",
        "hildir1", "killed_surtling", "killedbat", "killedtroll"]


def h01(ix, iz, seed):
    """EN: Integer hash of a grid point -> [0, 1).
    RU: Целочисленный хэш точки сетки -> [0, 1).
    """
    h = (ix * 374761393 + iz * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / float(0x1000000)


def vnoise(x, z, cell, seed):
    fx, fz = x / cell, z / cell
    ix, iz = math.floor(fx), math.floor(fz)
    tx, tz = fx - ix, fz - iz
    tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)
    a, b = h01(ix, iz, seed), h01(ix + 1, iz, seed)
    c, d = h01(ix, iz + 1, seed), h01(ix + 1, iz + 1, seed)
    return a + (b - a) * tx + (c - a) * tz + (a - b - c + d) * tx * tz


def fbm(x, z, seed):
    return (vnoise(x, z, 2600, seed) * 0.5 + vnoise(x, z, 1100, seed + 1) * 0.3
            + vnoise(x, z, 450, seed + 2) * 0.2)


def world_biome(x, z, seed):
    """EN: Biome at a point, or None for the sea.
    RU: Биом в точке или None для моря.
    """
    d = math.hypot(x, z)
    if d > WORLD_R:
        return None
    land = fbm(x, z, seed) + max(0.0, 1 - d / 2200) * 0.45 - (d / WORLD_R) ** 3 * 0.15
    if land < 0.42:
        return "coast" if land > 0.40 else None
    # EN: far south: the ring is centred 4 km to the north
    # RU: дальний юг: центр кольца на 4 км севернее
    if math.hypot(x, z - 4000) > 12000:
        return "ashlands"
    if math.hypot(x, z + 4000) > 12000:     # far north: centred 4 km to the south · дальний север: центр на 4 км южнее
        return "north"
    if d < 1600:
        return "meadows"
    m = fbm(x + 7777, z - 3333, seed + 10)
    if land > 0.71:
        return "mountain"
    if d > 6000 and m > 0.56:
        return "mist"
    if 2200 < d < 8500 and m < 0.36:
        return "swamp"
    if d > 3500 and m > 0.5:
        return "plains"
    if d > 2600 or m > 0.47:
        return "forest"
    return "meadows"


class Rand:
    """EN: Small LCG: same numbers on every Python version.
    RU: Маленький LCG: одинаковые числа в любой версии Python.
    """
    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFFFFFF

    def random(self):
        self.s = (self.s * 25214903917 + 11) & 0xFFFFFFFFFFFF
        return (self.s >> 17) / float(1 << 31)


def place(rnd, where, seed, near=None, rmin=0, rmax=WORLD_R):
    """EN: Random point of the wanted biome(s), optionally at a distance from (0, 0) between rmin and rmax.
    RU: Случайная точка нужного биома (или биомов), при желании на расстоянии от (0, 0) между rmin и rmax.
    """
    want = set(where.split())
    for _ in range(200000):
        r = math.sqrt(rnd.random() * (rmax ** 2 - rmin ** 2) + rmin ** 2)
        a = rnd.random() * 2 * math.pi
        x, z = r * math.sin(a), r * math.cos(a)
        b = world_biome(x, z, seed)
        if b in want or ("coast" in want and b == "coast"):
            return x, z
    raise SystemExit("could not place %s" % where)


def make(seed):
    rnd = Rand(seed)
    pts = {}
    for name, _b, where, n in TYPES:
        lst = []
        for _ in range(n):
            if where == "start":
                lst.append((12.0, -8.0))
            elif name == "Eikthyrnir":
                lst.append(place(rnd, where, seed, rmin=300, rmax=2200))
            elif name in ("GDKing", "Hildir_camp", "Vendor_BlackForest"):
                lst.append(place(rnd, where, seed, rmin=1500, rmax=5000))
            elif name == "Hildir_crypt":
                lst.append(place(rnd, where, seed, rmin=3000, rmax=7000))
            else:
                lst.append(place(rnd, where, seed))
        pts[name] = lst

    # EN: explored zones: the start area and trips to some places
    # RU: разведанные зоны: область старта и походы к некоторым местам
    size = 2 * ZONE_R
    seen = bytearray(size * size)

    def mark(x, z, r):
        zr = int(r / ZONE) + 1
        cx, cz = math.floor((x + 32) / ZONE), math.floor((z + 32) / ZONE)
        for zz in range(cz - zr, cz + zr + 1):
            for zx in range(cx - zr, cx + zr + 1):
                if -ZONE_R <= zx < ZONE_R and -ZONE_R <= zz < ZONE_R and math.hypot(zx * ZONE - x, zz * ZONE - z) <= r:
                    seen[(zz + ZONE_R) * size + zx + ZONE_R] = 1

    def trip(a, b, width):
        steps = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 120))
        wob = rnd.random() * 2 * math.pi
        for i in range(steps + 1):
            t = i / steps
            off = math.sin(t * math.pi * 3 + wob) * 350 * math.sin(t * math.pi)
            dx, dz = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dz) or 1
            x = a[0] + dx * t - dz / ln * off
            z = a[1] + dz * t + dx / ln * off
            mark(x, z, width * (0.7 + 0.6 * vnoise(x, z, 300, seed + 5)))

    start = pts["StartTemple"][0]
    for i in range(70):
        a = i / 70 * 2 * math.pi
        r = 1500 + 500 * vnoise(math.cos(a) * 900, math.sin(a) * 900, 400, seed + 7)
        trip(start, (math.sin(a) * r, math.cos(a) * r), 220)

    def nearest(name, p):
        return min(pts[name], key=lambda q: math.hypot(q[0] - p[0], q[1] - p[1]))

    stops = [nearest("GDKing", start), nearest("Vendor_BlackForest", start), nearest("Bonemass", start),
             nearest("Dragonqueen", start), nearest("GoblinKing", start)]
    prev = start
    for s in stops:
        trip(prev, s, 320)
        mark(s[0], s[1], 600)
        prev = s
    tomb = nearest("Hildir_crypt", start)
    trip(start, tomb, 300)
    mark(tomb[0], tomb[1], 500)
    queen = nearest("Mistlands_DvergrBossEntrance1", prev)
    trip(prev, queen, 300)
    mark(queen[0], queen[1], 450)

    def is_seen(x, z):
        zx, zz = math.floor((x + 32) / ZONE), math.floor((z + 32) / ZONE)
        return -ZONE_R <= zx < ZONE_R and -ZONE_R <= zz < ZONE_R and seen[(zz + ZONE_R) * size + zx + ZONE_R]

    bits = bytearray((size * size + 7) // 8)
    for k, v in enumerate(seen):
        if v:
            bits[k >> 3] |= 1 << (k & 7)
    types = []
    for name, b, _w, _n in sorted(TYPES):
        p = []
        for x, z in pts[name]:
            p.extend([round(x), round(z), 1 if is_seen(x, z) else 0])
        types.append({"n": name, "b": b, "p": p})
    return {"format": 1, "world": "Demo world", "day": 64.3, "keys": KEYS, "zoneR": ZONE_R,
            "zones": base64.b64encode(bytes(bits)).decode(), "types": types}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make data.json for an invented demo world.")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--check", metavar="FILE", help="exit 1 if FILE differs from what this script makes")
    a = ap.parse_args(argv)
    text = json.dumps(make(a.seed), separators=(",", ":"))
    if a.check:
        with open(a.check, encoding="utf-8") as f:
            old = f.read().strip()
        if old != text:
            print("%s is not the output of tools/make-demo.py --seed %d" % (a.check, a.seed), file=sys.stderr)
            return 1
        print("%s matches tools/make-demo.py --seed %d" % (a.check, a.seed))
        return 0
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
