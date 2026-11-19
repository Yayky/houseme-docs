#!/usr/bin/env python3
"""Generate the bench wiring diagram: one ESP32 DevKit and one of every part, on a breadboard.

    python3 gen_bench.py                      # writes bench_wiring.svg, checks the routing
    rsvg-convert -w 4000 -b white bench_wiring.svg -o bench_wiring.png

Every GPIO here is the same GPIO the part uses in the final model (housing_wiring.kicad_sch),
so code tested on the bench runs unchanged on the room, common-area and entrance nodes.

Layout: the ESP32 sits in the middle. Plain GPIO parts are on its left, SPI/UART parts on its right,
each lined up with the pins it uses. The I2C and 1-Wire parts sit under the breadboard, which
carries the rails and the shared buses. Every wire is drawn square-cornered in its own lane, and
the script refuses to write the file if two wires overlap, a wire runs through a part, or a wire
ends on top of another one.
"""
import os
import sys
from html import escape

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 4000, 2350

C = {  # wire colours
    "3V3": "#d62828", "5V": "#f77f00", "GND": "#222222", "SDA": "#1d6fd6", "SCL": "#d4a800",
    "1W": "#8e44ad", "SPI": "#2a9d8f", "UART": "#e056a0", "LED": "#6b8e23", "SIG": "#0aa3c2",
    "PV": "#b5651d",
}

svg = []
def add(s): svg.append(s)
def text(x, y, s, size=14, anchor="start", weight="normal", fill="#1b1b1b"):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
        f'fill="{fill}" font-family="Helvetica, Arial, sans-serif">{escape(s)}</text>')

# ---------------------------------------------------------------- breadboard
BX, BY, PITCH, NCOL, BH = 110, 1500, 22, 130, 400
def colx(c): return BX + 20 + c * PITCH
ROWS = {"T+": BY + 18, "T-": BY + 40,
        "a": BY + 80, "b": BY + 104, "c": BY + 128, "d": BY + 152, "e": BY + 176,
        "f": BY + 224, "g": BY + 248, "h": BY + 272, "i": BY + 296, "j": BY + 320,
        "B+": BY + 360, "B-": BY + 382}
RAILS = ("T+", "T-", "B+", "B-")
TRENCH = BY + 200
def hole(c, r): return (colx(c), ROWS[r])
def mid(r1, r2): return (ROWS[r1] + ROWS[r2]) / 2
RAIL_NAME = {"T+": "3V3", "T-": "GND", "B+": "3V3", "B-": "GND"}

def breadboard():
    x1, x2 = BX, colx(NCOL - 1) + 20
    add(f'<rect x="{x1}" y="{BY}" width="{x2 - x1}" height="{BH}" rx="8" fill="#f4f1ea" stroke="#bdb6a6" stroke-width="2"/>')
    add(f'<rect x="{x1}" y="{TRENCH - 12}" width="{x2 - x1}" height="24" fill="#e2ddd0"/>')
    for r in RAILS:
        y = ROWS[r]
        col = C["3V3"] if r.endswith("+") else "#1d4ed8"
        ly = y - 11 if r.endswith("+") else y + 11
        add(f'<line x1="{x1 + 14}" y1="{ly}" x2="{x2 - 14}" y2="{ly}" stroke="{col}" stroke-width="2"/>')
        text(x1 - 8, y + 5, RAIL_NAME[r], 13, "end", "bold", col)
        text(x2 + 8, y + 5, RAIL_NAME[r], 13, "start", "bold", col)
    for c in range(NCOL):
        for r, y in ROWS.items():
            if r in RAILS and c % 6 == 5:
                continue
            add(f'<rect x="{colx(c) - 3.5}" y="{y - 3.5}" width="7" height="7" rx="1.5" fill="#57534e" opacity="0.5"/>')
        if c % 10 == 0:
            text(colx(c), BY + 64, str(c), 10, "middle", fill="#8a8478")
    for r in "abcdefghij":
        text(x1 + 6, ROWS[r] + 4, r, 10, "start", fill="#8a8478")

