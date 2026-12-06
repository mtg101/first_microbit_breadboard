from microbit import *
import neopixel

# LED strips: two WS2812B ("NeoPixel") strips, cut from one roll, powered from the micro:bit's 3V pin.
# See strips.md.
#   strip 1: data on pin 1      strip 2: data on pin 8
#   button A (on the micro:bit, or the breadboard button on pin 5): next pattern on strip 1
#   button B (on the micro:bit, or the breadboard button on pin 11): next pattern on strip 2
#   touch the logo (the gold oval on the front): the LED on pin 2 is on while you touch it, and the display
#   shows a tick (back to the heart when you let go)
# Needs a micro:bit V2 (the touch logo).

LEDS_PER_STRIP = 8

# 0 to 255. Kept low: 16 LEDs at full brightness would want far more power than the 3V pin can give.
BRIGHTNESS = 32

PATTERNS = ["red", "green", "blue", "rainbow", "off"]

COLOURS = {
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "off": (0, 0, 0),
}

RAINBOW = [(255, 0, 0), (255, 128, 0), (255, 255, 0), (0, 255, 0),
           (0, 255, 255), (0, 0, 255), (128, 0, 255), (255, 0, 128)]


def dim(colour):
    """Scale a full-brightness colour down to BRIGHTNESS."""
    return tuple(c * BRIGHTNESS // 255 for c in colour)


def show_pattern(strip, pattern):
    if pattern == "rainbow":
        for i in range(LEDS_PER_STRIP):
            strip[i] = dim(RAINBOW[i * len(RAINBOW) // LEDS_PER_STRIP])
    else:
        strip.fill(dim(COLOURS[pattern]))
    strip.show()


strip1 = neopixel.NeoPixel(pin1, LEDS_PER_STRIP)
strip2 = neopixel.NeoPixel(pin8, LEDS_PER_STRIP)

pattern1 = 0   # strip 1 starts red
pattern2 = 2   # strip 2 starts blue
show_pattern(strip1, PATTERNS[pattern1])
show_pattern(strip2, PATTERNS[pattern2])
display.show(Image.HEART)
was_touched = False

while True:
    if button_a.was_pressed():
        pattern1 = (pattern1 + 1) % len(PATTERNS)
        show_pattern(strip1, PATTERNS[pattern1])
        print("Strip 1:", PATTERNS[pattern1])

    if button_b.was_pressed():
        pattern2 = (pattern2 + 1) % len(PATTERNS)
        show_pattern(strip2, PATTERNS[pattern2])
        print("Strip 2:", PATTERNS[pattern2])

    # The display shows the touch too (a tick while touched, the heart when not), so you can tell whether the
    # touch is seen even if the LED doesn't light. Only redrawn when it changes.
    touched = pin_logo.is_touched()
    if touched != was_touched:
        was_touched = touched
        if touched:
            pin2.write_digital(1)
            display.show(Image.YES)
            print("Logo: touched")
        else:
            pin2.write_digital(0)
            display.show(Image.HEART)
            print("Logo: let go")

    sleep(20)
