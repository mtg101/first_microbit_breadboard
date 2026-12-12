# First micro:bit breadboard

Learning MicroPython on the BBC micro:bit in VS Code, with circuits on a breadboard, and turning it into
MakeCode Blocks for the CCC classes.

Just my first VSCode project setup using Joseph Fergusson's micro:bit extension for VSCode.

It gets the library stubs, and can flash to device.

(Its stubs turned out to be micro:bit V1 only, so VS Code warned that `pin_logo`, `microphone` and `neopixel`
didn't exist. They're replaced by the micro:bit Foundation's own V2 stubs in [typings/](typings/), which VS Code
reads by itself, and `pyrightconfig.json` turns off the "not resolved from source" warning they'd otherwise
give: the source is on the micro:bit. Don't run the extension's "Fetch microbit modules" again.)

To see extension output: output tab, then select microdot from the right.

Flashing: initially wasn't working. Output showed can't find 'ufs' command so I made a .bat file for it. It does try alternatives but only the .bat worked. Had to do same for uflash. 

Buildto copies MicroPython .hex file first, then reboots and drops main.py script to run. 
Put-this-file just copies the .py file to the code area (separate to USB disk area). 
One reboot main.py script is run by uPython hex system. 

USB serial post debugging works when you select USB com port. I think that blocks the flashing too...

And as I'm breadboarding things - need a way to version control that! Wokwi simulator sounds great for PI PICO but micro:bit not supported for simulation so no diagrams either. 

Fritzing https://fritzing.org/ seems to be kinda common, it has micro_bit diagrams available from, it's FOSS... but you have to pay for a compiled version - well worth the €8 / pint of beer in London cost so I paid. 
I'm including PNGs as well as Fritzing file for those without the app. 

