from microbit import *
import math
import random

# OLED: a 128x64 SSD1306 OLED screen on the I2C pins. See oled.md.
#   VCC -> 3V, GND -> 0V, SCL -> pin 19, SDA -> pin 20
# It starts with the demo: "Catford Coding Club" in the yellow strip at the top (two-colour screens are yellow
# for the top 16 rows, blue below), with a shine sweeping across it, and an effect in the blue part:
#   1. the same words in big letters, scrolling along a wave
#   2. a wireframe cube, spinning in 3D
#   3. a starfield: stars streaming past, the near ones faster
# and three that show the micro:bit's sensors:
#   4. a thermometer and the temperature
#   5. a sound wave from the microphone, scrolling across
#   6. a marble in a tray: tilt the micro:bit to roll it about (the accelerometer)
#   7. a sun for the light level (the LEDs can sense light), and the screen dims in the dark
# and one for fun:
#   8. the Matrix: green-screen code raining down, as in the film (well, blue)
#   9. the Game of Life: cells living, dying and being born by four rules. Touch the logo for a new world
# B goes on to the next effect, A back to the one before (round and round).
# Needs a micro:bit V2 (the microphone).
# Only pins 19 and 20 work: today's MicroPython ignores other pins given to i2c.init (see oled.md).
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
FULL = 0xCF        # the screen's usual brightness (its "contrast"), out of 255


class OLED:
    """A 128x64 SSD1306 screen. show(pages) sends a picture: 8 pages, each a 0x40 and then 128 bytes of dots.
    On its own, show() sends the screen's own pages: blank, to start."""

    def __init__(self, address):
        self.address = address
        # One bytearray per page: a 0x40 first ("pixels follow"), then 128 columns of 8 dots each.
        self.pages = [bytearray(WIDTH + 1) for _ in range(PAGES)]
        for page in self.pages:
            page[0] = 0x40
        self.set_up = False     # show() sets the screen up first
        self.contrast = FULL    # how bright: 0 to 255. Change it, and show() sends it
        self.sent = FULL        # how bright the screen was last told to be
        self.show()             # a blank screen, to start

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
                  0x81, FULL,        # brightness
                  0xD9, 0xF1,
                  0xDB, 0x40,
                  0xA4,              # show what's in memory
                  0xA6,              # white on black
                  0xAF):             # screen on
            self.command(c)

    def command(self, c):
        i2c.write(self.address, bytes([0x00, c]))       # 0x00 first: "a command follows"

    def show(self, pages=None):
        """Send the picture: the pages given, or this screen's own (blank). True if it got there. A wobbly wire
        can make the screen miss a message (OSError),
        so then try again, setting the screen up again first in case it lost power, up to 3 times; after that,
        give up on this picture (False) rather than stop the program."""
        for attempt in range(3):
            try:
                if not self.set_up:
                    self.setup()
                    self.set_up = True
                    self.sent = FULL
                if self.contrast != self.sent:
                    self.command(0x81)           # brightness: the next byte says how bright
                    self.command(self.contrast)
                    self.sent = self.contrast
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


# The I2C pins: 19 and 20 are the micro:bit's own I2C pins (pull-up resistors built in).
SCL_PIN = pin19
SDA_PIN = pin20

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


def big_column(byte):
    """Big letters: each dot twice as wide and twice as tall. This makes a column of the font (8 dots, a byte)
    twice as tall: 16 dots. Drawing it twice makes it twice as wide."""
    tall = 0
    for bit in range(8):
        if byte >> bit & 1:
            tall |= 3 << (bit * 2)
    return tall


# MESSAGE_COLUMNS is every column of the message in big letters, worked out once at the start: 12 for each
# letter (its 5 columns, each twice, and a gap of 2).
MESSAGE_COLUMNS = []
for ch in MESSAGE:
    for col in range(6):
        tall = big_column(FONT[(ord(ch) - 32) * 5 + col] if col < 5 else 0)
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


def draw_title(t):
    """Step t of the shine across the title: the same whichever effect is on."""
    global shine
    flip(shine)                   # put the title back where the shine was...
    shine = t * 4 % 256 - 8
    flip(shine)                   # ...and shine further along: across the title, then off the edge for a while


