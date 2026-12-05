# First micro:bit breadboard

Learning MicroPython on the BBC micro:bit in VS Code, with circuits on a breadboard, and turning it into
MakeCode Blocks for the CCC classes.

Just my first VSCode project setup using Joseph Fergusson's micro:bit extension for VSCode.

It gets the library stubs, and can flash to device.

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

## The breadboard

| The diagram | The real thing |
|---|---|
| ![Breadboard diagram](diagrams/first_breadboard.png) | ![Photo of the real breadboard](photos/first_breadboard_real.jpg) |

The diagram is drawn by [tools/draw_breadboard.py](tools/draw_breadboard.py): the circuit is a short list of
parts and wires at the top of the script, using the real kit (Kitronik edge connector breakout, half-size
breadboard). Change the list, then run `python tools/draw_breadboard.py` to redraw
[diagrams/first_breadboard.svg](diagrams/first_breadboard.svg) and the `.png`. The PNG is made by Edge or
Chrome in headless mode (no window).

The diagram shows the same circuit as the photo, laid out tidily, not every wire in the same hole:

- pin 2 → 470 Ω resistor → LED (long leg) → LED short leg → 0V
- pin 5 → button → 0V. Pins 5 and 11 are what the micro:bit's own A and B buttons use, so these act exactly
  like pressing A or B. The code doesn't need to know they're there.
- pin 11 → button → 0V

## The .bat files

The extension calls the commands `ufs` and `uflash`, but pip installs those as Python modules, not as commands
Windows can find. Two tiny batch files fix that by passing everything on to Python:

- `ufs.bat` runs `py -m microfs %*` (microfs = copying files on and off the micro:bit)
- `uflash.bat` runs `py -m uflash %*` (flashing the MicroPython .hex)

The live copies are in `C:\bin`, which is on the PATH. Copies are kept in [tools/windows/](tools/windows/) so
they're in git. On a new PC: `py -m pip install microfs uflash`, then put both `.bat` files in a folder on the PATH.

## MakeCode versions for students

Students see the programs as MakeCode Blocks. MakeCode's Python is different from MicroPython, so each program
has a MakeCode version in [makecode/](makecode/). To make the blocks, either:

- run `python tools/make_mkcd.py makecode/<program>.py`, then in MakeCode use Import → Import File on the
  `.mkcd` it makes, and switch to Blocks; or
- paste the `.py` into a new MakeCode project's Python tab and switch to Blocks.

Shared MakeCode projects (students open the link to see the blocks):

| Program | MakeCode |
|---|---|
| First breadboard (heart, arrow on A, breadboard LED while B is held) | https://makecode.microbit.org/S94288-92273-93588-04529 |

See [PLAN.md](PLAN.md) for the details and what's next.
