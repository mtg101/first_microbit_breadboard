"""Draw the breadboard layouts as pictures: an SVG, plus a PNG made from it, for each one.

    python tools/draw_breadboard.py

writes, in diagrams/:
    led.svg / .png      the LED and the two buttons (what's in the photo)
    strips.svg / .png   the same, plus the two LED strips
    oled.svg / .png     an SSD1306 OLED screen on the I2C pins
    oled_pins13_14.svg / .png   the same OLED on pins 13 and 14

Why a script and not Fritzing: Fritzing is fiddly to drag about by hand, and its file can't be read or changed
easily. Here each circuit is a short list of parts and wires (below), so changing the breadboard means changing
a few lines, and git shows exactly what changed.

The drawing matches the real kit: a Kitronik edge connector breakout (v1.2, pins in its order) and a half-size
breadboard (30 columns, rows a-j, a power rail along the top and bottom).

How to say where things go:
    "j12"        breadboard hole: row letter (a-j) then column number (1-30)
    "top-12"     the top power rail's minus (0V) row, under column 12. "top+12" is the plus row;
                 "bot-12" / "bot+12" the bottom rail. Rail holes come in groups of five, so columns
                 6, 12, 18, 24 and 30 have no rail hole.
    "P5", "0V"   a pin on the breakout

LED strips (WS2812B, "NeoPixel") lie below the breadboard. Each has three leads from its input end: 0V (white),
Din, data in (green) and + (red). The pads are one hole apart, 0V first: say which column the 0V pad is under
("under") and which way the data flows along the strip ("towards": "left" or "right"). The arrows on a real
strip point the same way.

An OLED module plugs into the breadboard by its row of header pins ("row" and "first_col": where the first pin
goes); its board hangs down below them, as a real one does.

The PNG is made by Edge or Chrome in headless mode (no window). Plain Python 3, nothing to install.
"""

import shutil
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------------------------------------------
# The circuits. Change these to change the pictures.
# ---------------------------------------------------------------------------------------------------------------

LED = {
    "title": "LED: an LED and two buttons",
    "buttons": [
        # A push button across the middle gap. Its legs go in rows e and f of two columns; pressing it joins
        # the two columns together.
        {"cols": (3, 5), "label": "Button A"},
        {"cols": (26, 28), "label": "Button B"},
    ],
    "resistors": [
        {"from": "h16", "to": "h20", "bands": ["yellow", "violet", "brown", "gold"], "label": "470 Ω"},
    ],
    "leds": [
        # anode = the long leg (+), cathode = the short leg (-), on the flat side of the LED.
        {"anode": "g20", "cathode": "g21", "colour": "red", "label": "LED"},
    ],
    "strips": [],
    "wires": [
        {"from": "P5", "to": "j3", "colour": "purple"},
        {"from": "j5", "to": "top-5", "colour": "black"},
        {"from": "P11", "to": "j26", "colour": "white"},
        {"from": "j28", "to": "top-28", "colour": "black"},
        {"from": "P2", "to": "j16", "colour": "grey"},
        {"from": "j21", "to": "top-21", "colour": "black"},
        {"from": "0V", "to": "top-22", "colour": "black"},
    ],
    "notes": [
        ("purple", "Pin 5 to button A. The button joins pin 5 to 0V, exactly like pressing A on the micro:bit."),
        ("white", "Pin 11 to button B. The same again: pin 11 is button B on the micro:bit."),
        ("grey", "Pin 2 to the 470 Ω resistor, then to the LED's long leg (+)."),
        ("black", "0V: the breakout's 0V to the top blue (−) rail. The buttons' other side and the LED's short"),
        (None, "leg (−) go to that rail too."),
        ("LED", "The LED only works one way round! The long leg (+) goes towards the pin, the short leg (−)"),
        (None, "towards 0V. The short leg is on the side where the LED's rim is flat."),
    ],
}

