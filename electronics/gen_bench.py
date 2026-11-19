#!/usr/bin/env python3
"""Generate the bench wiring diagram: one ESP32 DevKit and one of every part, on a breadboard.

    python3 gen_bench.py                      # writes bench_wiring.svg
    rsvg-convert -w 2600 -b white bench_wiring.svg -o bench_wiring.png

Every GPIO here is the same GPIO the part uses in the final model (housing_wiring.kicad_sch),
so code tested on the bench runs unchanged on the room, common-area and entrance nodes.
The breadboard carries only the power rails and the shared buses (I2C, 1-Wire). Every other
signal is a female-female jumper straight from the module pin to the ESP32 pin.
"""
import os
from html import escape

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 2700, 1480

C = {  # wire colours
    "3V3": "#d62828", "5V": "#f77f00", "GND": "#222222", "SDA": "#1d6fd6", "SCL": "#e9c400",
    "1W": "#8e44ad", "SPI": "#2a9d8f", "UART": "#e056a0", "LED": "#6b8e23", "SIG": "#0aa3c2",
    "PV": "#b5651d",
}

svg = []
def add(s): svg.append(s)
def text(x, y, s, size=14, anchor="start", weight="normal", fill="#1b1b1b", family="Helvetica, Arial, sans-serif"):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
        f'fill="{fill}" font-family="{family}">{escape(s)}</text>')

# ---------------------------------------------------------------- breadboard
BX, BY, PITCH = 110, 1000, 20
NCOL = 96
def colx(c): return BX + 20 + c * PITCH
ROWS = {"T+": BY + 18, "T-": BY + 38,
        "a": BY + 78, "b": BY + 98, "c": BY + 118, "d": BY + 138, "e": BY + 158,
        "f": BY + 198, "g": BY + 218, "h": BY + 238, "i": BY + 258, "j": BY + 278,
        "B+": BY + 318, "B-": BY + 338}
def hole(c, r): return (colx(c), ROWS[r])

def breadboard():
    x1, x2 = BX, colx(NCOL - 1) + 20
    add(f'<rect x="{x1}" y="{BY}" width="{x2 - x1}" height="356" rx="8" fill="#f4f1ea" stroke="#bdb6a6" stroke-width="2"/>')
    add(f'<rect x="{x1}" y="{BY + 172}" width="{x2 - x1}" height="12" fill="#e2ddd0"/>')
    for r, col, lab in (("T+", C["3V3"], "3V3"), ("T-", "#1d4ed8", "GND"),
                        ("B+", C["5V"], "5V"), ("B-", "#1d4ed8", "GND")):
        y = ROWS[r]
        add(f'<line x1="{x1 + 14}" y1="{y + (-9 if r.endswith("+") else 9)}" x2="{x2 - 14}" '
            f'y2="{y + (-9 if r.endswith("+") else 9)}" stroke="{col}" stroke-width="2"/>')
        text(x1 - 8, y + 5, lab, 13, "end", "bold", col)
        text(x2 + 8, y + 5, lab, 13, "start", "bold", col)
    for c in range(NCOL):
        for r, y in ROWS.items():
            if r in ("T+", "T-", "B+", "B-") and c % 6 == 5:
                continue
            add(f'<rect x="{colx(c) - 3.5}" y="{y - 3.5}" width="7" height="7" rx="1.5" fill="#57534e" opacity="0.55"/>')
    for r in "abcdefghij":
        text(x1 + 8, ROWS[r] + 4, r, 10, "start", fill="#8a8478")
    text(x1, BY + 380, "Breadboard: top rails = 3V3 and GND, bottom rails = 5V and GND. Each numbered column a-e is one "
         "connection; that is how the I2C and 1-Wire buses are shared.", 14, fill="#57534e")

