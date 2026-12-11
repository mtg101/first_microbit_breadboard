# OLED: a 128×64 screen on the I2C pins

> **Work in progress.** The MicroPython version works on a real screen, on pins 19 and 20 (2026-12-10), effects
> and all (2026-12-11). The MakeCode version hasn't been opened in MakeCode yet.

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

Some breakouts (like the Kitronik one here) have bare holes for 19 and 20. Moving the OLED to pins with header
pins, like 13 and 14, looks easy in MicroPython, but **it doesn't work:** see the gotcha below. So 19 and 20 got
header pins of their own: Hammer Headers (below). (MakeCode's OLED extension always uses 19 and 20 anyway.)

### Gotcha: MicroPython ignores the I2C pins you give it

`i2c.init(scl=pin13, sda=pin14)` is accepted without a word, and the micro:bit V2's MicroPython carries on using
pins 19 and 20. Wired to 13 and 14, the program scrolls "No OLED". Found on 2026-12-08, with a copy of
`oled.py` on pins 13 and 14 (since removed: it was the same apart from `SCL_PIN` and `SDA_PIN`):

- **The wiring was fine.** Pins 13 and 14 read high even with the micro:bit's pull-down on (pin 15, with
  nothing on it, read low): the OLED's own pull-up resistors were there, so it had power and both wires
  reached it. No extra resistors needed, even though 13 and 14 have none on the micro:bit.
- **The OLED answered.** Making the I2C signals by hand, one pin change at a time, it answered at `0x3C`.
- **MicroPython's I2C didn't,** on both the `uflash` one (v2.0.0-beta.5, 2021) and the newest release (v2.1.2,
  2023), with the pins either way round.
- **Why:** in MicroPython's source, the V2 I2C set-up is just `// TODO set pins`: it never moves the pins.
  The code on GitHub has since been fixed (`uBit.i2c.redirect(...)`), but that's not in a release yet.
- **So moving I2C away from pins 19 and 20 needs a new MicroPython release**, one with that fix. Once there is
  one, changing the two lines in `oled.py` (`SCL_PIN = pin13`, `SDA_PIN = pin14`) should be all it takes.
- I2C done in software (each pin change by hand) would work on any pins, but it's slow (about 1.4 ms a byte:
  1.4 seconds for a whole screen), so it's not being done here.
- Two more things learned on the way: `uflash` (even the newest, 2.0.0) puts that 2021 beta MicroPython on
  with every program, and the MicroPython prompt over USB serial (Ctrl-C to stop the program) is a great way
  to poke at things like this.

### Header pins on 19 and 20

- No-solder ways to header 19 and 20: Pimoroni's press-fit "Hammer Header" (sold for the Pi Zero; snap off two),
  or the friction trick for testing: a 2-pin header pushed in at a slant, with jumper wires' female ends on it.
  Pimoroni's guide: [Fitting hammer headers](https://learn.pimoroni.com/article/fitting-hammer-headers). It's
  written for a whole 2×20 header on a Pi Zero, with the kit's acrylic jig, so with only two pins:
  - Take the micro:bit out of the breakout first, and support the board right under the holes.
  - Two pins take a whole tap between them, so press or tap very lightly (pliers, alternating ends), or use a
    vice or G-clamp to squeeze them in slowly.
  - The female header may be safer: you hit its plastic body, with no pin ends to bend. But it has to be cut to
    length (you lose a socket), where male header snaps.

### How the Hammer Headers went (2026-12-10)

- **"Hammer" overstates it:** two male pins snapped off went in easily, tapped with pliers.
- **Easily is the problem:** they're made to grip a Pi's holes, and they don't grip the Kitronik board's as
  firmly. The screen lit up and showed its first picture, then froze: the program had stopped, and the
  micro:bit's LEDs scrolled an error on line 103, `i2c.write(...)` in `show()`. Over USB serial it was
  `OSError: [Errno 19] ENODEV`: the screen didn't answer that message.
- **Finding it:** left alone, the program ran for minutes without a fault, and 1,600 test sends (at 400 and 100
  kHz) all got through; pressing the buttons, or the board near 19 and 20, froze it. So it's the pins moving
  in their holes, not the code or the I2C speed. Turning it off and on didn't help: nothing was stuck.