# The effects. Each draws step t of itself into the blue part of demo_pages (pages 2 to 7: rows 16 to 63). They're
# drawn 10 times a second or more, so they're written for speed: everything that can be worked out once already is.

def draw_scroller(t):
    """Effect 1: the message in big letters, scrolling along the wave. No drawing dot by dot: for each column of
    the blue part, its column of the message, put as far down as the wave says."""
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


BLANK = [bytes([0x40]) + bytes(WIDTH)] * (PAGES - 2)    # the blue part's 6 pages, empty (0x40 at the front)


def clear_blue(blank=BLANK):
    """Empty the blue part, for the effects drawn dot by dot: a fresh copy of each empty page (quicker than
    zeroing 128 bytes one at a time). Or give another 6 pages to start from, like the marble's tray."""
    for page in range(2, PAGES):
        demo_pages[page] = bytearray(blank[page - 2])


def dot(x, y):
    """Light one dot of the blue part: x from 0 to 127, y from 16 to 63 (the screen's rows). Dots off it are
    left out."""
    if 0 <= x < WIDTH and 16 <= y < 64:
        demo_pages[y >> 3][x + 1] |= 1 << (y & 7)


def vline(x, y0, y1):
    """An up-and-down line of dots in column x, from row y0 down to row y1: a byte (8 rows) at a time where it
    can, so it's much quicker than dot by dot."""
    if not 0 <= x < WIDTH:
        return
    y0 = max(y0, 16)
    y1 = min(y1, 63)
    while y0 <= y1:
        page = y0 >> 3
        last = min(y1, page * 8 + 7)               # the last row of the line on this page
        demo_pages[page][x + 1] |= (0xFF >> (7 - last + y0)) << (y0 & 7)
        y0 = last + 1


def disc(cx, cy, r):
    """A filled circle: middle (cx, cy), radius r. An up-and-down line for each column across it, as long as
    Pythagoras says. (r + 0.5 rounds it off: with just r, the columns at the very edge were single dots.)"""
    rr = (r + 0.5) * (r + 0.5)
    for dx in range(-r, r + 1):
        half = int(math.sqrt(rr - dx * dx))
        vline(cx + dx, cy - half, cy + half)


def text(words, x, page):
    """Small letters (5 by 7 dots, 6 apart) at dot x, on one page: 2 to 7 for the blue part."""
    row = demo_pages[page]
    for ch in words:
        for col in range(5):
            if 0 <= x + col < WIDTH:
                row[x + col + 1] = FONT[(ord(ch) - 32) * 5 + col]
        x += 6


def big_text(words, x, page):
    """Big letters (twice as wide, twice as tall: 12 dots apart) at dot x, on that page and the one below."""
    top, bottom = demo_pages[page], demo_pages[page + 1]
    for ch in words:
        for col in range(5):
            tall = big_column(FONT[(ord(ch) - 32) * 5 + col])
            for _ in range(2):
                if 0 <= x < WIDTH:
                    top[x + 1] = tall & 0xFF
                    bottom[x + 1] = tall >> 8
                x += 1
        x += 2


def line(x0, y0, x1, y1):
    """A straight line of dots from (x0, y0) to (x1, y1): Bresenham's way, with whole numbers only. err keeps
    track of how far the dots have drifted from the true line; each step goes across, down, or both."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        dot(x0, y0)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


# The cube: its 8 corners, each -1 or 1 across, up and deep. Corner number i is x * 4 + y * 2 + z (with 0 for -1),
# so two corners share an edge when their numbers differ in just one bit: 12 edges.
CORNERS = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
EDGES = [(i, j) for i in range(8) for j in range(i + 1, 8) if i ^ j in (1, 2, 4)]


def draw_cube(t):
    """Effect 2: a wireframe cube spinning in 3D. Each corner is turned round the up-down axis and then the
    side-to-side one, by angles that grow with t, at different speeds so it tumbles. Then perspective: the
    further away a corner is (z), the nearer the middle it's drawn."""
    clear_blue()
    a = t * 0.07
    b = t * 0.045
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    points = []
    for x, y, z in CORNERS:
        x, z = x * ca + z * sa, z * ca - x * sa      # round the up-down axis
        y, z = y * cb - z * sb, y * sb + z * cb      # round the side-to-side axis
        z += 4                                       # the cube's middle is 4 away from us
        # 34 sets the size: big, with a corner only now and then poking out of the blue part's 48 rows.
        points.append((64 + round(x * 34 / z), 40 + round(y * 34 / z)))
    for i, j in EDGES:
        x0, y0 = points[i]
        x1, y1 = points[j]
        line(x0, y0, x1, y1)


