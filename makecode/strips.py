# LED strips: the MakeCode version of micropython/strips.py, for students to see as Blocks. See strips.md.
# Needs the NeoPixel extension (Extensions -> neopixel). The .mkcd made by tools/make_mkcd.py adds it for you.
#
# What it does:
#   - strip 1 (data on pin 1) starts red, strip 2 (data on pin 8) starts blue
#   - button A: next pattern on strip 1: red, green, blue, rainbow, chaser (a blue light running round, with
#     a fading tail), scanner (a red light bouncing back and forth), twinkle (random LEDs sparkling and fading,
#     in random colours), sound (a meter: how loud it is, from the
#     microphone, with the first LED a dim green even in silence, to show it's listening), off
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
loudness = 0
sound_levels = [1, 3, 7, 12, 19, 27, 37, 48]
was_touched = False
# The twinkle: how brightly each LED is glowing (0 to 255) and its colour (a hue, 0 to 359, round the rainbow),
# for each strip. The neopixel blocks can't read a colour back from the strip, so the program keeps its own.
glow1 = [0, 0, 0, 0, 0, 0, 0, 0]
hue1 = [0, 0, 0, 0, 0, 0, 0, 0]
glow2 = [0, 0, 0, 0, 0, 0, 0, 0]
hue2 = [0, 0, 0, 0, 0, 0, 0, 0]

# The moving patterns, one step of them: 4 is the chaser, 5 the scanner, 6 the twinkle. Colours are full brightness here; the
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
    elif pattern == 5:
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
    else:
        # Twinkle: every LED fades to three quarters of its glow, and half the time one LED, picked at random,
        # sparkles up in a random colour.
        glow = glow1
        hue = hue1
        if strip_number == 2:
            glow = glow2
            hue = hue2
        for i in range(8):
            glow[i] = Math.idiv(glow[i] * 3, 4)
        if randint(0, 1) == 0:
            sparkle = randint(0, 7)
            glow[sparkle] = 255
            hue[sparkle] = randint(0, 359)
        for j in range(8):
            # hsl: the colour round the rainbow, full colour (100), lightness 0 (off) to 50 (the full colour)
            s.set_pixel_color(j, neopixel.hsl(hue[j], 100, Math.idiv(glow[j] * 50, 255)))
    s.show()

# The sound meter: loudness (0 to 255) as a bar, green, then yellow, then red at the top. sound_levels: how loud
# it has to be for each LED to light, close together at the quiet end so talking lights a few (measured: a quiet
# room 0, talking 6 to 17, shouting about 30, a clap 60 to 180). The first LED always glows dim green, even in
# silence: it's listening.
def draw_sound(strip_number: number):
    s = strip1
    if strip_number == 2:
        s = strip2
    s.clear()
    s.set_pixel_color(0, neopixel.rgb(0, 64, 0))
    for i in range(8):
        if loudness >= sound_levels[i]:
            if i < 5:
                s.set_pixel_color(i, neopixel.rgb(0, 255, 0))
            elif i < 7:
                s.set_pixel_color(i, neopixel.rgb(255, 160, 0))
            else:
                s.set_pixel_color(i, neopixel.rgb(255, 0, 0))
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
    elif pattern1 == 4 or pattern1 == 5 or pattern1 == 6:
        draw_moving(1, pattern1)
    elif pattern1 == 7:
        draw_sound(1)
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
    elif pattern2 == 4 or pattern2 == 5 or pattern2 == 6:
        draw_moving(2, pattern2)
    elif pattern2 == 7:
        draw_sound(2)
    else:
        strip2.clear()
        strip2.show()

def on_button_pressed_a():
    global pattern1
    pattern1 = (pattern1 + 1) % 9
    show_strip1()
input.on_button_pressed(Button.A, on_button_pressed_a)

def on_button_pressed_b():
    global pattern2
    pattern2 = (pattern2 + 1) % 9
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

# The moving patterns (chaser, scanner, twinkle): one step on every 80 ms.
def on_forever2():
    global step
    step += 1
    if pattern1 == 4 or pattern1 == 5 or pattern1 == 6:
        draw_moving(1, pattern1)
    if pattern2 == 4 or pattern2 == 5 or pattern2 == 6:
        draw_moving(2, pattern2)
    basic.pause(80)
basic.forever(on_forever2)

# The sound meter: every 20 ms, so it keeps up. It jumps up with the sound and falls back slowly (1 each time,
# about a second from full), so it doesn't just flicker.
def on_forever3():
    global loudness
    if pattern1 == 7 or pattern2 == 7:
        # Up with the sound, down slowly; never above full (48), so a loud clap doesn't keep it full for ages.
        loudness = Math.min(48, Math.max(input.sound_level(), loudness - 1))
        if pattern1 == 7:
            draw_sound(1)
        if pattern2 == 7:
            draw_sound(2)
    basic.pause(20)
basic.forever(on_forever3)

show_strip1()
show_strip2()
basic.show_icon(IconNames.HEART)
