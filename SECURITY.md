# Security policy

## What this project touches

- `tools/vh-export.py` opens the world save read-only. It reads only `_main.*.db2` (places, explored
  zones, world keys) and the server's `SoftRef/manifest` (names of places), and writes only the output
  file you name. The `*.chunk` files with buildings, items and player data are never opened, so player
  names and Steam IDs can't end up in `data.json`. No network.
- `index.html` is one static page. It loads only `data.json` from its own site (or a file you open with
  the button, which stays in the browser), sends nothing anywhere and keeps nothing in the browser.
  Its Content-Security-Policy blocks every other address. Everything from `data.json` is put on the
  page as text, never as HTML. `?data=` accepts only a plain file name next to the page.
- `tools/make-demo.py` makes the invented demo world and reads nothing.

## What `data.json` gives away

Every boss altar and dungeon of the world, and the zones where players have been, bases included.
That is the point of the map, but publish it only where you want it.

## Reporting a vulnerability

Please use GitHub's private reporting: **Security → Report a vulnerability** on this repository.
Do not open a public issue for security problems. You can expect a first answer within a week.

## Supported versions

Only the latest release.
