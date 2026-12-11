"""Run micropython/oled.py on this PC, with a pretend micro:bit and a pretend SSD1306 screen, and save pictures
of what the screen would show.

    python tools/oled_preview.py

writes a moving picture of each of the demo's effects, about three seconds of each, in diagrams/: oled_demo.webp
(the scroller), oled_cube.webp, oled_stars.webp, oled_temperature.webp, oled_sound.webp, oled_tilt.webp,
oled_light.webp, oled_matrix.webp and oled_life.webp. The pretend micro:bit is at 21 C, hears quiet talking and then loud claps, is tilted round
in a circle, and goes from bright light to dark and back. It also checks: B and A go on and back through the
effects (round and round), every effect has the same title, the thermometer rises to the reading, the sound wave
stays on the screen, the marble rolls and stays in its tray, the screen dims in the dark and is back to full
brightness after, and I2C is set up on pins 19 and 20.

It checks the program's screen driver without a real screen: the pretend SSD1306 follows the same commands
(where to write, then the bytes) and fills its memory the same way, so if the picture's right, the bytes sent are
right. The pictures are yellow for the top 16 rows and blue below, like the two-colour screens here, and dimmer
when the program turns the screen's brightness down. What it
can't check: the real I2C wiring and timing, the screen's own start-up, or how fast the real micro:bit runs the
demo (the animation runs at 17 steps a second, about what the real one does).

Needs Pillow (pip install pillow), for the pictures.
"""

import math
import random
import sys
import types
from pathlib import Path

from PIL import Image as PILImage, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PROGRAM = ROOT / "micropython" / "oled.py"
PINS = ("pin19", "pin20")   # SCL, SDA
EFFECT_OUT = [ROOT / "diagrams" / f"oled_{name}.webp" for name in ("demo", "cube", "stars", "temperature", "sound",
                                                                   "tilt", "light", "matrix", "life")]
FRAMES = 50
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
        self.contrast = 0x7F       # how bright: the SSD1306's own setting when it starts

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
            elif cmd == 0x81:
                self.contrast = args[0]
            return
        if b in ARGS:
            self.pending = [b]
        elif b == 0xAF:
            self.on = True
        elif b == 0xAE:
            self.on = False

    def picture(self, scale=4, contrast=None):
        """The screen as a picture. Dimmer when it's turned down: a real one never goes quite dark, so this goes
        from a quarter as bright (0) to full (255)."""
        img = PILImage.new("RGB", (128 * scale + 2 * scale, 64 * scale + 2 * scale), (10, 10, 10))
        draw = ImageDraw.Draw(img)
        bright = 0.25 + 0.75 * (self.contrast if contrast is None else contrast) / 255
        yellow, blue = [tuple(round(c * bright) for c in colour) for colour in (YELLOW, BLUE)]
        if self.on:
            for page in range(8):
                for x in range(128):
                    for bit in range(8):
                        if self.ram[page][x] >> bit & 1:
                            y = page * 8 + bit
                            left, top = scale + x * scale, scale + y * scale
                            draw.rectangle((left, top, left + scale - 2, top + scale - 2),
                                           fill=yellow if y < 16 else blue)
        return img


class Stop(Exception):
    pass


