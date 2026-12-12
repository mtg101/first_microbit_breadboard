---
layout: default
title: Devlog
---

# Devlog

Notes on [First micro:bit breadboard](https://github.com/mtg101/first_microbit_breadboard): learning MicroPython
on the BBC micro:bit in VS Code, with circuits on a breadboard, and turning it into MakeCode Blocks for the
coding club. Newest first. Pictures go in `docs/media/`.

<!-- New entries go at the top, under this line. Template:

## YYYY-MM-DD: Short title

What changed, what was learned, what's next.

![caption](media/YYYY-MM-DD-name.webp)
-->

## 2026-12-12: Binary files go on byte for byte

A bug from adding more than one file: the script turned Windows line endings into plain ones in *every* file, so
in a binary file (Techno:bit's compiled `song.bin`) any byte 13 became a 10. Techno:bit's player then read
nonsense: 3 patterns instead of 16. Now only `.py` files get their line endings tidied; any other file goes on
exactly as it is. Checked: a file holding every byte value from 0 to 255 reads back exactly from the hex, a `.py`
with Windows line endings still loses its `\r`s, and a program on its own gives the same hex as before.

## 2026-12-12: Tabs instead of spaces when files don't fit

When the files don't fit, the flash script now also indents them with tabs instead of spaces, on top of taking
the comments out. Python only needs the indents to be consistent, and a tab is 1 byte where 4 spaces are 4.
Techno:bit's player needed it: its code sits 5-7 levels deep, so a third of it, without comments, was spaces at
the starts of lines. Tabs saved 3.7 KB of its 15.5 KB.

The level of each line comes from Python's own tokenizer, so it works whatever the indent was (4 spaces, 2...);
lines inside a string that runs over several lines are left alone, and every line stays where it was. If the
result isn't the same program (checked by parsing both), the file keeps its spaces. Also fixed on the way: when
taking a docstring out leaves a function empty, the `pass` that takes its place now gets the docstring's own
indent (it used to be spaces, which would have clashed with tabs).

Checked: a file that fits gives byte for byte the same hex as before; the Techno:bit player goes on with tabs
and is the same program; a made-up 40 KB file indented with 2 spaces, which needed its docstrings out too, still
runs, with every line in its place and a string's spaces kept.

## 2026-12-12: Flashing more than one file

The flash script (`tools/windows/microbit_flash.py`, live in `C:\bin`) can now put more than one file on the
micro:bit: `py microbit_flash.py main.py song.py`. The first file goes on as `main.py`, as before; the others
go on under their own names, in the same file system. Techno:bit needed it: its single-board player reads its
tune from a `song.py` next to it.

Comment stripping now looks at all the files together: before, it only stripped when `main.py` alone didn't
fit, so a player that fitted on its own left no room for its song (the board said `ENOSPC`). Now, if the files
don't all fit, every `.py` file loses its comments (then docstrings), line numbers kept as before. Strings that
are part of the code, like a song's text, are never touched.

Checked: with one file the hex is byte for byte what it was (300 sizes, and a real program), so flashing from VS
Code hasn't changed; two files read back exactly from the hex (and with `main.py` ending exactly at a chunk's
end); and on a board, Techno:bit's player (16.5 KB with comments) and its song (5 KB) went on in one go,
comments stripped, and played.

## 2026-12-11: A spaceship, tried and dropped

For a while, effect 2's spinning cube was a spaceship: a wireframe dart of my own (a nose, swept-back wings, a tail fin: 7
corners and 10 edges) flying round in circles, banking gently one way and then the other, seen from just above.
It's the same 3D sums as the cube (turn each corner, then perspective, then join the corners with lines), with a
third turn added for the banking. The first go was too small to read, its lines crowded together; half as big
again and tipped further towards us, it reads better. But with every edge drawn it was still hard to tell
which way it was facing (the cube got away with it: everyone knows what a cube looks like). So now it has its
**hidden lines taken out**: the body is 6 triangles, and an edge is drawn only if a triangle it's on faces us
(back-face culling: does the triangle's normal, from a cross product, point our way?). For a convex body
that's exact. 33 ms a step to draw on the micro:bit: about 14 steps a second, still smooth.

- **Lines flashed on and off as it turned:** the back was two triangles folded at the line between the wing tips,
  a line that isn't drawn. At some angles that fold is part of the outline, so a piece of outline went missing.
  A flat back (its top and bottom pushed back level with the wing tips) means the two triangles turn together;
  over 400 steps, the outline's always complete. Lesson: an edge you leave out of the drawing has to be one that
  can never be on the outline.
- **Back to the cube.** Even with its hidden lines gone, a made-up shape turning on a 128×64 screen was hard to
  read. A cube is easy: everyone knows what one looks like, so the eye fills in the rest. The ship was never
  committed, so its code is gone, but the idea (back-face culling) is above. The flash script's fix stays.

- **The flash script tripped on the bigger file:** with comments it needed more than 255 chunks, and a chunk's
  number is one byte, so it crashed numbering them ("byte must be in range(0, 256)") before it could say "too
  big, take the comments out". It now checks the size first. Flashed: 16.3 KB of the 20 KB.

![The spaceship, from the pretend screen](media/2026-12-11-oled-ship.webp)

## 2026-12-11: The Game of Life

Effect 9, for the students who'll like it: John Conway's Game of Life. 384 cells (each 4 by 4 dots, in a world
32 by 12 that wraps round), four rules, and gliders, blinkers and things that grow. Touch the logo for a new
world.

![The Game of Life, from the pretend screen](media/2026-12-11-oled-life.webp)

- **Fast enough:** the first go took 56 ms a generation and 33 ms to draw, every step. Counting neighbours with
  running totals of columns (add up 1 new column per cell, not 8 neighbours) brought a generation to 31 ms, and
  drawing only after a generation, on the step after it, spread the work out: about 18 steps a second, like the
  other effects.
- **Out of room:** it didn't fit, even without comments: 20,992 bytes for 20,480. So the flash script now takes
  the docstrings out too, the first squeeze from yesterday's list, their lines left blank so line numbers still
  match. Checked: the same code apart from the docstrings, every line in its place. That brought it to 15.4 KB.
- **Two flashing hiccups, handled:** a copy that failed partway (`[Errno 22]`) left a 506, as it did yesterday;
  the script now waits and copies again. Then the drive came back too quickly to be seen going, and the check
  called a good flash a failure; now it looks for `FAIL.TXT` anyway and says it couldn't see the restart.
- **The preview checks the rules:** a blinker flips and back, a glider wraps round from the bottom right corner
  to the top left, and the logo makes a new world.

## 2026-12-11: The Matrix

An eighth effect, for fun (and for the grown-ups: none of the students will get it): the Matrix's falling code.
21 columns of mirrored characters, each column with a drop whose head falls a character at a time and whose trail
fades behind it. With one shade of blue, fading means lighting fewer dots: all of them near the head, then half
(a checkerboard), then a quarter at the very end. The first go was too sparse: new drops started up to 12 rows
above a screen only 6 rows tall, so most of the time they were out of sight. Starting them just above, and the
first ones scattered all down the screen, filled it.

![The Matrix effect, from the pretend screen](media/2026-12-11-oled-matrix.webp)

- **Space is getting tight:** the program is now 27.7 KB with its comments, and 18 KB without them, of the
  micro:bit's 20 KB of file space. The flash script takes the comments out when it has to, but there isn't
  room for many more effects. (The copy of the flash script in `C:\bin` turned out to be a version behind,
  without the comment stripping: brought up to date.)
- 22 ms a step to draw on the micro:bit, like the scroller: full speed.
- **The light effect keeps the face now.** The LEDs used to go off during it, because a hand over the happy
  face bounced its light back into the LEDs (which are also the light sensor). Tried with the face on and a
  phone torch, the way it's demoed: no difference. So the face stays on.

## 2026-12-11: The 10-second freeze

Now and then the OLED froze for 10 seconds or more, then carried on as if nothing had happened. Timing every
step of all seven effects on the board, 2,100 steps, caught one: 18 ms to draw, as usual, and **13.3 seconds**
to send that picture to the screen, which got there in the end. The micro:bit's own I2C code explains the
number: a send that starts but never finishes gets about 10 seconds to finish, then up to a second more to stop,
then the bus is cleared and it's an error, and `show()`'s retry sends it again. A send stuck partway is most
likely a glitch on the loose Hammer Header pins. Python can't shorten the wait (it's built into MicroPython), so
the fix is the firm connection already in the plan; until then, the odd pause. Lesson: a hang that ends by
itself is often a timeout, and the length of the hang is a clue to which one.

