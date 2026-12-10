"""Run micropython/oled.py on this PC, with a pretend micro:bit and a pretend SSD1306 screen, and save pictures
of what the screen would show.

    python tools/oled_preview.py

writes diagrams/oled_screen.png (the readings screen) and diagrams/oled_demo.webp (the demo, moving: about a
second and a half of it). It also checks the buttons: the program starts in the demo, A goes to the readings, and
touching the logo then A and B together goes back to the demo. And it runs micropython/oled_pins13_14.py, the
same program on pins 13 and 14, and checks it draws the same and sets up I2C on those pins.

It checks the program's screen driver without a real screen: the pretend SSD1306 follows the same commands
(where to write, then the bytes) and fills its memory the same way, so if the picture's right, the bytes sent are
right. The pictures are yellow for the top 16 rows and blue below, like the two-colour screens here. What it
can't check: the real I2C wiring and timing, the screen's own start-up, or how fast the real micro:bit runs the
demo (the animation runs at 17 steps a second, about what the real one does).

Needs Pillow (pip install pillow), for the pictures.
"""

import sys
import types
from pathlib import Path

from PIL import Image as PILImage, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PROGRAM = ROOT / "micropython" / "oled.py"
VARIANTS = {PROGRAM: ("pin19", "pin20"), ROOT / "micropython" / "oled_pins13_14.py": ("pin13", "pin14")}
OUT = ROOT / "diagrams" / "oled_screen.png"
DEMO_OUT = ROOT / "diagrams" / "oled_demo.webp"
YELLOW, BLUE = (255, 214, 0), (143, 216, 255)   # two-colour screens: the top 16 rows yellow, the rest blue
ARGS = {0x21: 2, 0x22: 2, 0xD5: 1, 0xA8: 1, 0xD3: 1, 0x8D: 1, 0x20: 1, 0xDA: 1, 0x81: 1, 0xD9: 1, 0xDB: 1}


class SSD1306:
    """The screen's side of I2C: a byte after 0x00 is a command, bytes after 0x40 are dots."""

    def __init__(self):
        self.ram = [[0] * 128 for _ in range(8)]
        self.cols, self.pages = (0, 127), (0, 7)
        self.col, self.page = 0, 0
        self.pending = []          # a command still waiting for its numbers
        self.on = False

    def receive(self, data):
        data = bytes(data)
        if data[0] == 0x00:
            for b in data[1:]:
                self.command_byte(b)
        elif data[0] == 0x40:
            for b in data[1:]:
                self.ram[self.page][self.col] = b
                self.col += 1
                if self.col > self.cols[1]:
                    self.col = self.cols[0]
                    self.page = self.page + 1 if self.page < self.pages[1] else self.pages[0]
        else:
            raise ValueError(f"control byte {data[0]:#04x}: should be 0x00 or 0x40")

    def command_byte(self, b):
        if self.pending:
            self.pending.append(b)
            if len(self.pending) - 1 < ARGS[self.pending[0]]:
                return
            cmd, *args = self.pending
            self.pending = []
            if cmd == 0x21:
                self.cols = tuple(args)
                self.col = args[0]
            elif cmd == 0x22:
                self.pages = tuple(args)
                self.page = args[0]
            return
        if b in ARGS:
            self.pending = [b]
        elif b == 0xAF:
            self.on = True
        elif b == 0xAE:
            self.on = False

    def picture(self, scale=4):
        img = PILImage.new("RGB", (128 * scale + 2 * scale, 64 * scale + 2 * scale), (10, 10, 10))
        draw = ImageDraw.Draw(img)
        if self.on:
            for page in range(8):
                for x in range(128):
                    for bit in range(8):
                        if self.ram[page][x] >> bit & 1:
                            y = page * 8 + bit
                            left, top = scale + x * scale, scale + y * scale
                            draw.rectangle((left, top, left + scale - 2, top + scale - 2),
                                           fill=YELLOW if y < 16 else BLUE)
        return img


class Stop(Exception):
    pass