# The LED breadboard, plus two LED strips.
STRIPS = {
    "title": "LED strips: two strips, plus the LED and buttons",
    "buttons": LED["buttons"],
    "resistors": LED["resistors"] + [
        {"from": "c8", "to": "c12", "bands": ["orange", "orange", "brown", "gold"], "label": "330 Ω"},
        {"from": "c14", "to": "c18", "bands": ["orange", "orange", "brown", "gold"], "label": "330 Ω"},
    ],
    "leds": LED["leds"],
    "strips": [
        # "lit": the colour each LED is drawn in (what the program starts with).
        {"label": "Strip 1: 8 LEDs, data from pin 1", "leds": 8, "under": 13, "towards": "left",
         "gnd": "bot-13", "din": "a12", "plus": "bot+11", "lit": "red"},
        {"label": "Strip 2: 8 LEDs, data from pin 8", "leds": 8, "under": 17, "towards": "right",
         "gnd": "bot-17", "din": "a18", "plus": "bot+19", "lit": "blue"},
    ],
    "wires": LED["wires"] + [
        {"from": "3V", "to": "top+20", "colour": "red"},
        {"from": "top-1", "to": "bot-1", "colour": "black"},
        {"from": "top+2", "to": "bot+2", "colour": "red"},
        {"from": "P1", "to": "e8", "colour": "yellow"},
        {"from": "P8", "to": "e14", "colour": "orange"},
    ],
    "notes": LED["notes"] + [
        ("red", "3V: the breakout's 3V to the top red (+) rail. Two wires at the left end join the bottom rails"),
        (None, "to the top ones, so the strips get 3V and 0V from the bottom rails."),
        ("yellow", "Pin 1 through a 330 Ω resistor to strip 1's Din (data in). Pin 8 (orange) the same for"),
        (None, "strip 2. The resistors are optional, but protect the first LED of each strip."),
        ("green", "The strips' own leads: white 0V, green Din, red +, from the strip's input end."),
    ],
}

# An SSD1306 OLED screen on its own: four wires, straight from the breakout.
OLED = {
    "title": "OLED: a 128×64 screen on the I2C pins (not tried yet)",
    "buttons": [],
    "resistors": [],
    "leds": [],
    "strips": [],
    "oleds": [
        # Russell's OLEDs, left to right: VCC, GND, SCL, SDA. Others have GND first: check the labels on yours.
        {"label": "OLED 128×64 (SSD1306)", "row": "a", "first_col": 21, "pins": ["VCC", "GND", "SCL", "SDA"],
         "screen": ["micro:bit + OLED", "A pressed: 3", "B: held", "Logo: -", "Temp: 21 C"]},
    ],
    "wires": [
        {"from": "3V", "to": "e21", "colour": "red"},
        {"from": "0V", "to": "e22", "colour": "black"},
        {"from": "P19", "to": "e23", "colour": "yellow"},
        {"from": "P20", "to": "e24", "colour": "blue"},
    ],
    "notes": [
        ("red", "3V to the OLED's VCC. SSD1306 modules run happily at 3V."),
        ("black", "0V to the OLED's GND."),
        ("yellow", "Pin 19 to SCL, the I2C clock."),
        ("blue", "Pin 20 to SDA, the I2C data. Pins 19 and 20 are the micro:bit's I2C pins, the two on their"),
        (None, "own at the breakout's right-hand end. The micro:bit has the pull-up resistors I2C needs built in."),
        (None, "This OLED's pins are VCC, GND, SCL, SDA. Check the labels on yours: some have GND first."),
    ],
}

# The same OLED on pins 13 and 14, for a breakout with no header pins on 19 and 20 (MicroPython only).
OLED_PINS13_14 = dict(OLED,
    title="OLED on pins 13 and 14: doesn't work yet (MicroPython ignores the pins)",
    wires=[
        {"from": "3V", "to": "e21", "colour": "red"},
        {"from": "0V", "to": "e22", "colour": "black"},
        {"from": "P13", "to": "e23", "colour": "yellow"},
        {"from": "P14", "to": "e24", "colour": "blue"},
    ],
    notes=[
        ("red", "3V to the OLED's VCC. SSD1306 modules run happily at 3V."),
        ("black", "0V to the OLED's GND."),
        ("yellow", "Pin 13 to SCL, the I2C clock."),
        ("blue", "Pin 14 to SDA, the I2C data. For micropython/oled_pins13_14.py, which doesn't work yet: today's"),
        (None, "micro:bit MicroPython ignores the I2C pins it's given and stays on 19 and 20 (see oled.md)."),
        (None, "This OLED's pins are VCC, GND, SCL, SDA: check yours, some have GND first."),
    ])

DIAGRAMS = {"led": LED, "strips": STRIPS, "oled": OLED, "oled_pins13_14": OLED_PINS13_14}

