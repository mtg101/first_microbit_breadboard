from microbit import *
import math

# OLED on pins 13 and 14: the same as oled.py, but the screen's I2C wires go to pins 13 and 14, for a breakout
# with no header pins on 19 and 20. See oled.md.
# DOESN'T WORK YET: micro:bit V2 MicroPython (up to v2.1.2) ignores the pins given to i2c.init and stays on 19
# and 20, so this scrolls "No OLED". Its source has been fixed since, but not released: see oled.md's gotcha.
#   VCC -> 3V, GND -> 0V, SCL -> pin 13, SDA -> pin 14
# MicroPython only: MakeCode's OLED extension always uses pins 19 and 20.
# It starts with a demo: "Catford Coding Club" in the yellow strip at the top (two-colour screens are yellow
# for the top 16 rows, blue below), with a shine sweeping across it, and the same in big letters scrolling
# along a wave in the blue part. Press A, B or the logo for the readings screen:
#   how many times A has been pressed, whether B is held and the logo touched (V2),
#   the temperature, and a bar for how loud it is (the V2's microphone)
# A and B together go back to the demo.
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
        self.set_up = False     # show() sets the screen up first
        self.clear()
        self.show()

    def setup(self):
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

    def show(self, pages=None):
        """Send the picture: this screen's pages, or the ones given. True if it got there. A wobbly wire can make the screen miss a message (OSError),
        so then try again, setting the screen up again first in case it lost power, up to 3 times; after that,
        give up on this picture (False) rather than stop the program."""
        for attempt in range(3):
            try:
                if not self.set_up:
                    self.setup()
                    self.set_up = True
                for c in (0x21, 0, WIDTH - 1,    # columns 0 to 127
                          0x22, 0, PAGES - 1):   # pages 0 to 7
                    self.command(c)
                for page in pages or self.pages:
                    i2c.write(self.address, page)
                return True
            except OSError:
                self.set_up = False
                sleep(10)
        return False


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


# The demo. -----------------------------------------------------------------------------------------------------
TITLE = "Catford Coding Club"
MESSAGE = "Catford Coding Club   "   # the scroller's words; the spaces are the gap before they come round again

# The demo has its own copy of the screen, 8 pages like the OLED's own, so the title is drawn into it just once.
demo_pages = [bytearray(WIDTH + 1) for _ in range(PAGES)]
for page in demo_pages:
    page[0] = 0x40

# Big letters: each dot twice as wide and twice as tall. A column of the font is 8 dots (a byte); doubled, it's
# 16. MESSAGE_COLUMNS is every column of the message in big letters, worked out once at the start: 12 for each
# letter (its 5 columns, each twice, and a gap of 2).
MESSAGE_COLUMNS = []
for ch in MESSAGE:
    for col in range(6):
        byte = FONT[(ord(ch) - 32) * 5 + col] if col < 5 else 0
        tall = 0
        for bit in range(8):
            if byte >> bit & 1:
                tall |= 3 << (bit * 2)
        MESSAGE_COLUMNS.append(tall)
        MESSAGE_COLUMNS.append(tall)

# The wave: for each column of the screen, how far down the big letters' top is there. The blue part is 48 rows
# tall and the letters 16, so the top could go from 0 to 32: a gentler 6 to 26 keeps the letters easy to read.
# One whole wave across the screen. The wave stays still and the letters scroll through it, like a 1990s demo:
# the first letter goes over each hill and the rest follow it, like a snake. (Moving the wave too, faster than
# the letters, made them look as if they were following the last letter.)
WAVE = [16 + round(10 * math.sin(x * 2 * math.pi / WIDTH)) for x in range(WIDTH + 1)]

# The title, in the middle of the yellow strip: 4 rows down, so its 8 rows of dots straddle pages 0 and 1.
x = (WIDTH - len(TITLE) * 6) // 2 + 1        # + 1: each page starts with its 0x40
for ch in TITLE:
    for col in range(5):
        column = FONT[(ord(ch) - 32) * 5 + col] << 4
        demo_pages[0][x + col] = column & 0xFF
        demo_pages[1][x + col] = column >> 8
    x += 6


def flip(start):
    """Turn 6 columns of the title strip, from start, the other way round, lit where they weren't: the shine.
    Doing it again puts them back."""
    for x in range(max(start, 1), min(start + 6, WIDTH + 1)):
        demo_pages[0][x] ^= 0xFF
        demo_pages[1][x] ^= 0xFF


shine = -100      # where the shine is now


def draw_demo(t):
    """Draw step t of the demo into demo_pages. It's drawn 10 times a second or more, so it's written for speed:
    no drawing dot by dot, and everything that can be worked out once already is."""
    global shine
    flip(shine)                   # put the title back where the shine was...
    shine = t * 4 % 256 - 8
    flip(shine)                   # ...and shine further along: across the title, then off the edge for a while

    # The scroller: for each column of the blue part (pages 2 to 7), its column of the message, put as far down
    # as the wave says.
    columns = MESSAGE_COLUMNS
    length = len(columns)
    p = t * 3 % length            # the message's first column on the screen: 3 more each step scrolls it left
    blue = demo_pages[2:]
    p2, p3, p4, p5, p6, p7 = blue
    for x in range(1, WIDTH + 1):
        y = WAVE[x]                             # how far down this column's letter starts
        tall = columns[p] << (y % 8)
        p += 1
        if p == length:
            p = 0
        p2[x] = p3[x] = p4[x] = p5[x] = p6[x] = p7[x] = 0
        page = y // 8
        blue[page][x] = tall & 0xFF
        blue[page + 1][x] = tall >> 8 & 0xFF
        blue[page + 2][x] = tall >> 16


# Round and round: the demo, or the readings. --------------------------------------------------------------------
demo = True       # start with the demo
t = 0             # the demo's step
presses = 0
misses = 0

while True:
    if demo:
        if button_a.was_pressed() or button_b.was_pressed() or pin_logo.is_touched():
            demo = False          # any button: the readings
            continue
        draw_demo(t)
        t += 1
    else:
        if button_a.is_pressed() and button_b.is_pressed():
            demo = True           # A and B together: back to the demo
            while button_a.is_pressed() or button_b.is_pressed():
                sleep(10)         # wait for both to be let go...
            button_a.was_pressed()
            button_b.was_pressed()  # ...and forget those presses, or the demo would leave straight away
            continue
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

    if oled.show(demo_pages if demo else None):
        display.show(Image.HAPPY)
    else:
        # The screen didn't answer, even after 3 tries: a loose wire? Carry on, and try again next time.
        display.show(Image.CONFUSED)
        misses += 1
        print("The screen didn't answer:", misses, "times")

    sleep(10 if demo else 50)   # the demo: as fast as it goes (about 17 steps a second)
