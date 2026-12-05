# LED: an LED and two buttons

The first breadboard: an LED on pin 2, and two push buttons that work just like the micro:bit's own A and B.

| The diagram | The real thing |
|---|---|
| ![Breadboard diagram](diagrams/led.png) | ![Photo of the real breadboard](photos/led_real.jpg) |

The diagram shows the same circuit as the photo, laid out tidily, not every wire in the same hole.

## The circuit

- **LED:** pin 2 → 470 Ω resistor → the LED's long leg (+). Its short leg (−) → 0V. An LED only works one
  way round: the short leg is on the side where the LED's rim is flat.
- **Button A:** pin 5 → button → 0V. Pin 5 is what the micro:bit's own A button uses, so pressing this button
  is exactly like pressing A. The program doesn't need to know it's there.
- **Button B:** pin 11 → button → 0V. The same again: pin 11 is button B.
- **0V:** the breakout's 0V → the top blue (−) rail, which the buttons and the LED connect to.

## Parts

- micro:bit V2, Kitronik edge connector breakout, half-size breadboard
- 1 LED (any colour) and a 470 Ω resistor (yellow, violet, brown, gold)
- 2 push buttons
- jumper wires

## What the program does

- shows a heart
- **A** (either A button): an arrow pointing right for half a second, and "Button A" to the computer
- **B held** (either B button): the LED on pin 2 is on

## The code

- MicroPython (VS Code): [micropython/led.py](micropython/led.py). Open it and use *Build current file to
  Micro:Bit*.
- MakeCode, for the Blocks: [makecode/led.py](makecode/led.py), or import [makecode/led.mkcd](makecode/led.mkcd)
  (Import → Import File). Shared project: https://makecode.microbit.org/S94288-92273-93588-04529

The MakeCode version makes A an event ("on button A pressed") and shows the heart only after the arrow, not
every 100 ms. MakeCode's "show icon" waits 600 ms each time, which would make the LED slow to react to B.

## Things to try

- Change the heart to another picture.
- Make the LED flash while B is held.
- Swap the jobs: LED on A, arrow on B.

Next: [strips.md](strips.md), which adds two LED strips.
