# First micro:bit breadboard: the plan

What's left to do, in order. **Only what's still to do goes here, never what's done:** when something's done, it
comes out, into the [devlog](docs/index.md) (what happened and what was learned) and the project pages, and a
part-done item keeps only what's still to do.

The project: learning MicroPython on the micro:bit in VS Code, with circuits on a breadboard, and turning the
work into MakeCode Blocks for the CCC classes. Each project has a page ([LED](LED.md), [LED strips](strips.md), [OLED](oled.md))
with its diagram, its MicroPython program and its MakeCode version; how the MakeCode side works is in
[makecode/README.md](makecode/README.md).

## 1. LED: finish the MakeCode version

- [ ] **Russell:** flash the MakeCode version and try it on the breadboard.
- [ ] Download its `.hex` into `hex/`.

## 2. LED strips: build it

Strip 1, the breadboard LED and the logo work (MicroPython). Still to do:
- [ ] **Russell:** wire strip 2 (data on pin 8) and try B on it.
- [ ] **Russell:** import `makecode/strips.mkcd`: does the NeoPixel extension come in, and are the blocks clean?
- [ ] A photo of the real thing, `photos/strips_real.jpg`, on strips.md.
- [ ] Share the MakeCode project; the link in the README and strips.md. Its `.hex` in `hex/`.

## 3. LED strips: more

- [ ] **Russell:** try the chaser, scanner and twinkle on the real strips. Then the MakeCode version of all the
      patterns: are the blocks clean, and do the chaser, scanner, twinkle and sound meter work?

## 4. OLED screen ([oled.md](oled.md)): try it

**On hold until the Hammer Headers arrive.** The OLED itself is fine (it answered at 0x3C, wired to pins 13 and
14), but moving I2C away from pins 19 and 20 needs a new MicroPython release (oled.md's gotcha), and software
I2C is too slow, so the OLED goes on 19 and 20.

- [ ] **Russell:** header pins 19 and 20 with the Hammer Headers (ordered): snap off two, rest the breakout on
      something solid right under the holes, tap them in. Do they hold firm, and does a jumper wire grip them?
      (If they don't suit the Kitronik board's holes: a breakout with 19 and 20 fitted, or a Qwiic/STEMMA QT
      socket, for the new micro:bit.) Pimoroni's guide and our notes for just two pins are in oled.md.
      Afterwards: how it went (male or female, what worked) into oled.md and the devlog.
- [ ] **Russell:** wire the OLED as in oled.md, on 19 and 20 (the diagram has your OLEDs' order: VCC, GND,
      SCL, SDA), and flash `micropython/oled.py`. Does the screen light up, the right way up? (If upside down:
      `0xA0, 0xC0` in place of `0xA1, 0xC8`.) Do A, B, the logo, the temperature and the sound bar work?
- [ ] **Russell:** import `makecode/oled.mkcd`: does the OLED extension come in, are the blocks clean, and does
      it work? (The extension's name in the `.mkcd`, `SSD1306_OLED`, is a guess from its `pxt.json`.)
- [ ] A photo, `photos/oled_real.jpg`, on oled.md. Then take "not tried yet" off oled.md, the README and the
      diagram's title.
- [ ] Then with the strips: show each strip's pattern on the screen, and the sound bar driving the strips.
- [ ] Pins 13 and 14: once a micro:bit MicroPython release has the I2C pins fix, try `oled_pins13_14.py` again.
      Or, one day, without waiting: build MicroPython ourselves from the latest code on GitHub
      (github.com/microbit-foundation/micropython-microbit-v2), which has the fix. That needs an ARM compiler
      (`arm-none-eabi-gcc`) and the build steps in that repo's README; `tools/microbit_flash.py` could then flash
      the `.hex` it makes. It's untested pre-release code, so it's only worth it if the headers don't do the job.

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
- **A repo of its own for the PC's micro:bit tools** (e.g. `microbit-tools`): `ufs.bat`, `uflash.bat` and
  `microbit_flash.py` live in `C:\bin` and serve every micro:bit project (Techno:bit too), but their copies are
  kept here in `tools/windows/`. Fine while they're a few small files; move them if they grow. A new repo needs
  GitHub's free security protections turned on, like the others.
