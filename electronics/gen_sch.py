#!/usr/bin/env python3
"""Generate the HouseMe! final model wiring schematic as real KiCad 8/9/10 files.

Four ESP32 DevKits (room 1, room 2, common area, entrance) plus one ESP32-CAM,
one powerbank, one solar panel. Every part is borrowable from Fontys Aura.
"""
import uuid, os, json

OUT  = os.path.dirname(os.path.abspath(__file__))
PROJ = "housing_wiring"
NSU  = uuid.UUID("12345678-1234-5678-1234-567812345678")
_n = [0]
def uid(tag=""):
    _n[0] += 1
    return str(uuid.uuid5(NSU, f"{tag}:{_n[0]}"))
ROOT_UUID = str(uuid.uuid5(NSU, "root-sheet"))

GRID = 1.27
def g(v):
    return round(round(v / GRID) * GRID, 4)
def gp(p):
    return (g(p[0]), g(p[1]))

def f(v):  # format number
    return f"{round(v,4):g}"

def eff(size=1.27, justify=None, hide=False):
    s = f"(effects (font (size {f(size)} {f(size)}))"
    if justify: s += f" (justify {justify})"
    if hide: s += " hide"
    return s + ")"

PIN_LEN = 2.54

# ---------------------------------------------------------------- symbols
class Sym:
    def __init__(self, name, w, h, ref, pins=(), graphics=(), power=False,
                 hide_nums=False, desc="", in_bom=True, no_box=False, zero=False):
        self.zero = zero
        self.name, self.w, self.h, self.ref = name, w, h, ref
        self.pins = list(pins)          # (name, num, side, off, etype)
        self.graphics = list(graphics)  # raw sexp strings in symbol space
        self.power, self.hide_nums, self.desc = power, hide_nums, desc
        self.in_bom, self.no_box = in_bom, no_box

    def pin_xy(self, pname):
        if self.zero:
            return (0.0, 0.0)
        for (n, num, side, off, et) in self.pins:
            if n == pname:
                w, h = self.w, self.h
                if side == 'L': return (-w/2 - PIN_LEN, off)
                if side == 'R': return ( w/2 + PIN_LEN, off)
                if side == 'T': return (off,  h/2 + PIN_LEN)
                if side == 'B': return (off, -h/2 - PIN_LEN)
        raise KeyError(f"{self.name}: no pin {pname}")

    def sexp(self):
        w, h = self.w, self.h
        L = [f'  (symbol "{self.name}"']
        if self.power: L.append('    (power)')
        if self.hide_nums: L.append('    (pin_numbers hide)')
        L.append('    (pin_names (offset 0.762))' if not self.power
                 else '    (pin_names (offset 0) hide)')
        L.append('    (exclude_from_sim no) (in_bom %s) (on_board yes)' %
                 ("yes" if self.in_bom else "no"))
        if self.power:
            L.append(f'    (property "Reference" "{self.ref}" (at 0 0 0) {eff(1.27, hide=True)})')
            vy = -3.81 if self.name == "GND" else 3.556
            L.append(f'    (property "Value" "{self.name}" (at 0 {f(vy)} 0) {eff(1.27)})')
        else:
            L.append(f'    (property "Reference" "{self.ref}" (at {f(-w/2)} {f(h/2+2.2)} 0) {eff(1.27,"left bottom")})')
            L.append(f'    (property "Value" "{self.name}" (at {f(-w/2)} {f(-h/2-2.2)} 0) {eff(1.27,"left top")})')
        L.append(f'    (property "Footprint" "" (at 0 0 0) {eff(1.27, hide=True)})')
        L.append(f'    (property "Datasheet" "" (at 0 0 0) {eff(1.27, hide=True)})')
        L.append(f'    (property "Description" "{self.desc}" (at 0 0 0) {eff(1.27, hide=True)})')
        L.append(f'    (symbol "{self.name}_0_1"')
        if not self.no_box:
            L.append(f'      (rectangle (start {f(-w/2)} {f(h/2)}) (end {f(w/2)} {f(-h/2)})'
                     f' (stroke (width 0.254) (type default)) (fill (type background)))')
        for g in self.graphics:
            L.append("      " + g)
        L.append('    )')
        L.append(f'    (symbol "{self.name}_1_1"')
        for (pn, num, side, off, et) in self.pins:
            if self.zero:
                x, y = 0.0, 0.0
                ang = 90 if side == 'T' else 270
                plen = 0
            else:
                w2, h2 = self.w / 2, self.h / 2
                x, y = {'L': (-w2 - PIN_LEN, off), 'R': (w2 + PIN_LEN, off),
                        'T': (off, h2 + PIN_LEN), 'B': (off, -h2 - PIN_LEN)}[side]
                ang = {'L':0, 'R':180, 'T':270, 'B':90}[side]
                plen = PIN_LEN
            hide = " hide" if self.power else ""
            L.append(f'      (pin {et} line (at {f(x)} {f(y)} {ang}) (length {f(plen)}){hide}'
                     f' (name "{pn}" {eff(1.0)}) (number "{num}" {eff(0.9)}))')
        L.append('    )')
        L.append('  )')
        return "\n".join(L)

def line(pts, width=0.254, fill="none"):
    p = " ".join(f"(xy {f(x)} {f(y)})" for x, y in pts)
    return (f'(polyline (pts {p}) (stroke (width {f(width)}) (type default))'
            f' (fill (type {fill})))')
def circ(cx, cy, r, fill="none"):
    return (f'(circle (center {f(cx)} {f(cy)}) (radius {f(r)})'
            f' (stroke (width 0.254) (type default)) (fill (type {fill})))')

SYMS = {}
def S(*a, **k):
    s = Sym(*a, **k); SYMS[s.name] = s; return s