## 2026-12-11: A compass, tried and dropped

The last sensor: effect 8 was a compass. A compass rose with N, E, S and W turns as the micro:bit turns, the
needle always pointing north, with the heading in big numbers and which way it's facing. The trick is turning
the rose the other way by the heading. The needle swings round smoothly, and the short way: from 350° to 10° is
20°, not 340°.

The first version used MicroPython's own compass set-up: a game, tilting the micro:bit to light all 25 LEDs. On
the breadboard it couldn't reach the bottom-right corner, the game gave up, and the program started it again,
over and over, with A and B stuck. So now it sets itself up the way phones do: turn it round once, flat, while a
ring fills in. The magnetometer reads the Earth's pull plus a steady pull from the board itself; a turn shows
where the middle of its readings is, and taking that off leaves north. Over the serial prompt first: reading
the raw magnetometer doesn't start the game, so this could work. 
Then it calibrated, and north still wouldn't stay put. The magnetometer feels everything magnetic or electrical
nearby: the breadboard's wires, the USB cable, the laptop. Fine on an empty table outdoors, hopeless in a
classroom full of laptops. So the compass is gone again. Lesson: try a sensor where it'll really be used before
polishing it; and a breadboard full of wires is the worst place for a compass.

![A compass rose turning, its needle pointing north](media/2026-12-11-oled-compass.webp)