# ------------------------------------------------------------------- modules
MODS = {}
STATUS = {"have": ("#2b8a3e", "HAVE"), "arriving": ("#e67700", "ARRIVING"), "borrow": ("#1c7ed6", "BORROW")}
PP = 44   # pin pitch on the side-header modules and on the ESP32
class Mod:
    """side: R/L = header on the right/left edge, T = header on the top edge (pin_x gives the x of each pin)."""
    def __init__(self, key, title, x, y, w, h, pins, side, pcb, status="have", pin_x=None, terms=None,
                 badge="below-left"):
        self.key, self.title, self.x, self.y, self.w, self.h = key, title, x, y, w, h
        self.pins, self.side, self.pcb, self.status = pins, side, pcb, status
        self.pin_x, self.terms, self.badge = pin_x, terms or {}, badge
        MODS[key] = self
    def pin(self, name):
        if name in self.terms:
            return (self.terms[name], self.y + self.h + 14)
        i = self.pins.index(name)
        if self.side == "R":
            return (self.x + self.w + 16, self.y + PP * (i + 1))
        if self.side == "L":
            return (self.x - 16, self.y + PP * (i + 1))
        return (self.pin_x[i], self.y - 14)
    def draw(self):
        add(f'<rect x="{self.x}" y="{self.y}" width="{self.w}" height="{self.h}" rx="6" fill="{self.pcb}" '
            f'stroke="#0b0b0b" stroke-width="1.5"/>')
        lines = self.title.split("\n")
        ty = self.y + self.h / 2 - (len(lines) - 1) * 9 + 5
        if self.side == "T":
            ty += 8
        for i, t in enumerate(lines):
            text(self.x + self.w / 2, ty + i * 18, t, 16 if i == 0 else 12.5, "middle",
                 "bold" if i == 0 else "normal", "#ffffff")
        col, lab = STATUS[self.status]
        bw = len(lab) * 8 + 12
        bx = self.x if "left" in self.badge else self.x + self.w - bw
        by = self.y + self.h + 4 if "below" in self.badge else self.y - 21
        add(f'<rect x="{bx}" y="{by}" width="{bw}" height="17" rx="3" fill="{col}"/>')
        text(bx + 6, by + 13, lab, 11, "start", "bold", "#ffffff")
        for p in self.pins:
            px, py = self.pin(p)
            if self.side == "R":
                add(f'<line x1="{self.x + self.w}" y1="{py}" x2="{px}" y2="{py}" stroke="#adb5bd" stroke-width="3"/>')
                text(self.x + self.w - 7, py + 4, p, 12, "end", "bold", "#ffffff")
            elif self.side == "L":
                add(f'<line x1="{self.x}" y1="{py}" x2="{px}" y2="{py}" stroke="#adb5bd" stroke-width="3"/>')
                text(self.x + 7, py + 4, p, 12, "start", "bold", "#ffffff")
            else:
                add(f'<line x1="{px}" y1="{self.y}" x2="{px}" y2="{py}" stroke="#adb5bd" stroke-width="3"/>')
                text(px, self.y + 16, p, 12, "middle", "bold", "#ffffff")
        if self.terms:   # screw terminal block on the bottom edge
            xs = sorted(self.terms.values())
            add(f'<rect x="{xs[0] - 22}" y="{self.y + self.h - 26}" width="{xs[-1] - xs[0] + 44}" height="26" '
                f'rx="3" fill="#2f9e44" stroke="#0b0b0b"/>')
            for name, tx in self.terms.items():
                add(f'<line x1="{tx}" y1="{self.y + self.h}" x2="{tx}" y2="{self.y + self.h + 14}" stroke="#adb5bd" stroke-width="3"/>')
                text(tx, self.y + self.h - 9, name, 11, "middle", "bold", "#ffffff")

# ------------------------------------------------------------------- ESP32
EX, EY, EW = 1500, 330, 300
EH = 932
LEFT = ["3V3", "EN", "VP/36", "VN/39", "34", "35", "32", "33", "25", "26", "27", "14", "12", "GND",
        "13", "D2", "D3", "CMD", "5V"]
RIGHT = ["GND", "23", "22", "TX0", "RX0", "21", "GND ", "19", "18", "5", "17", "16", "4", "0", "2",
         "15", "D1", "D0", "CLK"]