OUT_DIR = Path(__file__).resolve().parent.parent / "diagrams"

# ---------------------------------------------------------------------------------------------------------------
# Drawing. You shouldn't need to change anything below to change the circuit.
# ---------------------------------------------------------------------------------------------------------------

P = 24                      # hole spacing (0.1 inch) in picture units
WIDTH = 900

BB_X, BB_Y = 72, 540        # breadboard's top-left corner
COLS = 30
BB_W = 30 + (COLS - 1) * P + 30

ROW_Y = {}
_y = BB_Y + 22
ROW_Y["top-"], ROW_Y["top+"] = _y, _y + P
_y += P + 46
for r in "jihgf":
    ROW_Y[r] = _y
    _y += P
_y += P                     # the middle gap
for r in "edcba":
    ROW_Y[r] = _y
    _y += P
_y += 46 - P
ROW_Y["bot-"], ROW_Y["bot+"] = _y, _y + P
BB_H = ROW_Y["bot+"] + 22 - BB_Y

# The breakout's pins, left to right, as printed on the Kitronik board. None = a gap.
HEADER = ["3", "0", "4", "5", "6", "7", "1", "8", "9", "10", "11", "12", "2", "13", "14", "15", "16",
          "3V", "0V", "0V", None, None, "19", "20"]
HDR_X0 = BB_X + BB_W / 2 - (len(HEADER) - 1) * P / 2
HDR_Y = BB_Y - 120

WIRE_COLOURS = {
    "purple": "#7b4fc9", "white": "#f4f4f4", "grey": "#a9a9a9", "black": "#222222", "red": "#d93030",
    "green": "#2f9e44", "blue": "#2f6fd9", "yellow": "#f2c600", "orange": "#f08c00",
}
BAND_COLOURS = {
    "black": "#111", "brown": "#7a4a21", "red": "#d02020", "orange": "#f08c00", "yellow": "#f2d000",
    "green": "#2f9e44", "blue": "#2f6fd9", "violet": "#7b4fc9", "grey": "#888", "white": "#fff",
    "gold": "#c9a227", "silver": "#c0c0c0",
}


def col_x(col):
    return BB_X + 30 + (col - 1) * P


def has_rail_hole(col):
    return col % 6 != 0


def where(spot):
    """Turn "j12", "top-5", "P5" or "0V" into (x, y). An (x, y) is passed straight back."""
    if isinstance(spot, tuple):
        return spot
    if spot[:4] in ("top-", "top+", "bot-", "bot+"):
        col = int(spot[4:])
        if not has_rail_hole(col):
            sys.exit(f"{spot}: there's no rail hole under column {col}")
        return col_x(col), ROW_Y[spot[:4]]
    if spot[0] in "abcdefghij" and spot[1:].isdigit():
        return col_x(int(spot[1:])), ROW_Y[spot[0]]
    name = spot[1:] if spot.startswith("P") and spot[1:].isdigit() else spot
    if name not in HEADER:
        sys.exit(f"{spot}: not a breadboard hole or a breakout pin")
    return HDR_X0 + HEADER.index(name) * P, HDR_Y


def used_strips(circuit):
    """Breadboard holes in use, so their strips of five can be shaded the way a real breadboard joins them."""
    spots = []
    for b in circuit["buttons"]:
        for c in b["cols"]:
            spots += [f"e{c}", f"f{c}"]
    for r in circuit["resistors"]:
        spots += [r["from"], r["to"]]
    for l in circuit["leds"]:
        spots += [l["anode"], l["cathode"]]
    for w in circuit["wires"]:
        spots += [w["from"], w["to"]]
    for st in circuit.get("strips", []):
        spots += [st["plus"], st["din"], st["gnd"]]
    for o in circuit.get("oleds", []):
        spots += [f'{o["row"]}{o["first_col"] + k}' for k in range(len(o["pins"]))]
    spots = [s for s in spots if isinstance(s, str)]
    strips = set()
    for s in spots:
        if s[0] in "abcdefghij" and s[1:].isdigit():
            strips.add(("top" if s[0] in "fghij" else "bottom", int(s[1:])))
    return strips, set(spots)


