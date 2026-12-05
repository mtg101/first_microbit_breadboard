# First micro:bit breadboard: the plan

What this project is for, and what's next, in order. Tick steps off as they're done.

Last updated: 5 December 2026.

---

## What we're doing here

Learning to program a BBC micro:bit with **MicroPython in VS Code** and to build simple circuits on a
**breadboard**. Then turning that work into material for the **CCC** classes, where students need to see the
programs as **MakeCode Blocks**.

So each program here ends up as three things:

1. **The MicroPython program** (now `main.py`). This is the one we write and flash from VS Code.
2. **The breadboard layout**: a diagram drawn by `tools/draw_breadboard.py` (`diagrams/first_breadboard.svg`
   and `.png`), plus a photo of the real thing in `photos/`. (It used to be Fritzing: too fiddly by hand.)
3. **A MakeCode version** in `makecode/`: MakeCode Python that stays **Blocks-compatible**, so students can
   open it in MakeCode and switch to Blocks.

### Why the MakeCode version is a separate file

MakeCode's Python is **not** MicroPython. The two look alike but use different names for everything:

| MicroPython (`main.py`) | MakeCode Python (`makecode/`) |
|---|---|
| `display.show(Image.HEART)` | `basic.show_icon(IconNames.HEART)` |
| `sleep(100)` | `basic.pause(100)` |
| `button_a.was_pressed()` in a loop | `input.on_button_pressed(Button.A, ...)` (an event block) |
| `button_b.is_pressed()` | `input.button_is_pressed(Button.B)` |
| `pin2.write_digital(1)` | `pins.digital_write_pin(DigitalPin.P2, 1)` |
| `print("Button A")` | `serial.write_line("Button A")` |
| `while True:` | `basic.forever(on_forever)` |

So you can't paste `main.py` straight into MakeCode. Something has to translate it.

### How a student gets the Blocks (same routine as Techno:bit)

1. Open https://makecode.microbit.org, **New Project**, switch to **Python**.
2. Paste in the file from `makecode/`, switch to **Blocks**.
3. **Share** it (gives a `makecode.microbit.org/S.....` link for students) and **Download** the `.hex`.
4. Put the share link in the README and the `.hex` in `hex/`.

Students then open the share link, or drag the `.hex` onto the MakeCode page (a MakeCode `.hex` carries its
blocks inside it).

---

## 1. Tidy the project (done 5 Dec 2026)

- [x] `.gitignore` and `.gitattributes` (line endings; Fritzing and PNG files treated as binary).
- [x] The `ufs.bat` / `uflash.bat` files the README talks about: they live in `C:\bin` on Russell's PC (on the
      PATH). Copies are now in `tools/windows/` so they're in git; README explains them.
- [x] This plan.

## 2. First MakeCode version, by hand

- [x] `makecode/first_breadboard.py`: `main.py` translated into Blocks-compatible MakeCode Python.
      Small changes from `main.py`, so that the blocks make sense:
      - button A is an **event** ("on button A pressed") instead of a check inside the loop;
      - the heart is shown once at the start and after the arrow, not every 100 ms. (MakeCode's
        "show icon" waits 600 ms each time, which would make the button B LED slow to react.)
- [ ] **Russell:** paste it into MakeCode, check it turns into clean blocks, flash it, try it on the breadboard.
- [x] Shared: https://makecode.microbit.org/S94288-92273-93588-04529 (link in the README).
- [ ] Download its `.hex` into `hex/`.

## 3. Decide: how should MakeCode files be made from now on?

Decide before building anything:

- [ ] **Which is the master copy?**
  - **MicroPython is the master** (as now): write `main.py`, then translate. Needs a translator (below).
  - **MakeCode Python is the master**: write the class version first, in MakeCode style. Then the
    VS Code side is optional. Simplest for the classes; loses the "real" MicroPython.
  - **Both, kept by hand**: fine while programs are tiny like this one.
- [ ] **If we want a translator:** a Python script, `tools/to_makecode.py`, that turns a MicroPython program into
      MakeCode Python for the things the classes use (display, images, buttons, pins, sleep, print,
      `while True`). It would stop and say so when it meets something it can't turn into blocks. The
      `was_pressed` → event change above is the hard part: it changes the program's shape, not just names.
- [x] **Skip the paste step with a `.mkcd` file.** MakeCode's Import File takes `.hex`, `.mkcd`, `.ts`,
      `.blocks`, `.png` and `.zip` (not `.py`). A `.mkcd` is a whole project. MakeCode's own saves are
      LZMA-compressed JSON, but if the file starts with `{` MakeCode reads it as plain JSON (checked in
      MakeCode's source, `microsoft/pxt`, `webapp/src/app.tsx`). `tools/make_mkcd.py` writes one from a
      `makecode/*.py` file: `python tools/make_mkcd.py makecode/first_breadboard.py`.
- [ ] **Russell:** import `makecode/first_breadboard.mkcd` (Import → Import File), switch to Blocks.
      Does it open, and are the blocks right? (Not tried in MakeCode yet.)
- [ ] Inside a MakeCode `.hex` is the same project: after a marker (`41140E2FB82FA2BB`) the hex holds a
      little JSON header and then the LZMA-compressed files (`main.blocks`, `main.ts`, `main.py`, `pxt.json`,
      `README.md`). We can read these with Python. Making a `.hex` ourselves would need the compiled program
      too, so let MakeCode make those.
- [ ] Also possible: MakeCode can import a project from a GitHub repo (Import → Import URL) if it holds
      `pxt.json` + `main.ts`. Not tried.

## 4. Diagrams drawn by a script (done 5 Dec 2026)

- [x] `tools/draw_breadboard.py` draws the breadboard from a short list of parts and wires: micro:bit V2,
      Kitronik edge connector breakout, half-size breadboard, buttons, resistors, LEDs, wires. SVG, plus a PNG
      made with headless Edge.
- [x] Current setup drawn, now with the two breadboard buttons (pins 5 and 11 to 0V). Photo of the real
      breadboard in `photos/`, side by side with the diagram in the README.
- [x] Resistor checked: 470 Ω (the Fritzing file's 47 Ω was wrong).
- [x] Fritzing retired. Its files stay in the project for the record, not updated.

## 5. Two LED strips (next)

- [ ] Cut the 30-LED WS2812B strip into two pieces of about 8 LEDs. The cut-off piece needs wires on its input
      end (the arrows on the strip point away from it).
- [ ] Wire both: data to pin 1 (strip 1) and pin 8 (strip 2), power from the 3V pin and 0V. Optional 330 Ω on
      each data wire. Not pin 0: on a V2 it also carries sound.
- [ ] Code: brightness capped at about 1/8 (16 LEDs on the 3V pin, USB powered). A: next colour on strip 1.
      B: next colour on strip 2. Touch logo held: the pin 2 LED.
- [ ] Draw it: add a strip part to `tools/draw_breadboard.py`.
- [ ] MakeCode version: needs the NeoPixel extension; `tools/make_mkcd.py` to add it.
- [ ] Later: the LEDs react to sound from the microphone.

## 6. Breadboard projects for the class

- [ ] For each new circuit: the `.fzz`, a breadboard picture, the program, and its MakeCode version, together.
      Once there's more than one, give each its own folder (e.g. `projects/01_button_led/`).
- [ ] A short student sheet per project: the picture, the parts list, what to try changing.

## Parked (not now)

- The `microbit/` stubs folder (Joseph Fergusson's, for VS Code autocomplete) has a sub-folder with a space in
  its name (`properly set out`). Leave it alone; it's third-party.
