# First micro:bit breadboard: the plan

What's left to do, in order. **Only what's still to do goes here, never what's done:** when something's done, it
comes out, into the [devlog](docs/index.md) (what happened and what was learned) and the project pages, and a
part-done item keeps only what's still to do.

The project: learning MicroPython on the micro:bit in VS Code, with circuits on a breadboard, and turning the
work into MakeCode Blocks for the CCC classes. Each project has a page ([LED](LED.md), [LED strips](strips.md))
with its diagram, its MicroPython program and its MakeCode version; how the MakeCode side works is in
[makecode/README.md](makecode/README.md).

## 1. LED: finish the MakeCode version

- [ ] **Russell:** flash the MakeCode version and try it on the breadboard.
- [ ] Download its `.hex` into `hex/`.

## 2. LED strips: build it

- [ ] **Russell:** cut the 30-LED strip into two pieces of 8; wire the second piece's input end.
- [ ] **Russell:** build it as in [strips.md](strips.md), flash `micropython/strips.py` and try it.
- [ ] **Russell:** import `makecode/strips.mkcd`: does the NeoPixel extension come in, and are the blocks clean?
- [ ] A photo of the real thing, `photos/strips_real.jpg`, on strips.md.
- [ ] Share the MakeCode project; the link in the README and strips.md. Its `.hex` in `hex/`.

## 3. LED strips: more

- [ ] The LEDs react to sound, from the micro:bit's microphone.
- [ ] Moving patterns (a chaser, a twinkle), different on each strip.

## 4. OLED screen (I2C)

A small OLED screen on the micro:bit's I2C pins: no Pico needed, and the class can use it too. Russell already
has several: SSD1306 I2C modules, the cheap standard ones.

- [ ] Check its size (128×64 or 128×32) and its pin order (some swap VCC and GND).
- [ ] A new project, `oled.md`: VCC → 3V, GND → 0V, SCL → pin 19, SDA → pin 20 (the two pins on their own at the
      breakout's right-hand end). An OLED part for `tools/draw_breadboard.py`.
- [ ] First program: `i2c.scan()` to find the screen (usually address `0x3C`), then text on it.
- [ ] MicroPython: micro:bit MicroPython has no screen driver, so a small SSD1306 one of our own (or the
      community `ssd1306` module). A good look at how I2C works: bytes go to the screen, pixels light.
- [ ] MakeCode: the OLED extension (Tinkertanker's SSD1306): "show string", "show number", lines, a bar.
      `tools/make_mkcd.py` to add it, like NeoPixel.
- [ ] Then with the strips: show each strip's pattern, and a sound-level bar for the microphone idea.

## 5. Decide: how should MakeCode versions be made from now on?

- [ ] **Which is the master copy?**
  - **MicroPython is the master** (as now): write `micropython/*.py`, then translate. Needs a translator (below).
  - **MakeCode Python is the master**: write the class version first, in MakeCode style. Then the
    VS Code side is optional. Simplest for the classes; loses the "real" MicroPython.
  - **Both, kept by hand** (as now): fine while programs are small.
- [ ] **If we want a translator:** a Python script, `tools/to_makecode.py`, that turns a MicroPython program into
      MakeCode Python for the things the classes use (display, images, buttons, pins, sleep, print,
      `while True`, NeoPixel). It would stop and say so when it meets something it can't turn into blocks. The
      `was_pressed` → event change is the hard part: it changes the program's shape, not just names.
- Worth knowing, if useful later:
  - Inside a MakeCode `.hex` is the same project: after a marker (`41140E2FB82FA2BB`) the hex holds a little
    JSON header and then the LZMA-compressed files (`main.blocks`, `main.ts`, `main.py`, `pxt.json`,
    `README.md`). We can read these with Python. Making a `.hex` ourselves would need the compiled program
    too, so let MakeCode make those.
  - MakeCode can import a project from a GitHub repo (Import → Import URL) if it holds `pxt.json` + `main.ts`.
    Not tried.

## 6. For the class

- [ ] A short student sheet per project: the picture, the parts list, what to try changing. (The project pages
      have most of it already.)

## Parked (not now)

- The `microbit/` stubs folder (Joseph Fergusson's, for VS Code autocomplete) has a sub-folder with a space in
  its name (`properly set out`), and doesn't know the V2's extras (`neopixel`, `pin_logo`). Leave it alone;
  it's third-party.
