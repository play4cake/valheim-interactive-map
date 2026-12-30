#!/usr/bin/env python3
"""EN: Export a Valheim world save into data.json for the interactive map (read-only).

   The world is read, never written. Only the main world file (_main.*.db2) is opened: it holds
   the list of explored zones, the world keys and every location (boss altars, dungeons, villages).
   The *.chunk files with buildings, items and player data are not read, so no player names or
   Steam IDs can end up in the output.

   Location names are stored in the save as 32-bit hashes. To turn them back into names, the script
   hashes every name from the server's SoftRef manifest, the same way the game does.

   Usage:
     python3 tools/vh-export.py WORLD --manifest MANIFEST -o data.json
     python3 tools/vh-export.py WORLD --server-dir SERVER_DIR -o data.json

     WORLD       folder of the world (worlds_local/<world name>/) or its _main.*.db2 file
     MANIFEST    <server>/valheim_server_Data/StreamingAssets/SoftRef/manifest
     SERVER_DIR  the dedicated server folder (the one with valheim_server.x86_64)

   Supported: the chunked world format of current Valheim versions (a folder with _main.*.db2 and *.chunk
   files; tested with world version 42).
   The old single-file format (<world>.db + <world>.fwl) is not supported.
RU: Выгружает сохранение мира Valheim в data.json для интерактивной карты (только чтение).

   Мир читается, но никогда не записывается. Открывается только главный файл мира (_main.*.db2): в нём
   список разведанных зон, ключи мира и все локации (алтари боссов, подземелья, деревни).
   Файлы *.chunk с постройками, предметами и данными игроков не читаются, поэтому имена игроков и
   Steam ID не могут попасть в результат.

   Имена локаций хранятся в сохранении как 32-битные хэши. Чтобы получить имена обратно, скрипт
   хэширует каждое имя из манифеста SoftRef сервера тем же способом, что и игра.

   Запуск:
     python3 tools/vh-export.py WORLD --manifest MANIFEST -o data.json
     python3 tools/vh-export.py WORLD --server-dir SERVER_DIR -o data.json

     WORLD       папка мира (worlds_local/<имя мира>/) или его файл _main.*.db2
     MANIFEST    <сервер>/valheim_server_Data/StreamingAssets/SoftRef/manifest
     SERVER_DIR  папка выделенного сервера (та, где valheim_server.x86_64)

   Поддерживается: формат мира из чанков в текущих версиях Valheim (папка с файлами _main.*.db2 и *.chunk;
   проверено с версией мира 42).
   Старый формат из одного файла (<world>.db + <world>.fwl) не поддерживается.
"""
import argparse
import base64
import gzip
import json
import math
import os
import re
import struct
import sys

FORMAT_VERSION = 1
ZONE_SIZE = 64          # metres per zone · метров на зону
# EN: bitmap covers zones -165..164 on both axes (+-10560 m), the whole world
# RU: битовая карта: зоны -165..164 по обеим осям (+-10560 м), весь мир
ZONE_R = 165
DAY_SECONDS = 1800      # one in-game day · один игровой день


class ExportError(Exception):
    """EN: A problem the user can fix: wrong path, unsupported format, broken file.
    RU: Ошибка, которую может исправить пользователь: неверный путь, неподдерживаемый формат, испорченный файл.
    """


def stable_hash(s):
    """EN: Valheim's string.GetStableHashCode() as a signed 32-bit int.
    RU: string.GetStableHashCode() из Valheim как 32-битное число со знаком.
    """
    def i32(v):
        v &= 0xFFFFFFFF
        return v - (1 << 32) if v >= (1 << 31) else v
    n1 = n2 = 5381
    i = 0
    while i < len(s):
        n1 = i32(((n1 << 5) + n1) ^ ord(s[i]))
        if i == len(s) - 1:
            break
        n2 = i32(((n2 << 5) + n2) ^ ord(s[i + 1]))
        i += 2
    return i32(n1 + n2 * 1566083941)


def find_world_file(path):
    """EN: Return the newest _main.*.db2 for a world folder (or the file itself).
    RU: Возвращает самый новый _main.*.db2 из папки мира (или сам файл).
    """
    if os.path.isfile(path):
        if not re.fullmatch(r"_main\..*\.db2", os.path.basename(path)):
            if path.endswith((".db", ".fwl")):
                raise ExportError("%s is the old single-file world format, it is not supported" % path)
            raise ExportError("%s is not a _main.*.db2 world file" % path)
        return path
    if not os.path.isdir(path):
        raise ExportError("world folder not found: %s" % path)
    files = [os.path.join(path, f) for f in os.listdir(path) if re.fullmatch(r"_main\..*\.db2", f)]
    if not files:
        old = [f for f in os.listdir(path) if f.endswith(".db")]
        if old:
            raise ExportError("found %s: this is the old single-file world format, it is not supported. "
                              "Point to the chunked world folder (worlds_local/<world name>/)." % old[0])
        raise ExportError("no _main.*.db2 in %s. Point to worlds_local/<world name>/" % path)
    return max(files, key=os.path.getmtime)