- **So the program now shrugs it off:** if a send fails, `show()` sets the screen up again (in case it lost
  power for a moment) and tries again, up to 3 times. If it still fails, it gives up on that picture, not the
  program: the LEDs show a confused face instead of the happy one, serial says how many pictures have been
  missed, and the next picture tries again.
- **The real fix is a firm connection:** the pins pushed fully home and upright, jumpers that grip, or soldering
  the two pins (2.54 mm apart: a beginner's soldering job).
- **And sometimes a 10-second freeze (2026-12-11):** now and then the screen stops for 10 seconds or more, then
  carries on. Timing every step on the board caught one: drawing took its usual 18 ms, but sending that picture
  took 13.3 seconds, and then got through. Once in 2,100 steps (worst otherwise: 156 ms), with nobody touching
  it. The answer is in the micro:bit's I2C code (CODAL's `NRF52I2C.cpp`, under MicroPython): when a send starts
  but never finishes, it waits about **10 seconds**, then up to another second for the bus to stop, clears the
  bus, and reports an error; `show()`'s retry then sends the picture again, and that works. A send that never
  finishes usually means a wire glitched partway through, which fits the loose pins. (When the screen just
  doesn't answer, as with the ENODEV above, the error comes straight back: it's the stuck-partway kind that
  costs 10 seconds.)
  - Python can't shorten that wait: it's fixed when MicroPython is built (only our own build could change it).
  - Slower I2C might glitch less, but the demo would drop from about 17 steps a second to about 7.
  - So: expect the odd pause until the connection is firm. This is from the driver's source and one measured
    freeze whose length matches it; a freeze hasn't been caught in the act of raising the error.

## Parts

- micro:bit V2, Kitronik edge connector breakout, half-size breadboard
- a 0.96" 128×64 I2C OLED, SSD1306
- 4 jumper wires

## What the program does

It's a **demo**, for showing off at the club: "Catford Coding Club" across the top, and an effect under it.
**B** goes on to the next effect, **A** back to the one before, round and round. Three are just for show,
four show what the micro:bit's sensors are sensing, and two are for fun:

| 1. The scroller | 2. The cube | 3. The starfield |
|---|---|---|
| ![Big letters scrolling along a wave](diagrams/oled_demo.webp) | ![A wireframe cube spinning in 3D](diagrams/oled_cube.webp) | ![Stars streaming past, the near ones faster](diagrams/oled_stars.webp) |
| **4. The temperature** | **5. The sound** | **6. The tilt** |
| ![A thermometer, the mercury rising to 21 °C](diagrams/oled_temperature.webp) | ![A microphone, and a sound wave scrolling across](diagrams/oled_sound.webp) | ![A marble rolling round a tray](diagrams/oled_tilt.webp) |
| **7. The light** | **8. The Matrix** | **9. The Game of Life** |
| ![A sun whose rays shrink as it gets dark, the whole screen dimming](diagrams/oled_light.webp) | ![Mirrored characters raining down in columns, trails fading](diagrams/oled_matrix.webp) | ![Cells living, dying and being born](diagrams/oled_life.webp) |

- **The screens here are two-colour:** the top 16 rows (2 of the 8 pages) are yellow, the other 48 blue. The
  colour is built into the screen: the program just lights dots, and the dots in the top strip come out yellow.
- In the yellow strip, "Catford Coding Club", with a **shine** sweeping across it now and then: 6 columns turned
  the other way round, lit where they weren't.
- In the blue part, the same in **big letters** (each dot drawn twice as wide and twice as tall) **scrolling
  along a wave**: each column of dots is moved down by a sine wave. The wave stays still and the letters
  scroll through it, as in a 1990s demo: the first letter goes over the hill and the rest follow, like a snake.
  (The first version moved the wave too, faster than the letters, and it looked backwards: as if they were
  following the last letter.)
- (Fading the title was the first idea, but the SSD1306 has one brightness for the whole screen: the scroller
  would have faded too.)
- It's drawn about 17 times a second. Drawing dot by dot was too slow, so the scroller works out everything it
  can at the start (each column of the message in big letters, the wave, the title) and writes whole bytes.
