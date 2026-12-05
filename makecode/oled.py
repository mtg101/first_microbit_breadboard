# OLED: the MakeCode version of micropython/oled.py, for students to see as Blocks. See oled.md.
# Not tried on a real screen yet.
# Needs the OLED extension (Extensions -> search "oled", Tinkertanker's SSD1306_OLED). The .mkcd made by
# tools/make_mkcd.py adds it for you.
#
# What it does: shows how many times A has been pressed, whether B is held, whether the logo is touched, and
# the temperature. The screen is only redrawn when one of those changes: the extension sends each letter to
# the screen separately, so redrawing all the time would flicker. (So no sound bar here: it changes all the
# time. The MicroPython version has one.)

OLED.init(128, 64)
presses = 0
shown_presses = -1
shown_b = False
shown_logo = False
shown_temp = -100

def on_button_pressed_a():
    global presses
    presses += 1
input.on_button_pressed(Button.A, on_button_pressed_a)

def redraw():
    OLED.clear()
    OLED.write_string_new_line("micro:bit + OLED")
    OLED.new_line()
    OLED.write_string("A pressed: ")
    OLED.write_num_new_line(shown_presses)
    if shown_b:
        OLED.write_string_new_line("B: held")
    else:
        OLED.write_string_new_line("B: -")
    if shown_logo:
        OLED.write_string_new_line("Logo: touched")
    else:
        OLED.write_string_new_line("Logo: -")
    OLED.write_string("Temp: ")
    OLED.write_num(shown_temp)
    OLED.write_string_new_line(" C")

def on_forever():
    global shown_presses, shown_b, shown_logo, shown_temp
    if presses != shown_presses or input.button_is_pressed(Button.B) != shown_b or input.logo_is_pressed() != shown_logo or input.temperature() != shown_temp:
        shown_presses = presses
        shown_b = input.button_is_pressed(Button.B)
        shown_logo = input.logo_is_pressed()
        shown_temp = input.temperature()
        redraw()
    basic.pause(100)
basic.forever(on_forever)

basic.show_icon(IconNames.HAPPY)