# ------------------------------------------------------------------- modules
MODS = {}
STATUS = {"have": ("#2b8a3e", "HAVE"), "arriving": ("#e67700", "ARRIVING"), "borrow": ("#1c7ed6", "BORROW")}
class Mod:
    def __init__(self, key, title, x, y, w, h, pins, side, pcb="#1f3d7a", status="have", note=""):
        self.key, self.title, self.x, self.y, self.w, self.h = key, title, x, y, w, h
        self.pins, self.side, self.pcb, self.status, self.note = pins, side, pcb, status, note
        MODS[key] = self
    def pin(self, name):
        i = self.pins.index(name)
        n = len(self.pins)
        if self.side == "B":
            step = self.w / (n + 1)
            return (self.x + step * (i + 1), self.y + self.h + 14), (0, 1)
        step = self.h / (n + 1)
        return (self.x + self.w + 14, self.y + step * (i + 1)), (1, 0)
    def draw(self):
        add(f'<rect x="{self.x}" y="{self.y}" width="{self.w}" height="{self.h}" rx="6" fill="{self.pcb}" '
            f'stroke="#0b0b0b" stroke-width="1.5"/>')
        lines = self.title.split("\n")
        for i, t in enumerate(lines):
            text(self.x + self.w / 2, self.y + 22 + i * 17, t, 15 if i == 0 else 12, "middle",
                 "bold" if i == 0 else "normal", "#ffffff")
        col, lab = STATUS[self.status]
        add(f'<rect x="{self.x}" y="{self.y - 20}" width="{len(lab) * 8 + 12}" height="17" rx="3" fill="{col}"/>')
        text(self.x + 6, self.y - 7, lab, 11, "start", "bold", "#ffffff")
        if self.note:
            text(self.x + len(lab) * 8 + 18, self.y - 7, self.note, 11, "start", fill="#495057")
        for p in self.pins:
            (px, py), d = self.pin(p)
            if self.side == "B":
                add(f'<line x1="{px}" y1="{self.y + self.h}" x2="{px}" y2="{py}" stroke="#adb5bd" stroke-width="3"/>')
                text(px, self.y + self.h - 7, p, 11, "middle", "bold", "#ffffff")
            else:
                add(f'<line x1="{self.x + self.w}" y1="{py}" x2="{px}" y2="{py}" stroke="#adb5bd" stroke-width="3"/>')
                text(self.x + self.w - 6, py + 4, p, 11, "end", "bold", "#ffffff")
            add(f'<circle cx="{px}" cy="{py}" r="3.5" fill="#495057"/>')

# ------------------------------------------------------------------- ESP32
EX, EY, EW, EH = 900, 250, 300, 640
LEFT = ["3V3", "EN", "VP/36", "VN/39", "34", "35", "32", "33", "25", "26", "27", "14", "12", "GND",
        "13", "D2", "D3", "CMD", "5V"]
RIGHT = ["GND", "23", "22", "TX0", "RX0", "21", "GND ", "19", "18", "5", "17", "16", "4", "0", "2",
         "15", "D1", "D0", "CLK"]
USED = {"3V3", "GND", "5V", "34", "35", "32", "33", "25", "26", "27", "14",
        "23", "22", "21", "19", "18", "5", "17", "16", "4"}
def esp_pin(name):
    if name in LEFT:
        i = LEFT.index(name); return (EX - 14, EY + 50 + i * 30), (-1, 0)
    i = RIGHT.index(name); return (EX + EW + 14, EY + 50 + i * 30), (1, 0)