# ---- boards -------------------------------------------------------------
# Pin "numbers" are the GPIO numbers, not header positions: the borrowed
# "ESP32 WiFi en Bluetooth Board - CP2102" comes as 30- and 38-pin variants and
# the header position differs between them. The GPIO number does not.
def esp_pins(sig, left=()):
    """sig / left: lists of (gpio, label, etype), drawn top to bottom on that side."""
    pins = [("5V", "5V", 'T', -7.62, "power_in"), ("3V3", "3V3", 'T', 7.62, "power_out"),
            ("GND", "GND", 'B', 0, "power_in")]
    for side, lst in (('R', sig), ('L', left)):
        top = (len(lst) - 1) * 5.08 / 2
        for i, (gpio, lab, et) in enumerate(lst):
            pins.append((f"GPIO{gpio}{(' ' + lab) if lab else ''}", str(gpio), side, g(top - i * 5.08), et))
    return pins

ROOM_SIG = [(21, "SDA", "bidirectional"), (22, "SCL", "bidirectional"), (4, "1W", "bidirectional"),
            (32, "", "output"), (34, "ADC", "input"),
            (25, "", "output"), (26, "", "output"), (27, "", "output")]
COMMON_SIG = [(21, "SDA", "bidirectional"), (22, "SCL", "bidirectional"), (4, "1W", "bidirectional")]
COMMON_LEFT = [(35, "", "input"), (13, "", "input"), (16, "RX2", "input"), (17, "TX2", "output"),
               (32, "", "output"), (34, "ADC", "input"),
               (25, "", "output"), (26, "", "output"), (27, "", "output")]
ENTRY_SIG = [(5, "SS", "output"), (18, "SCK", "output"), (23, "MOSI", "output"),
             (19, "MISO", "input"), (14, "", "output"),
             (21, "SDA", "bidirectional"), (22, "SCL", "bidirectional"),
             (33, "", "output"), (25, "", "output"), (26, "", "output")]

def esp_h(sig):
    return g(len(sig) * 5.08 + 10.16)

S("ESP32-DevKitC_Room", 27.94, esp_h(ROOM_SIG), "A", pins=esp_pins(ROOM_SIG),
  desc="ESP32 DevKit (WROOM-32), room node. Only the pins used here are drawn.")
S("ESP32-DevKitC_Common", 27.94, esp_h(COMMON_LEFT), "A", pins=esp_pins(COMMON_SIG, COMMON_LEFT),
  desc="ESP32 DevKit (WROOM-32), common-area node. Only the pins used here are drawn.")
S("ESP32-DevKitC_Entrance", 27.94, esp_h(ENTRY_SIG), "A", pins=esp_pins(ENTRY_SIG),
  desc="ESP32 DevKit (WROOM-32), entrance node. Only the pins used here are drawn.")
S("ESP32-CAM", 25.4, 17.78, "A", desc="ESP32-CAM, entrance camera. Own board, own Wi-Fi; only power is wired.",
  pins=[("5V", "1", 'T', -6.35, "power_in"), ("GND", "2", 'B', 0, "power_in"),
        ("3V3", "3", 'R', 2.54, "power_out")])

# ---- sensors ------------------------------------------------------------
S("BME280", 20.32, 17.78, "U", desc="Temperature / humidity / pressure breakout, I2C 0x76.",
  pins=[("VIN", "1", 'T', -5.08, "power_in"), ("GND", "2", 'B', 0, "power_in"),
        ("SCL", "3", 'L', 3.81, "input"), ("SDA", "4", 'L', 1.27, "bidirectional"),
        ("CSB", "5", 'R', 3.81, "input"), ("SDO", "6", 'R', 1.27, "input")])
S("TSL2561_Grove", 22.86, 15.24, "U", desc="Grove Digital Light Sensor (TSL2561), I2C 0x29.",
  pins=[("VCC", "2", 'T', -5.08, "power_in"), ("GND", "1", 'B', 0, "power_in"),
        ("SCL", "4", 'L', 2.54, "input"), ("SDA", "3", 'L', 0, "bidirectional")])
S("INA226_20A", 25.4, 20.32, "U", desc="INA226 current/voltage module, I2C 0x40. High-side: supply in, load out.",
  pins=[("VCC", "1", 'T', -6.35, "power_in"), ("GND", "2", 'B', 0, "power_in"),
        ("SCL", "3", 'L', 3.81, "input"), ("SDA", "4", 'L', 1.27, "bidirectional"),
        ("SUPPLY+", "5", 'R', 3.81, "passive"), ("LOAD+", "6", 'R', -1.27, "passive")])
S("DS18B20", 15.24, 12.7, "U", desc="1-Wire floor-surface temperature sensor (waterproof probe or KY-001).",
  pins=[("VDD", "3", 'T', -3.81, "power_in"), ("GND", "1", 'B', 0, "power_in"),
        ("DQ", "2", 'L', 0, "bidirectional")])
S("HC-SR501", 20.32, 12.7, "U", desc="PIR motion sensor. 5 V supply, 3.3 V output.",
  pins=[("VCC", "1", 'T', -5.08, "power_in"), ("GND", "3", 'B', 0, "power_in"),
        ("OUT", "2", 'L', 0, "output")])
S("MH-Z19", 22.86, 15.24, "U", desc="NDIR CO2 sensor, UART 9600. 5 V supply, 3.3 V logic.",
  pins=[("Vin", "1", 'T', -6.35, "power_in"), ("GND", "2", 'B', 0, "power_in"),
        ("TX", "3", 'L', 2.54, "output"), ("RX", "4", 'L', 0, "input")])
S("WaterLevel", 20.32, 12.7, "U", desc="Water level sensor used as a leak probe. Powered from a GPIO only while reading.",
  pins=[("+", "1", 'L', 2.54, "passive"), ("S", "2", 'L', -2.54, "output"),
        ("-", "3", 'B', 0, "power_in")])
