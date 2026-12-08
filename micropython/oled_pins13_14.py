from microbit import *

# OLED on pins 13 and 14: the same as oled.py, but the screen's I2C wires go to pins 13 and 14, for a breakout
# with no header pins on 19 and 20. See oled.md.
# DOESN'T WORK YET: micro:bit V2 MicroPython (up to v2.1.2) ignores the pins given to i2c.init and stays on 19
# and 20, so this scrolls "No OLED". Its source has been fixed since, but not released: see oled.md's gotcha.
#   VCC -> 3V, GND -> 0V, SCL -> pin 13, SDA -> pin 14
# MicroPython only: MakeCode's OLED extension always uses pins 19 and 20.
# The screen shows:
#   how many times A has been pressed, whether B is held and the logo touched (V2),
#   the temperature, and a bar for how loud it is (the V2's microphone)
# Needs a micro:bit V2 (the touch logo and the microphone).
# The same program as oled.py apart from the pins: change one, change the other.
#
# micro:bit MicroPython has no screen driver built in, so a small one is here, in this file: "Build current
# file" puts just this one file on the micro:bit.

# The letters: 5 columns of 8 dots for each character from " " to "~". Each byte is one column, the top dot
# in its lowest bit. The classic "glcdfont", as in Tinkertanker's MakeCode OLED extension
# (github.com/tinkertanker/pxt-oled-ssd1306, MIT licence, Copyright (c) Tinkertanker Pte Ltd).
FONT = (
    b"\x00\x00\x00\x00\x00\x00\x00\x5f\x00\x00\x00\x07\x00\x07\x00\x14\x7f\x14\x7f\x14\x24\x2a\x7f\x2a\x12\x23\x13\x08\x64\x62\x36\x49\x56\x20\x50\x00\x08\x07\x03\x00"
    b"\x00\x1c\x22\x41\x00\x00\x41\x22\x1c\x00\x2a\x1c\x7f\x1c\x2a\x08\x08\x3e\x08\x08\x00\x80\x70\x30\x00\x08\x08\x08\x08\x08\x00\x00\x60\x60\x00\x20\x10\x08\x04\x02"
    b"\x3e\x51\x49\x45\x3e\x00\x42\x7f\x40\x00\x72\x49\x49\x49\x46\x21\x41\x49\x4d\x33\x18\x14\x12\x7f\x10\x27\x45\x45\x45\x39\x3c\x4a\x49\x49\x31\x41\x21\x11\x09\x07"
    b"\x36\x49\x49\x49\x36\x46\x49\x49\x29\x1e\x00\x00\x14\x00\x00\x00\x40\x34\x00\x00\x00\x08\x14\x22\x41\x14\x14\x14\x14\x14\x00\x41\x22\x14\x08\x02\x01\x59\x09\x06"
    b"\x3e\x41\x5d\x59\x4e\x7c\x12\x11\x12\x7c\x7f\x49\x49\x49\x36\x3e\x41\x41\x41\x22\x7f\x41\x41\x41\x3e\x7f\x49\x49\x49\x41\x7f\x09\x09\x09\x01\x3e\x41\x41\x51\x73"
    b"\x7f\x08\x08\x08\x7f\x00\x41\x7f\x41\x00\x20\x40\x41\x3f\x01\x7f\x08\x14\x22\x41\x7f\x40\x40\x40\x40\x7f\x02\x1c\x02\x7f\x7f\x04\x08\x10\x7f\x3e\x41\x41\x41\x3e"
    b"\x7f\x09\x09\x09\x06\x3e\x41\x51\x21\x5e\x7f\x09\x19\x29\x46\x26\x49\x49\x49\x32\x03\x01\x7f\x01\x03\x3f\x40\x40\x40\x3f\x1f\x20\x40\x20\x1f\x3f\x40\x38\x40\x3f"
    b"\x63\x14\x08\x14\x63\x03\x04\x78\x04\x03\x61\x59\x49\x4d\x43\x00\x7f\x41\x41\x41\x02\x04\x08\x10\x20\x00\x41\x41\x41\x7f\x04\x02\x01\x02\x04\x40\x40\x40\x40\x40"
    b"\x00\x03\x07\x08\x00\x20\x54\x54\x78\x40\x7f\x28\x44\x44\x38\x38\x44\x44\x44\x28\x38\x44\x44\x28\x7f\x38\x54\x54\x54\x18\x00\x08\x7e\x09\x02\x18\xa4\xa4\x9c\x78"
    b"\x7f\x08\x04\x04\x78\x00\x44\x7d\x40\x00\x20\x40\x40\x3d\x00\x7f\x10\x28\x44\x00\x00\x41\x7f\x40\x00\x7c\x04\x78\x04\x78\x7c\x08\x04\x04\x78\x38\x44\x44\x44\x38"
    b"\xfc\x18\x24\x24\x18\x18\x24\x24\x18\xfc\x7c\x08\x04\x04\x08\x48\x54\x54\x54\x24\x04\x04\x3f\x44\x24\x3c\x40\x40\x20\x7c\x1c\x20\x40\x20\x1c\x3c\x40\x30\x40\x3c"
    b"\x44\x28\x10\x28\x44\x4c\x90\x90\x90\x7c\x44\x64\x54\x4c\x44\x00\x08\x36\x41\x00\x00\x00\x77\x00\x00\x00\x41\x36\x08\x00\x02\x01\x02\x04\x02"
)

