# OLED: a 128×64 screen on the I2C pins

> **Work in progress: not tried yet.** Written ahead, to try once the [LED strips](strips.md) are working.
> Nothing here has been on a real screen: the MicroPython program has only run on a PC, against a pretend
> screen (below), and the MakeCode version hasn't been opened in MakeCode.

A small OLED screen (the cheap, standard SSD1306 kind, 128×64 dots) on the micro:bit. No Pico needed: the
micro:bit talks I2C, a two-wire way of talking to sensors and screens, on pins 19 and 20.

![Breadboard diagram](diagrams/oled.png)

## The circuit

Four wires, straight from the breakout to the OLED's pins:

| OLED pin | Goes to | What it is |
|---|---|---|
| VCC | 3V | power: SSD1306 modules run happily at 3V |
| GND | 0V | |
| SCL | pin 19 | the I2C clock |
| SDA | pin 20 | the I2C data |

- Pins 19 and 20 are the two on their own at the breakout's right-hand end.
- **Check the labels on your OLED.** The ones here are VCC, GND, SCL, SDA, left to right, as in the diagrams;
  others are GND, VCC, SCL, SDA. Getting VCC and GND the wrong way round can kill the screen.
- The micro:bit has the pull-up resistors I2C needs built in, so no resistors.
- I2C devices have addresses, so several can share pins 19 and 20. The OLED is usually `0x3C` (some are `0x3D`).

## No header pins on 19 and 20?

Some breakouts (like the Kitronik one here) have bare holes for 19 and 20. There's a MicroPython version on
**pins 13 and 14**, which have header pins: [micropython/oled_pins13_14.py](micropython/oled_pins13_14.py). **But
it doesn't work yet:** see the gotcha below. For now, header 19 and 20 (the Hammer Headers in the plan).

### Gotcha: MicroPython ignores the I2C pins you give it

`i2c.init(scl=pin13, sda=pin14)` is accepted without a word, and the micro:bit V2's MicroPython carries on using
pins 19 and 20. Wired to 13 and 14, the program scrolls "No OLED". Found on 2026-12-08:

- **The wiring was fine.** Pins 13 and 14 read high even with the micro:bit's pull-down on (pin 15, with
  nothing on it, read low): the OLED's own pull-up resistors were there, so it had power and both wires
  reached it. No extra resistors needed.
- **The OLED answered.** Making the I2C signals by hand, one pin change at a time, it answered at `0x3C`.
- **MicroPython's I2C didn't,** on both the `uflash` one (v2.0.0-beta.5, 2021) and the newest release (v2.1.2,
  2023), with the pins either way round.
- **Why:** in MicroPython's source, the V2 I2C set-up is just `// TODO set pins`: it never moves the pins.
  The code on GitHub has since been fixed (`uBit.i2c.redirect(...)`), but that's not in a release yet.
- **So moving I2C away from pins 19 and 20 needs a new MicroPython release**, one with that fix. Until then,
  the OLED goes on 19 and 20 (headered with Hammer Headers). Once a release has the fix,
  `oled_pins13_14.py` should work as it is.
- I2C done in software (each pin change by hand) would work on any pins, but it's slow (about 1.4 ms a byte:
  1.4 seconds for a whole screen), so it's not being done here.
- Two more things learned on the way: `uflash` (even the newest, 2.0.0) puts that 2021 beta MicroPython on
  with every program, and the MicroPython prompt over USB serial (Ctrl-C to stop the program) is a great way
  to poke at things like this.

![The OLED on pins 13 and 14](diagrams/oled_pins13_14.png)

- The same program, apart from two lines: `SCL_PIN = pin13` and `SDA_PIN = pin14`. Change one program, change
  the other (`tools/oled_preview.py` checks they draw the same screen).
- Pins 13 and 14 have no pull-up resistors on the micro:bit, but the OLED modules here have their own: no
  extra resistors needed.
- **MicroPython only:** MakeCode's OLED extension always uses pins 19 and 20.
- No-solder ways to header 19 and 20: Pimoroni's press-fit "Hammer Header" (sold for the Pi Zero; snap off two),
  or the friction trick for testing: a 2-pin header pushed in at a slant, with jumper wires' female ends on it.
  Pimoroni's guide: [Fitting hammer headers](https://learn.pimoroni.com/article/fitting-hammer-headers). It's
  written for a whole 2×20 header on a Pi Zero, with the kit's acrylic jig, so with only two pins:
  - Take the micro:bit out of the breakout first, and support the board right under the holes.
  - Two pins take a whole tap between them, so press or tap very lightly (pliers, alternating ends), or use a
    vice or G-clamp to squeeze them in slowly.
  - The female header may be safer: you hit its plastic body, with no pin ends to bend. But it has to be cut to
    length (you lose a socket), where male header snaps.

## Parts

- micro:bit V2, Kitronik edge connector breakout, half-size breadboard
- a 0.96" 128×64 I2C OLED, SSD1306
- 4 jumper wires

## What the program does

![What the screen should show, from the pretend screen](diagrams/oled_screen.png)

- the title, and a line under it
- how many times **A** has been pressed
- whether **B** is held, and whether the **logo** is touched
- the **temperature** (the micro:bit's own sensor: it reads a bit warm, from the micro:bit itself)
- a **sound** bar: how loud it is, from the micro:bit's microphone (MicroPython version only)

If no screen answers, the micro:bit scrolls "No OLED": check the four wires.

## The code

- MicroPython (VS Code): [micropython/oled.py](micropython/oled.py). Open it and use *Build current file to
  Micro:Bit*. Serial output shows which I2C addresses answered.
  - micro:bit MicroPython has no screen driver, so the program has a small one of its own, and its letters
    (a 5×7 font), in the same file: *Build current file* only puts one file on the micro:bit.
  - How it works: the micro:bit keeps its own copy of the screen (1 KB: 128 columns × 8 "pages" of 8 dots,
    each column of a page one byte), draws into that, then sends the whole lot over I2C. A byte `0x00` first
    means "a command follows", `0x40` means "dots follow".
- MakeCode, for the Blocks: [makecode/oled.py](makecode/oled.py), or import [makecode/oled.mkcd](makecode/oled.mkcd)
  (Import → Import File), which adds the OLED extension for you. If you paste the `.py` instead, add it first:
  Extensions → search "oled" → Tinkertanker's SSD1306.
  - The extension sends each letter to the screen separately, so redrawing the whole screen all the time would
    flicker. The MakeCode version only redraws when something changes, and has no sound bar (it changes all
    the time).
  - The extension always uses address `0x3C`.

## Trying it without a screen

`python tools/oled_preview.py` runs `micropython/oled.py` on the PC with a pretend micro:bit (A pressed 3
times, B held, 21 °C, a middling sound) and a pretend SSD1306 that obeys the same commands, then saves what
the screen would show: [diagrams/oled_screen.png](diagrams/oled_screen.png), the picture above. That checks
the driver's drawing and the bytes it sends; it can't check the wiring, the I2C timing or the screen's own
start-up. Needs Pillow (`pip install pillow`).

## To try, on the real thing

- Wire it up and flash `micropython/oled.py` (or `oled_pins13_14.py`, on pins 13 and 14). Does the screen
  light up, the right way up?
- If it's upside down: in the program, swap `0xA1, 0xC8` for `0xA0, 0xC0` (in both versions).
- Import `makecode/oled.mkcd` in MakeCode: does the OLED extension come in, and are the blocks clean?

## Then

- With the LED strips: show which pattern each strip is on.
- The sound bar driving the strips too: the microphone idea from the plan.