def fake_microbit(screen, frames, a_held=None, b_held=None, logo=None, on_frame=None):
    """A pretend micro:bit. The program's loop sleeps once a time round: each sleep is a frame, and after `frames`
    of them it stops. a_held and b_held say, for a frame number, whether that button is held. Holding a button down counts as one press, like the real thing. on_frame(screen) is called each
    frame."""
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
        def __init__(self, held):
            self.held = held or never
            self.presses = 0
            self.was_down = False

        def was_pressed(self):
            """Any presses since last asked? And forget them, like the real one."""
            self.is_pressed()
            pressed = self.presses > 0
            self.presses = 0
            return pressed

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
    mb.pin_logo = types.SimpleNamespace(is_touched=lambda: (logo or never)(frame["n"]))
    mb.button_a = Button(a_held)
    mb.button_b = Button(b_held)
    # Sound: quiet talking for 12 frames (up to 6), then claps (up to 60, more than full), and so on.
    def sound_level():
        n = frame["n"]
        return int((60 if n // 12 % 2 else 6) * abs(math.sin(n * 0.9)))
    mb.microphone = types.SimpleNamespace(sound_level=sound_level)
    # Tilt: tipped about 30 degrees, the low side going round in a circle every 50 frames.
    mb.accelerometer = types.SimpleNamespace(get_x=lambda: int(500 * math.cos(frame["n"] * math.pi / 25)),
                                             get_y=lambda: int(500 * math.sin(frame["n"] * math.pi / 25)))
    mb.temperature = lambda: 21
    # Light: bright (220), dark by frame 31, bright again by frame 50 (when the light effect's on, from frame 12).
    def read_light_level():
        return int(110 + 110 * math.cos((frame["n"] - 12) * math.pi / 19))
    mb.display = types.SimpleNamespace(show=lambda *a, **k: None, scroll=lambda *a, **k: None, clear=lambda: None,
                                       read_light_level=read_light_level)
    mb.Image = types.SimpleNamespace(HAPPY=None, CONFUSED=None)
    mb.sleep = sleep
    pins = [f"pin{n}" for n in range(21)]
    for name in pins:
        setattr(mb, name, Pin(name))
    mb.__all__ = pins + ["i2c", "pin_logo", "button_a", "button_b", "microphone", "accelerometer", "temperature", "display", "Image",
                         "sleep"]
    return mb


def run(program, frames, **buttons):
    """Run a program against a fresh pretend micro:bit and screen; give back the screen, and the program's own
    variables when it stopped."""
    screen = SSD1306()
    sys.modules["microbit"] = fake_microbit(screen, frames, **buttons)
    random.seed(1)                 # the same stars every time
    code = compile(program.read_text(encoding="utf-8"), str(program), "exec")
    names = {"__name__": "__main__"}
    try:
        exec(code, names)
    except Stop:
        pass
    return screen, names


def main():
    program = PROGRAM
    n_effects = len(EFFECT_OUT)
    # 1. Each effect: left alone for the scroller, B pressed once, twice... for the others (every other frame, so
    #    each is a new press). Keep every frame, for the animations.
    movies, brightness, ends = [], [], []
    for effect in range(n_effects):
        frames, contrasts = [], []

        def keep(s):
            frames.append([row[:] for row in s.ram])
            contrasts.append(s.contrast)
        screen, names = run(program, FRAMES, b_held=lambda n: n % 2 == 0 and n < 2 * effect, on_frame=keep)
        assert names["effect"] == effect, f"B pressed {effect} times: effect {names['effect']}, should be {effect}"
        assert screen.i2c_pins == PINS, f"I2C on {screen.i2c_pins}, should be SCL {PINS[0]}, SDA {PINS[1]}"
        movies.append(frames[2 * effect:])    # from when B got there
        brightness.append(contrasts[2 * effect:])
        ends.append(names)
    for effect, frames in enumerate(movies):
        same = [f[:2] for f in movies[0][2 * effect:]]
        assert [f[:2] for f in frames] == same, f"effect {effect + 1} should have the title"
        # All but the thermometer keep moving. The light goes down and back up through the same levels, so its
        # frames come in pairs: half as many different ones.
        different = len({str(f[2:]) for f in frames})
        # The Game of Life only changes every 3 steps.
        if effect != 3:
            part = {6: 1 / 3, 8: 1 / 4}.get(effect, 2 / 3)
            assert different > len(frames) * part, f"effect {effect + 1} should move"

    # 2. A from the first effect goes round to the last; B from the last goes round to the first.
    _, names = run(program, 4, a_held=lambda n: n == 1)
    assert names["effect"] == n_effects - 1, "A from the first effect should go round to the last"
    _, names = run(program, 8, a_held=lambda n: n == 1, b_held=lambda n: n == 4)
    assert names["effect"] == 0, "B from the last effect should go round to the first"

    # 3. The sensors.
    assert abs(ends[3]["mercury"] - 21) < 0.5, "the thermometer should have risen to 21"
    heights = ends[4]["sound"]
    assert max(heights) == 23 and any(0 < h < 12 for h in heights), "the wave: claps full height, talking smaller"
    x, y, vx, vy = ends[5]["marble"]
    r = ends[5]["R"]
    assert 1 + r <= x <= 126 - r and 17 + r <= y <= 62 - r, "the marble should stay in its tray"
    assert len({str(f[2:]) for f in movies[5]}) > FRAMES * 2 // 3, "the marble should roll"
    # The Game of Life's rules: a blinker (3 in a row) turns upright and back; a glider moves 1 across and 1 down
    # every 4 generations, and wraps round from the bottom right corner to the top left.
    life = ends[8]
    W2, LW, LH = life["W2"], life["LW"], life["LH"]

    def cells():
        return {((i % W2) - 1, (i // W2) - 1) for i in range(len(life["world"])) if life["world"][i]
                and 1 <= i % W2 <= LW and 1 <= i // W2 <= LH}

    def place(points):
        for i in range(len(life["world"])):
            life["world"][i] = 0
        for x, y in points:
            life["world"][(y + 1) * W2 + x + 1] = 1
    place({(4, 5), (5, 5), (6, 5)})
    life["generation"]()
    assert cells() == {(5, 4), (5, 5), (5, 6)}, "a blinker should turn upright"
    life["generation"]()
    assert cells() == {(4, 5), (5, 5), (6, 5)}, "and back"
    glider = {(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)}
    place({(x + LW - 3, y + LH - 3) for x, y in glider})
    for _ in range(4 * 3):
        life["generation"]()
    assert cells() == {((x + LW) % LW, (y + LH) % LH) for x, y in glider}, "a glider should wrap round"
    screen, names = run(program, 20, b_held=lambda n: n % 2 == 0 and n < 16, logo=lambda n: n == 18)
    assert names["effect"] == 8 and names["life"][0] <= 2, "touching the logo should make a new world"

    full = ends[0]["FULL"]
    assert all(c == full for i, b in enumerate(brightness) if i != 6 for c in b), "only the light effect should dim"
    assert min(brightness[6]) < 20 and max(brightness[6]) == 255, "the light effect: dim in the dark, bright in light"
    screen, names = run(program, 22, b_held=lambda n: n % 2 == 0 and n < 12, a_held=lambda n: n == 19)
    assert names["effect"] == 5 and screen.contrast == full, "leaving the light effect: full brightness again"
    print(f"{program.name}: I2C SCL {PINS[0]}, SDA {PINS[1]}; B and A go round the {n_effects} effects, all with the "
          f"title; the thermometer rises, the sound wave fits, the marble stays in its tray, the light dims the "
          f"screen and leaving puts it back")

    still = SSD1306()
    still.on = True
    for frames, contrasts, out in zip(movies, brightness, EFFECT_OUT):
        movie = []
        for ram, contrast in zip(frames, contrasts):
            still.ram = ram
            movie.append(still.picture(scale=3, contrast=contrast))
        movie[0].save(out, save_all=True, append_images=movie[1:], duration=60, loop=0, lossless=True)
    print(f"wrote {', '.join(o.name for o in EFFECT_OUT)} (up to {FRAMES} frames of each)")


if __name__ == "__main__":
    main()