[CircuitCanvas](https://circuitcanvas.com/) looks great but the microbit imports are too big and I can't work out how to resize. 

Fritzing turned out too fiddly to drag about by hand, so Claude drew the diagrams with a script instead (below),
and, Claude would like it noted, did a better job: the real Kitronik breakout and half-size breadboard rather
than a full-size one, the two breadboard buttons Fritzing never got, labels that say what each wire is for,
and a circuit you can change by editing one line instead of an afternoon of dragging. 😏  ((Human note - yeah AI just killed another app... But this is just reality now: I can have AI make my diagrams without me fiddling with an app, and I can focus on making the project and how I'm going to get the students in coding club to learn about breadboarding hardware))

The old Fritzing file and its picture are kept for the record: [first_breadboard.fzz](first_breadboard.fzz) and
[first_breadboard_bb.png](first_breadboard_bb.png). They're out of date (no breadboard buttons, and the
resistor says 47 Ω), and won't be updated.

## The projects

| Project | What it is |
|---|---|
| [LED](LED.md) | An LED on pin 2, and two breadboard buttons that work like A and B. The one in the photo. |
| [LED strips](strips.md) | The same, plus two WS2812B LED strips on pins 1 and 8. |
| [OLED](oled.md) | A 128×64 SSD1306 OLED screen on the I2C pins, 19 and 20. A demo: a shining title over nine effects, B and A to change: a big wavy scroller, a spinning 3D cube, a sideways starfield, and four for the sensors: a thermometer, a sound wave, a marble you roll by tilting, and a sun that dims the screen in the dark; and the Matrix's falling code and the Game of Life (touch the logo for a new world). Work in progress: the MicroPython version works on the real screen; the MakeCode one isn't tried yet. |

Each page has its diagram, the parts, what the program does, and its code: MicroPython in
[micropython/](micropython/) and the MakeCode version in [makecode/](makecode/).

## The breadboard

| The diagram | The real thing |
|---|---|
| ![Breadboard diagram](diagrams/led.png) | ![Photo of the real breadboard](photos/led_real.jpg) |

The diagram shows the same circuit as the photo, laid out tidily, not every wire in the same hole. The
[LED strips](strips.md) page has the next version's diagram.

The diagrams are drawn by [tools/draw_breadboard.py](tools/draw_breadboard.py): each circuit is a short list of
parts and wires at the top of the script, using the real kit (Kitronik edge connector breakout, half-size
breadboard). Change the list, then run `python tools/draw_breadboard.py` to redraw everything in
[diagrams/](diagrams/). The PNGs are made by Edge or Chrome in headless mode (no window).

## Flashing a program

The extension's *Build current file to Micro:Bit* flashes whichever file is open, so open
[micropython/led.py](micropython/led.py) or [micropython/strips.py](micropython/strips.py) and build. The file
doesn't need to be called `main.py`: the flashing script builds it into the MicroPython `.hex` as `main.py`, and
the micro:bit runs it when it starts. It puts **MicroPython v2.1.2** on (the newest release), not the 2021 beta
that uflash puts on (see below).

It then waits for the micro:bit to finish (about 20 seconds) and says **Flashed OK**, or **Flash failed** with the
reason. Copying the `.hex` onto the MICROBIT drive is only half of flashing: then the board writes it into itself,
and if that goes wrong it shows a sad face and a number (like 506) and leaves `FAIL.TXT` on the drive saying why.
The script reads that, so a failed flash can't pass for a good one. It also waits for the drive to be ready
first: flashing again while it's still coming back from the last flash is what causes a 506.

**Too big?** MicroPython's file system has about 20 KB for the program. One that doesn't fit is flashed without
its comments (the file keeps them) and indented with tabs instead of spaces (1 byte a level instead of 4), and
the script says so. Each comment leaves a blank line, so line numbers in error messages still match the file.
Still too big, and its docstrings (the `"""..."""` explanations at the top
of functions) come out too, the same way: their lines left blank (and a `pass` where a docstring was all a
function had). If the program doesn't fit even then, it says so and stops before copying anything. In VS Code that looks like nothing happening: see the extension's output (Output tab, microdot).

**Squeezing it more**, like a `.min.js` for Python: worked out on 2026-12-11, when `oled.py` was 27.7 KB, and
18 KB without its comments. What each would save on that 18 KB:

| Squeeze | Saves about | Line numbers still match? |
|---|---|---|
| Take out the docstrings too, each replaced with blank lines: **done** (the Game of Life didn't fit without it) | 4.3 KB | yes |
| Indent with a tab, not 4 spaces (as small as 1 space, and looks the same in an editor): **done** (2026-12-12, for Techno:bit's player) | 1.9 KB | yes |
| Short names (`draw_scroller` to `a`): only our own; the micro:bit's (`display`, `i2c`, `pin19`) and Python's can't change | about 2 KB (4.1 KB of names in all: 198 names, used 1,022 times) | yes, but errors name `a`, not `draw_scroller` |
| Join lines with `;` | a little more | no |

The first two change nothing you'd notice, so they come first, and both are done; short names only if that's
still not enough; joining lines never (errors on the LEDs, like
"line 103", must point at the right line in the file). There's a ready-made tool, python-minifier (`pip install
python-minifier`), but our own few lines in `microbit_flash.py` (Python's tokenizer, which it already uses) do
it and keep every line where it was.

**Two flashing hiccups it copes with:** now and then Windows fails partway through copying (`[Errno 22] Invalid
argument`), and the board, given half a program, shows 506. A whole copy puts that right, so the script waits
for the drive and copies once more. And sometimes the drive comes back too quickly to be seen going (straight
after a failed flash): then it still looks for `FAIL.TXT`, and says it couldn't see the restart rather than
calling it a failure.

## The .bat files

The extension calls the commands `ufs` and `uflash`, but pip installs those as Python modules, not as commands
Windows can find. Two tiny batch files fix that by passing everything on to Python:

- `ufs.bat` runs `py -m microfs %*` (microfs = copying files on and off the micro:bit)
- `uflash.bat` runs `py C:\bin\microbit_flash.py %*` (flashing the MicroPython .hex). Until Dec 2026 it ran
  `py -m uflash %*`, but uflash always puts its own built-in MicroPython on, a 2021 beta (v2.0.0-beta.5), and
  its option to use another (`-r`) no longer works; uflash isn't updated any more.
  [microbit_flash.py](tools/windows/microbit_flash.py) does uflash's job with the MicroPython named at its top
  (now `micropython-microbit-v2.1.2.hex`). It's for the micro:bit V2 only. The old line is in the `.bat` as a
  comment, to undo. It can flash more than one file: `py C:\bin\microbit_flash.py main.py song.py` puts the
  first on as `main.py` and the rest under their own names, stripping comments from all the `.py` files (and indenting them with
  tabs) if they don't fit together.

The live copies are in `C:\bin`, which is on the PATH. Copies are kept in [tools/windows/](tools/windows/) so
they're in git; they serve every micro:bit project on the PC (Techno:bit too), so one day they may get a repo of
their own (see the plan). On a new PC:

1. `py -m pip install microfs`
2. Put `ufs.bat`, `uflash.bat` and `microbit_flash.py` in `C:\bin`, and `C:\bin` on the PATH.
3. Download `micropython-microbit-v2.1.2.hex` from
   [MicroPython's releases](https://github.com/microbit-foundation/micropython-microbit-v2/releases) into
   `C:\bin` (it's 1.2 MB, so it isn't kept here). For a newer MicroPython: download it there and change the
   `RUNTIME` line at the top of `microbit_flash.py`.

To check which MicroPython a board has: stop the program with Ctrl-C over USB serial, then
`import os; print(os.uname())`.

## MakeCode versions for students

Students see the programs as MakeCode Blocks. MakeCode's Python is different from MicroPython, so each program
has a MakeCode version in [makecode/](makecode/). To make the blocks, either:

- run `python tools/make_mkcd.py makecode/<program>.py`, then in MakeCode use Import → Import File on the
  `.mkcd` it makes, and switch to Blocks; or
- paste the `.py` into a new MakeCode project's Python tab and switch to Blocks.

Shared MakeCode projects (students open the link to see the blocks):

| Program | MakeCode |
|---|---|
| LED (heart, arrow on A, breadboard LED while B is held) | https://makecode.microbit.org/S00013-40219-27027-32519 |
| LED strips | not shared yet |
| OLED | not shared yet |

How the MakeCode versions work, and how they differ from MicroPython: [makecode/README.md](makecode/README.md).

## More

- [Devlog](https://mtg101.github.io/first_microbit_breadboard/) ([source](docs/index.md)): what's been done and
  learned, newest first, with pictures.
- [PLAN.md](PLAN.md): what's left to do.