def draw_esp():
    add(f'<rect x="{EX}" y="{EY}" width="{EW}" height="{EH}" rx="8" fill="#1e1e1e" stroke="#000" stroke-width="2"/>')
    add(f'<rect x="{EX + 95}" y="{EY - 40}" width="{EW - 190}" height="150" rx="4" fill="#b8bcc2" stroke="#6c757d"/>')
    text(EX + EW / 2, EY + 10, "WROOM-32", 13, "middle", "bold", "#343a40")
    text(EX + EW / 2, EY + 230, "ESP32 DevKit", 20, "middle", "bold", "#ffffff")
    text(EX + EW / 2, EY + 254, "(Aura: ESP32 WiFi en", 13, "middle", fill="#ced4da")
    text(EX + EW / 2, EY + 271, "Bluetooth Board - CP2102)", 13, "middle", fill="#ced4da")
    col, lab = STATUS["borrow"]
    add(f'<rect x="{EX + EW / 2 - 40}" y="{EY + 285}" width="80" height="17" rx="3" fill="{col}"/>')
    text(EX + EW / 2, EY + 298, lab, 11, "middle", "bold", "#ffffff")
    add(f'<rect x="{EX + EW / 2 - 28}" y="{EY + EH - 6}" width="56" height="34" rx="4" fill="#adb5bd" stroke="#495057"/>')
    text(EX + EW / 2, EY + EH + 48, "USB to laptop: powers the bench", 13, "middle", fill="#495057")
    for name in LEFT + RIGHT:
        (px, py), d = esp_pin(name)
        used = name.strip() in USED and name != "GND "
        edge = EX if d[0] < 0 else EX + EW
        add(f'<line x1="{edge}" y1="{py}" x2="{px}" y2="{py}" stroke="{"#ced4da" if used else "#6c757d"}" stroke-width="3"/>')
        add(f'<circle cx="{px}" cy="{py}" r="4" fill="{"#f8f9fa" if used else "#6c757d"}" stroke="#000"/>')
        lab = name.strip()
        lab = lab if not lab.isdigit() else "GPIO" + lab
        tx = edge + 10 if d[0] < 0 else edge - 10
        text(tx, py + 4, lab, 12, "start" if d[0] < 0 else "end", "bold" if used else "normal",
             "#ffffff" if used else "#868e96")

# -------------------------------------------------------------------- wires
WIRES = []
def wire(a, b, color, frm, to, sag=1.0):
    WIRES.append((a, b, color, frm, to, sag))
def P(key, pin): return MODS[key].pin(pin)
def E(name): return esp_pin(name)
def Hh(c, r): return hole(c, r), (0, -1)

