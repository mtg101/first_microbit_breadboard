from microbit import *

# LED: the first breadboard. See LED.md.
#   shows a heart
#   button A (on the micro:bit, or the breadboard button on pin 5): an arrow for half a second,
#     and "Button A" to the computer
#   button B (on the micro:bit, or the breadboard button on pin 11): the LED on pin 2 is on while it's held

while True:
    display.show(Image.HEART)

    sleep(100)

    if button_a.was_pressed():
        display.show(Image.ARROW_E)
        print("Button A")
        sleep(500)

    if button_b.is_pressed():
        pin2.write_digital(1)
    else:
        pin2.write_digital(0)