def fake_microbit(screen, frames, a_presses=0, a_held=None, b_held=None, logo=None, on_frame=None):
    """A pretend micro:bit. The program's loop sleeps once a time round: each sleep is a frame, and after `frames`
    of them it stops. a_held, b_held and logo say, for a frame number, whether that button is held (or the logo
    touched); a_presses is how many presses of A are waiting to be noticed. on_frame(screen) is called each frame."""
    mb = types.ModuleType("microbit")
    frame = {"n": 0}
    never = lambda n: False

    class Pin:
        def __init__(self, name):
            self.name = name

    class I2C:
        def init(self, freq=100000, sda=None, scl=None):
            screen.i2c_pins = (scl.name if scl else "pin19", sda.name if sda else "pin20")

        def scan(self):
            return [0x3C]

        def write(self, addr, buf, repeat=False):
            assert addr == 0x3C, addr
            screen.receive(buf)

    class Button:
        def __init__(self, presses, held):
            self.presses, self.held = presses, held or never
            self.was_down = False

        def was_pressed(self):
            if self.presses:
                self.presses -= 1
                return True
            return False

        def is_pressed(self):
            down = self.held(frame["n"])
            if down and not self.was_down:
                self.presses += 1      # like the real thing: holding it down counts as a press, once
            self.was_down = down
            return down

    def sleep(ms):
        if on_frame:
            on_frame(screen)
        frame["n"] += 1
        if frame["n"] >= frames:
            raise Stop

    mb.i2c = I2C()
    mb.button_a = Button(a_presses, a_held)
    mb.button_b = Button(0, b_held)
    mb.pin_logo = types.SimpleNamespace(is_touched=lambda: (logo or never)(frame["n"]))
    mb.microphone = types.SimpleNamespace(sound_level=lambda: 140)
    mb.temperature = lambda: 21
    mb.display = types.SimpleNamespace(show=lambda *a, **k: None, scroll=lambda *a, **k: None)
    mb.Image = types.SimpleNamespace(HAPPY=None, CONFUSED=None)
    mb.sleep = sleep
    pins = [f"pin{n}" for n in range(21)]
    for name in pins:
        setattr(mb, name, Pin(name))
    mb.__all__ = pins + ["i2c", "button_a", "button_b", "pin_logo", "microphone", "temperature", "display", "Image",
                         "sleep"]
    return mb


def run(program, frames, **buttons):
    """Run a program against a fresh pretend micro:bit and screen; give back the screen, and the program's own
    variables when it stopped."""
    screen = SSD1306()
    sys.modules["microbit"] = fake_microbit(screen, frames, **buttons)
    code = compile(program.read_text(encoding="utf-8"), str(program), "exec")
    names = {"__name__": "__main__"}
    try:
        exec(code, names)
    except Stop:
        pass
    return screen, names


def main():
    pictures = {}
    for program, pins in VARIANTS.items():
        # 1. Left alone: the demo. Keep every frame, for the animation.
        frames = []
        screen, names = run(program, 40, on_frame=lambda s: frames.append([row[:] for row in s.ram]))
        assert names["demo"], f"{program.name} should start in the demo"
        scl, sda = pins
        assert screen.i2c_pins == pins, f"{program.name}: I2C on {screen.i2c_pins}, should be SCL {scl}, SDA {sda}"
        assert len({str(f) for f in frames}) > 30, f"{program.name}: the demo should move"

        # 2. A pressed 4 times and B held: the first press leaves the demo, the other 3 are counted.
        readings, names = run(program, 4, a_presses=4, b_held=lambda n: True)
        assert not names["demo"] and names["presses"] == 3, f"{program.name}: A should go to the readings"

        # 3. The logo touched: the readings; then A and B held together for 2 frames: back to the demo.
        _, names = run(program, 8, logo=lambda n: n == 0, a_held=lambda n: 2 <= n < 4, b_held=lambda n: 2 <= n < 4)
        assert names["demo"], f"{program.name}: A and B together should go back to the demo"
        assert names["t"] > 0, f"{program.name}: the demo should carry on after going back to it"

        pictures[program] = (frames, readings.ram)
        print(f"{program.name}: I2C SCL {scl}, SDA {sda}; starts in the demo, A leaves it, A+B goes back")
    for program, picture in pictures.items():
        assert picture == pictures[PROGRAM], f"{program.name} draws differently from oled.py"

    frames, readings = pictures[PROGRAM]
    still = SSD1306()
    still.on = True
    still.ram = readings
    still.picture().save(OUT)
    movie = []
    for ram in frames:
        still.ram = ram
        movie.append(still.picture(scale=3))
    movie[0].save(DEMO_OUT, save_all=True, append_images=movie[1:], duration=60, loop=0, lossless=True)
    print(f"both draw the same; wrote {OUT.name} (A pressed 3 times, B held, logo not touched, 21 C, sound "
          f"level 140) and {DEMO_OUT.name} ({len(movie)} frames of the demo)")


if __name__ == "__main__":
    main()
