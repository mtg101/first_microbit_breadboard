# LED strips: two strips, plus the LED and buttons

The [LED](LED.md) breadboard, plus two WS2812B ("NeoPixel") LED strips: single-wire strips where every LED can
be any colour. One data wire controls the whole strip.

![Breadboard diagram](diagrams/strips.png)

Not built yet: this is the plan. A photo of the real thing goes here once it is.

## The circuit

Everything from [LED.md](LED.md), plus:

- **Power:** the breakout's 3V → the top red (+) rail. Two wires at the left end join the bottom rails to the
  top ones, so the strips get 3V and 0V from the bottom rails.
- **Strip 1:** pin 1 → 330 Ω resistor → strip 1's Din (data in). Its + → the bottom + rail, its 0V → the bottom
  − rail.
- **Strip 2:** the same, from pin 8.

Why these pins: pins 3, 4, 6, 7 and 10 drive the micro:bit's own display, and 5 and 11 are the buttons. Pin 0
also carries sound on a V2, so it's left free.

## Parts

- everything from [LED.md](LED.md)
- a WS2812B LED strip (a metre with 30 LEDs), cut into two pieces of 8
- 2 × 330 Ω resistors (orange, orange, brown, gold). Optional, but they protect the first LED of each strip.
- jumper wires

## Cutting and wiring the strip

- Cut only across the copper pads between two LEDs (there's usually a line and scissors marked there).
- A strip has a direction: the little arrows point away from the input end. The wires go on the input end,
  the one marked **Din**. The output end (**Dout**) of the first piece is the input end of the next.
- The roll's first piece comes with wires (often red +, green Din, white 0V). The second piece needs wires
  soldered to its input pads, or clips.

## Power: why 8 LEDs and low brightness

The strips run from the micro:bit's 3V pin, with the micro:bit on USB. One WS2812B LED at full white can use
about 60 mA, so 16 at full brightness would want about a whole amp: far more than the 3V pin can give
(roughly 200 mA). So the program keeps brightness at 32 out of 255, about an eighth, which keeps 16 LEDs under
about 120 mA even all white. WS2812B strips are made for 5V but run happily at 3V, just a little dimmer, and
then the micro:bit's 3V data signal is strong enough for them.

For longer strips, or full brightness: a separate 5V supply on the rails, its 0V joined to the micro:bit's 0V.

## What the program does

- strip 1 starts red, strip 2 starts blue, and the micro:bit shows a heart
- **A** (either A button): the next pattern on strip 1: red, green, blue, rainbow, chaser, scanner, off
  - **chaser:** a blue light running round the strip, with a fading tail, then starting again at the beginning
  - **scanner:** a red light bouncing back and forth, its fading tail behind it
- **B** (either B button): the next pattern on strip 2
- **touch the logo** (the gold oval on the front, V2 only): the LED on pin 2 is on while you touch it, and the
  display shows a tick (back to the heart when you let go): if the tick shows but the LED stays off, the touch
  is working and it's the LED's wiring

## The code

- MicroPython (VS Code): [micropython/strips.py](micropython/strips.py). Open it and use *Build current file to
  Micro:Bit*. (VS Code may underline `neopixel` and `pin_logo`: the stubs in `microbit/` are older than the V2.
  They work on the micro:bit.)
- MakeCode, for the Blocks: [makecode/strips.py](makecode/strips.py), or import
  [makecode/strips.mkcd](makecode/strips.mkcd) (Import → Import File), which adds the NeoPixel extension for
  you. If you paste the `.py` instead, add it first: Extensions → neopixel.

The two versions differ a little: MakeCode has its own brightness and rainbow blocks, so its rainbow is a
smooth fade where MicroPython's is 8 set colours.

### How the moving patterns work

The other patterns are drawn once, when you press the button. The chaser and scanner have to be drawn again
and again: every 80 ms the program works out the next step, clears the strip, sets the lit LED and its tail
(the LEDs behind it at a quarter and a sixteenth of the brightness), and sends it with `show()`.

- **Chaser:** the lit LED is at `step % 8`: 0, 1, ... 7, then 0 again. Its tail is behind it, wrapping round
  the end the same way.
- **Scanner:** there and back is 14 steps for 8 LEDs (0 up to 7, then 6 down to 1), so `step % 14`: under 8,
  it's going up with its tail below; from 8, it's coming back, at `14 - place`, with its tail above.
- In MicroPython, the main loop's 20 ms round checks the time (`running_time() // 80`) and draws a step when
  it's moved on. In MakeCode, a second "forever" block does a step and pauses 80 ms.

## What the MakeCode simulator shows

The simulator draws the two strips on a breadboard, wired up, but not the LED on pin 2 or the breadboard
buttons. They're all in the program, though:

- **The simulator only draws parts that come from an extension**: here, the NeoPixel strips. Switching a pin
  on and off ("digital write pin", the LED on pin 2) gets no picture.
- **The breadboard buttons are A and B.** They're wired to pins 5 and 11, the same pins as the micro:bit's own
  buttons, so the program can't tell them apart. In the simulator, click A and B on the micro:bit.
- **Touch the logo** by clicking the gold oval on the simulator's micro:bit (V2): the display shows a tick
  and pin 2 goes on while it's held. On the real breadboard, that lights the LED.

## Next

- The LEDs react to sound, from the micro:bit's microphone.
- More moving patterns (a twinkle), and the speed from a potentiometer.
