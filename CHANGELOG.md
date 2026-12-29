# Changelog

## Unreleased

- README: a diagram, a terminal, more screenshots of the demo (the way to the Queen, the lower part of the page, phones), one row of badges; `tools/render-images.sh` makes them. No code changes.

## 1.0.0 — 2026-12-19

First public version. The format of the world save was worked out on a LinuxGSM dedicated server (world version 42).

- `index.html` — one static page in English and Russian: places coloured by biome, explored zones under fog, boss altars, all Queen entrances, Smouldering Tombs, Infested Mines, Hildir, Haldor and the Bog Witch. Drag, wheel and pinch zoom; tap for coordinates and the distance.
- Where is the Queen: the nearest entrance and the direction from the start, a Smouldering Tomb or any place you tap, and the list of all entrances by distance.
- Bosses from the world keys; other keys are shown as they are in the save.
- `tools/vh-export.py` — read-only export of a world (`_main.*.db2` + the server's `SoftRef/manifest`) into `data.json`; clear errors for the old single-file format and broken files; the world name only with `--name`.
- `tools/make-demo.py` — an invented demo world; `data.json` in the repo is its output.
- Tests on synthetic world files, name hashes, the demo and the page; a headless Chrome smoke test; secrets audit; CI.