def load_names(manifest_path):
    """EN: Map hash -> location name, from the strings in the SoftRef manifest.
    RU: Соответствие хэш -> имя локации по строкам из манифеста SoftRef.
    """
    try:
        with open(manifest_path, "rb") as f:
            raw = f.read()
    except OSError as e:
        raise ExportError("cannot read the manifest %s: %s" % (manifest_path, e.strerror))
    names = {}
    for m in re.finditer(rb"[A-Za-z0-9_\-\.]{3,120}", raw):
        s = m.group().decode("ascii").split(".")[0]      # names look like Name.prefab · имена выглядят как Name.prefab
        if s:
            names.setdefault(stable_hash(s), s)
    if len(names) < 100:
        raise ExportError("%s does not look like a SoftRef manifest (%d names)" % (manifest_path, len(names)))
    return names


def read_7bit_string(data, p):
    """EN: C# BinaryWriter string: 7-bit encoded length, then UTF-8 bytes.
    RU: Строка C# BinaryWriter: длина по 7 бит, затем байты UTF-8.
    """
    n = shift = 0
    while True:
        b = data[p]
        p += 1
        n |= (b & 0x7F) << shift
        if not b & 0x80:
            break
        shift += 7
        if shift > 28:
            raise ExportError("broken string length in the world file")
    return data[p:p + n].decode("utf-8", "replace"), p + n


def parse_world(raw):
    """EN: Parse _main.*.db2 bytes. Returns (nettime, zones[(x, z)], keys[str], locations[(hash, x, z, placed)]).
    RU: Разбирает байты _main.*.db2. Возвращает (nettime, zones[(x, z)], keys[str], locations[(hash, x, z, placed)]).
    """
    if len(raw) < 18:
        raise ExportError("the world file is too short")
    try:
        _ver, nettime, ln = struct.unpack_from("<idi", raw, 0)
    except struct.error:
        raise ExportError("the world file is too short")
    body = raw[16:16 + ln]
    if ln <= 0 or len(body) != ln or body[:2] != b"\x1f\x8b":
        raise ExportError("unknown world file format: expected a gzip block after the header "
                          "(the chunked world format of current Valheim versions)")
    try:
        data = gzip.decompress(body)
    except (OSError, EOFError) as e:
        raise ExportError("cannot unpack the world file: %s" % e)
    try:
        # EN: 1. zones that were ever loaded: int count + int16 pairs (x, z)
        # RU: 1. зоны, которые когда-либо загружались: число int + пары int16 (x, z)
        n = struct.unpack_from("<i", data, 0)[0]
        if n < 0 or 4 + n * 4 > len(data):
            raise ExportError("unexpected zone list in the world file")
        h16 = struct.unpack_from("<%dh" % (n * 2), data, 4)
        zones = list(zip(h16[0::2], h16[1::2]))
        p = 4 + n * 4 + 4   # + one int (version of the next block) · + одно int (версия следующего блока)
        # EN: 2. world keys
        # RU: 2. ключи мира
        kc = struct.unpack_from("<i", data, p)[0]
        p += 4
        if kc < 0 or kc > 10000:
            raise ExportError("unexpected world key list in the world file")
        keys = []
        for _ in range(kc):
            s, p = read_7bit_string(data, p)
            keys.append(s)
        # EN: 3. locations: bool generated, int count, 17-byte records (hash, x, y, z, placed)
        # RU: 3. локации: bool generated, число int, записи по 17 байт (hash, x, y, z, placed)
        p += 1
        lc = struct.unpack_from("<i", data, p)[0]
        p += 4
        if lc < 0 or p + lc * 17 != len(data):
            raise ExportError("the location list does not match the file size: unknown world format version")
        locs = []
        for _ in range(lc):
            h, x, _y, z = struct.unpack_from("<ifff", data, p)
            locs.append((h, x, z, 1 if data[p + 16] else 0))
            p += 17
    except (struct.error, IndexError):
        raise ExportError("the world file ended too early: unknown or broken format")
    return nettime, zones, keys, locs