def svg_microbit(out):
    w, h = 420, 250
    x = BB_X + BB_W / 2 - w / 2
    y = HDR_Y - 70 - h
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h + 20}" rx="14" fill="#1b1b1b"/>')
    out.append(f'<polygon points="{x},{y + 14} {x + 14},{y} {x + 70},{y} {x},{y + 70}" fill="#2bb5a0"/>')
    out.append(f'<polygon points="{x + 80},{y} {x + 120},{y} {x + 80},{y + 40}" fill="#2bb5a0"/>')
    cx = x + w / 2
    out.append(f'<rect x="{cx - 26}" y="{y + 22}" width="52" height="26" rx="13" fill="none" '
               f'stroke="#c8a24a" stroke-width="4"/>')
    for r in range(5):
        for c in range(5):
            out.append(f'<rect x="{cx - 64 + c * 32 - 3}" y="{y + 70 + r * 30 - 6}" width="6" height="12" '
                       f'fill="#d33"/>')
    for bx, name in ((x + 50, "A"), (x + w - 50, "B")):
        out.append(f'<rect x="{bx - 18}" y="{y + 115}" width="36" height="36" fill="#999"/>')
        out.append(f'<circle cx="{bx}" cy="{y + 133}" r="11" fill="#222"/>')
        out.append(f'<text x="{bx}" y="{y + 180}" class="mb">{name}</text>')
    out.append(f'<text x="{cx}" y="{y + h + 2}" class="mb small">micro:bit V2</text>')


def svg_breakout(out):
    x0 = HDR_X0 - 40
    x1 = HDR_X0 + (len(HEADER) - 1) * P + 40
    y0 = HDR_Y - 70
    out.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="140" rx="6" fill="#151515"/>')
    out.append(f'<rect x="{x0 + 30}" y="{y0 + 2}" width="{x1 - x0 - 60}" height="30" fill="#000"/>')
    for i, name in enumerate(HEADER):
        if name is None:
            continue
        hx = HDR_X0 + i * P
        out.append(f'<rect x="{hx - 7}" y="{HDR_Y - 7}" width="14" height="14" fill="#555"/>')
        out.append(f'<circle cx="{hx}" cy="{HDR_Y}" r="3.5" fill="#bbb"/>')
    out.append(f'<text x="{x0 + 10}" y="{y0 + 128}" class="pin left">Kitronik breakout</text>')


def svg_pin_labels(out, circuit):
    """The breakout's pin names, drawn over the wires so none is hidden. Pins in use are picked out."""
    used_x = {where(w[k])[0] for w in circuit["wires"] for k in ("from", "to") if where(w[k])[1] == HDR_Y}
    for i, name in enumerate(HEADER):
        if name is None:
            continue
        hx = HDR_X0 + i * P
        on = hx in used_x
        out.append(f'<rect x="{hx - 11}" y="{HDR_Y + 18}" width="22" height="16" rx="3" fill="#151515"/>')
        out.append(f'<text x="{hx}" y="{HDR_Y + 30}" class="pin{" on" if on else ""}">{name}</text>')


def label(x, y, text, cls="label", anchor="middle"):
    """Text on a pale patch, so it reads clearly over the breadboard's holes."""
    w = len(text) * 8 + 8
    left = {"middle": x - w / 2, "start": x - 4, "end": x - w + 4}[anchor]
    extra = {"middle": "", "start": " left", "end": " end"}[anchor]
    return (f'<rect x="{left}" y="{y - 14}" width="{w}" height="19" rx="4" fill="#fff" opacity="0.9"/>'
            f'<text x="{x}" y="{y}" class="{cls}{extra}">{text}</text>')