def draw_wire(a, b, color, sag):
    (x1, y1), d1 = a
    (x2, y2), d2 = b
    k = max(60, min(260, (abs(x2 - x1) + abs(y2 - y1)) * 0.45)) * sag
    c1 = (x1 + d1[0] * k, y1 + d1[1] * k)
    c2 = (x2 + d2[0] * k, y2 + d2[1] * k)
    path = f'M{x1:.1f},{y1:.1f} C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {x2:.1f},{y2:.1f}'
    add(f'<path d="{path}" fill="none" stroke="#00000033" stroke-width="7" stroke-linecap="round"/>')
    add(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
    for (x, y) in ((x1, y1), (x2, y2)):
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{color}" stroke="#000" stroke-width="1"/>')

def resistor(h1, h2, label):
    (x1, y1), (x2, y2) = h1, h2
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#868e96" stroke-width="2.5"/>')
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    add(f'<rect x="{mx - 18}" y="{my - 7}" width="36" height="14" rx="6" fill="#e8d5b0" stroke="#7a6a4f"/>')
    text(mx, my - 12, label, 12, "middle", "bold", "#5c4b2e")

# ------------------------------------------------------------- the parts
# right-hand side: I2C / 1-Wire / UART / SPI parts, pins on their bottom edge
Mod("bme", "BME280\nair temp, RH, pressure\nI2C 0x76", 1300, 110, 170, 110, ["VIN", "GND", "SCL", "SDA"], "B", "#5f3dc4")
Mod("tsl", "TSL2561 (Grove)\nlight, I2C 0x29", 1500, 110, 170, 110, ["GND", "VCC", "SDA", "SCL"], "B", "#2f9e44")
Mod("ina", "INA226 20A\ncurrent + voltage\nI2C 0x40", 1700, 110, 240, 110,
    ["VCC", "GND", "SCL", "SDA", "IN+", "OUT+"], "B", "#c92a2a", "arriving")
Mod("pv", "Solar panel\n0.5 W, 5.5 V", 1985, 110, 170, 80, ["+", "-"], "B", "#1b2a49")
Mod("co2", "MH-Z19\nCO2, UART", 1985, 270, 170, 90, ["Vin", "GND", "TX", "RX"], "B", "#495057", "borrow")
Mod("ds", "DS18B20\nwaterproof probe", 1985, 450, 170, 90, ["VDD", "DQ", "GND"], "B", "#343a40")
Mod("ky1", "KY-001\nDS18B20 module", 1985, 630, 170, 90, ["-", "+", "S"], "B", "#1e1e1e", "arriving",
    "own 4.7k")
Mod("rc", "RC522 card reader\n3.3 V ONLY", 1290, 790, 300, 90,
    ["SDA", "SCK", "MOSI", "MISO", "IRQ", "GND", "RST", "3.3V"], "B", "#1864ab")
# left-hand side: plain GPIO parts, pins on their right edge
Mod("led", "KY-016\nRGB LED = light", 560, 170, 170, 120, ["-", "R", "G", "B"], "R", "#1e1e1e", "borrow")
Mod("bz", "KY-012\nactive buzzer", 560, 360, 170, 100, ["S", "+", "-"], "R", "#1e1e1e", "have")
Mod("pir", "HC-SR501\nPIR motion\n5 V supply", 560, 520, 170, 100, ["VCC", "OUT", "GND"], "R", "#2b8a3e", "borrow")
Mod("leak", "Water level sensor\n= leak probe", 560, 680, 170, 100, ["S", "+", "-"], "R", "#c92a2a", "borrow")

# -- ESP32 power onto the rails
wire(E("3V3"), Hh(30, "T+"), C["3V3"], "ESP32 3V3", "top + rail (3V3)")
wire(E("GND"), Hh(32, "T-"), C["GND"], "ESP32 GND", "top - rail (GND)")
wire(E("5V"), Hh(34, "B+"), C["5V"], "ESP32 5V (USB)", "bottom + rail (5V)")
wire(Hh(93, "T-"), Hh(93, "B-"), C["GND"], "top - rail", "bottom - rail (bridge the grounds)")
# -- buses on the breadboard: SDA col 60, SCL col 63, 1-Wire col 68
SDA, SCL, OW = 60, 63, 68
wire(E("21"), Hh(SDA, "a"), C["SDA"], "ESP32 GPIO21", f"SDA bus, column {SDA}")
wire(E("22"), Hh(SCL, "a"), C["SCL"], "ESP32 GPIO22", f"SCL bus, column {SCL}")
wire(E("4"), Hh(OW, "a"), C["1W"], "ESP32 GPIO4", f"1-Wire bus, column {OW}")
wire(Hh(OW + 4, "a"), Hh(OW + 4, "T+"), C["3V3"], f"column {OW + 4}", "3V3 rail (pull-up)", 0.4)
# BME280
wire(P("bme", "VIN"), Hh(52, "T+"), C["3V3"], "BME280 VIN", "3V3 rail")
wire(P("bme", "GND"), Hh(54, "T-"), C["GND"], "BME280 GND", "GND rail")
wire(P("bme", "SCL"), Hh(SCL, "b"), C["SCL"], "BME280 SCL", "SCL bus")
wire(P("bme", "SDA"), Hh(SDA, "b"), C["SDA"], "BME280 SDA", "SDA bus")
# TSL2561
wire(P("tsl", "GND"), Hh(57, "T-"), C["GND"], "TSL2561 GND", "GND rail")
wire(P("tsl", "VCC"), Hh(56, "T+"), C["3V3"], "TSL2561 VCC", "3V3 rail")
wire(P("tsl", "SDA"), Hh(SDA, "c"), C["SDA"], "TSL2561 SDA", "SDA bus")
wire(P("tsl", "SCL"), Hh(SCL, "c"), C["SCL"], "TSL2561 SCL", "SCL bus")
# INA226 + panel + load
LOADC = 84
wire(P("ina", "VCC"), Hh(74, "T+"), C["3V3"], "INA226 VCC", "3V3 rail")
wire(P("ina", "GND"), Hh(75, "T-"), C["GND"], "INA226 GND", "GND rail")
wire(P("ina", "SCL"), Hh(SCL, "d"), C["SCL"], "INA226 SCL", "SCL bus")
wire(P("ina", "SDA"), Hh(SDA, "d"), C["SDA"], "INA226 SDA", "SDA bus")
wire(P("pv", "+"), P("ina", "IN+"), C["PV"], "Solar +", "INA226 IN+ (supply) terminal", 0.6)
wire(P("ina", "OUT+"), Hh(LOADC, "a"), C["PV"], "INA226 OUT+ (load) terminal", f"column {LOADC}")
wire(Hh(LOADC + 4, "a"), Hh(LOADC + 4, "T-"), C["GND"], f"column {LOADC + 4}", "GND rail (test load)", 0.4)
wire(P("pv", "-"), Hh(91, "T-"), C["GND"], "Solar -", "GND rail")
# MH-Z19
wire(P("co2", "Vin"), Hh(48, "B+"), C["5V"], "MH-Z19 Vin", "5V rail")
wire(P("co2", "GND"), Hh(49, "B-"), C["GND"], "MH-Z19 GND", "GND rail")
wire(P("co2", "TX"), E("16"), C["UART"], "MH-Z19 TX", "ESP32 GPIO16 (RX2)")
wire(P("co2", "RX"), E("17"), C["UART"], "MH-Z19 RX", "ESP32 GPIO17 (TX2)")
# DS18B20 probe and KY-001 on the same bus
wire(P("ds", "VDD"), Hh(66, "T+"), C["3V3"], "DS18B20 red (VDD)", "3V3 rail")
wire(P("ds", "DQ"), Hh(OW, "b"), C["1W"], "DS18B20 yellow (DQ)", "1-Wire bus")
wire(P("ds", "GND"), Hh(71, "T-"), C["GND"], "DS18B20 black (GND)", "GND rail")
wire(P("ky1", "-"), Hh(78, "T-"), C["GND"], "KY-001 -", "GND rail")
wire(P("ky1", "+"), Hh(79, "T+"), C["3V3"], "KY-001 middle (+)", "3V3 rail")
wire(P("ky1", "S"), Hh(OW, "c"), C["1W"], "KY-001 S", "1-Wire bus")
# RC522 straight to the ESP32
wire(P("rc", "SDA"), E("5"), C["SPI"], "RC522 SDA (SS)", "ESP32 GPIO5")
wire(P("rc", "SCK"), E("18"), C["SPI"], "RC522 SCK", "ESP32 GPIO18")
wire(P("rc", "MOSI"), E("23"), C["SPI"], "RC522 MOSI", "ESP32 GPIO23")
wire(P("rc", "MISO"), E("19"), C["SPI"], "RC522 MISO", "ESP32 GPIO19")
wire(P("rc", "RST"), E("14"), C["SPI"], "RC522 RST", "ESP32 GPIO14", 1.6)
wire(P("rc", "GND"), Hh(44, "T-"), C["GND"], "RC522 GND", "GND rail")
wire(P("rc", "3.3V"), Hh(46, "T+"), C["3V3"], "RC522 3.3V", "3V3 rail - never 5V")
# left side
wire(P("led", "-"), Hh(14, "T-"), C["GND"], "KY-016 -", "GND rail")
wire(P("led", "R"), E("25"), C["LED"], "KY-016 R", "ESP32 GPIO25")
wire(P("led", "G"), E("26"), C["LED"], "KY-016 G", "ESP32 GPIO26")
wire(P("led", "B"), E("27"), C["LED"], "KY-016 B", "ESP32 GPIO27")
wire(P("bz", "S"), E("33"), C["SIG"], "KY-012 S", "ESP32 GPIO33")
wire(P("bz", "+"), Hh(17, "T+"), C["3V3"], "KY-012 middle (+)", "3V3 rail")
wire(P("bz", "-"), Hh(19, "T-"), C["GND"], "KY-012 -", "GND rail")
wire(P("pir", "VCC"), Hh(22, "B+"), C["5V"], "HC-SR501 VCC", "5V rail")
wire(P("pir", "OUT"), E("35"), C["SIG"], "HC-SR501 OUT", "ESP32 GPIO35")
wire(P("pir", "GND"), Hh(24, "B-"), C["GND"], "HC-SR501 GND", "GND rail")
wire(P("leak", "S"), E("34"), C["SIG"], "Leak S", "ESP32 GPIO34 (ADC)")
wire(P("leak", "+"), E("32"), C["SIG"], "Leak +", "ESP32 GPIO32 (power while reading)")
wire(P("leak", "-"), Hh(27, "B-"), C["GND"], "Leak -", "GND rail")

# ------------------------------------------------------------------ render
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
svg.insert(0, svg.pop())
add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
text(40, 52, "HouseMe! - bench wiring (one of every part)", 30, weight="bold")
text(40, 80, "Same GPIO for every part as on the final model, so test code carries over unchanged. "
     "Final sheet: housing_wiring.pdf. Generated by electronics/gen_bench.py.", 15, fill="#495057")
# camera note
add('<rect x="40" y="130" width="420" height="120" rx="8" fill="#f1f3f5" stroke="#adb5bd" stroke-dasharray="6 4"/>')
text(56, 158, "ESP32-CAM - not on this bench", 16, weight="bold")
for i, t in enumerate(["Test it on its own USB adapter (ESP32-CAM-MB or",
                       "USB-serial). It shares no pins with this board; in the",
                       "final model it only takes 5V and GND from the rail."]):
    text(56, 182 + i * 20, t, 13, fill="#495057")
breadboard()
for a, b, col, frm, to, sag in WIRES:
    draw_wire(a, b, col, sag)
draw_esp()
for m in MODS.values():
    m.draw()
for a, b, col, frm, to, sag in WIRES:   # re-mark the wire ends on top of the boards
    for (x, y), _ in (a, b):
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{col}" stroke="#000" stroke-width="1"/>')
resistor(hole(OW, "e"), hole(OW + 4, "e"), "4.7k")
resistor(hole(LOADC, "c"), hole(LOADC + 4, "c"), "330")

# wire table
TX = 2215
add(f'<rect x="{TX - 20}" y="100" width="{W - TX}" height="{H - 130}" fill="#f8f9fa" stroke="#dee2e6"/>')
text(TX, 132, "Wire list", 20, weight="bold")
y = 158
for _, _, col, frm, to, _ in WIRES:
    add(f'<rect x="{TX}" y="{y - 10}" width="22" height="8" rx="2" fill="{col}"/>')
    text(TX + 30, y, f"{frm}  ->  {to}", 11.5)
    y += 17.2
y += 12
for t, b in (("Before power-on", True),
             ("1. RC522 on 3V3 only. 5V destroys it.", False),
             ("2. Only one 4.7k on the 1-Wire bus. Leave the", False),
             ("   breadboard one out once the KY-001 is fitted.", False),
             ("3. i2cscan should show 0x29, 0x40 and 0x76.", False),
             ("   BME280 at 0x77? Tie its SDO pin to GND.", False),
             ("4. Buzzer: S to 3V3 by hand first. Steady tone =", False),
             ("   active (KY-012). A click only = passive.", False),
             ("5. 4.7k: none in the S3 tech kit - use two 10k", False),
             ("   in parallel (= 5k), which works on a bench.", False)):
    text(TX, y, t, 13 if b else 11.5, weight="bold" if b else "normal")
    y += 18 if b else 16
add('</svg>')
open(os.path.join(OUT, "bench_wiring.svg"), "w").write("\n".join(svg))
print(f"{len(WIRES)} wires, {len(MODS)} modules")
