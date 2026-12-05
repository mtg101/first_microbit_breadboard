# MakeCode versions

Students see the programs as MakeCode Blocks, so each MicroPython program in [../micropython/](../micropython/)
has a MakeCode version here, in MakeCode Python that stays **Blocks-compatible**: open it in MakeCode, switch
to Blocks.

| Program | MakeCode Python | Import file |
|---|---|---|
| [LED](../LED.md) | [led.py](led.py) | [led.mkcd](led.mkcd) |
| [LED strips](../strips.md) | [strips.py](strips.py) | [strips.mkcd](strips.mkcd) |
| [OLED](../oled.md) (not tried yet) | [oled.py](oled.py) | [oled.mkcd](oled.mkcd) |

## Making the blocks

- **Import a `.mkcd`:** in MakeCode, Import → Import File, pick the `.mkcd`, switch to Blocks. Make one with
  `python tools/make_mkcd.py makecode/<program>.py`; it adds any extension the program needs (NeoPixel and the OLED one, so far).
- **Or paste:** a new MakeCode project, the Python tab, paste the `.py`, switch to Blocks (add any extension
  the program needs first, from Extensions: neopixel, or "oled" for Tinkertanker's SSD1306).

Why a `.mkcd`: MakeCode's Import File takes `.hex`, `.mkcd`, `.ts`, `.blocks`, `.png` and `.zip`, not `.py`. A
`.mkcd` is a whole project. MakeCode's own saves are LZMA-compressed JSON, but if the file starts with `{`
MakeCode reads it as plain JSON (MakeCode's source, `microsoft/pxt`, `webapp/src/app.tsx`), so the script
writes plain JSON. Tried with `led.mkcd`: it imports and gives clean blocks.

## The simulator doesn't show the whole breadboard

MakeCode's simulator only draws parts that come from an extension (like the NeoPixel strips), wired to a
breadboard. A plain LED switched on with "digital write pin" gets no picture, and buttons on pins 5 and 11 are
just A and B (they use the same pins as the micro:bit's own buttons), so click those. The program still does
everything; the real breadboard shows it. More on the strips project: [strips.md](../strips.md#what-the-makecode-simulator-shows).

## Why the MakeCode version is a separate file

MakeCode's Python is **not** MicroPython. The two look alike but use different names for everything:

| MicroPython (`micropython/`) | MakeCode Python (`makecode/`) |
|---|---|
| `display.show(Image.HEART)` | `basic.show_icon(IconNames.HEART)` |
| `sleep(100)` | `basic.pause(100)` |
| `button_a.was_pressed()` in a loop | `input.on_button_pressed(Button.A, ...)` (an event block) |
| `button_b.is_pressed()` | `input.button_is_pressed(Button.B)` |
| `pin2.write_digital(1)` | `pins.digital_write_pin(DigitalPin.P2, 1)` |
| `print("Button A")` | `serial.write_line("Button A")` |
| `while True:` | `basic.forever(on_forever)` |
| `pin_logo.is_touched()` | `input.logo_is_pressed()` |
| `neopixel.NeoPixel(pin1, 8)` | `neopixel.create(DigitalPin.P1, 8, NeoPixelMode.RGB)` (NeoPixel extension) |

So you can't paste a MicroPython program straight into MakeCode. Something has to translate it.

## How a student gets the Blocks (same routine as Techno:bit)

1. Open https://makecode.microbit.org, **New Project**, switch to **Python**.
2. Paste in the file from `makecode/`, switch to **Blocks**.
3. **Share** it (gives a `makecode.microbit.org/S.....` link for students) and **Download** the `.hex`.
4. Put the share link in the README and the project's page, and the `.hex` in `hex/`.

Students then open the share link, or drag the `.hex` onto the MakeCode page (a MakeCode `.hex` carries its
blocks inside it).