# EN: Biome of a location, by its name (colours of the dots on the map). Unknown names are "other".
# RU: Биом локации по её имени (цвета точек на карте). Неизвестные имена попадают в "other".
BIOME_RULES = [
    ("ashlands", r"^(Charred|Fader|Morgen|LeviathanLava|FortressRuins|VoltureNest|PlaceofMystery|AshlandRuins"
                 r"|SulfurArch|Runestone_Ashlands)"),
    ("north", r"^(DN_|North|FrozenShip|IcePond|Runestone_DeepNorth)|_DN$"),
    ("mist", r"^(Mistlands_|Runestone_Mistlands)"),
    ("plains", r"^(GoblinKing|GoblinCamp|GoblinHut|StoneHenge|TarPit|Runestone_Plains|Hildir_plainsfortress)"),
    ("mountain", r"^(Dragonqueen|Drake|MountainCave|MountainGrave|MountainWell|AbandonedLogCabin|Hildir_cave"
                 r"|Runestone_Mountains)"),
    ("swamp", r"^(Bonemass|SunkenCrypt|Runestone_Draugr|Runestone_Swamps|Swamp|InfestedTree|Grave1|FireHole|BogWitch)"),
    ("forest", r"^(GDKing|Crypt|TrollCave|Greydwarf_camp|Runestone_Greydwarfs|Runestone_BlackForest|StoneTower[13]$"
               r"|StoneHouse|Vendor_BlackForest|Hildir_crypt|BearCave)"),
    ("meadows", r"^(StartTemple|Eikthyrnir|Runestone_Meadows|Runestone_Boars|WoodHouse|WoodFarm|WoodVillage"
                r"|ShipSetting|Dolmen|Hildir_camp)"),
]


def biome(name):
    for b, rx in BIOME_RULES:
        if re.search(rx, name):
            return b
    return "other"


def build(nettime, zones, keys, locs, names, world_name=None):
    """EN: Turn parsed save data into the data.json structure.
    RU: Превращает разобранные данные сохранения в структуру data.json.
    """
    size = 2 * ZONE_R
    bits = bytearray((size * size + 7) // 8)
    for zx, zz in zones:
        # EN: other values are service entries
        # RU: другие значения - служебные записи
        if -ZONE_R <= zx < ZONE_R and -ZONE_R <= zz < ZONE_R:
            k = (zz + ZONE_R) * size + (zx + ZONE_R)
            bits[k >> 3] |= 1 << (k & 7)
    by = {}
    for h, x, z, placed in locs:
        nm = names.get(h, "hash%d" % h)
        by.setdefault(nm, []).extend([round(x), round(z), placed])
    out = {
        "format": FORMAT_VERSION,
        "day": round(nettime / DAY_SECONDS, 1),
        "keys": sorted(keys),
        "zoneR": ZONE_R,
        "zones": base64.b64encode(bytes(bits)).decode(),
        "types": [{"n": nm, "b": biome(nm), "p": v} for nm, v in sorted(by.items())],
    }
    if world_name:
        out["world"] = world_name
    return out


def explored_zones(out):
    bits = base64.b64decode(out["zones"])
    return sum(bin(b).count("1") for b in bits)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Export a Valheim world into data.json for the interactive map.")
    ap.add_argument("world", help="world folder (worlds_local/<world name>/) or its _main.*.db2 file")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--manifest", help="SoftRef manifest of the server (for location names)")
    g.add_argument("--server-dir", help="dedicated server folder, the manifest is looked up inside")
    ap.add_argument("-o", "--output", default="-", help="output file (default: stdout)")
    ap.add_argument("--name", help="world name to show on the page (not included by default)")
    a = ap.parse_args(argv)
    try:
        manifest = a.manifest or os.path.join(a.server_dir, "valheim_server_Data", "StreamingAssets", "SoftRef", "manifest")
        path = find_world_file(a.world)
        names = load_names(manifest)
        try:
            with open(path, "rb") as f:
                raw = f.read()
        except OSError as e:
            raise ExportError("cannot read %s: %s" % (path, e.strerror))
        nettime, zones, keys, locs = parse_world(raw)
        out = build(nettime, zones, keys, locs, names, a.name)
    except ExportError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    text = json.dumps(out, separators=(",", ":"))
    if a.output == "-":
        sys.stdout.write(text)
    else:
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(text)
    unknown = sum(1 for t in out["types"] if t["n"].startswith("hash"))
    print("world file %s: day ~%s, %d locations of %d types%s, %d explored zones (%.1f %% of the map), %d world keys"
          % (os.path.basename(path), out["day"], len(locs), len(out["types"]),
             " (%d without a name)" % unknown if unknown else "", explored_zones(out),
             explored_zones(out) * ZONE_SIZE * ZONE_SIZE / (math.pi * 10000 ** 2) * 100, len(keys)), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