WIDTH = 128
PAGES = 8          # the screen's 64 rows of dots come in 8 "pages" of 8 rows


class OLED:
    """A 128x64 SSD1306 screen. Draw into the micro:bit's copy of the screen, then show() sends it all."""

    def __init__(self, address):
        self.address = address
        # One bytearray per page: a 0x40 first ("pixels follow"), then 128 columns of 8 dots each.
        self.pages = [bytearray(WIDTH + 1) for _ in range(PAGES)]
        for page in self.pages:
            page[0] = 0x40
        for c in (0xAE,              # screen off while setting up
                  0xD5, 0x80,        # clock
                  0xA8, 0x3F,        # 64 rows
                  0xD3, 0x00,        # no offset
                  0x40,              # start at row 0
                  0x8D, 0x14,        # turn on the screen's own voltage booster
                  0x20, 0x00,        # fill left to right, then page by page
                  0xA1, 0xC8,        # the right way up
                  0xDA, 0x12,        # how the rows are wired
                  0x81, 0xCF,        # brightness
                  0xD9, 0xF1,
                  0xDB, 0x40,
                  0xA4,              # show what's in memory
                  0xA6,              # white on black
                  0xAF):             # screen on
            self.command(c)
        self.clear()
        self.show()

    def command(self, c):
        i2c.write(self.address, bytes([0x00, c]))       # 0x00 first: "a command follows"

    def clear(self):
        for page in self.pages:
            for x in range(1, WIDTH + 1):
                page[x] = 0

    def pixel(self, x, y, on=True):
        if 0 <= x < WIDTH and 0 <= y < PAGES * 8:
            if on:
                self.pages[y >> 3][x + 1] |= 1 << (y & 7)
            else:
                self.pages[y >> 3][x + 1] &= ~(1 << (y & 7))

    def text(self, words, x, line):
        """Write words at dot x (0-127) on a text line (0-7). Each letter is 6 dots wide: 21 fit on a line."""
        page = self.pages[line]
        for ch in words:
            n = ord(ch) - 32
            if not 0 <= n < 95:
                n = ord("?") - 32
            for col in range(5):
                if 0 <= x + col < WIDTH:
                    page[x + col + 1] = FONT[n * 5 + col]
            x += 6

    def rect(self, x, y, w, h, fill=True):
        for i in range(w):
            for j in range(h):
                if fill or i in (0, w - 1) or j in (0, h - 1):
                    self.pixel(x + i, y + j)

    def show(self):
        for c in (0x21, 0, WIDTH - 1,    # columns 0 to 127
                  0x22, 0, PAGES - 1):   # pages 0 to 7
            self.command(c)
        for page in self.pages:
            i2c.write(self.address, page)


# The I2C pins: 13 and 14 (once MicroPython honours them: see the top). They have no pull-up resistors on the
# micro:bit, but the OLED modules here have their own.
SCL_PIN = pin13
SDA_PIN = pin14

i2c.init(freq=400000, scl=SCL_PIN, sda=SDA_PIN)   # fast I2C: a whole screen takes about 25 ms
found = i2c.scan()
print("I2C addresses found:", [hex(a) for a in found])
if 0x3C in found:
    address = 0x3C
elif 0x3D in found:
    address = 0x3D
else:
    # No screen answered: check the four wires (and that GND and VCC aren't swapped).
    while True:
        display.scroll("No OLED")

oled = OLED(address)
display.show(Image.HAPPY)
presses = 0

while True:
    if button_a.was_pressed():
        presses += 1

    oled.clear()
    oled.text("micro:bit + OLED", 16, 0)
    oled.rect(0, 10, WIDTH, 1)
    oled.text("A pressed: " + str(presses), 0, 2)
    oled.text("B: " + ("held" if button_b.is_pressed() else "-"), 0, 3)
    oled.text("Logo: " + ("touched" if pin_logo.is_touched() else "-"), 0, 4)
    oled.text("Temp: " + str(temperature()) + " C", 0, 5)
    oled.text("Sound", 0, 7)
    oled.rect(36, 56, 92, 8, fill=False)
    oled.rect(38, 58, microphone.sound_level() * 88 // 255, 4)
    oled.show()

    sleep(50)