S("RC522", 25.4, 33.02, "U", desc="MFRC522 RFID reader. 3.3 V ONLY - 5 V destroys it.",
  pins=[("3.3V", "1", 'T', -6.35, "power_in"), ("GND", "8", 'B', 0, "power_in"),
        ("SDA/SS", "2", 'L', 12.7, "input"), ("SCK", "3", 'L', 10.16, "input"),
        ("MOSI", "4", 'L', 7.62, "input"), ("MISO", "5", 'L', 5.08, "output"),
        ("RST", "7", 'L', 2.54, "input"), ("IRQ", "6", 'R', 0, "output")])

# ---- outputs ------------------------------------------------------------
S("KY-016", 17.78, 15.24, "D", desc="RGB 5 mm LED module, common cathode, 150 Ohm per colour on board.",
  pins=[("R", "2", 'L', 2.54, "input"), ("G", "3", 'L', 0, "input"),
        ("B", "4", 'L', -2.54, "input"), ("-", "1", 'B', 0, "power_in")])
S("KY-012", 15.24, 12.7, "BZ", desc="Active buzzer module. S high = beep.",
  pins=[("S", "1", 'L', 0, "input"), ("+", "2", 'T', -2.54, "power_in"),
        ("-", "3", 'B', 0, "power_in")])
S("R", 2.54, 7.62, "R", hide_nums=True, desc="Resistor",
  pins=[("~", "1", 'T', 0, "passive"), ("~", "2", 'B', 0, "passive")])

# ---- power path ---------------------------------------------------------
S("Powerbank", 25.4, 22.86, "BT", desc="Intenso XS5000 powerbank (Aura 'Powerbank Arduino Auto'), 5000 mAh, 5 V USB out.",
  pins=[("IN+", "1", 'L', 5.08, "passive"), ("IN-", "2", 'L', -5.08, "passive"),
        ("OUT+", "3", 'R', 5.08, "power_out"), ("OUT-", "4", 'R', -5.08, "passive")])
S("USB-C_Breakout", 20.32, 20.32, "J", desc="USB-C female to DIP breakout. Fed from the powerbank by a USB-A to C cable.",
  pins=[("VBUS", "1", 'L', 5.08, "passive"), ("GND", "2", 'L', -5.08, "passive"),
        ("CC1", "3", 'R', 2.54, "passive"), ("CC2", "4", 'R', -2.54, "passive")])
S("Solar_0.5W", 20.32, 12.7, "PV", desc="Solar panel 55 x 70 mm, 0.5 W, 5.5 V typical.",
  pins=[("+", "1", 'R', 2.54, "power_out"), ("-", "2", 'R', -2.54, "passive")])

# ---- power ports --------------------------------------------------------
for n in ("+5V", "+5V_R1", "+5V_R2", "+3V3_R1", "+3V3_R2", "+3V3_C", "+3V3_E"):
    S(n, 0, 0, "#PWR", power=True, in_bom=False, no_box=True, zero=True,
      graphics=[line([(0,0),(0,1.905)]), line([(-0.762,1.27),(0,2.54),(0.762,1.27)])],
      pins=[(n,"1",'T',0,"power_in")])
S("GND", 0, 0, "#PWR", power=True, in_bom=False, no_box=True, zero=True,
  graphics=[line([(0,0),(0,-1.27)]), line([(-1.27,-1.27),(1.27,-1.27)]),
            line([(-0.762,-1.778),(0.762,-1.778)]), line([(-0.254,-2.286),(0.254,-2.286)])],
  pins=[("GND","1",'B',0,"power_in")])
S("PWR_FLAG", 0, 0, "#FLG", power=True, in_bom=False, no_box=True, zero=True,
  graphics=[line([(0,0),(0,1.27)]),
            line([(0,1.27),(-1.016,1.905),(0,2.54),(1.016,1.905),(0,1.27)])],
  pins=[("pwr","1",'T',0,"power_out")])

def mirrored(name):
    """Same part with its left and right pins swapped, for parts left of a board."""
    src = SYMS[name]
    sw = {'L': 'R', 'R': 'L'}
    return S(name + "_M", src.w, src.h, src.ref, desc=src.desc, hide_nums=src.hide_nums,
             pins=[(n, num, sw.get(sd, sd), off, et) for (n, num, sd, off, et) in src.pins])
for _sym in ("HC-SR501", "MH-Z19", "WaterLevel", "KY-016"):
    mirrored(_sym)

# ====================================================================== sheet
class Inst:
    def __init__(self, sym, ref, value, X, Y):
        self.sym, self.ref, self.value, self.X, self.Y = sym, ref, value, X, Y
        self.val_at = None
    def p(self, pin):
        px, py = self.sym.pin_xy(pin)
        return (g(self.X + px), g(self.Y - py))

