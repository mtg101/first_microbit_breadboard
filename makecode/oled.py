# OLED: the MakeCode version of micropython/oled.py, for students to see as Blocks. See oled.md.
# Not tried on a real screen yet.
# Needs the OLED extension (Extensions -> search "oled", Tinkertanker's SSD1306_OLED). The .mkcd made by
# tools/make_mkcd.py adds it for you.
#
# What it does: B goes on to the next screen, A back to the one before (round and round):
#   0. the title, "Catford Coding Club"
#   1. the temperature
#   2. a sound bar: how loud it is, from the microphone
#   3. which way the micro:bit is tilted
#   4. the light level (the LEDs can sense light)
# The MicroPython version has moving effects (a scroller, a cube, a starfield, a thermometer, a sound wave, a
# marble to roll, and a sun that dims the screen in the dark). MakeCode's OLED extension sends each letter to the
# screen separately, too slowly for those, so here the screens are words, and each is only redrawn when what it shows changes (redrawing all the time would
# flicker).

OLED.init(128, 64)
SCREENS = 5
screen = 0
shown = ""        # what the screen shows now: redraw only when it changes

def on_button_pressed_a():
    global screen
    screen = (screen + SCREENS - 1) % SCREENS
input.on_button_pressed(Button.A, on_button_pressed_a)

def on_button_pressed_b():
    global screen
    screen = (screen + 1) % SCREENS
input.on_button_pressed(Button.B, on_button_pressed_b)

def sound_bar():
    # The microphone gives 0 (silent) to 255; a clap is about 48. Its square root sets the bar's length, as in the
    # MicroPython version: talking shows, and only a shout or a clap fills it. Up to 16 "=", in steps.
    level = Math.min(input.sound_level(), 48)
    bar = ""
    for i in range(Math.round(16 * Math.sqrt(level / 48))):
        bar = bar + "="
    return bar

def tilt():
    # The accelerometer reads about 1024 for the whole pull of gravity: tipped more than about 20 degrees is 350.
    x = input.acceleration(Dimension.X)
    y = input.acceleration(Dimension.Y)
    if x > 350:
        return "right"
    if x < -350:
        return "left"
    if y > 350:              # the logo end lower: with the logo away from you, tipped away
        return "away"
    if y < -350:
        return "towards you"
    return "flat"

def on_forever():
    global shown
    if screen == 0:
        now = "Catford Coding|Club"
    elif screen == 1:
        now = "Temperature|" + str(input.temperature()) + " C"
    elif screen == 2:
        now = "Sound|" + sound_bar()
    elif screen == 3:
        now = "Tilted|" + tilt()
    else:
        now = "Light|" + str(input.light_level())
    if now != shown:
        shown = now
        lines = now.split("|")
        OLED.clear()
        OLED.new_line()
        OLED.write_string_new_line(lines[0])
        OLED.new_line()
        OLED.write_string_new_line(lines[1])
    basic.pause(100)
basic.forever(on_forever)

basic.show_icon(IconNames.HAPPY)
