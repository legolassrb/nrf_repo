# Design source

The editable source of every screen, copied from the design canvas on 24 December 2026. The canvas itself lives in the owner's Claude project (link in `docs/13`, private) and stays the place to edit.

| File | What it is |
|---|---|
| `canvas.json` | The canvas: which screens exist, their place, titles and groups |
| `<Screen>.dc.html` | One screen: layout, words and the small scripts that make it clickable |

## Keeping it in step

After each change on the canvas, copy the changed files here and replace their pictures in [`renders/`](../renders/) in the same commit, so the source, the renders and [design.md](../design.md) always match.

The files open only inside the canvas, which adds the runtime (`support.js`). Two pictures in them, the hub and the probe, point to the canvas's own storage (`/_blob/…`) and show only there.
