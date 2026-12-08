"""Run micropython/oled.py on this PC, with a pretend micro:bit and a pretend SSD1306 screen, and save a picture
of what the screen would show.

    python tools/oled_preview.py

writes diagrams/oled_screen.png. It also runs micropython/oled_pins13_14.py, the same program on pins 13 and 14,
and checks it draws the same screen and sets up I2C on those pins. It checks the program's screen driver without a real screen: the pretend
SSD1306 follows the same commands (where to write, then the bytes) and fills its memory the same way, so if the
picture's right, the bytes sent are right. What it can't check: the real I2C wiring and timing, and the screen's
own start-up.

Needs Pillow (pip install pillow), for the picture.
"""

import sys
import types
from pathlib import Path

from PIL import Image as PILImage

ROOT = Path(__file__).resolve().parent.parent
PROGRAM = ROOT / "micropython" / "oled.py"
VARIANTS = {PROGRAM: ("pin19", "pin20"), ROOT / "micropython" / "oled_pins13_14.py": ("pin13", "pin14")}
OUT = ROOT / "diagrams" / "oled_screen.png"
FRAMES = 4                     # how many times round the program's loop before taking the picture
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
        if self.on:
            for page in range(8):
                for x in range(128):
                    for bit in range(8):
                        if self.ram[page][x] >> bit & 1:
                            y = page * 8 + bit
                            for i in range(scale - 1):
                                for j in range(scale - 1):
                                    img.putpixel((scale + x * scale + i, scale + y * scale + j), (143, 216, 255))
        return img


class Stop(Exception):
    pass


def fake_microbit(screen):
    mb = types.ModuleType("microbit")
    frames = {"n": 0}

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
            self.presses, self.held = presses, held

        def was_pressed(self):
            if self.presses:
                self.presses -= 1
                return True
            return False

        def is_pressed(self):
            return self.held

    def sleep(ms):
        frames["n"] += 1
        if frames["n"] >= FRAMES:
            raise Stop

    mb.i2c = I2C()
    mb.button_a = Button(presses=3, held=False)
    mb.button_b = Button(presses=0, held=True)
    mb.pin_logo = types.SimpleNamespace(is_touched=lambda: False)
    mb.microphone = types.SimpleNamespace(sound_level=lambda: 140)
    mb.temperature = lambda: 21
    mb.display = types.SimpleNamespace(show=lambda *a, **k: None, scroll=lambda *a, **k: None)
    mb.Image = types.SimpleNamespace(HAPPY=None)
    mb.sleep = sleep
    pins = [f"pin{n}" for n in range(21)]
    for name in pins:
        setattr(mb, name, Pin(name))
    mb.__all__ = pins + ["i2c", "button_a", "button_b", "pin_logo", "microphone", "temperature", "display", "Image",
                  "sleep"]
    return mb


def run(program):
    """Run a program against a fresh pretend micro:bit and screen; give back the screen."""
    screen = SSD1306()
    sys.modules["microbit"] = fake_microbit(screen)
    code = compile(program.read_text(encoding="utf-8"), str(program), "exec")
    try:
        exec(code, {"__name__": "__main__"})
    except Stop:
        pass
    return screen


def main():
    screens = {}
    for program, pins in VARIANTS.items():
        screen = run(program)
        scl, sda = pins
        assert screen.i2c_pins == pins, f"{program.name}: I2C on {screen.i2c_pins}, should be SCL {scl}, SDA {sda}"
        screens[program] = screen
        print(f"{program.name}: I2C SCL {scl}, SDA {sda}")
    for program, screen in screens.items():
        assert screen.ram == screens[PROGRAM].ram, f"{program.name} draws a different screen from oled.py"
    screens[PROGRAM].picture().save(OUT)
    print(f"both draw the same screen; wrote {OUT}  (A pressed 3 times, B held, logo not touched, 21 C, "
          "sound level 140)")


if __name__ == "__main__":
    main()
