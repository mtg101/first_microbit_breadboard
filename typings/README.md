# micro:bit V2 MicroPython stubs, for VS Code

So VS Code (Pylance) knows the micro:bit's MicroPython: `pin_logo`, `microphone`, `speaker`, `neopixel` and the
rest, with their help text. Pylance reads this `typings` folder on its own: no settings needed.

These are the micro:bit Foundation's own stubs, the ones python.microbit.org uses:
https://github.com/microbit-foundation/micropython-microbit-stubs, `lang/en/typeshed/stdlib`, commit `19aa9ed`
(9 Dec 2026). MIT licensed: see [LICENSE.md](LICENSE.md). Only the micro:bit modules are copied, not the
MicroPython versions of Python's standard library, so `tools/` (ordinary Python on the PC) is checked as normal.

To update: copy the same files again from a newer commit. (They replace the old V1-only stubs that the VS Code
micro:bit extension's "Fetch microbit modules" puts in a `microbit` folder: don't run that, or delete the folder
it makes.)