- The **cube**: its 8 corners are turned round two ways (by angles that grow at different speeds, so it
  tumbles), then drawn with **perspective**: divided by how far away they are, so the near side comes out
  bigger. Then its 12 edges, as straight lines of dots (Bresenham's way, whole numbers only).
- The **starfield**: stars streaming past sideways, in 3 layers. The near ones move faster (like the view from
  a train window: **parallax**) and are drawn as longer streaks; the far ones are single dots, creeping along.
  There are fewer near ones. A star gone off the left starts again off the right, at a new height.
  - The first starfield flew *into* the screen, stars streaming out from the middle (perspective, like the
    cube). On the real 128×64 screen it didn't feel 3D: too small for the stars to grow much. Sideways, the
    depth comes from speed instead, and that shows up even on a tiny screen.

The sensor effects:

- The **temperature**: a thermometer, and the reading in big numbers. The mercury rises from 0 each time you
  come to it, a fifth of the way to the reading each step, so it slows down as it gets there. The micro:bit's
  sensor is inside its processor, so it reads a bit warm.
- The **sound**: a sound wave from the microphone, with a little mic so you know it's listening. Each step adds
  a line up and down from the middle, as tall as it's loud, on the right, and the rest move left. The height
  goes by the square root of the loudness, as in the LED strips' sound meter (and with the same measured
  numbers: a clap close up is about 48), so talking shows and only a clap or a shout fills it.
- The **tilt**: a marble in a tray. Tilt the micro:bit and it rolls downhill (the accelerometer says which way
  is down), faster the more it's tipped, slowing a little each step and bouncing off the sides. If it rolls the
  wrong way (the screen turned round from the micro:bit), change `TILT_X` or `TILT_Y` in the program to `-1` or `1`.
- The **light**: a sun whose rays grow with the light, the level in big numbers, and the **whole screen dims in
  the dark**. The micro:bit's LEDs can sense light as well as give it out (`display.read_light_level()`: 0 dark
  to 255 bright), and the SSD1306 has a brightness setting (its "contrast", command `0x81`, 0 to 255). The
  brightness is 1 + 4 × the light level, so full from about 64 up; 1 is dim but still showing. The rays go by
  the square root of the light, so dim light still shows some. Leave the effect and the screen's back to full
  brightness. It prints the light level to serial about once a second, to set how dim it goes.
  - **It needs a fair bit of light:** an ordinary dimly lit room reads 0 (so the screen dims, which is fair).
    To demo it, **shine a phone torch on the top of the LEDs**: the number jumps up and the sun shines.
  - **Only the top two rows of LEDs sense light** (on the V2): covering the bottom rows changes nothing.
  - **Showing a face on the LEDs:** at first the program showed a happy face on them every step, and the sensor
    read 0 nearly always, with the odd wild reading: the LEDs are the sensor, and showing a picture on them
    every step kept it from getting a reading. Now the face only changes when it has to. For a while the LEDs
    also went off during this effect: even shown just once, a hand over the face bounced its light back into
    them, so covering them made the reading go *up*. But with a phone torch, the way it's demoed, the face makes
    no difference (tried 2026-12-11), so the face stays on. Covering it with a hand may still read a little
    high.
- The **Matrix**: code raining down, as in the film's titles (blue, not green: it's what the screen does).
  21 columns of characters, one character per page (8 rows), so each drop falls a whole character at a time,
  as in the film. Each column has a drop: its head moves down a row every 1 to 4 steps with a new character, and
  its trail (3 to 9 long) fades behind it. The screen has only one shade, so **fading is done by lighting fewer
  dots**: the head and the two behind it all their dots, then half (a checkerboard), and the very end a
  quarter. The characters are drawn **mirrored** (as in the film), and a few change at random every step.
  About 22 ms a step to draw on the micro:bit: full speed.