USED = {"3V3", "GND", "5V", "34", "35", "32", "33", "25", "26", "27", "14",
        "23", "22", "21", "19", "18", "5", "17", "16", "4"}
def row(i): return EY + 70 + i * PP
LT, RT = EX - 16, EX + EW + 16          # pin tips
def E(name):
    if name in LEFT:
        return (LT, row(LEFT.index(name)))
    return (RT, row(RIGHT.index(name)))
def draw_esp():
    add(f'<rect x="{EX}" y="{EY}" width="{EW}" height="{EH}" rx="8" fill="#1e1e1e" stroke="#000" stroke-width="2"/>')
    add(f'<rect x="{EX + 95}" y="{EY - 40}" width="{EW - 190}" height="150" rx="4" fill="#b8bcc2" stroke="#6c757d"/>')
    text(EX + EW / 2, EY + 10, "WROOM-32", 13, "middle", "bold", "#343a40")
    cy = EY + 300
    text(EX + EW / 2, cy, "ESP32 DevKit", 22, "middle", "bold", "#ffffff")
    text(EX + EW / 2, cy + 26, "(Aura: ESP32 WiFi en", 13, "middle", fill="#ced4da")
    text(EX + EW / 2, cy + 44, "Bluetooth Board - CP2102)", 13, "middle", fill="#ced4da")
    col, lab = STATUS["borrow"]
    add(f'<rect x="{EX + EW / 2 - 40}" y="{cy + 58}" width="80" height="17" rx="3" fill="{col}"/>')
    text(EX + EW / 2, cy + 71, lab, 11, "middle", "bold", "#ffffff")
    add(f'<rect x="{EX + EW / 2 - 28}" y="{EY + EH - 6}" width="56" height="34" rx="4" fill="#adb5bd" stroke="#495057"/>')
    text(EX + EW / 2, EY + EH + 50, "USB to laptop: powers the bench", 13, "middle", fill="#495057")
    for name in LEFT + RIGHT:
        px, py = E(name) if name != "GND " else (RT, row(RIGHT.index("GND ")))
        left = px < EX
        used = name.strip() in USED and name != "GND " and not (name == "GND" and not left)
        edge = EX if left else EX + EW
        add(f'<line x1="{edge}" y1="{py}" x2="{px}" y2="{py}" stroke="{"#ced4da" if used else "#6c757d"}" stroke-width="3"/>')
        add(f'<circle cx="{px}" cy="{py}" r="4" fill="{"#f8f9fa" if used else "#6c757d"}" stroke="#000"/>')
        lab = name.strip()
        lab = "GPIO" + lab if lab.isdigit() else lab
        text(edge + 10 if left else edge - 10, py + 4, lab, 13, "start" if left else "end",
             "bold" if used else "normal", "#ffffff" if used else "#868e96")

# -------------------------------------------------------------------- wires
WIRES = []
def wire(color, frm, to, start, *moves, end=None):
    """Orthogonal wire: start point, then ('h', x) / ('v', y) moves; `end` is checked, not added."""
    pts = [start]
    for kind, v in moves:
        x, y = pts[-1]
        pts.append((v, y) if kind == "h" else (x, v))
    if end is not None:
        assert abs(pts[-1][0] - end[0]) < 0.01 and abs(pts[-1][1] - end[1]) < 0.01, (frm, pts[-1], end)
    WIRES.append({"pts": pts, "color": color, "frm": frm, "to": to})
def h(x): return ("h", x)
def v(y): return ("v", y)

def path_d(pts, r=9):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l1 = abs(x1 - x0) + abs(y1 - y0); l2 = abs(x2 - x1) + abs(y2 - y1)
        rr = min(r, l1 / 2, l2 / 2)
        ax = x1 - (x1 - x0) / l1 * rr if l1 else x1; ay = y1 - (y1 - y0) / l1 * rr if l1 else y1
        bx = x1 + (x2 - x1) / l2 * rr if l2 else x1; by = y1 + (y2 - y1) / l2 * rr if l2 else y1
        d += f" L{ax:.1f},{ay:.1f} Q{x1:.1f},{y1:.1f} {bx:.1f},{by:.1f}"
    d += f" L{pts[-1][0]:.1f},{pts[-1][1]:.1f}"
    return d