# The starfield, sideways: stars streaming past from right to left, in 3 layers. Near stars move faster than far
# ones (like the view from a train window: parallax), and they're drawn longer, as streaks. That's what makes it look
# deep. Each layer: how many stars, how many dots they move each step, and how long they're drawn. Fewer near ones.
LAYERS = ((24, 1, 1), (12, 2, 2), (6, 4, 5))

# Each star: [across, down, its layer's speed, its length]. They start anywhere; one that's gone off the left
# starts again just off the right, at a new height.
stars = [[random.randint(0, WIDTH - 1), random.randint(16, 63), speed, length]
         for count, speed, length in LAYERS for _ in range(count)]


def draw_stars(t):
    """Effect 3: a starfield, flying sideways through space. Each star moves left by its speed, and is drawn as a
    line of its length trailing behind it: whole numbers only, so it's quick."""
    clear_blue()
    for star in stars:
        x, y, speed, length = star
        x -= speed
        if x < -length:
            x = WIDTH + random.randint(0, 20)    # a bit past the edge, so they don't all come back in a line
            star[1] = y = random.randint(16, 63)
        star[0] = x
        page = demo_pages[y >> 3]
        bit = 1 << (y & 7)
        for i in range(max(x, 0), min(x + length, WIDTH)):
            page[i + 1] |= bit


# The sensors. ---------------------------------------------------------------------------------------------------

mercury = 0.0     # how high the thermometer's mercury is drawn, in degrees: it rises to the reading


def draw_temperature(t):
    """Effect 4: a thermometer, and the temperature in big letters. The micro:bit's sensor is inside its
    processor, so it reads a bit warm. The mercury rises from 0 each time you come to this effect, a fifth of
    the way to the reading each step: quick at first, then slowing down as it gets there."""
    global mercury
    clear_blue()
    reading = temperature()
    mercury += (reading - mercury) / 5
    # The tube, rows 20 to 51, 0 degrees at the bottom and 40 at the top; the bulb under it, full of mercury.
    vline(10, 20, 51)
    vline(18, 20, 51)
    for x in range(11, 18):
        dot(x, 19)
    disc(14, 56, 6)
    top = 51 - round(max(0, min(40, mercury)) * 30 / 40)
    for x in range(12, 17):
        vline(x, top, 51)
    for degrees in range(0, 41, 10):            # a mark every 10 degrees
        y = 51 - degrees * 30 // 40
        for x in range(20, 23):
            dot(x, y)
    # The reading: big numbers, a little degree ring, and a big C.
    number = str(reading)
    big_text(number, 36, 3)
    x = 36 + 12 * len(number)
    for dx, dy in ((1, 0), (2, 0), (0, 1), (3, 1), (0, 2), (3, 2), (1, 3), (2, 3)):
        dot(x + dx, 24 + dy)
    big_text("C", x + 6, 3)
    text("Temperature", 36, 6)


# The microphone icon, drawn from a little picture: each # is a dot.
MIC = ("   ###   ",
       "  #####  ",
       "  #####  ",
       "  #####  ",
       "  #####  ",
       "# ##### #",
       "#  ###  #",
       " #     # ",
       "  #####  ",
       "    #    ",
       "    #    ",
       "  #####  ")
MIC_DOTS = [(x + 2, y + 34) for y, row in enumerate(MIC) for x, ch in enumerate(row) if ch == "#"]