- The **Game of Life**: John Conway's, from 1970. A world of cells, each alive or dead; each generation, a
  cell counts its 8 neighbours: a live one with 2 or 3 lives on (fewer: lonely, more: crowded, and it dies),
  and a dead one with exactly 3 comes alive. Out of four rules come gliders walking across the world,
  blinkers, and things that grow and grow. **Touch the logo for a new world** (about one cell in three alive,
  at random).
  - The cells are 4×4 dots (drawn 3×3, so there's a gap), so the world is 32 by 12: 384 cells. Single dots would
    be 6,144 cells, far too many to work out in micro:bit Python.
  - The world **wraps round**: off the right, back on the left; off the bottom, back at the top. It's kept with a
    border of copies of the far side, so every cell has 8 neighbours and nothing needs checking for edges.
    So the world is doughnut-shaped, like plenty of 8-bit game worlds (fly off one side, come back on the
    other). It's why dots sometimes **appear from nowhere at an edge**: their neighbours are on the far edge.
  - Counting neighbours quickly: along a row, it keeps the totals of the 3 columns of 3 round a cell, so moving
    on one cell adds up only 1 new column. That took a generation from 56 ms to 31.
  - A generation every 3 steps (about 6 a second, easier to watch), drawn on the step after, so no step has
    to do both. If it gets stuck (all gone, or only still lifes and blinkers) for 30 generations, or after
    500, a new world.
  - The preview checks the rules: a blinker flips and back, and a glider wraps round from one corner to the other.
- The effects drawn dot by dot (the cube, the stars, the sensors) only draw a few hundred dots a step, and
  upright lines a byte (8 dots) at a time, so they run smoothly on the real micro:bit.
- **No compass.** One was tried (2026-12-11, see the devlog) and dropped: the magnetometer is pulled about by
  anything magnetic or electrical near it, the breadboard's own wires and the laptop included, so in a
  classroom it would never point north for long. MicroPython's own compass set-up, `compass.calibrate()`, is
  also a tilt-to-light-every-LED game that a breadboard can't easily play, and it holds the program up while it
  runs. Reading `compass.get_x()` and friends doesn't start it, though, if it's ever tried again.

There used to be a readings screen too (how many times A was pressed, whether B was held, the temperature and a
sound bar), behind a touch of the logo. The sensor effects took its place, so the logo isn't used now.

If no screen answers, the micro:bit scrolls "No OLED": check the four wires. While it's running, the LEDs show
a happy face; a confused face means the screen stopped answering (a loose wire?), and the program keeps trying.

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
    flicker, and moving effects are out. So the MakeCode version has the same idea in words: B and A go round
    a title screen, the temperature, a sound bar (a row of `=`), which way it's tilted, and the light level (the
    extension can't dim the screen). Each is only redrawn when what it shows changes.
  - The extension always uses address `0x3C`.

## Trying it without a screen

`python tools/oled_preview.py` runs `micropython/oled.py` on the PC with a pretend micro:bit and a pretend
SSD1306 that obeys the same commands, and saves what the screen would show: each effect, moving, the
`diagrams/oled_*.webp` pictures above. The pretend micro:bit is at 21 °C, hears quiet talking then loud claps, and
is tilted round in a circle. It also checks: B and A go round the effects, every effect has the same title, the
thermometer rises to the reading, the sound wave fits, the marble rolls and stays in its tray, and the light
effect dims the screen (the pictures dim too) and leaving it puts it back. That checks
the driver's drawing and the bytes it sends; it can't check the wiring, the I2C timing or the screen's own
start-up. Needs Pillow (`pip install pillow`).

## To try, on the real thing

- `micropython/oled.py` lights the screen, and the effects run smoothly. With a firm connection: does the
  sideways starfield look deep? The sensor effects: does the temperature look right, does the wave jump when
  you clap, and does the marble roll downhill (or the wrong way: `TILT_X`, `TILT_Y`)? Does the screen dim when
  you cover the micro:bit, and is it bright enough in a normal room (serial shows the light level)?
- If it's ever upside down (another make of screen): in the program, swap `0xA1, 0xC8` for `0xA0, 0xC0` (in
  both versions).
- Import `makecode/oled.mkcd` in MakeCode: does the OLED extension come in, and are the blocks clean?

## Then

- With the LED strips: show which pattern each strip is on.
- The sound bar driving the strips too: the microphone idea from the plan.