class Sheet:
    def __init__(self):
        self.items, self.insts = [], []
        self.counters = {}
    def nref(self, prefix):
        self.counters[prefix] = self.counters.get(prefix, 0) + 1
        return f"{prefix}{self.counters[prefix]}"
    def place(self, symname, ref, X, Y, value=None, val_at=None):
        sym = SYMS[symname]
        value = value if value is not None else symname
        if ref is None:
            ref = self.nref(sym.ref)
        elif ref.startswith("#"):
            ref = self.nref(ref)
        X, Y = g(X), g(Y)
        inst = Inst(sym, ref, value, X, Y)
        inst.val_at = val_at
        self.insts.append(inst)
        return inst
    def pwr(self, net, pt):
        pt = gp(pt)
        self.place(net, "#PWR", pt[0], pt[1])
        return pt
    def flag(self, pt):
        pt = gp(pt)
        self.place("PWR_FLAG", "#FLG", pt[0], pt[1])
    def wire(self, p1, p2):
        p1, p2 = gp(p1), gp(p2)
        if p1 == p2: return
        self.items.append(f'  (wire (pts (xy {f(p1[0])} {f(p1[1])}) (xy {f(p2[0])} {f(p2[1])}))'
                          f' (stroke (width 0) (type default)) (uuid "{uid("w")}"))')
    def poly(self, pts):
        for a, b in zip(pts, pts[1:]): self.wire(a, b)
    def junction(self, p):
        p = gp(p)
        self.items.append(f'  (junction (at {f(p[0])} {f(p[1])}) (diameter 0)'
                          f' (color 0 0 0 0) (uuid "{uid("j")}"))')
    def nc(self, p):
        p = gp(p)
        self.items.append(f'  (no_connect (at {f(p[0])} {f(p[1])}) (uuid "{uid("nc")}"))')
    def label(self, txt, p, ang=0, just="left bottom"):
        p = gp(p)
        self.items.append(f'  (label "{txt}" (at {f(p[0])} {f(p[1])} {ang})'
                          f' (fields_autoplaced yes) {eff(1.27, just)} (uuid "{uid("l")}"))')
    def text(self, txt, x, y, size=1.8, just="left top", bold=False):
        e = f'(effects (font (size {f(size)} {f(size)})' + (' bold' if bold else '') + f') (justify {just}))'
        self.items.append(f'  (text "{txt}" (exclude_from_sim yes) (at {f(x)} {f(y)} 0) {e} (uuid "{uid("t")}"))')
    def box(self, x1, y1, x2, y2, title=None):
        self.items.append(f'  (rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)})'
                          f' (stroke (width 0.254) (type dash)) (fill (type none)) (uuid "{uid("r")}"))')
        if title: self.text(title, x1 + 2, y1 + 1.5, 3.2, "left top", bold=True)

    # --- routing -----------------------------------------------------
    def net(self, chan_x, tips):
        """tips: list of (x,y) or (x,y,'V',stub). Trunk at chan_x."""
        pts = []
        for t in tips:
            if len(t) == 2:
                pts.append((t[0], t[1]))
            else:
                x, y, _, stub = t
                self.wire((x, y), (x, y - stub))
                pts.append((x, y - stub))
        ys = [p[1] for p in pts]
        ymin, ymax = min(ys), max(ys)
        if ymax > ymin:
            self.wire((chan_x, ymin), (chan_x, ymax))
        for (x, y) in pts:
            if x != chan_x:
                self.wire((x, y), (chan_x, y))
            if ymin < y < ymax:
                self.junction((chan_x, y))

    # --- composite: switched LED group -------------------------------
    def led_group(self, qx, qy, n, rail, spacing=12.7, gap=20.32):
        """Low-side MOSFET switch + n LEDs with 220R each.
        rail = ("pwr", "+3V3_A") or ("label", "LIGHT_A").
        Returns the list of tips that belong to the gate net."""
        q = self.place("Q_NMOS", None, qx, qy, "AO3400")
        d, s_, g = q.p("D"), q.p("S"), q.p("G")
        self.wire(s_, (s_[0], s_[1] + 3.81)); self.pwr("GND", (s_[0], s_[1] + 3.81))
        rg = self.place("R", None, qx - 12.7, qy + 16.51, "10k")
        rtop = (rg.X, rg.Y - (rg.sym.h / 2 + PIN_LEN))
        rbot = (rg.X, rg.Y + (rg.sym.h / 2 + PIN_LEN))
        self.wire(rbot, (rbot[0], rbot[1] + 3.81)); self.pwr("GND", (rbot[0], rbot[1] + 3.81))
        xs = [qx + gap + i * spacing for i in range(n)]
        led_y = d[1] - 5.08
        rail_y = led_y - 5.08 - 12.7 - 6.35
        for x in xs:
            led = self.place("LED", None, x, led_y, "white 3mm")
            r = self.place("R", None, x, led_y - 17.78, "220")
            rbot_i = (x, r.Y + (r.sym.h / 2 + PIN_LEN))
            rtop_i = (x, r.Y - (r.sym.h / 2 + PIN_LEN))
            self.wire(rbot_i, led.p("A"))
            self.wire(rtop_i, (x, rail_y))
            self.wire(led.p("K"), (x, d[1]))
        self.wire((xs[0], rail_y), (xs[-1], rail_y))
        self.wire((xs[0], d[1]), (xs[-1], d[1]))
        self.wire(d, (xs[0], d[1]))
        self.junction((xs[0], d[1]))
        for x in xs[1:-1]:
            self.junction((x, rail_y)); self.junction((x, d[1]))
        kind, net = rail
        if kind == "pwr":
            self.wire((xs[0], rail_y), (xs[0], rail_y - 3.81))
            self.pwr(net, (xs[0], rail_y - 3.81))
        else:
            self.wire((xs[0], rail_y), (xs[0] - 12.7, rail_y))
            self.label(net, (xs[0] - 12.7, rail_y))
        return [g, (rtop[0], rtop[1], 'V', 3.81)]

sh = Sheet()

class Chan:
    def __init__(self, x0, step=2.54): self.x, self.step = x0, step
    def n(self):
        v = self.x; self.x += self.step; return v

def up_to(pt, net, d=3.81):
    sh.wire(pt, (pt[0], pt[1] - d)); sh.pwr(net, (pt[0], pt[1] - d))
def down_to(pt, d=3.81, dx=0.0):
    if dx:
        sh.poly([pt, (pt[0], pt[1] + d), (pt[0] + dx, pt[1] + d)])
        sh.pwr("GND", (pt[0] + dx, pt[1] + d))
    else:
        sh.wire(pt, (pt[0], pt[1] + d)); sh.pwr("GND", (pt[0], pt[1] + d))
def side_up(pt, net, dx, dy=6.0):
    sh.poly([pt, (pt[0] + dx, pt[1]), (pt[0] + dx, pt[1] - dy)])
    sh.pwr(net, (pt[0] + dx, pt[1] - dy))
def side_down(pt, dx, dy=6.0):
    sh.poly([pt, (pt[0] + dx, pt[1]), (pt[0] + dx, pt[1] + dy)])
    sh.pwr("GND", (pt[0] + dx, pt[1] + dy))
def powered(inst, vnet, vpin="VCC", gpin="GND", gdx=8.89):
    up_to(inst.p(vpin), vnet); down_to(inst.p(gpin), 3.81, gdx)