## 2026-12-11: A screen that dims in the dark

A seventh effect: the light level. The micro:bit's 25 LEDs can sense light as well as give it out, and the
SSD1306 has a brightness setting, so the screen can follow the room: a sun whose rays grow with the light, the
reading in big numbers, and in the dark the whole screen dims. Leaving the effect puts it back to full. The
brightness is sent only when it changes, and again if the screen has to be set up afresh after a wobble. The
PC preview's pretend screen now knows its brightness too, so the animation dims. How dim it should go is a
guess for now: the effect prints the light level to serial, to tune it from real readings, as with the strips'
sound meter.

On the real micro:bit it looked backwards: 0 in the room, going up when the LEDs were covered. Two causes. The
program showed its happy face on the LEDs every step, and the LEDs *are* the light sensor, so it hardly ever got
a reading: the serial readings were 0, 0, 0, 156, 0. And with the face on, a hand over it reflected the face's
own light back in, so covering read brighter. Now the face only changes when it has to, and the LEDs are off for
this effect. What's left is real: the room was simply too dim to register, and a phone torch makes the number
jump. Lessons: a sensor that's also a display shares its time with the display; and serial readings beat
guessing (the first guess, reflection, was only half of it).

![A sun whose rays shrink as it gets dark, the whole screen dimming](media/2026-12-11-oled-light.webp)

## 2026-12-11: Too big to flash

With the sensor effects, *Build current file* on `oled.py` did nothing at all. The flashing script was saying
why, just not anywhere you'd see: the program, 22 KB, didn't fit MicroPython's 20 KB file system. A third of it
is comments, which the micro:bit doesn't need, so now a program that's too big is flashed without them (the
file keeps them). Each comment leaves a blank line, so an error on the micro:bit still points at the right line
of the file. `oled.py` goes on at 15 KB. Lesson: when a tool "does nothing", look for where it's telling you why.

## 2026-12-11: The sensors get effects too

The readings screen is gone: its numbers became three more effects. A **thermometer** whose mercury rises to
the temperature, a **sound wave** scrolling across from the microphone (with a little mic, so you know it's
listening), and a **marble in a tray** that rolls downhill when you tilt the micro:bit, bouncing off the sides.
So it's all one demo now, six effects, B and A to go round them, and the logo is free. The sound wave uses the
loudness numbers measured for the LED strips, and the marble is a tiny physics engine: tilt is a push, friction
slows it, and each bounce loses some speed. Upright lines are drawn 8 dots at a time (a whole byte of the
screen), which keeps the sound wave quick. MakeCode gets the same screens in words.