def resistor(h1, h2, label, lx=0, ly=-12):
    (x1, y1), (x2, y2) = h1, h2
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#868e96" stroke-width="2.5"/>')
    for x, y in (h1, h2):
        add(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#868e96"/>')
    import math
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    add(f'<rect x="{mx - 16}" y="{my - 6}" width="32" height="12" rx="5" fill="#e8d5b0" stroke="#7a6a4f" '
        f'transform="rotate({ang:.1f} {mx} {my})"/>')
    text(mx + lx, my + ly, label, 12, "middle", "bold", "#5c4b2e")

# =============================================================== the parts
# left of the ESP32: plain GPIO parts, header on the right edge, in a staircase so each power
# wire drops to the breadboard on the outside of the parts below it
Mod("leak", "Water level sensor\n= leak probe", 110, 360, 210, 176, ["S", "+", "-"], "R", "#c92a2a", "borrow")
Mod("pir", "HC-SR501\nPIR motion\n5 V supply", 400, 600, 210, 176, ["VCC", "OUT", "GND"], "R", "#2b8a3e", "borrow")
Mod("bz", "KY-012\nactive buzzer", 690, 820, 210, 176, ["S", "+", "-"], "R", "#1e1e1e", "have")
Mod("led", "KY-016\nRGB LED = light", 1010, 1040, 210, 220, ["-", "R", "G", "B"], "R", "#1e1e1e", "borrow")
# right of the ESP32: header on the left edge (modules drawn rotated, pin order kept)
Mod("rc", "RC522\ncard reader\n3.3 V ONLY", 2396, 700, 220, 396,
    ["3.3V", "RST", "GND", "IRQ", "MISO", "MOSI", "SCK", "SDA"], "L", "#1864ab", "have")
Mod("co2", "MH-Z19\nCO2, UART\n5 V supply", 2076, 1110, 200, 220, ["RX", "TX", "GND", "Vin"], "L", "#495057", "borrow")
# under the breadboard: bus parts, header on the top edge, pins on breadboard columns
LY, LHT = 1990, 110
Mod("ds", "DS18B20\nwaterproof probe", 1054, LY, 176, LHT, ["VDD", "DQ", "GND"], "T", "#343a40", "have",
    [colx(44), colx(46), colx(48)])
Mod("ky1", "KY-001\nDS18B20 module", 1274, LY, 176, LHT, ["-", "+", "S"], "T", "#1e1e1e", "arriving",
    [colx(54), colx(56), colx(58)])
Mod("bme", "BME280\nair temp, RH, pressure", 1846, LY, 220, LHT, ["VIN", "GND", "SCL", "SDA"], "T", "#5f3dc4",
    "have", [colx(80), colx(82), colx(84), colx(86)])
Mod("tsl", "TSL2561 (Grove)\nlight level", 2110, LY, 220, LHT, ["GND", "VCC", "SDA", "SCL"], "T", "#2f9e44",
    "have", [colx(92), colx(94), colx(96), colx(98)])
Mod("ina", "INA226 20A\ncurrent + voltage", 2418, LY, 220, LHT, ["VCC", "GND", "SCL", "SDA"], "T", "#c92a2a",
    "arriving", [colx(106), colx(108), colx(110), colx(112)], {"IN+": 2462, "OUT+": 2528}, "below-right")
Mod("pv", "Solar panel\n0.5 W, 5.5 V", 2390, 2185, 200, 90, ["-", "+"], "T", "#1b2a49", "have", [2418, 2462],
    badge="below-right")
def P(key, pin): return MODS[key].pin(pin)

# ------------------------------------------------------------- the wires
# ESP32 power and the rail bridges
wire(C["3V3"], "ESP32 3V3", "top 3V3 rail, column 0", E("3V3"), h(1466), v(320), h(60), v(1470), h(colx(0)),
     v(ROWS["T+"]), end=hole(0, "T+"))
wire(C["GND"], "ESP32 GND", "top GND rail, column 60", E("GND"), h(colx(60)), v(ROWS["T-"]), end=hole(60, "T-"))
wire(C["5V"], "ESP32 5V (USB)", "column 61 row a (5V, top half)", E("5V"), h(colx(61)), v(ROWS["a"]),
     end=hole(61, "a"))
wire(C["3V3"], "top 3V3 rail, column 2", "bottom 3V3 rail (bridge)", hole(2, "T+"), v(ROWS["B+"]))
wire(C["GND"], "top GND rail, column 3", "bottom GND rail (bridge)", hole(3, "T-"), v(ROWS["B-"]))
# left side
wire(C["SIG"], "Leak S", "ESP32 GPIO34 (ADC)", P("leak", "S"), h(1394), v(row(4)), h(LT), end=E("34"))
wire(C["SIG"], "Leak +", "ESP32 GPIO32 (power while reading)", P("leak", "+"), h(1374), v(row(6)), h(LT),
     end=E("32"))
wire(C["GND"], "Leak -", "top GND rail, column 10", P("leak", "-"), h(colx(10)), v(ROWS["T-"]))
wire(C["5V"], "HC-SR501 VCC", "column 61 row b (5V)", P("pir", "VCC"), h(640), v(580), h(colx(11)),
     v(ROWS["b"]), h(colx(61)), end=hole(61, "b"))
wire(C["SIG"], "HC-SR501 OUT", "ESP32 GPIO35", P("pir", "OUT"), h(1270), v(row(5)), h(LT), end=E("35"))
wire(C["GND"], "HC-SR501 GND", "top GND rail, column 24", P("pir", "GND"), h(colx(24)), v(ROWS["T-"]))
wire(C["SIG"], "KY-012 S", "ESP32 GPIO33", P("bz", "S"), h(1290), v(row(7)), h(LT), end=E("33"))
wire(C["3V3"], "KY-012 middle (+)", "top 3V3 rail, column 38", P("bz", "+"), h(colx(38)), v(ROWS["T+"]))
wire(C["GND"], "KY-012 -", "top GND rail, column 37", P("bz", "-"), h(colx(37)), v(ROWS["T-"]))
wire(C["GND"], "KY-016 -", "top GND rail, column 39", P("led", "-"), h(1250), v(1020), h(colx(39)), v(ROWS["T-"]))
wire(C["LED"], "KY-016 R", "ESP32 GPIO25", P("led", "R"), h(1310), v(row(8)), h(LT), end=E("25"))
wire(C["LED"], "KY-016 G", "ESP32 GPIO26", P("led", "G"), h(1330), v(row(9)), h(LT), end=E("26"))
wire(C["LED"], "KY-016 B", "ESP32 GPIO27", P("led", "B"), h(1350), v(row(10)), h(LT), end=E("27"))
# right side: RC522
wire(C["3V3"], "RC522 3.3V", "top 3V3 rail, column 114 (never 5V)", P("rc", "3.3V"), h(2368), v(688),
     h(colx(114)), v(ROWS["T+"]))
wire(C["SPI"], "RC522 RST", "ESP32 GPIO14 (under the ESP32)", P("rc", "RST"), h(2354), v(676), h(2660), v(1420),
     h(1416), v(row(11)), h(LT), end=E("14"))
wire(C["GND"], "RC522 GND", "top GND rail, column 116", P("rc", "GND"), h(2340), v(664), h(colx(116)),
     v(ROWS["T-"]))
wire(C["SPI"], "RC522 MISO", "ESP32 GPIO19", P("rc", "MISO"), h(1954), v(row(7)), h(RT), end=E("19"))
wire(C["SPI"], "RC522 MOSI", "ESP32 GPIO23", P("rc", "MOSI"), h(1976), v(row(1)), h(RT), end=E("23"))
wire(C["SPI"], "RC522 SCK", "ESP32 GPIO18", P("rc", "SCK"), h(1932), v(row(8)), h(RT), end=E("18"))
wire(C["SPI"], "RC522 SDA (SS)", "ESP32 GPIO5", P("rc", "SDA"), h(1912), v(row(9)), h(RT), end=E("5"))
# right side: MH-Z19
wire(C["UART"], "MH-Z19 RX", "ESP32 GPIO17 (TX2)", P("co2", "RX"), h(1890), v(row(10)), h(RT), end=E("17"))
wire(C["UART"], "MH-Z19 TX", "ESP32 GPIO16 (RX2)", P("co2", "TX"), h(1870), v(row(11)), h(RT), end=E("16"))
wire(C["GND"], "MH-Z19 GND", "top GND rail, column 86", P("co2", "GND"), h(colx(86)), v(ROWS["T-"]))
wire(C["5V"], "MH-Z19 Vin", "column 61 row c (5V)", P("co2", "Vin"), h(colx(87)), v(ROWS["c"]), h(colx(61)),
     end=hole(61, "c"))
# ESP32 onto the buses
wire(C["SCL"], "ESP32 GPIO22", "SCL bus: column 118 row f", E("22"), h(colx(118)), v(ROWS["f"]), end=hole(118, "f"))
wire(C["SDA"], "ESP32 GPIO21", "SDA bus: column 117 row f", E("21"), h(colx(117)), v(ROWS["f"]), end=hole(117, "f"))
wire(C["1W"], "ESP32 GPIO4", "1-Wire bus: column 40 row f (along the gap)", E("4"), h(colx(78)), v(TRENCH),
     h(colx(40)), v(ROWS["f"]), end=hole(40, "f"))
# under the board: 1-Wire
wire(C["3V3"], "DS18B20 red (VDD)", "bottom 3V3 rail, column 44", P("ds", "VDD"), v(ROWS["B+"]))
wire(C["1W"], "DS18B20 yellow (DQ)", "1-Wire bus: column 40 row h", P("ds", "DQ"), v(ROWS["h"]), h(colx(40)),
     end=hole(40, "h"))
wire(C["GND"], "DS18B20 black (GND)", "bottom GND rail, column 48", P("ds", "GND"), v(ROWS["B-"]))
wire(C["GND"], "KY-001 -", "bottom GND rail, column 54", P("ky1", "-"), v(ROWS["B-"]))
wire(C["3V3"], "KY-001 middle (+)", "bottom 3V3 rail, column 56", P("ky1", "+"), v(ROWS["B+"]))
wire(C["1W"], "KY-001 S", "1-Wire bus: column 40 row g", P("ky1", "S"), v(ROWS["g"]), h(colx(40)), end=hole(40, "g"))
# under the board: I2C
wire(C["3V3"], "BME280 VIN", "bottom 3V3 rail, column 80", P("bme", "VIN"), v(ROWS["B+"]))
wire(C["GND"], "BME280 GND", "bottom GND rail, column 82", P("bme", "GND"), v(ROWS["B-"]))
wire(C["SCL"], "BME280 SCL", "SCL bus: column 118 row g", P("bme", "SCL"), v(mid("f", "g")), h(colx(118)),
     v(ROWS["g"]), end=hole(118, "g"))
wire(C["SDA"], "BME280 SDA", "SDA bus: column 117 row g", P("bme", "SDA"), v(ROWS["g"]), h(colx(117)),
     end=hole(117, "g"))
wire(C["GND"], "TSL2561 GND", "bottom GND rail, column 92", P("tsl", "GND"), v(ROWS["B-"]))
wire(C["3V3"], "TSL2561 VCC", "bottom 3V3 rail, column 94", P("tsl", "VCC"), v(ROWS["B+"]))
wire(C["SDA"], "TSL2561 SDA", "SDA bus: column 117 row h", P("tsl", "SDA"), v(ROWS["h"]), h(colx(117)),
     end=hole(117, "h"))
wire(C["SCL"], "TSL2561 SCL", "SCL bus: column 118 row i", P("tsl", "SCL"), v(ROWS["i"]), h(colx(118)),
     end=hole(118, "i"))
wire(C["3V3"], "INA226 VCC", "bottom 3V3 rail, column 106", P("ina", "VCC"), v(ROWS["B+"]))
wire(C["GND"], "INA226 GND", "bottom GND rail, column 108", P("ina", "GND"), v(ROWS["B-"]))
wire(C["SCL"], "INA226 SCL", "SCL bus: column 118 row j", P("ina", "SCL"), v(mid("i", "j")), h(colx(118)),
     v(ROWS["j"]), end=hole(118, "j"))
wire(C["SDA"], "INA226 SDA", "SDA bus: column 117 row j", P("ina", "SDA"), v(ROWS["j"]), h(colx(117)),
     end=hole(117, "j"))
wire(C["PV"], "Solar +", "INA226 IN+ terminal", P("pv", "+"), v(P("ina", "IN+")[1]), end=P("ina", "IN+"))
wire(C["GND"], "Solar -", "bottom GND rail, column 102", P("pv", "-"), v(2150), h(colx(102)), v(ROWS["B-"]))
wire(C["PV"], "INA226 OUT+ terminal", "column 120 row j (330 ohm test load to GND)", P("ina", "OUT+"), v(2138),
     h(colx(120)), v(ROWS["j"]), end=hole(120, "j"))

RESISTORS = [(hole(40, "j"), hole(43, "B+"), "4.7k", -50, 6), (hole(120, "h"), hole(122, "B-"), "330", 40, 4)]

# ------------------------------------------------------------------ checks
def check():
    """Overlapping wires, wires through parts, and wire ends sitting on another wire are errors."""
    errs, crossings = [], 0
    segs = []
    for wi, w in enumerate(WIRES):
        for a, b in zip(w["pts"], w["pts"][1:]):
            if a != b:
                segs.append((wi, a, b))
    def on_seg(p, a, b, eps=0.5):
        return (min(a[0], b[0]) - eps <= p[0] <= max(a[0], b[0]) + eps and
                min(a[1], b[1]) - eps <= p[1] <= max(a[1], b[1]) + eps and
                (abs(a[0] - b[0]) < eps and abs(p[0] - a[0]) < eps or abs(a[1] - b[1]) < eps and abs(p[1] - a[1]) < eps))
    for i in range(len(segs)):
        wi, a, b = segs[i]
        for j in range(i + 1, len(segs)):
            wj, c, d = segs[j]
            if wi == wj:
                continue
            ah, ch = a[1] == b[1], c[1] == d[1]
            if ah == ch:   # parallel: must not overlap, and keep 8 px apart where they run side by side
                k = 0 if ah else 1      # coordinate along the run
                lo = max(min(a[k], b[k]), min(c[k], d[k]))
                hi = min(max(a[k], b[k]), max(c[k], d[k]))
                gap = abs(a[1 - k] - c[1 - k])
                if hi - lo > 0.5 and gap < 8:
                    errs.append(f"parallel {gap:.0f}px: {WIRES[wi]['frm']} / {WIRES[wj]['frm']}")
                continue
            hs, vs = ((a, b), (c, d)) if ah else ((c, d), (a, b))
            y, x = hs[0][1], vs[0][0]
            inx = min(hs[0][0], hs[1][0]) < x < max(hs[0][0], hs[1][0])
            iny = min(vs[0][1], vs[1][1]) < y < max(vs[0][1], vs[1][1])
            if inx and iny:
                crossings += 1
    for wi, w in enumerate(WIRES):       # a wire end lying on another wire looks like a joint
        for p in (w["pts"][0], w["pts"][-1]):
            for wj, a, b in segs:
                if wj != wi and on_seg(p, a, b, 6):
                    errs.append(f"end of {w['frm']} touches {WIRES[wj]['frm']}")
    boxes = [(m.title.split(chr(10))[0], m.x, m.y, m.x + m.w, m.y + m.h) for m in MODS.values()]
    boxes.append(("ESP32", EX, EY, EX + EW, EY + EH))
    for wi, a, b in segs:
        for name, x1, y1, x2, y2 in boxes:
            if (max(a[0], b[0]) > x1 + 1 and min(a[0], b[0]) < x2 - 1 and
                    max(a[1], b[1]) > y1 + 1 and min(a[1], b[1]) < y2 - 1):
                errs.append(f"{WIRES[wi]['frm']} runs through {name}")
    return errs, crossings

errs, crossings = check()
if errs:
    print("\n".join(sorted(set(errs))))
    sys.exit(1)

# ------------------------------------------------------------------ render
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
svg.insert(0, svg.pop())
add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
text(40, 56, "HouseMe! - bench wiring (one of every part)", 34, weight="bold")
text(40, 88, "Same GPIO for every part as on the final model, so test code carries over unchanged. "
     "Final sheet: housing_wiring.pdf. Generated by electronics/gen_bench.py.", 16, fill="#495057")
add('<rect x="40" y="130" width="440" height="120" rx="8" fill="#f1f3f5" stroke="#adb5bd" stroke-dasharray="6 4"/>')
text(56, 158, "ESP32-CAM - not on this bench", 16, weight="bold")
for i, t in enumerate(["Test it on its own USB adapter (ESP32-CAM-MB or",
                       "USB-serial). It shares no pins with this board; in the",
                       "final model it only takes 5V and GND from the rail."]):
    text(56, 182 + i * 20, t, 13, fill="#495057")
breadboard()
for w in WIRES:   # white halo first, so a wire that crosses another shows a clear gap
    add(f'<path d="{path_d(w["pts"])}" fill="none" stroke="#ffffff" stroke-width="10" stroke-linecap="round" '
        f'stroke-linejoin="round"/>')
    add(f'<path d="{path_d(w["pts"])}" fill="none" stroke="{w["color"]}" stroke-width="4.5" stroke-linecap="round" '
        f'stroke-linejoin="round"/>')
for a, b, lab, lx, ly in RESISTORS:
    resistor(a, b, lab, lx, ly)
draw_esp()
for m in MODS.values():
    m.draw()
for w in WIRES:
    for x, y in (w["pts"][0], w["pts"][-1]):
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{w["color"]}" stroke="#000" stroke-width="1"/>')
# bus labels under the board
for x, lab, col in ((colx(40), "1-Wire bus", C["1W"]), (colx(117) + 11, "SDA | SCL", C["SDA"]),
                    (colx(61) + 12, "5V", C["5V"])):
    yy = BY + BH + 18 if lab != "5V" else ROWS["a"] - 8
    text(x, yy, lab, 12, "middle" if lab != "5V" else "start", "bold", col)
text(BX, H - 24, "Breadboard: both rail pairs are 3V3 (+) and GND (-), joined by the two bridge wires at the left end. "
     "5V exists only in column 61, top half (ESP32 5V, HC-SR501, MH-Z19). Each numbered column a-e or f-j is one "
     "connection: column 40 = 1-Wire, 117 = SDA, 118 = SCL, 120 = solar test load.", 15, fill="#57534e")

# wire list
TX = 3060
add(f'<rect x="{TX - 20}" y="110" width="{W - TX}" height="{H - 160}" fill="#f8f9fa" stroke="#dee2e6"/>')
text(TX, 144, f"Wire list ({len(WIRES)} jumpers)", 22, weight="bold")
y = 174
for w in WIRES:
    add(f'<rect x="{TX}" y="{y - 10}" width="24" height="9" rx="2" fill="{w["color"]}"/>')
    text(TX + 32, y, f"{w['frm']}  ->  {w['to']}", 13)
    y += 20.5
y += 18
for t, b in (("Before power-on", True),
             ("1. RC522 on 3V3 only. 5V destroys it.", False),
             ("2. Fit both bridge wires: the parts under the board take", False),
             ("   3V3 and GND from the bottom rails.", False),
             ("3. Only one 4.7k on the 1-Wire bus. Leave the breadboard", False),
             ("   one out once the KY-001 (own 4.7k) is fitted.", False),
             ("4. i2cscan should show 0x29, 0x40 and 0x76.", False),
             ("   BME280 at 0x77? Tie its SDO pin to GND.", False),
             ("5. Buzzer: S to 3V3 by hand first. Steady tone = active", False),
             ("   (KY-012). A click only = passive.", False),
             ("6. 4.7k: none in the S3 tech kit - use two 10k in", False),
             ("   parallel (= 5k), which works on a bench.", False)):
    text(TX, y, t, 15 if b else 13, weight="bold" if b else "normal")
    y += 22 if b else 19
add('</svg>')
open(os.path.join(OUT, "bench_wiring.svg"), "w").write("\n".join(svg))
print(f"{len(WIRES)} wires, {len(MODS)} modules, {crossings} crossings, 0 overlaps")