def pullup(x, y, net3v3, value="4.7k"):
    """Resistor whose bottom pin lands exactly on the horizontal wire at y."""
    r = sh.place("R", None, x, y - 6.35, value, val_at=(x - 2.5, y - 6.35, "right"))
    up_to((x, y - 12.7), net3v3, 3.81)
    sh.junction((x, y))
    return r


# ===================================================================== POWER
sh.box(16, 20, 330, 250, "Power - powerbank, solar input, 5 V rail")
bt = sh.place("Powerbank", "BT1", 95, 95, "Powerbank 5000 mAh")
j1 = sh.place("USB-C_Breakout", "J1", 175, 95, "USB-C breakout")
sh.wire(bt.p("OUT+"), j1.p("VBUS"))
sh.wire(bt.p("OUT-"), j1.p("GND"))
# VBANK leaves the box as a label; it reaches U-main on the common-area node
vb = bt.p("OUT+")
mid = (g((vb[0] + j1.p("VBUS")[0]) / 2), vb[1])
sh.poly([mid, (mid[0], mid[1] - 12.7), (mid[0] + 25.4, mid[1] - 12.7)])
sh.junction(mid)
sh.label("VBANK", (mid[0] + 25.4, mid[1] - 12.7))
gm = (g((bt.p("OUT-")[0] + j1.p("GND")[0]) / 2), bt.p("OUT-")[1])
sh.junction(gm)
down_to(gm, 8.89)
sh.nc(j1.p("CC1")); sh.nc(j1.p("CC2"))
sh.text("USB-A to USB-C cable between BT1 and J1", 112, 72, 1.6)
# charge input
sh.wire(bt.p("IN+"), (bt.p("IN+")[0] - 15.24, bt.p("IN+")[1]))
sh.label("VCHG", (bt.p("IN+")[0] - 15.24, bt.p("IN+")[1]))
sh.flag((bt.p("IN+")[0] - 7.62, bt.p("IN+")[1]))
sh.junction((bt.p("IN+")[0] - 7.62, bt.p("IN+")[1]))
down_to(bt.p("IN-"), 6.35, -6.35)
# solar panel
pv = sh.place("Solar_0.5W", "PV1", 95, 160, "Solar 0.5 W 5.5 V")
sh.wire(pv.p("+"), (pv.p("+")[0] + 15.24, pv.p("+")[1]))
sh.label("PV+", (pv.p("+")[0] + 15.24, pv.p("+")[1]))
side_down(pv.p("-"), 7.62, 7.62)
# rail flags: the rails are driven through passive INA226 shunts
for net, x in (("+5V", 250), ("GND", 280)):
    if net == "GND":
        sh.pwr("GND", (x, 140)); sh.wire((x, 140), (x, 132.38)); sh.flag((x, 132.38))
    else:
        sh.pwr(net, (x, 132.38)); sh.wire((x, 132.38), (x, 140)); sh.flag((x, 140))
POWER_NOTES = [
 "Chain: BT1 -> J1 -> VBANK -> U-main (common node, measures the whole",
 "model) -> +5V rail -> every node. Rooms get their own feed through",
 "their own INA226: +5V -> U-room -> +5V_R1 / +5V_R2.",
 "Solar: PV1 -> PV+ -> U-solar (entrance node) -> VCHG -> powerbank",
 "charge input, through a cable that fits its input port.",
 "5000 mAh x 3.7 V = 18.5 Wh. At about 4 W that is roughly 4 hours:",
 "borrow two powerbanks (26 at R10) and swap. Indoors the 0.5 W panel",
 "gives a few mA - it is measured, not relied on.",
 "One common GND for everything, including the panel and camera.",
]
for i, t in enumerate(POWER_NOTES):
    sh.text(t, 20, 186 + i * 4.6, 1.8)

# ================================================================== helpers
def esp_power(esp, v5, v3):
    up_to(esp.p("5V"), v5, 8.0)
    up_to(esp.p("3V3"), v3, 8.0)
    down_to(esp.p("GND"), 8.0)

def bme(x, y, v3, ref):
    u = sh.place("BME280", ref, x, y, "BME280 0x76")
    powered(u, v3, "VIN")
    side_up(u.p("CSB"), v3, 7.0, 6.0)
    side_down(u.p("SDO"), 12.0, 9.0)
    return u

def ina(x, y, v3, ref, value, supply, load, flag_load=False):
    """supply/load: ('pwr', net) or ('label', net)."""
    u = sh.place("INA226_20A", ref, x, y, value)
    powered(u, v3)
    for pin, (kind, net), dx, dy in (("SUPPLY+", supply, 6.35, 6.35), ("LOAD+", load, 13.97, 13.97)):
        p = u.p(pin)
        if kind == "pwr":
            side_up(p, net, dx, dy)
        else:
            sh.wire(p, (p[0] + dx + 8.89, p[1]))
            sh.label(net, (p[0] + dx + 8.89, p[1]))
    if flag_load:
        p = u.p("LOAD+")
        sh.wire((p[0] + 13.97, p[1]), (p[0] + 13.97, p[1] + 5.08))
        sh.flag((p[0] + 13.97, p[1] + 5.08))
    return u

def ds18(x, y, v3, ref, value="DS18B20 floor"):
    u = sh.place("DS18B20", ref, x, y, value)
    powered(u, v3, "VDD")
    return u

def leak(x, y, ref, value):
    u = sh.place("WaterLevel", ref, x, y, value)
    down_to(u.p("-"), 5.08)
    return u

def light(x, y, ref, value):
    u = sh.place("KY-016", ref, x, y, value)
    down_to(u.p("-"), 5.08)
    return u