| The temperature | The sound | The tilt |
|---|---|---|
| ![A thermometer rising to 21 °C](media/2026-12-11-oled-temperature.webp) | ![A sound wave scrolling across](media/2026-12-11-oled-sound.webp) | ![A marble rolling round a tray](media/2026-12-11-oled-tilt.webp) |

## 2026-12-11: More effects: a cube and a starfield

The OLED demo has three effects now, all under the same shining "Catford Coding Club": the wave scroller, a
**wireframe cube** tumbling in 3D, and a **starfield**. B and A step through them. The
logo flips to the readings screen and back (so the readings no longer show whether it's touched), and in
MakeCode, which can't draw fast enough for effects, it flips to a still title. The cube is 3D by perspective:
divide by how far away a corner is, and the near ones come out bigger. The PC preview makes a moving picture of
each, and checks the buttons; its pretend buttons now forget all their presses when asked, like the real ones.

On the real micro:bit both ran smoothly, but the first starfield, flying *into* the screen with stars streaming
out from the middle, didn't feel 3D: 128×64 is too small for stars to grow much. So now it's sideways, in 3
layers: near stars move faster and are drawn as longer streaks, far ones creep along as dots. Parallax, like a
train window. Lesson: on a tiny screen, show depth with speed, not size.

| The cube | The starfield |
|---|---|
| ![A wireframe cube spinning](media/2026-12-11-oled-cube.webp) | ![Stars streaming past, the near ones faster](media/2026-12-11-oled-stars.webp) |

## 2026-12-11: Goodbye, pins 13 and 14

With the OLED working on 19 and 20 (Hammer Headers), the pins 13 and 14 version, its program and its diagram, is
gone: it never worked, because MicroPython ignores the I2C pins it's given. The gotcha stays on
[the OLED page](https://github.com/mtg101/first_microbit_breadboard/blob/main/oled.md), in case a MicroPython
release fixes it: then it's two lines to change in `oled.py`.

## 2026-12-10: Did the flash work?

A flash went wrong today: the micro:bit showed a sad face and **506**, "file sent out of order", from flashing a
second time while the board was still busy with the first. And nothing on the PC said so: copying the `.hex` to
the MICROBIT drive had worked, and that's all the flashing script checked. The board does the rest itself, and
when that fails it leaves `FAIL.TXT` on its drive saying why. So `microbit_flash.py` now waits for the drive to
be ready before copying, then waits for the board to finish (its drive vanishes and comes back, about 20 seconds
in all) and reads `FAIL.TXT`: "Flashed OK", or "Flash failed" and the reason. Lesson: "copied" isn't "worked".

## 2026-12-10: A demo for the club

The OLED program now starts with a demo, for showing the students: "Catford Coding Club" in the screen's yellow
strip with a shine sweeping across it, and the same in big letters scrolling along a wave in the blue part. A,
B or the logo go to the readings screen; A and B together come back.

![The demo, from the pretend screen](media/2026-12-10-oled-demo.webp)

- **Two colours, one screen:** these OLEDs are yellow for the top 16 rows and blue for the rest. That's built
  into the glass: the program only lights dots.
- **One brightness for everything:** the first idea was the title fading in and out, but the SSD1306's brightness
  setting is for the whole screen, so the scroller would have faded too. A shine sweeping across it instead.
- **The wave stays still:** at first the wave moved left too, faster than the letters, so the hills ran
  forwards through the words and it looked backwards, as if the letters were following the last one. A 1990s
  scroller's wave stands still and the letters ride through it, the first letter leading.
- **Fast enough:** the first version took 54 ms to draw each step, on top of 29 ms to send it: about 10 steps a
  second, and jerky. This MicroPython has none of the usual speed-ups (no `@micropython.native` or `viper`, not
  even copying part of a bytearray in one go), so the speed came from working everything out once at the start
  (every column of the message in big letters, the wave, the title, drawn once with only the shine's 6 columns
  changing): 19 ms to draw, about 17 steps a second. Lesson: on a micro:bit, measure first, then move work out
  of the loop.
- **The preview grew:** `tools/oled_preview.py` now saves the demo as an animation, in the screen's two colours,
  and checks the buttons switch between the screens.

## 2026-12-10: VS Code learns about the V2

VS Code kept warning that `pin_logo`, `microphone` and `neopixel` don't exist, though they work on the board.
Its idea of the micro:bit came from a `microbit` folder the VS Code extension had downloaded: stubs (descriptions
of a module, for the editor) written for the V1, before the V2's logo, microphone and speaker. They're replaced
by the micro:bit Foundation's own V2 stubs, the ones python.microbit.org uses, in `typings/`: now VS Code knows
every V2 feature, with its help text, and the warnings are gone.

## 2026-12-10: The OLED lights up, and a loose pin

The Hammer Headers came, and two male pins on 19 and 20 went in with a few taps of a pair of pliers: no hammer
needed. The OLED lit up with the program's screen, and then never changed, whatever was pressed.

The micro:bit's LEDs had the clue: an error on line 103, the `i2c.write` that sends the picture to the screen.
Over USB serial it was `OSError: [Errno 19] ENODEV`, the screen not answering. But only sometimes: left alone,
the program ran for minutes, and 1,600 test sends at two speeds all got through. Pressing the buttons, or the
board near 19 and 20, is what froze it. Hammer Headers are made to grip a Raspberry Pi's holes, and they sit
looser in the Kitronik breakout's: which is also why they went in so easily.

- **The program now copes:** a failed send is tried again, up to 3 times, setting the screen up again first;
  after that it skips that picture rather than stopping. The LEDs show a happy face while the screen answers
  and a confused one when it doesn't, and serial counts the missed pictures.
- **Still to do:** a firm connection: push the pins home, or solder them (2.54 mm apart, a beginner's job).
- Also learned: the board had `oled_pins13_14.py` on it, and it still worked, because MicroPython ignores those
  pins and stays on 19 and 20 (the gotcha below). Pimoroni's [guide to fitting hammer headers](https://learn.pimoroni.com/article/fitting-hammer-headers)
  is for a whole Pi header with a jig; two pins need a lighter touch.

## 2026-12-10: Flashing the newest MicroPython, not a 2021 beta

While starting a MicroPython sound test for Techno:bit, it turned out every program flashed from VS Code had been
running on **MicroPython v2.0.0-beta.5**, a test version from March 2021: the board said so over USB serial
(`os.uname()`). The extension flashes with `uflash`, and uflash carries its own copy of MicroPython built in,
from when it was last released (2021). Updating uflash can't help (2.0.0 is the newest), and its option to use
another MicroPython, `-r`, is still in its help but its code says "The 'runtime' flag is no longer supported."
The whole desktop toolchain has gone quiet: the micro:bit Foundation's own tool is the browser editor at
python.microbit.org, and MicroPython for the micro:bit's newest release is **v2.1.2** (October 2023).

So `uflash.bat` now runs our own script, [microbit_flash.py](https://github.com/mtg101/first_microbit_breadboard/blob/main/tools/windows/microbit_flash.py),
which does uflash's job with v2.1.2. The extension doesn't notice: it still runs `uflash <file>`.

- **How it knows where the program goes:** MicroPython's hex has a little layout table (the Bluetooth code,
  MicroPython itself, the file system), which the script reads instead of assuming. In v2.1.2 the file
  system is at 0x6D000-0x73000, the same place uflash used; its last 4 KB is a scratch page.
- **Checked before a board saw it:** `strips.py` read back out of the built hex matched byte for byte; for 300
  programs of different sizes the file system came out the same as uflash's; every hex line's checksum right.
- **A bug the checks caught:** a hex line holds only the bottom 16 bits of its address; the file system crosses
  into the next 64 KB at 0x70000, and the first draft didn't say so, so any program over about 12 KB would have
  landed on top of MicroPython. Fixed before it went near a board. Lesson: test the sizes you don't expect to
  use, not just the one in front of you.
- **The I2C pins gotcha (below) isn't fixed by this:** it was already tried on v2.1.2.
- **Tried on the board:** `strips.py` flashed from VS Code this way works, and over USB serial the board says
  `release='2.1.2'` (built 2023-10-30), with one file, `main.py`, 8,186 characters: the same as `strips.py`.

## 2026-12-08: A gotcha: MicroPython ignores the I2C pins

The OLED on pins 13 and 14 just scrolled "No OLED". The detective work, over the USB serial line with
MicroPython's prompt: the lines read high even against the micro:bit's pull-down (so the OLED's own pull-ups
were there: power and wires fine, no extra resistors); making the I2C signals by hand, a pin change at a time,
the OLED answered at `0x3C`; but MicroPython's I2C didn't, on the 2021 beta `uflash` puts on or on the newest
release, v2.1.2. The answer was in MicroPython's source: the V2's I2C set-up says `// TODO set pins`, and never
moves them. It's fixed on GitHub but not released. So 19 and 20 it is, with the Hammer Headers. Lesson: when
software takes a setting without complaint, check it actually used it.

## 2026-12-08: The OLED's pins, the right way round

Kuro's OLEDs have their pins in the order VCC, GND, SCL, SDA, left to right; the diagrams had GND first, the
other common order. Wiring power the wrong way round can kill the screen, so the diagrams (and the OLED
pictures further down this log) now show VCC first: 3V to VCC, 0V to GND.

## 2026-12-08: Twinkle

A **twinkle** pattern: each step every LED fades a little, and now and then one, picked at random, sparkles
up in a random colour. It's the first pattern where the two versions really work differently: MicroPython reads
each LED's colour back from the strip to fade it, but MakeCode's neopixel blocks can't, so the MakeCode
version keeps its own lists of each LED's glow and colour. The sound meter stays the last pattern before off.

## 2026-12-08: The strips hear you

A **sound** pattern: a meter from the V2's microphone, green, yellow, then red at the top, jumping up with a
sound and falling back over about a second. In silence a meter is just dark, and dark looks the same as off, so
the first LED always glows dim green: it's listening.

On the real strip it jumped for a clap but hardly moved for a shout. So the program printed the microphone's
readings, and Claude read them off the USB serial port while Kuro went quiet, talked, shouted and clapped: a
quiet room 0, talking 6 to 17, shouting about 30, a clap 60 to 180. The guess of 160 for a full bar was far too
high (it had assumed talking would be 50 to 150). At 48, evenly spread, a shout was fine but talking only
brightened the first LED; so each LED now has its own level, bunched up at the quiet end (1, 3, 7, 12, 19, 27,
37, 48), like a real level meter. Lesson: measure before choosing a scale.

## 2026-12-08: A chaser and a scanner

Each LED on a WS2812B strip has its own little chip, so each can be its own colour: the strip's a list of
colours, sent down the one data wire. Two moving patterns join red, green, blue and rainbow: a **chaser** (a
blue light running round, with a fading tail) and a **scanner** (a red light bouncing back and forth).
Moving patterns have to be redrawn every step, every 80 ms, not just when a button's pressed. Tried on the PC
against a pretend strip; not on the real one yet.

## 2026-12-08: The OLED on pins 13 and 14 too

The Kitronik breakout has bare holes for pins 19 and 20, the micro:bit's I2C pins, and soldering two header
pins that close together is hard going. A V2 can do I2C on other pins (its own sensors are on a separate,
internal I2C), so the OLED program now comes in two versions: `oled.py` on 19 and 20, and `oled_pins13_14.py`
on pins 13 and 14, which have header pins. The same program apart from two lines; the PC preview runs both and
checks they draw the same screen. MakeCode's OLED extension only does 19 and 20, so the Blocks version still
needs those headered.

![The OLED on pins 13 and 14](media/2026-12-08-oled-pins13-14.webp)

## 2026-12-06: The first strip lights up

Strip 1 works on the real breadboard: button A steps it through red, green, blue, rainbow and off. Strip 2
still needs its wires.

Touching the logo didn't light the LED, and there was no way to tell whether the micro:bit wasn't feeling the
touch or the LED wasn't getting it. So the program now shows the touch on the 5×5 display too (a tick while
touched, the heart when not), in both the MicroPython and MakeCode versions. The tick showed, so the touch was
fine: it was a loose wire. Lesson: when an output doesn't work, give the program a second way to show what it
thinks is happening.

## 2026-12-05: An OLED screen, written ahead

| The breadboard | What the screen should show |
|---|---|
| ![The OLED project: a 128x64 SSD1306 OLED screen wired to the breakout's 3V, 0V and pins 19 and 20](media/2026-12-05-oled-diagram.webp) | ![The pretend screen: the title, A pressed 3 times, B held, the temperature and a sound bar](media/2026-12-05-oled-screen.webp) |

It turns out an OLED screen doesn't need a Pico: the micro:bit talks I2C on pins 19 and 20, and the cheap,
standard SSD1306 128×64 screens run at its 3V. So there's a third project,
[OLED](https://github.com/mtg101/first_microbit_breadboard/blob/main/oled.md), written ahead to try after the
LED strips. **Not tried on a real screen yet.**

- **Four wires**, straight from the breakout: 0V, 3V, pin 19 to SCL and pin 20 to SDA. No resistors: the
  micro:bit has I2C's pull-ups built in.
- **MicroPython has no screen driver, so the program has its own,** in the same file (*Build current file* only
  puts one file on the micro:bit): one short class, and a 5×7 font. The micro:bit keeps a 1 KB copy of the
  screen, draws into it, and sends it all over I2C at 400 kHz, about 25 ms a screen. The font is the classic
  "glcdfont", from Tinkertanker's MakeCode OLED extension (MIT licence).
- **Tested without a screen:** `tools/oled_preview.py` runs the real program on the PC, with a pretend micro:bit
  and a pretend SSD1306 that obeys the same commands, and saves what the screen would show (above). It came out
  right first time: the title, A pressed 3 times, B held, 21 °C and a half-full sound bar.
- **The MakeCode version uses Tinkertanker's OLED extension.** It sends every letter to the screen separately,
  so redrawing all the time would flicker: the program only redraws when something changes, and has no sound
  bar. `tools/make_mkcd.py` adds the extension to the `.mkcd`.
- **The diagram script has an OLED part now:** the module plugs into the breadboard by its header pins and hangs
  off the edge, its screen showing what the program shows.

**Next:** still the LED strips; the OLED after them.

## 2026-12-05: The .mkcd import works

The first real try of `tools/make_mkcd.py`'s plain-JSON `.mkcd`: `makecode/led.mkcd`, imported into MakeCode
with Import → Import File, opened, and switched to Blocks with clean blocks. No pasting needed. That's the
version shared now: [the LED project in MakeCode](https://makecode.microbit.org/S00013-40219-27027-32519).

**Next:** the same for the LED strips, once they're built: its `.mkcd` brings the NeoPixel extension in too.

## 2026-12-05: LED strips, on paper

![The LED strips breadboard: two strips of 8 LEDs below the breadboard, data from pins 1 and 8 through 330 ohm resistors, power from the 3V pin](media/2026-12-05-strips-diagram.webp)

Next on the breadboard: a metre of WS2812B LED strip ("NeoPixels": every LED any colour, one data wire for
the whole strip), 30 LEDs, cut into two pieces of 8 to show two strips doing different things at once. It's
designed, drawn and coded; not built yet.

- **Pins 1 and 8 for the data.** Pins 3, 4, 6, 7 and 10 drive the micro:bit's own display, 5 and 11 are the
  buttons, 2 is the LED, and pin 0 also carries the V2's sound. A 330 Ω resistor on each data wire protects
  the first LED.
- **Powered from the 3V pin, so kept dim.** One WS2812B at full white wants about 60 mA; 16 of them would want
  nearly an amp, and the 3V pin gives roughly 200 mA. At 32 out of 255 brightness, 16 LEDs stay under about
  120 mA even all white. WS2812B strips are made for 5V but run at 3V, a little dimmer, and then the
  micro:bit's 3V data signal is strong enough for them.
- **The program:** A steps strip 1 through red, green, blue, rainbow and off, B does the same for strip 2,
  and touching the logo (V2's gold oval) lights the LED on pin 2. The breadboard buttons still work as A and B.
- **MakeCode needs an extension for NeoPixels,** so `tools/make_mkcd.py` now adds it to the project when a
  program uses `neopixel.`: importing the `.mkcd` brings it in with no clicking.
- **Two versions now.** The LED-and-buttons setup (what's built, and in the photo) and the strips version each
  have a page ([LED](https://github.com/mtg101/first_microbit_breadboard/blob/main/LED.md),
  [LED strips](https://github.com/mtg101/first_microbit_breadboard/blob/main/strips.md)), a diagram, and a
  MicroPython and a MakeCode program. The VS Code extension flashes whichever file is open (it runs
  `uflash <file>`), so the programs don't need to be called `main.py`.

**Next:** cut the strip, build it, try both programs, and a photo of the real thing.

## 2026-12-05: Diagrams drawn by a script, goodbye Fritzing

| The diagram | The real thing |
|---|---|
| ![The LED breadboard drawn by the script: micro:bit on a Kitronik breakout, LED on pin 2, buttons on pins 5 and 11](media/2026-12-05-led-diagram.webp) | ![Photo of the real breadboard: the same circuit, with rather more tangled wires](media/2026-12-05-led-real.webp) |

Fritzing was too fiddly to drag about by hand, and nobody wanted to do it again. So now
`tools/draw_breadboard.py` draws the breadboard: each circuit is a short list of parts and wires
(`{"from": "P5", "to": "j3", "colour": "purple"}`), and it writes an SVG and a PNG.

- **It draws the real kit:** the micro:bit V2 on a Kitronik edge connector breakout (its pins in the board's
  own order) and a half-size breadboard, where Fritzing's picture had a full-size one.
- **It shows things Fritzing never got:** the two breadboard buttons on pins 5 and 11, pins in use picked out
  on the breakout, the strips of five holes that are joined inside the breadboard shaded, and a key saying
  what each wire is for. The LED shows which way round it goes: a longer, bent + leg, and a flat edge on
  its rim by the − leg, as on a real LED.
- **The resistor is 470 Ω**, from its bands (yellow, violet, brown, gold). The Fritzing file said 47 Ω.
- **The diagram is the circuit, not a copy of the photo.** The real wires were too tangled to trace hole by
  hole, so it lays the same circuit out tidily.
- **Fritzing can't run hidden on Windows.** Fritzing has a command to export pictures and quit, but the
  Windows build only has Qt's normal window mode, not its "offscreen" one, so trying to run it invisibly
  popped up an error instead. The script makes its PNGs with Edge in headless mode: no window at all.
- **Diagrams are text now,** so git shows exactly what changed in a circuit. The Fritzing file stays in the
  repo, for the record, not updated.

**Next:** the LED strips.

## 2026-12-05: MakeCode versions, and a tidy

The coding club sees programs as MakeCode Blocks, and MakeCode's Python isn't MicroPython: the two look alike
but use different names for everything (`display.show(Image.HEART)` is `basic.show_icon(IconNames.HEART)`). So
each program gets a MakeCode version, written in MakeCode Python that turns into clean blocks.

- **The first one, by hand:** button A became an event block ("on button A pressed") instead of a check in a
  loop, and the heart is shown only after the arrow, not every 100 ms, because MakeCode's "show icon" waits
  600 ms each time and would make the button B LED slow. Shared:
  [the LED project in MakeCode](https://makecode.microbit.org/S00013-40219-27027-32519).
- **No pasting needed, maybe.** MakeCode's Import File won't take a `.py`, but it takes a `.mkcd`, a whole
  project. MakeCode's own are LZMA-compressed, but reading MakeCode's source showed that one starting with `{`
  is read as plain JSON. So `tools/make_mkcd.py` writes one from a MakeCode `.py`.
- **The `.bat` files are in git now.** The VS Code extension calls `ufs` and `uflash`, but pip installs those
  as Python modules, not commands Windows can find; two one-line batch files fix it. They live in `C:\bin` on
  the PATH, and copies are in `tools/windows/`.
- `.gitignore`, `.gitattributes` and a plan.

**Next:** better diagrams.

## 2026-07-12: First breadboard: an LED on button B

![The first breadboard as drawn in Fritzing: an LED and resistor on pin 2](media/2026-07-12-fritzing.webp)

The first project in VS Code, with the micro:bit extension: it fetches the library stubs, so autocomplete
works, and flashes to the micro:bit. The program shows a heart, an arrow on A, and lights an LED on the
breadboard while B is held.

- **Flashing didn't work at first:** the extension couldn't find the `ufs` command. A `.bat` file that runs
  the Python module fixed it, and the same for `uflash`.
- **Version-controlling a breadboard:** Wokwi's simulator doesn't do the micro:bit, and CircuitCanvas's
  micro:bit came in too big to resize. Fritzing has micro:bit parts and is free and open source, but the
  ready-built version costs €8 (a pint in London), so it got paid for, and drew the picture above.

**Next:** MakeCode versions for the coding club.