# The sound wave: how loud it was, for each of the last 112 steps, newest last. Drawn as a line up and down from
# the middle (row 40) for each, so it scrolls left as new ones come in on the right.
sound = [0] * 112
SOUND_FULL = 48   # a clap, close up (measured for the LED strips: see strips.py)


def draw_sound(t):
    """Effect 5: a sound wave. The microphone gives 0 (silent) to 255; claps are about 48. Its square root sets
    the height, as with the strips' meter: talking shows, and only a shout or a clap fills it."""
    clear_blue()
    level = min(microphone.sound_level(), SOUND_FULL)
    sound.pop(0)
    sound.append(int(23 * math.sqrt(level / SOUND_FULL)))
    for i, h in enumerate(sound):
        vline(16 + i, 40 - h, 40 + h)
    for x, y in MIC_DOTS:
        dot(x, y)


# The tray: the blue part's 6 pages, empty but for a box round the edge: worked out once, then copied each step.
TRAY = []
for page in range(2, PAGES):
    row = bytearray(BLANK[0])
    for x in range(1, WIDTH + 1):
        row[x] = (1 if page == 2 else 0) | (0x80 if page == PAGES - 1 else 0)   # the top and bottom
    row[1] = row[WIDTH] = 0xFF                                                   # the sides
    TRAY.append(bytes(row))

# The marble: where it is and how fast it's rolling, across and down, in dots (and dots each step).
marble = [64.0, 40.0, 0.0, 0.0]
R = 4             # its radius
# Which way is downhill. The accelerometer reads 1024 for the whole pull of gravity along one direction: x is
# positive when the right side is lower, y when the logo end is. The screen's top is towards the logo here, so
# a lower logo end means rolling up the screen: -1. If the marble rolls the wrong way, change these to -1 or 1.
TILT_X = 1
TILT_Y = -1


def draw_tilt(t):
    """Effect 6: a marble in a tray. Tilt the micro:bit and it rolls downhill, speeding up the more it's tipped,
    slowing a little each step (friction), and bouncing off the sides, losing some speed each bounce."""
    clear_blue(TRAY)
    x, y, vx, vy = marble
    vx = (vx + TILT_X * accelerometer.get_x() / 2000) * 0.98
    vy = (vy + TILT_Y * accelerometer.get_y() / 2000) * 0.98
    x += vx
    y += vy
    if x < 1 + R or x > WIDTH - 2 - R:
        vx = -vx * 0.6
        x = max(1 + R, min(WIDTH - 2 - R, x))
    if y < 17 + R or y > 62 - R:
        vy = -vy * 0.6
        y = max(17 + R, min(62 - R, y))
    marble[:] = [x, y, vx, vy]
    disc(round(x), round(y), R)


# The sun's 8 rays: which way each one points (across, down), worked out once.
RAYS = [(math.cos(n * math.pi / 4), math.sin(n * math.pi / 4)) for n in range(8)]


def draw_light(t):
    """Effect 7: the light level, and the screen dims to suit. The micro:bit's LEDs can sense light as well as
    give it out: read_light_level() gives 0 (dark) to 255 (bright). The sun's rays grow with it, and the screen's
    brightness follows it, so in the dark it isn't glaring. The level goes to serial now and then: the numbers
    for setting how dim it goes."""
    clear_blue()
    level = display.read_light_level()
    if t % 17 == 0:
        print("Light:", level)
    oled.contrast = min(255, 1 + level * 4)      # 1: dim, but still showing; bright from a level of about 64
    rays = round(13 * math.sqrt(level / 255))   # up to 13 dots long; the square root so dim light shows too
    disc(26, 40, 6)
    if rays:
        for c, s in RAYS:
            line(26 + round(9 * c), 40 + round(9 * s), 26 + round((9 + rays) * c), 40 + round((9 + rays) * s))
    big_text(str(level), 60, 3)
    text("Light", 60, 6)


# The Matrix. ----------------------------------------------------------------------------------------------------
# Columns of characters raining down, like the film's titles. The characters sit on the pages, one per page (8 rows
# tall), so each drop falls a whole character at a time: just as in the film. 21 columns of 6 dots, 6 rows.
COLS = WIDTH // 6
ROWS = PAGES - 2
# The character in each place (column by column, top to bottom): any from "!" to "~". A few change every step.
rain = bytearray(COLS * ROWS)
for i in range(COLS * ROWS):
    rain[i] = random.randint(33, 126)