# ==================================================================== ROOMS
def room(bx, n):
    v5, v3 = f"+5V_R{n}", f"+3V3_R{n}"
    sh.box(bx, 262, bx + 254, 575, f"Room {n} node - ESP32 DevKit")
    TIP = bx + 150.0
    esp = sh.place("ESP32-DevKitC_Room", f"A{n}", bx + 45, 400.05, "ESP32 DevKit")
    esp_power(esp, v5, v3)
    ch = Chan(esp.p("GPIO21 SDA")[0] + 7.62)
    u_bme = bme(TIP + 12.7, 300, v3, f"U{n}01")
    u_ina = ina(TIP + 13.97, 345, v3, f"U{n}02", f"INA226 room {n}",
                ("pwr", "+5V"), ("pwr", v5), flag_load=True)
    u_ds = ds18(TIP + 10.16, 395, v3, f"U{n}03")
    u_lk = leak(TIP + 12.7, 432, f"U{n}04", "leak probe, bathroom")
    u_li = light(TIP + 11.43, 475, f"D{n}01", f"KY-016 room light")
    sh.net(ch.n(), [esp.p("GPIO21 SDA"), u_bme.p("SDA"), u_ina.p("SDA")])
    sh.net(ch.n(), [esp.p("GPIO22 SCL"), u_bme.p("SCL"), u_ina.p("SCL")])
    sh.net(ch.n(), [esp.p("GPIO4 1W"), u_ds.p("DQ")])
    pullup(TIP - 10.16, u_ds.p("DQ")[1], v3)
    sh.net(ch.n(), [esp.p("GPIO32"), u_lk.p("+")])
    sh.net(ch.n(), [esp.p("GPIO34 ADC"), u_lk.p("S")])
    sh.net(ch.n(), [esp.p("GPIO25"), u_li.p("R")])
    sh.net(ch.n(), [esp.p("GPIO26"), u_li.p("G")])
    sh.net(ch.n(), [esp.p("GPIO27"), u_li.p("B")])
    T = [f"Everything in room {n} draws from +5V_R{n}, so U{n}02 is the room's",
         "electricity meter: board, sensors and light together.",
         "Leak probe: powered from GPIO32 only while it is read (slows",
         "corrosion). GPIO34 is ADC1, which keeps working with Wi-Fi on.",
         "Light: all three colours on = white. 150 Ohm per colour on the board.",
         "Pull-up: 4.7k, or two 10k from the S3 tech kit in parallel. A KY-001",
         "has one on board - then leave this resistor out."]
    for i, t in enumerate(T):
        sh.text(t, bx + 4, 530 + i * 4.6, 1.8)

room(16, 1)
room(280, 2)

# =============================================================== COMMON AREA
# Parts on both sides of the board, like the DevKit's two headers.
bx = 544
sh.box(bx, 262, 830, 575, "Common area node - ESP32 DevKit")
XE = bx + 125.0
espC = sh.place("ESP32-DevKitC_Common", "A3", XE, 412.75, "ESP32 DevKit")
esp_power(espC, "+5V", "+3V3_C")
TIP = XE + 45.0
c_bme = bme(TIP + 12.7, 300, "+3V3_C", "U301")
c_lux = sh.place("TSL2561_Grove", "U302", TIP + 13.97, 345, "TSL2561 Grove 0x29")
powered(c_lux, "+3V3_C")
c_ina = ina(TIP + 13.97, 392, "+3V3_C", "U303", "INA226 whole model",
            ("label", "VBANK"), ("pwr", "+5V"))
c_ds = ds18(TIP + 10.16, 446.5, "+3V3_C", "U304")
chR = Chan(espC.p("GPIO21 SDA")[0] + 7.62)
sh.net(chR.n(), [espC.p("GPIO21 SDA"), c_bme.p("SDA"), c_lux.p("SDA"), c_ina.p("SDA")])
sh.net(chR.n(), [espC.p("GPIO22 SCL"), c_bme.p("SCL"), c_lux.p("SCL"), c_ina.p("SCL")])
sh.net(chR.n(), [espC.p("GPIO4 1W"), c_ds.p("DQ")])
pullup(TIP - 10.16, c_ds.p("DQ")[1], "+3V3_C")
LX = XE - 72.0
c_p1 = sh.place("HC-SR501_M", "U305", LX, 300, "HC-SR501 PIR 1")
powered(c_p1, "+5V")
c_p2 = sh.place("HC-SR501_M", "U306", LX, 340, "HC-SR501 PIR 2")
powered(c_p2, "+5V")
c_co2 = sh.place("MH-Z19_M", "U307", LX, 381, "MH-Z19 CO2")
powered(c_co2, "+5V", "Vin")
c_lk = sh.place("WaterLevel_M", "U308", LX, 427.99, "leak probe, kitchen")
down_to(c_lk.p("-"), 5.08)
c_li = sh.place("KY-016_M", "D301", LX, 470, "KY-016 common light")
down_to(c_li.p("-"), 5.08)
chL = Chan(espC.p("GPIO35")[0] - 7.62, -2.54)
sh.net(chL.n(), [espC.p("GPIO35"), c_p1.p("OUT")])
sh.net(chL.n(), [espC.p("GPIO13"), c_p2.p("OUT")])
sh.net(chL.n(), [espC.p("GPIO16 RX2"), c_co2.p("TX")])
sh.net(chL.n(), [espC.p("GPIO17 TX2"), c_co2.p("RX")])
sh.net(chL.n(), [espC.p("GPIO32"), c_lk.p("+")])
sh.net(chL.n(), [espC.p("GPIO34 ADC"), c_lk.p("S")])
sh.net(chL.n(), [espC.p("GPIO25"), c_li.p("R")])
sh.net(chL.n(), [espC.p("GPIO26"), c_li.p("G")])
sh.net(chL.n(), [espC.p("GPIO27"), c_li.p("B")])
T = ["U303 sits between the powerbank and the +5V rail: it measures the whole model.",
     "Light on when either PIR fires and the TSL2561 reads dark; off after the hold time.",
     "HC-SR501 and MH-Z19 need 5 V supply; their signal pins are 3.3 V, safe for the ESP32.",
     "MH-Z19 crosses over: its TX goes to RX2 (GPIO16), its RX to TX2 (GPIO17)."]
for i, t in enumerate(T):
    sh.text(t, bx + 4, 548 + i * 4.6, 1.8)