def svg_breadboard(out, strips, used):
    out.append(f'<rect x="{BB_X}" y="{BB_Y}" width="{BB_W}" height="{BB_H}" rx="8" fill="#f2f2ef" '
               f'stroke="#cfcfcf"/>')
    # the middle gap
    gy = ROW_Y["f"] + P / 2
    out.append(f'<rect x="{BB_X}" y="{gy}" width="{BB_W}" height="{P}" fill="#dcdcd8"/>')
    # rail stripes: blue for minus, red for plus
    for rail in ("top", "bot"):
        ym, yp = ROW_Y[rail + "-"], ROW_Y[rail + "+"]
        out.append(f'<line x1="{BB_X + 20}" x2="{BB_X + BB_W - 20}" y1="{ym - 14}" y2="{ym - 14}" '
                   f'stroke="#3b6fd6" stroke-width="2"/>')
        out.append(f'<line x1="{BB_X + 20}" x2="{BB_X + BB_W - 20}" y1="{yp + 14}" y2="{yp + 14}" '
                   f'stroke="#d63b3b" stroke-width="2"/>')
        out.append(f'<text x="{BB_X + 12}" y="{ym + 5}" class="rail" fill="#3b6fd6">−</text>')
        out.append(f'<text x="{BB_X + 12}" y="{yp + 6}" class="rail" fill="#d63b3b">+</text>')
        out.append(f'<text x="{BB_X + BB_W - 12}" y="{ym + 5}" class="rail" fill="#3b6fd6">−</text>')
        out.append(f'<text x="{BB_X + BB_W - 12}" y="{yp + 6}" class="rail" fill="#d63b3b">+</text>')
    # strips of five that something is plugged into: shaded, because they're joined inside the breadboard
    for half, col in sorted(strips):
        rows = "jf" if half == "top" else "ea"
        y0, y1 = ROW_Y[rows[0]], ROW_Y[rows[1]]
        out.append(f'<rect x="{col_x(col) - 9}" y="{y0 - 9}" width="18" height="{y1 - y0 + 18}" rx="9" '
                   f'fill="#cdeccf"/>')
    # holes
    for col in range(1, COLS + 1):
        x = col_x(col)
        for r in "jihgfedcba":
            out.append(hole(x, ROW_Y[r], f"{r}{col}" in used))
        if has_rail_hole(col):
            for rail in ("top-", "top+", "bot-", "bot+"):
                out.append(hole(x, ROW_Y[rail], f"{rail}{col}" in used))
        if col == 1 or col % 5 == 0:
            out.append(f'<text x="{x}" y="{ROW_Y["j"] - 16}" class="num">{col}</text>')
            out.append(f'<text x="{x}" y="{ROW_Y["a"] + 24}" class="num">{col}</text>')
    for r in "jihgfedcba":
        out.append(f'<text x="{BB_X + 14}" y="{ROW_Y[r] + 4}" class="num">{r}</text>')
        out.append(f'<text x="{BB_X + BB_W - 14}" y="{ROW_Y[r] + 4}" class="num">{r}</text>')


def hole(x, y, in_use):
    if in_use:
        return f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="#333" stroke="#2f9e44" stroke-width="2"/>'
    return f'<rect x="{x - 3.5}" y="{y - 3.5}" width="7" height="7" fill="#6a6a6a"/>'