# The screen has only one shade, so a trail fades by lighting fewer of its dots: the head and the two characters
# behind it all of them, then half (every other dot, a checkerboard), and the very end a quarter.
FULL_DOTS = (0xFF, 0xFF)
HALF_DOTS = (0x55, 0xAA)
QUARTER_DOTS = (0x11, 0x44)


def new_drop(top=-5):
    """A drop: [its head's row (a little above the screen, so they don't all arrive at once), how many steps it
    waits between moves (slow drops and fast ones), how long its trail is, steps since it last moved]."""
    return [random.randint(top, 0), random.randint(1, 4), random.randint(3, 9), 0]


drops = [new_drop(-5) for _ in range(COLS)]
for drop in drops:
    drop[0] += random.randint(0, ROWS + 4)   # to start with, all down the screen: busy straight away


def draw_matrix(t):
    """Effect 8: the Matrix. Each column has a drop: its head moves down a row every few steps, with a new
    character each time, and its trail fades behind it. Once the whole trail is off the bottom, a new drop starts
    above the top. The characters are drawn mirrored, as in the film."""
    clear_blue()
    for _ in range(3):                           # a few characters change anyway: the code's always flickering
        rain[random.randint(0, COLS * ROWS - 1)] = random.randint(33, 126)
    for c in range(COLS):
        drop = drops[c]
        drop[3] += 1
        if drop[3] >= drop[1]:
            drop[3] = 0
            drop[0] += 1
            if drop[0] - drop[2] >= ROWS:        # all of it gone off the bottom: start again
                drop = drops[c] = new_drop()
            elif 0 <= drop[0] < ROWS:
                rain[c * ROWS + drop[0]] = random.randint(33, 126)   # a new character at the head
        head, _, trail, _ = drop
        x = c * 6 + 2                            # + 1 for the page's 0x40, + 1 to put the 126 dots in the middle
        for row in range(max(0, head - trail + 1), min(head, ROWS - 1) + 1):
            age = head - row                     # 0: the head, 1: just behind it, and so on
            mask = FULL_DOTS if age < 3 else HALF_DOTS if age < trail - 1 else QUARTER_DOTS
            n = (rain[c * ROWS + row] - 32) * 5
            page = demo_pages[row + 2]
            for col in range(5):
                page[x + col] = FONT[n + 4 - col] & mask[col & 1]     # 4 - col: mirrored


# The Game of Life. ----------------------------------------------------------------------------------------------
# John Conway's, from 1970: a world of cells, each alive or dead. Each generation, a cell looks at its 8 neighbours:
#   a live cell with 2 or 3 live neighbours lives on; with fewer it dies (lonely), with more it dies (crowded);
#   a dead cell with exactly 3 live neighbours comes alive (born).
# That's all, and out of it come gliders that walk across the world, blinkers, and things that grow and grow.
# The cells are 4 by 4 dots, so the world is 32 across and 12 down: two rows of cells on each page. Each is drawn
# 3 by 3, leaving a gap, so they look like cells. The world wraps round: off the right, back on the left.
LW = WIDTH // 4
LH = (PAGES - 2) * 2
W2 = LW + 2       # the world is kept with a border of 1 all round, a copy of the far side (that's the wrap):
world = bytearray(W2 * (LH + 2))   # then every cell has 8 neighbours to look at, with no checks for edges
born = bytearray(W2 * (LH + 2))    # the next generation, worked out here, then the two swap
history = []      # the last two generations: when it's back to one of them, it's stopped changing
life = [0, 0, -9]  # [generations so far, generations it's been stuck, the step it was last drawn]
# How a page's column looks for each pair of cells, one above the other: neither, top, bottom, both.
CELL_DOTS = (0, 0x07, 0x70, 0x77)


def new_world():
    """A fresh world: about one cell in three alive, at random."""
    for i in range(len(world)):
        world[i] = random.randint(0, 2) == 0
    life[0] = life[1] = 0


