# LED: the MakeCode version of micropython/led.py, for students to see as Blocks. See LED.md.
# Paste this into a new MakeCode project's Python tab, then switch to Blocks.
#
# What it does:
#   - shows a heart
#   - button A: shows an arrow pointing right for half a second, sends "Button A"
#     to the computer, then shows the heart again
#   - while button B is held: the LED on the breadboard (pin 2) is on

def on_button_pressed_a():
    basic.show_arrow(ArrowNames.EAST)
    serial.write_line("Button A")
    basic.pause(500)
    basic.show_icon(IconNames.HEART)
input.on_button_pressed(Button.A, on_button_pressed_a)

def on_forever():
    if input.button_is_pressed(Button.B):
        pins.digital_write_pin(DigitalPin.P2, 1)
    else:
        pins.digital_write_pin(DigitalPin.P2, 0)
basic.forever(on_forever)

basic.show_icon(IconNames.HEART)