def svg_buttons(out, circuit):
    for b in circuit["buttons"]:
        c0, c1 = b["cols"]
        x0, x1 = col_x(c0), col_x(c1)
        y0, y1 = ROW_Y["f"], ROW_Y["e"]
        for x in (x0, x1):
            for y in (y0, y1):
                out.append(f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="#888"/>')
        out.append(f'<rect x="{x0 - 2}" y="{y0 - 2}" width="{x1 - x0 + 4}" height="{y1 - y0 + 4}" rx="3" '
                   f'fill="#3a3a3a" stroke="#111"/>')
        out.append(f'<circle cx="{(x0 + x1) / 2}" cy="{(y0 + y1) / 2}" r="{(x1 - x0) / 3}" fill="#111"/>')
        out.append(label((x0 + x1) / 2, y1 + 34, b["label"]))


def svg_resistors(out, circuit):
    for r in circuit["resistors"]:
        (x0, y0), (x1, y1) = where(r["from"]), where(r["to"])
        out.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="#9a9a9a" stroke-width="3"/>')
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        bw = abs(x1 - x0) * 0.6
        out.append(f'<rect x="{mx - bw / 2}" y="{my - 8}" width="{bw}" height="16" rx="7" fill="#e6d3a3" '
                   f'stroke="#a8956a"/>')
        n = len(r["bands"])
        for i, band in enumerate(r["bands"]):
            bx = mx - bw / 2 + bw * (0.18 + 0.64 * i / (n - 1))
            out.append(f'<rect x="{bx - 2.5}" y="{my - 8}" width="5" height="16" fill="{BAND_COLOURS[band]}"/>')
        out.append(label(mx, my - 16, r["label"]))


def svg_leds(out, circuit):
    """An LED, showing which way round it goes: the + leg (anode) is longer, drawn with a bend; the - leg
    (cathode) is short and straight, on the side where the LED's rim is flat."""
    for l in circuit["leds"]:
        (ax, ay), (kx, ky) = where(l["anode"]), where(l["cathode"])
        mx = (ax + kx) / 2
        by = ay + P * 1.25
        cy = by + 6
        side = 1 if kx > ax else -1          # which side the cathode (flat side) is on
        # the long + leg, with a kink in it, and the short - leg
        out.append(f'<path d="M{ax},{ay} L{ax},{ay + 8} L{ax - side * 5},{ay + 13} L{ax},{ay + 18} L{ax},{by}" '
                   f'fill="none" stroke="#9a9a9a" stroke-width="3"/>')
        out.append(f'<line x1="{kx}" y1="{ky}" x2="{kx}" y2="{by}" stroke="#9a9a9a" stroke-width="3"/>')
        fill = WIRE_COLOURS.get(l["colour"], l["colour"])
        # the rim, round except for a flat edge on the cathode's side
        r, d = 17, 12
        h = (r * r - d * d) ** 0.5
        fx = mx + side * d
        sweep = 0 if side > 0 else 1
        out.append(f'<path d="M{fx},{cy - h} A{r},{r} 0 1 {sweep} {fx},{cy + h} Z" fill="{fill}" '
                   f'stroke="#8a1010" stroke-width="2"/>')
        out.append(f'<line x1="{fx}" y1="{cy - h}" x2="{fx}" y2="{cy + h}" stroke="#5a0808" stroke-width="3"/>')
        out.append(f'<circle cx="{mx - side * 2}" cy="{cy}" r="11" fill="{fill}" stroke="#a51a1a" stroke-width="1"/>')
        out.append(f'<circle cx="{mx - side * 6}" cy="{cy - 5}" r="3.5" fill="#fff" opacity="0.6"/>')
        out.append(label(mx - side * 24, cy + 5, "+ long leg", anchor="end" if side > 0 else "start"))
        out.append(label(mx + side * 24, cy + 5, "− flat side", anchor="start" if side > 0 else "end"))


STRIP_Y = BB_Y + BB_H + 90    # middle of the LED strips
LED_PITCH = 36
PADS = [("gnd", "0V", "white"), ("din", "Din", "green"), ("plus", "+", "red")]   # from the input end inwards
PAD_ZONE = 14 + 2 * P + 22    # room at the input end for the pads


def pad_x(st, k):
    side = -1 if st["towards"] == "left" else 1
    return col_x(st["under"]) + side * P * k


def strip_leads(st):
    """The three leads of a strip, as wires: from the pads at its input end to the breadboard."""
    return [{"from": (pad_x(st, k), STRIP_Y - 14), "to": st[key], "colour": colour}
            for k, (key, _, colour) in enumerate(PADS)]


def svg_strips(out, circuit):
    for st in circuit.get("strips", []):
        side = -1 if st["towards"] == "left" else 1
        x_in = col_x(st["under"]) - side * 14     # the strip's cut end
        length = PAD_ZONE + st["leds"] * LED_PITCH
        x_far = x_in + side * length
        out.append(f'<rect x="{min(x_in, x_far)}" y="{STRIP_Y - 22}" width="{length}" height="44" rx="4" '
                   f'fill="#f7f7f7" stroke="#bbb" stroke-width="1.5"/>')
        # copper pads across the input end
        for k, (_, name, _) in enumerate(PADS):
            px = pad_x(st, k)
            out.append(f'<rect x="{px - 6}" y="{STRIP_Y - 18}" width="12" height="12" fill="#d9a441"/>')
            out.append(f'<text x="{px}" y="{STRIP_Y + 12}" class="tiny2">{name}</text>')
        lit = WIRE_COLOURS.get(st["lit"], st["lit"])
        for i in range(st["leds"]):
            cx = x_in + side * (PAD_ZONE + LED_PITCH * (i + 0.5) - 4)
            if abs(cx - x_in) > length - 6:
                continue
            out.append(f'<circle cx="{cx}" cy="{STRIP_Y}" r="15" fill="{lit}" opacity="0.25"/>')
            out.append(f'<rect x="{cx - 9}" y="{STRIP_Y - 9}" width="18" height="18" rx="2" fill="#fff" '
                       f'stroke="#999"/>')
            out.append(f'<circle cx="{cx}" cy="{STRIP_Y}" r="6" fill="{lit}"/>')
            # an arrow after each LED, the way the data flows
            ax = cx + side * LED_PITCH / 2
            if abs(ax - x_in) < length - 4:
                out.append(f'<polygon points="{ax - side * 3},{STRIP_Y - 15} {ax + side * 3},{STRIP_Y - 12} '
                           f'{ax - side * 3},{STRIP_Y - 9}" fill="#777"/>')
        out.append(label((x_in + x_far) / 2, STRIP_Y + 46, st["label"]))


OLED_SIZE = 254      # a 0.96 inch module is about 27 mm square: 10.6 holes


def oled_box(o):
    """The module's left, top, right and bottom."""
    xs = [col_x(o["first_col"] + k) for k in range(len(o["pins"]))]
    cx = (xs[0] + xs[-1]) / 2
    top = ROW_Y[o["row"]] - 14
    return cx - OLED_SIZE / 2, top, cx + OLED_SIZE / 2, top + OLED_SIZE


def svg_oleds(out, circuit):
    for o in circuit.get("oleds", []):
        x0, y0, x1, y1 = oled_box(o)
        out.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="6" fill="#1f4fa8" '
                   f'stroke="#163a7a" stroke-width="2" opacity="0.97"/>')
        for hx in (x0 + 12, x1 - 12):          # mounting holes
            for hy in (y0 + 12, y1 - 12):
                out.append(f'<circle cx="{hx}" cy="{hy}" r="5" fill="#f2f2ef" stroke="#c9a227" stroke-width="2"/>')
        for k, name in enumerate(o["pins"]):
            px = col_x(o["first_col"] + k)
            py = ROW_Y[o["row"]]
            out.append(f'<rect x="{px - 6}" y="{py - 6}" width="12" height="12" fill="#c9a227"/>')
            out.append(f'<rect x="{px - 2}" y="{py - 2}" width="4" height="4" fill="#555"/>')
            out.append(f'<text x="{px}" y="{py + 22}" class="oledpin">{name}</text>')
        # the screen, showing what the program puts on it
        sx0, sy0, sx1, sy1 = x0 + 10, y0 + 50, x1 - 10, y1 - 40
        out.append(f'<rect x="{sx0}" y="{sy0}" width="{sx1 - sx0}" height="{sy1 - sy0}" fill="#0b0b0b"/>')
        for i, line in enumerate(o.get("screen", [])):
            out.append(f'<text x="{sx0 + 10}" y="{sy0 + 26 + i * 25}" class="screen">{line}</text>')
        out.append(label((x0 + x1) / 2, y1 + 26, o["label"]))


