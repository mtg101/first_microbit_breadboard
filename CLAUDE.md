# First micro:bit breadboard: Claude Code

Claude Code loads this file at the start of every session. What's here: [README.md](README.md). What's left to do:
[PLAN.md](PLAN.md). Progress: the devlog, [docs/index.md](docs/index.md), published by GitHub Pages at
https://mtg101.github.io/first_microbit_breadboard/.

## Docs

- **PLAN.md holds only what's left.** When something's done: what happened and what was learned go in the
  devlog (a new entry at the top of `docs/index.md`, pictures as `.webp` in `docs/media/`), how it works in the
  project pages (`LED.md`, `strips.md`, `oled.md`) or `makecode/README.md`; a part-done item keeps only what's still to do.
- **Before committing:** the docs are up to date (plan, devlog, README, project pages).
- Each project has a page, a diagram (`tools/draw_breadboard.py`, never Fritzing), a MicroPython program in
  `micropython/` and a MakeCode version in `makecode/` (with its `.mkcd`: `tools/make_mkcd.py`).

## On the PC

- Diagrams: `python tools/draw_breadboard.py` redraws everything in `diagrams/` (PNGs via headless Edge, no
  window). Look at the PNG after changing a circuit.
- OLED: `python tools/oled_preview.py` runs `micropython/oled.py` (and `oled_pins13_14.py`, checking it draws the
  same) against a pretend micro:bit and SSD1306 and saves `diagrams/oled_screen.png`. Run it after changing the OLED program.
- The micro:bit is a V2, on a Kitronik edge connector breakout and a half-size breadboard.
