# First micro:bit breadboard: the plan

What's left to do, in order. **Only what's still to do goes here, never what's done:** when something's done, it
comes out, into the [devlog](docs/index.md) (what happened and what was learned) and the project pages, and a
part-done item keeps only what's still to do.

The project: learning MicroPython on the micro:bit in VS Code, with circuits on a breadboard, and turning the
work into MakeCode Blocks for the CCC classes. Each project has a page ([LED](LED.md), [LED strips](strips.md), [OLED](oled.md))
with its diagram, its MicroPython program and its MakeCode version; how the MakeCode side works is in
[makecode/README.md](makecode/README.md).

## 1. LED: finish the MakeCode version

- [ ] **Kuro:** flash the MakeCode version and try it on the breadboard.
- [ ] Download its `.hex` into `hex/`.

## 2. LED strips: build it

Strip 1, the breadboard LED and the logo work (MicroPython). Still to do:
- [ ] **Kuro:** wire strip 2 (data on pin 8) and try B on it.
- [ ] **Kuro:** import `makecode/strips.mkcd`: does the NeoPixel extension come in, and are the blocks clean?
- [ ] A photo of the real thing, `photos/strips_real.jpg`, on strips.md.
- [ ] Share the MakeCode project; the link in the README and strips.md. Its `.hex` in `hex/`.

## 3. LED strips: more

- [ ] **Kuro:** try the chaser, scanner and twinkle on the real strips. Then the MakeCode version of all the
      patterns: are the blocks clean, and do the chaser, scanner, twinkle and sound meter work?

## 4. OLED screen ([oled.md](oled.md)): try it

The MicroPython version works on 19 and 20, with Hammer Header pins; but they sit loose in the Kitronik
board's holes, and a wobble made the screen stop answering (oled.md, "How the Hammer Headers went"). The
program now retries rather than stopping.

- [ ] **Kuro:** a firm connection on 19 and 20: the pins pushed fully home and upright, jumpers that grip,
      or solder the two pins (a good first soldering job). Or a breakout with 19 and 20 fitted, or a
      Qwiic/STEMMA QT socket, for the new micro:bit.
- [ ] **Kuro:** on the real screen: does the sideways starfield look deep now? The sensor effects: does the
      wave jump when you clap, and does the marble roll downhill? (If not, flip `TILT_X` or `TILT_Y`.) The light
      effect works (a dim room reads 0; a phone torch makes it jump). Worth tuning `1 + level * 4` in `draw_light`
      in a brighter room, from the light levels serial prints.
- [ ] More effects? The program's nearly full: 18 KB of the 20 KB, even without its comments (room for about
      one more). If it's needed, the flash script can squeeze more out: the README's "If a program outgrows even
      that" (docstrings and indents first: down to about 12 KB). Ideas, if room
      can be made: bouncing balls, the Game of Life. The logo's free now, for something (kick the
      marble? scatter the stars?). Two-micro:bit ideas for the club: a radio "hot or cold" signal-strength meter. Whole-screen ones (plasma, fire) would be too slow.
- [ ] MakeCode and the demo: the MakeCode OLED extension draws letter by letter, too slowly for the effects, so
      the MakeCode version shows the same sensors in words instead. Worth a simple moving MakeCode demo?
- [ ] **Kuro:** import `makecode/oled.mkcd`: does the OLED extension come in, are the blocks clean, and does
      it work? (The extension's name in the `.mkcd`, `SSD1306_OLED`, is a guess from its `pxt.json`.)
- [ ] A photo, `photos/oled_real.jpg`, on oled.md: the demo running would be a good one.
- [ ] Then with the strips: show each strip's pattern on the screen, and the sound bar driving the strips.
- [ ] Other I2C pins: once a micro:bit MicroPython release has the I2C pins fix, try `oled.py` with
      `SCL_PIN = pin13`, `SDA_PIN = pin14` (see oled.md).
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
- **Much later, to learn how it works: below MicroPython.** Not switching: MicroPython (and MakeCode) suit the
  club. But to see what's underneath:
  - The chip: a Nordic nRF52833, an Arm Cortex-M4F at 64 MHz, with 512 KB of flash and 128 KB of RAM. MicroPython
    takes about 303 KB of the flash (410 KB with the Bluetooth stack and start-up code), leaving a 24 KB file
    system for the program (20 KB free: the devlog's "Too big to flash").
  - **C++ with CODAL**, the micro:bit's own runtime (what MakeCode builds on): no interpreter, so far more room
    and far faster. Needs `arm-none-eabi-gcc` and CMake. Port the OLED demo and compare frame rates? Whole-screen
    effects (plasma, fire) might become possible.
  - Or **Arduino** with a micro:bit board package: C++ with an easier setup, and ready-made SSD1306 libraries.
  - **A little Arm assembler** (Thumb-2), to see what the Cortex-M4 actually does. The easiest start, if the
    micro:bit's MicroPython has it switched on (check): `@micropython.asm_thumb`, assembler inside a MicroPython
    program. Otherwise a tiny routine called from C.