# ================================================================== ENTRANCE
bx = 340
sh.box(bx, 20, 600, 250, "Entrance node - ESP32 DevKit")
TIP = bx + 160.0
espE = sh.place("ESP32-DevKitC_Entrance", "A4", bx + 45, 121.92, "ESP32 DevKit")
esp_power(espE, "+5V", "+3V3_E")
ch = Chan(espE.p("GPIO5 SS")[0] + 7.62)
e_rc = sh.place("RC522", "U401", TIP + 15.24, 58, "RC522 card reader")
powered(e_rc, "+3V3_E", "3.3V")
sh.wire(e_rc.p("IRQ"), (e_rc.p("IRQ")[0] + 5.08, e_rc.p("IRQ")[1]))
sh.nc((e_rc.p("IRQ")[0] + 5.08, e_rc.p("IRQ")[1]))
e_bme = bme(TIP + 12.7, 103, "+3V3_E", "U402")
e_ina = ina(TIP + 13.97, 147.32, "+3V3_E", "U403", "INA226 solar",
            ("label", "PV+"), ("label", "VCHG"))
e_bz = sh.place("KY-012", "BZ401", TIP + 10.16, 181, "KY-012 buzzer")
up_to(e_bz.p("+"), "+3V3_E", 4.0)
down_to(e_bz.p("-"), 5.08)
e_li = light(TIP + 11.43, 208, "D401", "KY-016 entry red/green")
sh.nc(e_li.p("B"))
sh.net(ch.n(), [espE.p("GPIO5 SS"), e_rc.p("SDA/SS")])
sh.net(ch.n(), [espE.p("GPIO18 SCK"), e_rc.p("SCK")])
sh.net(ch.n(), [espE.p("GPIO23 MOSI"), e_rc.p("MOSI")])
sh.net(ch.n(), [espE.p("GPIO19 MISO"), e_rc.p("MISO")])
sh.net(ch.n(), [espE.p("GPIO14"), e_rc.p("RST")])
sh.net(ch.n(), [espE.p("GPIO21 SDA"), e_bme.p("SDA"), e_ina.p("SDA")])
sh.net(ch.n(), [espE.p("GPIO22 SCL"), e_bme.p("SCL"), e_ina.p("SCL")])
sh.net(ch.n(), [espE.p("GPIO33"), e_bz.p("S")])
sh.net(ch.n(), [espE.p("GPIO25"), e_li.p("R")])
sh.net(ch.n(), [espE.p("GPIO26"), e_li.p("G")])
T = ["RC522 is 3.3 V only - 5 V on its supply pin destroys it.",
     "U402 is the outdoor BME280, on the outside wall by the door.",
     "Green = card accepted, red = refused or door closing (D19).",
     "U403 measures what the panel delivers into the powerbank."]
for i, t in enumerate(T):
    sh.text(t, bx + 4, 228 + i * 4.6, 1.8)

# ==================================================================== CAMERA
sh.box(610, 20, 830, 72, "Entrance camera - ESP32-CAM")
cam = sh.place("ESP32-CAM", "A5", 650, 48, "ESP32-CAM")
up_to(cam.p("5V"), "+5V", 4.0)
down_to(cam.p("GND"), 4.0)
sh.wire(cam.p("3V3"), (cam.p("3V3")[0] + 5.08, cam.p("3V3")[1]))
sh.nc((cam.p("3V3")[0] + 5.08, cam.p("3V3")[1]))
sh.text("Outside, aimed at the card reader.", 680, 40, 1.8)
sh.text("Own Wi-Fi; only 5 V and GND are wired.", 680, 44.6, 1.8)
sh.text("Flash it on its own USB adapter, then", 680, 49.2, 1.8)
sh.text("move it to the rail.", 680, 53.8, 1.8)

# ===================================================================== NOTES
sh.box(610, 80, 830, 250, "Read this before wiring anything")
NOTES = [
 ("What this sheet is", True),
 ("The final model: four ESP32 DevKits (room 1, room 2, common area,", False),
 ("entrance) and one ESP32-CAM. Every part is borrowable from Fontys", False),
 ("Aura; nothing on this sheet is bought. Bench version: bench_wiring.svg.", False),
 ("", False),
 ("Power", True),
 ("1  One powerbank feeds one 5 V rail. +3V3_R1, +3V3_R2, +3V3_C and", False),
 ("   +3V3_E are four separate nets, each one board's own regulator.", False),
 ("   Never link them.", False),
 ("2  One common ground. A floating ground gives drifting readings.", False),
 ("3  Do not plug a node into USB while it is on the rail unless the", False),
 ("   board has a diode on VIN. Flash with the rail disconnected.", False),
 ("", False),
 ("Parts that bite", True),
 ("4  RC522 is 3.3 V only. GPIO 34-39 are input-only.", False),
 ("5  Every node has one BME280 at 0x76 and at most one INA226 at 0x40,", False),
 ("   so no address clashes. TSL2561 is 0x29.", False),
 ("6  One 4.7k pull-up per 1-Wire bus, not one per sensor.", False),
 ("7  INA226 module: check the shunt. 2 mOhm = 1.25 mA steps - fine for a", False),
 ("   room, coarse for the panel indoors.", False),
 ("", False),
 ("Real building, not in the model", True),
 ("Per-apartment kWh meter instead of an INA226, window and door", False),
 ("contacts, a card reader per room door. See DESIGN.md section 3.4.", False),
]
_y = 90.0
for txt, bold in NOTES:
    if txt:
        sh.text(txt, 613, _y, 2.0 if bold else 1.75, "left top", bold)
    _y += 5.0 if bold else 4.4

