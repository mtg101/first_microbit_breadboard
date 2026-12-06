# LED strips: the MakeCode version of micropython/strips.py, for students to see as Blocks. See strips.md.
# Needs the NeoPixel extension (Extensions -> neopixel). The .mkcd made by tools/make_mkcd.py adds it for you.
#
# What it does:
#   - strip 1 (data on pin 1) starts red, strip 2 (data on pin 8) starts blue
#   - button A: next pattern on strip 1 (red, green, blue, rainbow, off)
#   - button B: next pattern on strip 2
#   - while you touch the logo: the LED on the breadboard (pin 2) is on, and the display shows a tick
#     (back to the heart when you let go)
#   The breadboard buttons on pins 5 and 11 work just like A and B.
#   Brightness is kept low (32 out of 255), because the strips run from the micro:bit's 3V pin.

strip1 = neopixel.create(DigitalPin.P1, 8, NeoPixelMode.RGB)
strip2 = neopixel.create(DigitalPin.P8, 8, NeoPixelMode.RGB)
strip1.set_brightness(32)
strip2.set_brightness(32)
pattern1 = 0
pattern2 = 2
was_touched = False

def show_strip1():
    if pattern1 == 0:
        strip1.show_color(neopixel.colors(NeoPixelColors.RED))
    elif pattern1 == 1:
        strip1.show_color(neopixel.colors(NeoPixelColors.GREEN))
    elif pattern1 == 2:
        strip1.show_color(neopixel.colors(NeoPixelColors.BLUE))
    elif pattern1 == 3:
        strip1.show_rainbow(1, 360)
    else:
        strip1.clear()
        strip1.show()

def show_strip2():
    if pattern2 == 0:
        strip2.show_color(neopixel.colors(NeoPixelColors.RED))
    elif pattern2 == 1:
        strip2.show_color(neopixel.colors(NeoPixelColors.GREEN))
    elif pattern2 == 2:
        strip2.show_color(neopixel.colors(NeoPixelColors.BLUE))
    elif pattern2 == 3:
        strip2.show_rainbow(1, 360)
    else:
        strip2.clear()
        strip2.show()

def on_button_pressed_a():
    global pattern1
    pattern1 = (pattern1 + 1) % 5
    show_strip1()
input.on_button_pressed(Button.A, on_button_pressed_a)

def on_button_pressed_b():
    global pattern2
    pattern2 = (pattern2 + 1) % 5
    show_strip2()
input.on_button_pressed(Button.B, on_button_pressed_b)

def on_forever():
    global was_touched
    if input.logo_is_pressed() != was_touched:
        was_touched = input.logo_is_pressed()
        if was_touched:
            pins.digital_write_pin(DigitalPin.P2, 1)
            basic.show_icon(IconNames.YES)
        else:
            pins.digital_write_pin(DigitalPin.P2, 0)
            basic.show_icon(IconNames.HEART)
basic.forever(on_forever)

show_strip1()
show_strip2()
basic.show_icon(IconNames.HEART)
