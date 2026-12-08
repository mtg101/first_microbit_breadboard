# LED strips: the MakeCode version of micropython/strips.py, for students to see as Blocks. See strips.md.
# Needs the NeoPixel extension (Extensions -> neopixel). The .mkcd made by tools/make_mkcd.py adds it for you.
#
# What it does:
#   - strip 1 (data on pin 1) starts red, strip 2 (data on pin 8) starts blue
#   - button A: next pattern on strip 1: red, green, blue, rainbow, chaser (a blue light running round, with
#     a fading tail), scanner (a red light bouncing back and forth), off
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
step = 0
was_touched = False

# The moving patterns, one step of them: 4 is the chaser, 5 the scanner. Colours are full brightness here; the
# strip's brightness (32) scales them down. The neopixel blocks ignore a position off the end of the strip, so the
# scanner's tail can just stop there.
def draw_moving(strip_number: number, pattern: number):
    s = strip1
    if strip_number == 2:
        s = strip2
    s.clear()
    if pattern == 4:
        # Round and round: 0, 1, ... 7, 0, 1, ...  The tail is behind it. (+ 7 and + 6, not - 1 and - 2, so it
        # never goes below 0: those wrap round to the end the same way.)
        head = step % 8
        s.set_pixel_color(head, neopixel.rgb(0, 0, 255))
        s.set_pixel_color((head + 7) % 8, neopixel.rgb(0, 0, 64))
        s.set_pixel_color((head + 6) % 8, neopixel.rgb(0, 0, 16))
    else:
        # Back and forth: 0, 1, ... 7, 6, ... 1, then again: 14 steps there and back.
        place = step % 14
        if place < 8:
            s.set_pixel_color(place, neopixel.rgb(255, 0, 0))
            s.set_pixel_color(place - 1, neopixel.rgb(64, 0, 0))
            s.set_pixel_color(place - 2, neopixel.rgb(16, 0, 0))
        else:
            s.set_pixel_color(14 - place, neopixel.rgb(255, 0, 0))
            s.set_pixel_color(15 - place, neopixel.rgb(64, 0, 0))
            s.set_pixel_color(16 - place, neopixel.rgb(16, 0, 0))
    s.show()

def show_strip1():
    if pattern1 == 0:
        strip1.show_color(neopixel.colors(NeoPixelColors.RED))
    elif pattern1 == 1:
        strip1.show_color(neopixel.colors(NeoPixelColors.GREEN))
    elif pattern1 == 2:
        strip1.show_color(neopixel.colors(NeoPixelColors.BLUE))
    elif pattern1 == 3:
        strip1.show_rainbow(1, 360)
    elif pattern1 == 4 or pattern1 == 5:
        draw_moving(1, pattern1)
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
    elif pattern2 == 4 or pattern2 == 5:
        draw_moving(2, pattern2)
    else:
        strip2.clear()
        strip2.show()

def on_button_pressed_a():
    global pattern1
    pattern1 = (pattern1 + 1) % 7
    show_strip1()
input.on_button_pressed(Button.A, on_button_pressed_a)

def on_button_pressed_b():
    global pattern2
    pattern2 = (pattern2 + 1) % 7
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

# The moving patterns: one step on every 80 ms.
def on_forever2():
    global step
    step += 1
    if pattern1 == 4 or pattern1 == 5:
        draw_moving(1, pattern1)
    if pattern2 == 4 or pattern2 == 5:
        draw_moving(2, pattern2)
    basic.pause(80)
basic.forever(on_forever2)

show_strip1()
show_strip2()
basic.show_icon(IconNames.HEART)