def generation():
    """Work out the next generation, by the rules, for every cell. Quickly: going along a row, it keeps the totals
    of the 3 columns of 3 round the cell (left, here, right), so moving one cell on only adds up 1 new column. The
    9 cells they cover include the cell itself, so the rules become: 3 alive, it's alive next (born, or living on
    with 2 neighbours); 4 alive and it's one of them, it lives on (3 neighbours); anything else, dead."""
    global world, born
    w, n = world, born
    for x in range(W2):                          # the border: copies of the far side, so the world wraps round
        w[x] = w[LH * W2 + x]
        w[(LH + 1) * W2 + x] = w[W2 + x]
    for y in range(0, (LH + 2) * W2, W2):
        w[y] = w[y + LW]
        w[y + LW + 1] = w[y + 1]
    for mid in range(W2, (LH + 1) * W2, W2):     # the start of each row of the world
        up = mid - W2
        down = mid + W2
        left = w[up] + w[mid] + w[down]
        here = w[up + 1] + w[mid + 1] + w[down + 1]
        for i in range(1, LW + 1):
            right = w[up + i + 1] + w[mid + i + 1] + w[down + i + 1]
            total = left + here + right
            n[mid + i] = total == 3 or (total == 4 and w[mid + i])
            left = here
            here = right
    world, born = n, w


def draw_life(t):
    """Effect 9: the Game of Life. A generation every 3 steps (about 6 a second: easier to watch), drawn on the
    next step: the work spread out, so no step is slow. If it's been stuck for 30 generations (all gone, or only
    things that stay still or blink), or after 500, a new world. Touch the logo for one any time."""
    if pin_logo.is_touched() or not life[0]:
        new_world()
        generation()
        life[0] = 1
    elif t % 3 == 0:
        generation()
        key = bytes(world)
        life[1] = life[1] + 1 if key in history else 0
        history[:] = [key] + history[:1]
        life[0] += 1
        if life[1] > 30 or life[0] > 500:
            life[0] = 0
    if t % 3 == 1 or t != life[2] + 1:           # draw the step after a generation, or on coming to this effect
        for page in range(2, PAGES):             # each page: two rows of cells, 3 dots tall, a gap under each
            row = demo_pages[page]
            i = ((page - 2) * 2 + 1) * W2 + 1    # the first cell of the page's top row in world
            for x in range(1, WIDTH + 1, 4):
                row[x] = row[x + 1] = row[x + 2] = CELL_DOTS[world[i] + 2 * world[i + W2]]
                row[x + 3] = 0
                i += 1
    life[2] = t


EFFECTS = (draw_scroller, draw_cube, draw_stars, draw_temperature, draw_sound, draw_tilt, draw_light, draw_matrix,
           draw_life)


# Round and round. ----------------------------------------------------------------------------------------------
effect = 0        # which effect: B goes on one, A back one
t = 0             # the demo's step
misses = 0
face = None      # what the LEDs show: "happy", "confused" or "off". Only changed when it needs to

while True:
    change = 0
    if button_a.was_pressed():
        change = -1
    if button_b.was_pressed():
        change += 1
    if change:
        effect = (effect + change) % len(EFFECTS)
        mercury = 0.0             # the thermometer rises again each time you come to it
        oled.contrast = FULL      # and the screen's back to full brightness after the light effect
    draw_title(t)
    EFFECTS[effect](t)
    t += 1

    ok = oled.show(demo_pages)
    if not ok:
        # The screen didn't answer, even after 3 tries: a loose wire? Carry on, and try again next time.
        misses += 1
        print("The screen didn't answer:", misses, "times")
    # The LEDs: a happy face while the screen answers, a confused one when it doesn't. Only changed when it needs
    # to: the LEDs are also the light sensor, and showing a picture every step kept it from getting a reading.
    # The face stays on for the light effect too: with a phone torch shining on it, the face doesn't matter.
    now = "happy" if ok else "confused"
    if now != face:
        display.show(Image.HAPPY if ok else Image.CONFUSED)
        face = now

    sleep(10)   # as fast as it goes (about 17 steps a second)