# ---- sanity check: collinear overlapping wires would merge two nets -------
def check_overlaps():
    hs, vs, bad = {}, {}, []
    for it in sh.items:
        if not it.startswith("  (wire"):
            continue
        nums = it.split("(pts ")[1].split(")) ")[0]
        a, b = nums.split(") (")
        x1, y1 = [float(v) for v in a.replace("(xy ", "").split()]
        x2, y2 = [float(v) for v in b.replace("xy ", "").split()]
        if abs(y1 - y2) < 1e-6:
            hs.setdefault(round(y1, 3), []).append((min(x1, x2), max(x1, x2)))
        elif abs(x1 - x2) < 1e-6:
            vs.setdefault(round(x1, 3), []).append((min(y1, y2), max(y1, y2)))
    for table, axis in ((hs, "y"), (vs, "x")):
        for k, segs in table.items():
            segs.sort()
            for i in range(len(segs) - 1):
                for j in range(i + 1, len(segs)):
                    lo = max(segs[i][0], segs[j][0]); hi = min(segs[i][1], segs[j][1])
                    if hi - lo > 1e-6:
                        bad.append((axis, k, segs[i], segs[j]))
    return bad

# =================================================================== EMIT
def inst_sexp(inst):
    sym, X, Y = inst.sym, inst.X, inst.Y
    L = [f'  (symbol (lib_id "housing:{sym.name}") (at {f(X)} {f(Y)} 0) (unit 1)',
         '    (exclude_from_sim no) (in_bom %s) (on_board yes) (dnp no)' % ("yes" if sym.in_bom else "no"),
         f'    (uuid "{uid("s")}")']
    if sym.zero:
        vy = -3.81 if sym.name == "GND" else 3.556
        L.append(f'    (property "Reference" "{inst.ref}" (at {f(X)} {f(Y)} 0) {eff(1.27, hide=True)})')
        L.append(f'    (property "Value" "{inst.value}" (at {f(X)} {f(Y - vy)} 0) {eff(1.27)})')
    else:
        L.append(f'    (property "Reference" "{inst.ref}" (at {f(X - sym.w/2)} {f(Y - sym.h/2 - 2.2)} 0)'
                 f' {eff(1.27, "left bottom")})')
        if inst.val_at:
            vx, vy, vj = inst.val_at
            L.append(f'    (property "Value" "{inst.value}" (at {f(vx)} {f(vy)} 0) {eff(1.27, vj)})')
        else:
            L.append(f'    (property "Value" "{inst.value}" (at {f(X - sym.w/2)} {f(Y + sym.h/2 + 2.2)} 0)'
                     f' {eff(1.27, "left top")})')
    L.append(f'    (property "Footprint" "" (at {f(X)} {f(Y)} 0) {eff(1.27, hide=True)})')
    L.append(f'    (property "Datasheet" "" (at {f(X)} {f(Y)} 0) {eff(1.27, hide=True)})')
    L.append(f'    (property "Description" "{sym.desc}" (at {f(X)} {f(Y)} 0) {eff(1.27, hide=True)})')
    L.append(f'    (instances (project "{PROJ}" (path "/{ROOT_UUID}"'
             f' (reference "{inst.ref}") (unit 1))))')
    L.append('  )')
    return "\n".join(L)

os.makedirs(OUT, exist_ok=True)

used = sorted({i.sym.name for i in sh.insts})
lib = ['(kicad_symbol_lib (version 20231120) (generator "housing_gen") (generator_version "8.0")']
for n in used:
    lib.append(SYMS[n].sexp())
lib.append(')')
open(os.path.join(OUT, "housing.kicad_sym"), "w").write("\n".join(lib) + "\n")

sch = ['(kicad_sch (version 20231120) (generator "housing_gen") (generator_version "8.0")',
       f'  (uuid "{ROOT_UUID}")',
       '  (paper "A1")',
       '  (title_block',
       '    (title "HouseMe! - final wiring of the 1:25 model")',
       '    (date "2026-11-19")',
       '    (rev "B")',
       '    (company "Challenge 3 - PR.Student Housing BV - Fontys ICT")',
       '    (comment 1 "Four ESP32 nodes + ESP32-CAM; pins match DESIGN.md 4.2 and bench_wiring.svg")',
       '    (comment 2 "Board symbols show only the pins used on that node; pin number = GPIO number")',
       '    (comment 3 "Generated from electronics/gen_sch.py - edit the script, not the sheet")',
       '  )',
       '  (lib_symbols']
for n in used:
    s = SYMS[n]
    body = s.sexp()
    body = body.replace(f'  (symbol "{s.name}"', f'  (symbol "housing:{s.name}"', 1)
    sch.append(body)
sch.append('  )')
sch += sh.items
sch += [inst_sexp(i) for i in sh.insts]
sch.append(f'  (sheet_instances (path "/" (page "1")))')
sch.append(')')
open(os.path.join(OUT, f"{PROJ}.kicad_sch"), "w").write("\n".join(sch) + "\n")

open(os.path.join(OUT, "sym-lib-table"), "w").write(
 '(sym_lib_table\n  (version 7)\n'
 '  (lib (name "housing")(type "KiCad")(uri "${KIPRJMOD}/housing.kicad_sym")(options "")'
 '(descr "HouseMe! model symbols"))\n)\n')

pro = {"board": {"design_settings": {}, "layer_presets": [], "viewports": []},
       "boards": [], "cvpcb": {"equivalence_files": []},
       "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
       "meta": {"filename": f"{PROJ}.kicad_pro", "version": 1},
       "net_settings": {"classes": [{"name": "Default", "wire_width": 6, "bus_width": 12}]},
       "pcbnew": {"page_layout_descr_file": ""},
       "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
       "sheets": [[ROOT_UUID, "Root"]], "text_variables": {}}
open(os.path.join(OUT, f"{PROJ}.kicad_pro"), "w").write(json.dumps(pro, indent=2) + "\n")

bad = check_overlaps()
if bad:
    print("OVERLAPPING COLLINEAR WIRE RUNS (possible shorts):")
    for b in bad[:30]:
        print("   ", b)
else:
    print("no overlapping collinear wire runs")
print(f"symbols used: {len(used)}   instances: {len(sh.insts)}   graphic items: {len(sh.items)}")