def svg_wires(out, circuit):
    wires = list(circuit["wires"])
    for st in circuit.get("strips", []):
        wires += strip_leads(st)
    for w in wires:
        (x0, y0), (x1, y1) = where(w["from"]), where(w["to"])
        dy = y1 - y0
        bend = max(abs(dy) * 0.5, 30) * (1 if dy >= 0 else -1)
        d = f"M{x0},{y0} C{x0},{y0 + bend} {x1},{y1 - bend} {x1},{y1}"
        colour = WIRE_COLOURS.get(w["colour"], w["colour"])
        out.append(f'<path d="{d}" fill="none" stroke="#333" stroke-width="9" stroke-linecap="round" '
                   f'opacity="0.85"/>')
        out.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="6" stroke-linecap="round"/>')
        for x, y in ((x0, y0), (x1, y1)):
            out.append(f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" rx="2" fill="#222"/>')


def svg_notes(out, circuit):
    y = BB_Y + BB_H + 40
    if circuit.get("strips"):
        y = STRIP_Y + 100
    for o in circuit.get("oleds", []):
        y = max(y, oled_box(o)[3] + 70)
    out.append(f'<text x="{BB_X}" y="{y}" class="head left">The wires</text>')
    for colour, text in circuit["notes"]:
        y += 26
        if colour == "LED":
            # a little LED, flat side on the right: the long leg (+) on the left, the short leg (-) on the right
            cx, cy = BB_X + 17, y - 12
            out.append(f'<line x1="{cx - 5}" y1="{cy}" x2="{cx - 5}" y2="{cy + 30}" stroke="#9a9a9a" stroke-width="2.5"/>')
            out.append(f'<line x1="{cx + 5}" y1="{cy}" x2="{cx + 5}" y2="{cy + 20}" stroke="#9a9a9a" stroke-width="2.5"/>')
            out.append(f'<path d="M{cx + 7},{cy - 7.1} A10,10 0 1 0 {cx + 7},{cy + 7.1} Z" fill="#d93030" '
                       f'stroke="#8a1010" stroke-width="2"/>')
            out.append(f'<text x="{cx - 13}" y="{cy + 30}" class="tiny">+</text>')
            out.append(f'<text x="{cx + 14}" y="{cy + 24}" class="tiny">−</text>')
            out.append(f'<text x="{BB_X + 50}" y="{y}" class="note left">{text}</text>')
            continue
        if colour:
            out.append(f'<line x1="{BB_X}" y1="{y - 5}" x2="{BB_X + 34}" y2="{y - 5}" stroke="#333" '
                       f'stroke-width="9" stroke-linecap="round"/>')
            out.append(f'<line x1="{BB_X}" y1="{y - 5}" x2="{BB_X + 34}" y2="{y - 5}" '
                       f'stroke="{WIRE_COLOURS[colour]}" stroke-width="6" stroke-linecap="round"/>')
        else:
            y -= 6
        out.append(f'<text x="{BB_X + 50}" y="{y}" class="note left">{text}</text>')
    y += 34
    out.append(f'<text x="{BB_X}" y="{y}" class="note left">Shaded strips: each column\'s five holes '
               f'(a–e, or f–j) are joined inside the breadboard.</text>')
    return y


STYLE = """
text { font-family: Segoe UI, Helvetica, Arial, sans-serif; text-anchor: middle; }
.title { font-size: 24px; font-weight: 600; fill: #222; }
.mb { font-size: 16px; fill: #ddd; font-weight: 600; }
.small { font-size: 13px; fill: #aaa; font-weight: 400; }
.pin { font-size: 11px; fill: #ddd; }
.on { fill: #ffd43b; font-weight: 700; }
.num { font-size: 10px; fill: #999; }
.rail { font-size: 18px; font-weight: 700; }
.label { font-size: 14px; fill: #222; font-weight: 600; }
.tiny { font-size: 14px; fill: #222; font-weight: 700; }
.tiny2 { font-size: 10px; fill: #555; }
.oledpin { font-size: 10px; fill: #fff; font-weight: 700; }
.screen { font-family: Consolas, "Courier New", monospace; font-size: 17px; fill: #8fd8ff; text-anchor: start; }
.head { font-size: 17px; font-weight: 600; fill: #222; }
.note { font-size: 14px; fill: #333; }
.left { text-anchor: start; }
.end { text-anchor: end; }
"""


def build_svg(circuit):
    """The whole picture, as SVG text, and its height."""
    strips, used = used_strips(circuit)
    out = [f"<style>{STYLE}</style>", "BACKGROUND",
           f'<text x="{WIDTH / 2}" y="40" class="title">{circuit["title"]}</text>']
    svg_breakout(out)
    svg_microbit(out)
    svg_breadboard(out, strips, used)
    svg_buttons(out, circuit)
    svg_resistors(out, circuit)
    svg_leds(out, circuit)
    svg_strips(out, circuit)
    svg_oleds(out, circuit)
    svg_wires(out, circuit)
    svg_pin_labels(out, circuit)
    height = round(svg_notes(out, circuit) + 40)
    out[1] = f'<rect width="{WIDTH}" height="{height}" fill="#fff"/>'
    out.insert(0, f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
                  f'viewBox="0 0 {WIDTH} {height}">')
    out.append("</svg>")
    return "\n".join(out), height


def find_browser():
    for path in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                 r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                 r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if Path(path).exists():
            return path
    for name in ("msedge", "google-chrome", "chromium", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    return None


def make_png(svg_path, png_path, height):
    browser = find_browser()
    if not browser:
        print("no Edge or Chrome found, so no PNG (the SVG is fine on its own)")
        return
    subprocess.run([browser, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={WIDTH},{height}", f"--screenshot={png_path}", svg_path.as_uri()],
                   check=True, capture_output=True)
    print(f"wrote {png_path}")


def main():
    OUT_DIR.mkdir(exist_ok=True)
    for name, circuit in DIAGRAMS.items():
        svg, height = build_svg(circuit)
        svg_path = OUT_DIR / f"{name}.svg"
        svg_path.write_text(svg, encoding="utf-8", newline="\n")
        print(f"wrote {svg_path}")
        make_png(svg_path, OUT_DIR / f"{name}.png", height)


if __name__ == "__main__":
    main()
