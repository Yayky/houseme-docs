#!/usr/bin/env python3
"""Generate the HouseMe! model wiring schematic as real KiCad 8/9/10 files."""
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
S("ESP32-DevKitC_NodeA", 27.94, 45.72, "A", desc="ESP32 DevKitC, Node A (common area). Only the pins used on this node are drawn.",
  pins=[("5V","19",'T',-7.62,"power_in"), ("3V3","1",'T',7.62,"power_out"),
        ("GND","38",'B',0,"power_in"),
        ("GPIO21","33",'R', 19.05,"bidirectional"), ("GPIO22","36",'R', 16.51,"bidirectional"),
        ("GPIO27","11",'R', 11.43,"input"),        ("GPIO26","10",'R', 8.89,"input"),
        ("GPIO4","26",'R', 3.81,"bidirectional"),
        ("GPIO25","9",'R', -1.27,"output"),        ("GPIO33","8",'R', -3.81,"output"),
        ("GPIO34","6",'R', -8.89,"input"),         ("GPIO35","7",'R', -11.43,"input")])

S("ESP32-DevKitC_NodeB", 27.94, 53.34, "A", desc="ESP32 DevKitC, Node B (corridor + room 2). Only the pins used on this node are drawn.",
  pins=[("5V","19",'T',-7.62,"power_in"), ("3V3","1",'T',7.62,"power_out"),
        ("GND","38",'B',0,"power_in"),
        ("GPIO18","30",'R', 22.86,"output"), ("GPIO19","31",'R', 20.32,"input"),
        ("GPIO23","37",'R', 17.78,"output"), ("GPIO5","29",'R', 15.24,"output"),
        ("GPIO17","28",'R', 12.7,"output"),
        ("GPIO21","33",'R', 7.62,"bidirectional"), ("GPIO22","36",'R', 5.08,"bidirectional"),
        ("GPIO4","26",'R', 0,"bidirectional"),
        ("GPIO27","11",'R', -5.08,"input"),
        ("GPIO16","27",'R', -10.16,"output"), ("GPIO13","16",'R', -12.7,"output"),
        ("GPIO25","9",'R', -17.78,"output")])

S("FireBeetle-ESP32-E", 27.94, 33.02, "A", desc="DFRobot FireBeetle ESP32-E, Node C (room 1). ~13 uA deep sleep, onboard LiPo charger.",
  pins=[("3V3","1",'T',7.62,"power_out"),
        ("BAT+","B1",'L',7.62,"power_in"), ("BAT-","B2",'L',2.54,"power_in"),
        ("GND","2",'B',0,"power_in"),
        ("IO21/SDA","21",'R', 10.16,"bidirectional"), ("IO22/SCL","22",'R', 7.62,"bidirectional"),
        ("IO4/D9","4",'R', 2.54,"bidirectional"), ("IO25/D2","25",'R', -2.54,"output")])

S("ESP32-CAM", 25.4, 27.94, "A", desc="AI-Thinker ESP32-CAM. 300 mA peaks: own 470 uF, never off another board's 3V3.",
  pins=[("5V","1",'T',-6.35,"power_in"), ("GND","2",'B',0,"power_in"),
        ("U0T","3",'L', 7.62,"output"), ("U0R","4",'L', 5.08,"input"),
        ("IO0","5",'L', 2.54,"input"), ("3V3","6",'R', 7.62,"power_out")])

# ---- sensors ------------------------------------------------------------
S("BME280", 20.32, 17.78, "U", desc="Temperature / humidity / pressure breakout, I2C.",
  pins=[("VIN","1",'T',-5.08,"power_in"), ("GND","2",'B',0,"power_in"),
        ("SCL","3",'L', 3.81,"input"), ("SDA","4",'L', 1.27,"bidirectional"),
        ("CSB","5",'R', 3.81,"input"), ("SDO","6",'R', 1.27,"input")])
S("BH1750", 20.32, 15.24, "U", desc="Ambient light sensor, I2C 0x23.",
  pins=[("VCC","1",'T',-5.08,"power_in"), ("GND","2",'B',0,"power_in"),
        ("SCL","3",'L', 2.54,"input"), ("SDA","4",'L', 0,"bidirectional"),
        ("ADDR","5",'R', 2.54,"input")])
S("INA219", 22.86, 20.32, "U", desc="Current / voltage monitor, I2C 0x40.",
  pins=[("VCC","1",'T',-6.35,"power_in"), ("GND","2",'B',0,"power_in"),
        ("SCL","3",'L', 5.08,"input"), ("SDA","4",'L', 2.54,"bidirectional"),
        ("VIN+","5",'R', 5.08,"passive"), ("VIN-","6",'R', 2.54,"passive")])
S("DS18B20", 15.24, 12.7, "U", desc="1-Wire floor-surface temperature sensor, TO-92.",
  pins=[("VDD","3",'T',-3.81,"power_in"), ("GND","1",'B',0,"power_in"),
        ("DQ","2",'L', 0,"bidirectional")])
S("AM312", 20.32, 12.7, "U", desc="PIR motion sensor, 3.3 V logic.",
  pins=[("VCC","1",'T',-5.08,"power_in"), ("GND","3",'B',0,"power_in"),
        ("OUT","2",'L', 0,"output")])
S("RC522", 25.4, 33.02, "U", desc="MFRC522 RFID reader. 3.3 V ONLY - 5 V destroys it.",
  pins=[("3.3V","1",'T',-6.35,"power_in"), ("GND","8",'B',0,"power_in"),
        ("SDA/SS","2",'L', 12.7,"input"), ("SCK","3",'L', 10.16,"input"),
        ("MOSI","4",'L', 7.62,"input"), ("MISO","5",'L', 5.08,"output"),
        ("IRQ","6",'L', 0,"output"), ("RST","7",'L', -5.08,"input")])

# ---- passives / discretes ----------------------------------------------
S("R", 2.54, 7.62, "R", hide_nums=True, desc="Resistor",
  pins=[("~","1",'T',0,"passive"), ("~","2",'B',0,"passive")])
S("C", 3.81, 2.54, "C", hide_nums=True, no_box=True, desc="Ceramic capacitor",
  graphics=[line([(-2.54,0.762),(2.54,0.762)]), line([(-2.54,-0.762),(2.54,-0.762)])],
  pins=[("~","1",'T',0,"passive"), ("~","2",'B',0,"passive")])
S("CP", 5.08, 5.08, "C", hide_nums=True, no_box=True, desc="Polarised electrolytic capacitor",
  graphics=[line([(-2.54,1.27),(2.54,1.27)]),
            line([(-2.54,-1.27),(-1.27,-1.778),(1.27,-1.778),(2.54,-1.27)]),
            line([(-2.03,2.54),(-1.02,2.54)]), line([(-1.52,3.05),(-1.52,2.03)])],
  pins=[("+","1",'T',0,"passive"), ("-","2",'B',0,"passive")])
S("LED", 5.08, 5.08, "D", hide_nums=True, no_box=True, desc="3 mm LED",
  graphics=[line([(-1.905,1.27),(1.905,1.27),(0,-1.27),(-1.905,1.27)], fill="none"),
            line([(-1.905,-1.27),(1.905,-1.27)]),
            line([(2.159,2.286),(3.683,3.81)]), line([(3.683,3.81),(2.794,3.683)]),
            line([(3.683,3.81),(3.556,2.921)]),
            line([(0.635,2.794),(2.159,4.318)]), line([(2.159,4.318),(1.27,4.191)]),
            line([(2.159,4.318),(2.032,3.429)])],
  pins=[("A","1",'T',0,"passive"), ("K","2",'B',0,"passive")])
S("D_Schottky", 5.08, 5.08, "D", hide_nums=True, no_box=True, desc="1N5819 Schottky",
  graphics=[line([(-1.27,1.905),(-1.27,-1.905),(1.905,0),(-1.27,1.905)]),
            line([(1.905,1.905),(1.905,-1.905)]),
            line([(1.905,1.905),(1.016,1.905)]), line([(1.905,-1.905),(2.794,-1.905)])],
  pins=[("A","1",'L',0,"passive"), ("K","2",'R',0,"passive")])
S("Q_NMOS", 7.62, 10.16, "Q", hide_nums=True, no_box=True, desc="Logic-level N-channel MOSFET (IRLZ44N / AO3400)",
  graphics=[line([(-2.54,3.81),(-2.54,-3.81)]),                    # gate bar
            line([(-1.27,3.81),(-1.27,2.032)]),                     # channel segs
            line([(-1.27,0.889),(-1.27,-0.889)]),
            line([(-1.27,-2.032),(-1.27,-3.81)]),
            line([(-1.27,2.921),(2.54,2.921)]), line([(2.54,2.921),(2.54,5.08)]),
            line([(-1.27,-2.921),(2.54,-2.921)]), line([(2.54,-2.921),(2.54,-5.08)]),
            line([(-1.27,0),(2.54,0)]), line([(2.54,0),(2.54,-2.921)]),
            line([(0.635,0.762),(0.635,-0.762),(-0.254,0),(0.635,0.762)], fill="outline"),
            circ(0.635,0,4.826)],
  pins=[("G","1",'L',0,"input"), ("D","2",'T',2.54,"passive"), ("S","3",'B',2.54,"passive")])
S("Buzzer", 12.7, 10.16, "BZ", desc="Active piezo buzzer, 3.3 V",
  pins=[("+","1",'T',-3.81,"passive"), ("-","2",'B',-3.81,"passive")])

# ---- power path ---------------------------------------------------------
S("Solar_6V_2W", 20.32, 15.24, "PV", desc="6 V 2 W solar panel, ~110 x 136 mm",
  pins=[("+","1",'R', 3.81,"power_out"), ("-","2",'R', -3.81,"passive")])
S("CN3065", 25.4, 20.32, "M", desc="CN3065 / CN3791 solar Li-ion charger. NOT TP4056: it brown-out loops on a sagging panel.",
  pins=[("IN+","1",'L', 5.08,"power_in"), ("IN-","2",'L', -5.08,"passive"),
        ("BAT+","3",'R', 5.08,"power_out"), ("BAT-","4",'R', -5.08,"passive")])
S("LiPo_1000mAh", 20.32, 12.7, "BT", desc="1000-2000 mAh protected LiPo, JST-PH 2-pin",
  pins=[("+","1",'T',-5.08,"passive"), ("-","2",'B',-5.08,"passive")])
S("USB-C_Breakout", 20.32, 25.4, "J", desc="USB-C female to DIP breakout, 5 V 3 A supply",
  pins=[("VBUS","1",'R', 8.89,"passive"), ("GND","2",'R', -8.89,"passive"),
        ("CC1","3",'R', 2.54,"passive"), ("CC2","4",'R', 0,"passive")])
S("TerminalBlock_5V", 25.4, 33.02, "TB", desc="Screw terminal distribution bus. EVERY ground in the model meets here.",
  pins=[("IN+","1",'L', 12.7,"passive"), ("IN-","2",'L', 10.16,"passive"),
        ("A+","3",'R', 12.7,"passive"), ("A-","4",'R', 10.16,"passive"),
        ("B+","5",'R', 5.08,"passive"), ("B-","6",'R', 2.54,"passive"),
        ("D+","7",'R', -2.54,"passive"), ("D-","8",'R', -5.08,"passive"),
        ("E+","9",'R', -10.16,"passive"), ("E-","10",'R', -12.7,"passive")])
S("Conn_1x04", 10.16, 12.7, "J", desc="Programming header",
  pins=[("1","1",'R', 3.81,"passive"), ("2","2",'R', 1.27,"passive"),
        ("3","3",'R', -1.27,"passive"), ("4","4",'R', -3.81,"passive")])

# ---- power ports --------------------------------------------------------
for n in ("+5V", "+3V3_A", "+3V3_B", "+3V3_C"):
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
sh.box(16, 20, 182, 126, "Mains 5 V supply and distribution")
j1 = sh.place("USB-C_Breakout", "J1", 45, 70, "USB-C 5V 3A")
vb, gb = j1.p("VBUS"), j1.p("GND")
sh.poly([vb, (vb[0], 50.0)]); sh.pwr("+5V", (vb[0], 50.0))
sh.poly([(vb[0], 56.0), (46.0, 56.0)]); sh.flag((46.0, 56.0)); sh.junction((vb[0], 56.0))
sh.poly([gb, (gb[0], 88.0)]); sh.pwr("GND", (gb[0], 88.0))
sh.poly([(gb[0], 84.0), (66.0, 84.0)]); sh.flag((66.0, 84.0)); sh.junction((gb[0], 84.0))
for pin, rx in (("CC1", 74.0), ("CC2", 84.0)):
    t = j1.p(pin)
    sh.place("R", None, rx, 95, "5.1k")
    sh.poly([t, (rx, t[1]), (rx, 88.65)])
    down_to((rx, 101.35), 3.81)
c3 = sh.place("CP", "C3", 105, 70, "1000u 16V")
up_to(c3.p("+"), "+5V", 7.0); down_to(c3.p("-"), 7.0)
tb = sh.place("TerminalBlock_5V", "TB1", 142, 70, "5V / GND bus")
side_up(tb.p("IN+"), "+5V", -6.0, 7.0)
side_down(tb.p("IN-"), -9.0, 9.0)
for pin, net in (("A+", "+5V"), ("A-", "GND"), ("B+", "+5V"), ("B-", "GND"),
                 ("D+", "+5V"), ("D-", "GND"), ("E+", "+5V"), ("E-", "GND")):
    t = tb.p(pin)
    sh.wire(t, (t[0] + 8.89, t[1]))
    sh.label(net, (t[0] + 8.89, t[1]))
sh.text("TB1 feeds: A = Node A, B = Node B, D/E = cameras.", 18, 110, 1.8)
sh.text("Every ground in the model meets here (HARDWARE-BOM.md 6.8).", 18, 114.5, 1.8)
sh.text("Node C is NOT on this rail: it runs from the cell (see Node C).", 18, 119, 1.8)

# =================================================================== CAMERAS
sh.box(16, 130, 182, 262, "Cameras - D and E, own nodes, 5 V")
sh.text("Header is for flashing only. 470 uF at each camera's own pins; never run", 18, 136, 1.8)
sh.text("a camera off another board's 3V3 regulator - it browns out at 300 mA peaks.", 18, 140.5, 1.8)
for ref, jref, cy, where in (("A4", "J2", 180, "entrance"), ("A5", "J3", 232, "container hallway")):
    cam = sh.place("ESP32-CAM", ref, 120, cy, "ESP32-CAM " + where)
    up_to(cam.p("5V"), "+5V", 4.0)
    down_to(cam.p("GND"), 4.0)
    sh.wire(cam.p("3V3"), (cam.p("3V3")[0] + 6.0, cam.p("3V3")[1]))
    sh.nc((cam.p("3V3")[0] + 6.0, cam.p("3V3")[1]))
    cp = sh.place("CP", None, 162, cy, "470u 16V")
    up_to(cp.p("+"), "+5V", 6.0); down_to(cp.p("-"), 6.0)
    jp = sh.place("Conn_1x04", jref, 70, cy - 3.81, "prog header")
    for pnum, cpin in (("1", "U0T"), ("2", "U0R"), ("3", "IO0")):
        sh.wire(jp.p(pnum), cam.p(cpin))
    down_to(jp.p("4"), 6.0)

# ===================================================================== NODE A
sh.box(16, 268, 240, 566, "Node A - common area (ESP32 DevKitC, mains)")
TIPA = 150.0
espA = sh.place("ESP32-DevKitC_NodeA", "A1", 55, 400, "ESP32-DevKitC")
up_to(espA.p("5V"), "+5V", 8.0)
up_to(espA.p("3V3"), "+3V3_A", 8.0)
down_to(espA.p("GND"), 8.0)
chA = Chan(76.2)
bme1 = sh.place("BME280", "U1", TIPA + 12.7, 300, "BME280 0x76")
powered(bme1, "+3V3_A", "VIN")
side_up(bme1.p("CSB"), "+3V3_A", 7.0, 6.0)
side_down(bme1.p("SDO"), 12.0, 9.0)
bh1 = sh.place("BH1750", "U2", TIPA + 12.7, 334, "BH1750 0x23")
powered(bh1, "+3V3_A")
side_down(bh1.p("ADDR"), 7.0, 6.0)
ina1 = sh.place("INA219", "U3", TIPA + 13.97, 368, "INA219 0x40")
powered(ina1, "+3V3_A")
side_up(ina1.p("VIN+"), "+3V3_A", 9.0, 7.0)
sh.wire(ina1.p("VIN-"), (ina1.p("VIN-")[0] + 13.97, ina1.p("VIN-")[1]))
sh.label("LIGHT_A", (ina1.p("VIN-")[0] + 13.97, ina1.p("VIN-")[1]))
pir1 = sh.place("AM312", "U4", TIPA + 12.7, 402, "AM312")
powered(pir1, "+3V3_A")
pir2 = sh.place("AM312", "U5", TIPA + 12.7, 430, "AM312")
powered(pir2, "+3V3_A")
ds1 = sh.place("DS18B20", "U6", TIPA + 10.16, 458, "DS18B20 floor")
powered(ds1, "+3V3_A", "VDD")
bz1 = sh.place("Buzzer", "BZ1", TIPA + 8.89, 490, "active 3.3V")
down_to(bz1.p("-"), 5.0)
gateA = sh.led_group(TIPA + 6.35, 530, 3, ("label", "LIGHT_A"))
sh.net(chA.n(), [espA.p("GPIO21"), bme1.p("SDA"), bh1.p("SDA"), ina1.p("SDA")])
sh.net(chA.n(), [espA.p("GPIO22"), bme1.p("SCL"), bh1.p("SCL"), ina1.p("SCL")])
sh.net(chA.n(), [espA.p("GPIO27"), pir1.p("OUT")])
sh.net(chA.n(), [espA.p("GPIO26"), pir2.p("OUT")])
sh.net(chA.n(), [espA.p("GPIO4"), ds1.p("DQ")])
pullup(TIPA - 10.16, ds1.p("DQ")[1], "+3V3_A")
sh.net(chA.n(), [espA.p("GPIO25")] + gateA)
sh.net(chA.n(), [espA.p("GPIO33"), (bz1.p("+")[0], bz1.p("+")[1], 'V', 5.0)])
sh.nc(espA.p("GPIO34")); sh.nc(espA.p("GPIO35"))
sh.text("GPIO34 / GPIO35 are free. DESIGN.md 4.2 assigns them to an MQ-2 gas", 18, 544, 1.8)
sh.text("sensor and a leak probe; HARDWARE-BOM.md 1 lists neither part. Resolve", 18, 548.5, 1.8)
sh.text("before week 2 - both are ADC1 pins, so the assignment still works.", 18, 553, 1.8)
sh.text("LIGHT_A is the lighting rail: it is fed from +3V3_A through U3, so U3", 18, 557.5, 1.8)
sh.text("measures exactly what the lighting draws.", 18, 562, 1.8)

# ===================================================================== NODE B
sh.box(248, 268, 474, 566, "Node B - corridor and room 2 (ESP32 DevKitC, mains)")
TIPB = 380.0
espB = sh.place("ESP32-DevKitC_NodeB", "A2", 285, 395, "ESP32-DevKitC")
up_to(espB.p("5V"), "+5V", 8.0)
up_to(espB.p("3V3"), "+3V3_B", 8.0)
down_to(espB.p("GND"), 8.0)
chB = Chan(306.0)
rc = sh.place("RC522", "U7", TIPB + 15.24, 300, "RC522 RFID")
powered(rc, "+3V3_B", "3.3V")
sh.wire(rc.p("IRQ"), (rc.p("IRQ")[0] - 5.0, rc.p("IRQ")[1]))
sh.nc((rc.p("IRQ")[0] - 5.0, rc.p("IRQ")[1]))
bme2 = sh.place("BME280", "U8", TIPB + 12.7, 352, "BME280 0x77")
powered(bme2, "+3V3_B", "VIN")
side_up(bme2.p("CSB"), "+3V3_B", 7.0, 6.0)
side_up(bme2.p("SDO"), "+3V3_B", 13.0, 11.0)
ds2 = sh.place("DS18B20", "U9", TIPB + 10.16, 386, "DS18B20 floor")
powered(ds2, "+3V3_B", "VDD")
pir3 = sh.place("AM312", "U10", TIPB + 12.7, 414, "AM312 corridor")
powered(pir3, "+3V3_B")
entry, entry_refs = [], []
for (ex, col, stub, what) in ((TIPB, "3mm green - open", 3.81, "door open"),
                              (TIPB + 20.32, "3mm red - closing", 8.89, "door closing")):
    r = sh.place("R", None, ex, 444, "220")
    led = sh.place("LED", None, ex, 460, col)
    entry_refs.append(led.ref)
    sh.wire((ex, 444 + 6.35), led.p("A"))
    down_to(led.p("K"), 5.0)
    entry.append((ex, 444 - 6.35, 'V', stub))
gateB = sh.led_group(TIPB + 6.35, 512, 3, ("pwr", "+3V3_B"))
sh.net(chB.n(), [espB.p("GPIO18"), rc.p("SCK")])
sh.net(chB.n(), [espB.p("GPIO19"), rc.p("MISO")])
sh.net(chB.n(), [espB.p("GPIO23"), rc.p("MOSI")])
sh.net(chB.n(), [espB.p("GPIO5"), rc.p("SDA/SS")])
sh.net(chB.n(), [espB.p("GPIO17"), rc.p("RST")])
sh.net(chB.n(), [espB.p("GPIO21"), bme2.p("SDA")])
sh.net(chB.n(), [espB.p("GPIO22"), bme2.p("SCL")])
sh.net(chB.n(), [espB.p("GPIO4"), ds2.p("DQ")])
pullup(TIPB - 10.16, ds2.p("DQ")[1], "+3V3_B")
sh.net(chB.n(), [espB.p("GPIO27"), pir3.p("OUT")])
sh.net(chB.n(), [espB.p("GPIO16"), entry[0]])
sh.net(chB.n(), [espB.p("GPIO13"), entry[1]])
sh.net(chB.n(), [espB.p("GPIO25")] + gateB)
sh.text("RC522 is the only SPI device and is 3.3 V only - 5 V on VCC destroys it.", 250, 544, 1.8)
sh.text("U8 sits at 0x77 (SDO high) so it can share a bus with a 0x76 part later.", 250, 548.5, 1.8)
sh.text(f"{entry_refs[0]} / {entry_refs[1]} are the door state: no moving doors in the model (D19, W11).", 250, 553, 1.8)

# ===================================================================== NODE C
sh.box(486, 20, 834, 258, "Node C - room 1 (FireBeetle ESP32-E, solar + LiPo, deep sleep)")
TIPC = 640.0
fb = sh.place("FireBeetle-ESP32-E", "A3", 545, 95, "FireBeetle ESP32-E")
up_to(fb.p("3V3"), "+3V3_C", 8.0)
down_to(fb.p("GND"), 8.0)
sh.wire(fb.p("BAT+"), (fb.p("BAT+")[0] - 13.97, fb.p("BAT+")[1]))
sh.label("VBAT", (fb.p("BAT+")[0] - 13.97, fb.p("BAT+")[1]))
sh.poly([fb.p("BAT-"), (fb.p("BAT-")[0] - 8.0, fb.p("BAT-")[1]),
         (fb.p("BAT-")[0] - 8.0, fb.p("BAT-")[1] + 6.0)])
sh.pwr("GND", (fb.p("BAT-")[0] - 8.0, fb.p("BAT-")[1] + 6.0))
chC = Chan(566.0)
bme3 = sh.place("BME280", "U11", TIPC + 12.7, 50, "BME280 0x76")
powered(bme3, "+3V3_C", "VIN")
side_up(bme3.p("CSB"), "+3V3_C", 7.0, 6.0)
side_down(bme3.p("SDO"), 12.0, 9.0)
ds3 = sh.place("DS18B20", "U12", TIPC + 10.16, 85, "DS18B20 floor")
powered(ds3, "+3V3_C", "VDD")
ina2 = sh.place("INA219", "U13", TIPC + 13.97, 120, "INA219 0x40 battery")
powered(ina2, "+3V3_C")
sh.wire(ina2.p("VIN+"), (ina2.p("VIN+")[0] + 10.16, ina2.p("VIN+")[1]))
sh.label("CELL+", (ina2.p("VIN+")[0] + 10.16, ina2.p("VIN+")[1]))
sh.wire(ina2.p("VIN-"), (ina2.p("VIN-")[0] + 10.16, ina2.p("VIN-")[1]))
sh.label("VBAT", (ina2.p("VIN-")[0] + 10.16, ina2.p("VIN-")[1]))
gateC = sh.led_group(TIPC + 6.35, 168, 2, ("pwr", "+3V3_C"), gap=30.48)
sh.net(chC.n(), [fb.p("IO21/SDA"), bme3.p("SDA"), ina2.p("SDA")])
sh.net(chC.n(), [fb.p("IO22/SCL"), bme3.p("SCL"), ina2.p("SCL")])
sh.net(chC.n(), [fb.p("IO4/D9"), ds3.p("DQ")])
pullup(TIPC - 10.16, ds3.p("DQ")[1], "+3V3_C")
sh.net(chC.n(), [fb.p("IO25/D2")] + gateC)
# --- solar / battery chain
pv = sh.place("Solar_6V_2W", "PV1", 512, 209.73, "6V 2W panel")
d9 = sh.place("D_Schottky", "D11", 542.78, 205.92, "1N5819 (DNP)")
sh.wire(pv.p("+"), d9.p("A"))
m1 = sh.place("CN3065", "M1", 580, 211, "CN3065 solar charger")
sh.wire(d9.p("K"), m1.p("IN+"))
sh.poly([pv.p("-"), (pv.p("-")[0] + 4.0, pv.p("-")[1]),
         (pv.p("-")[0] + 4.0, m1.p("IN-")[1]), m1.p("IN-")])
bt = sh.place("LiPo_1000mAh", "BT1", 625, 214.81, "1000 mAh protected")
sh.wire(m1.p("BAT+"), bt.p("+"))
sh.label("CELL+", (606, m1.p("BAT+")[1]))
sh.junction(((m1.p("BAT+")[0] + bt.p("+")[0]) / 2, m1.p("BAT+")[1])) if False else None
down_to(bt.p("-"), 6.0)
sh.poly([m1.p("BAT-"), (m1.p("BAT-")[0] + 5.0, m1.p("BAT-")[1]),
         (m1.p("BAT-")[0] + 5.0, m1.p("BAT-")[1] + 8.0)])
sh.pwr("GND", (m1.p("BAT-")[0] + 5.0, m1.p("BAT-")[1] + 8.0))
sh.poly([(d9.p("K")[0] + 2.54, d9.p("K")[1]), (d9.p("K")[0] + 2.54, d9.p("K")[1] - 7.62)])
sh.flag((d9.p("K")[0] + 2.54, d9.p("K")[1] - 7.62))
sh.junction((d9.p("K")[0] + 2.54, d9.p("K")[1]))
sh.poly([(fb.p("BAT+")[0] - 7.62, fb.p("BAT+")[1]),
         (fb.p("BAT+")[0] - 7.62, fb.p("BAT+")[1] - 7.62)])
sh.flag((fb.p("BAT+")[0] - 7.62, fb.p("BAT+")[1] - 7.62))
sh.junction((fb.p("BAT+")[0] - 7.62, fb.p("BAT+")[1]))
sh.text("D11 only if M1 has no reverse blocking of its own (P4).", 488, 228, 1.8)
sh.text("Do not substitute TP4056: it brown-out loops on a sagging panel.", 488, 232.5, 1.8)
sh.text("U13 sits high-side between the cell and the board, so the node", 488, 237, 1.8)
sh.text("measures its own harvest and its own draw.", 488, 241.5, 1.8)
sh.text("Node C shares GND with the mains rail - one common ground, warning 8.", 488, 246, 1.8)
sh.text("+3V3_C is the FireBeetle regulator. The three 3V3 rails are separate nets", 488, 250.5, 1.8)
sh.text("on purpose: paralleling three regulators is not a thing you do.", 488, 255, 1.8)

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

# ===================================================================== NOTES
sh.box(486, 266, 834, 516, "Read this before wiring anything")
NOTES = [
 ("Where these nets come from", True),
 ("Pin numbers follow docs/DESIGN.md 4.2; parts and quantities follow", False),
 ("docs/HARDWARE-BOM.md. Board symbols show only the pins each node uses.", False),
 ("", False),
 ("Power", True),
 ("1  Nodes A, B and both cameras run off the 5 V mains rail. Node C runs off", False),
 ("   the cell. DESIGN.md 4.1 still shows the older single merged rail; the BOM", False),
 ("   of 9 Nov splits them, and this sheet follows the BOM.", False),
 ("2  +3V3_A, +3V3_B and +3V3_C are three separate nets. Each is one board's", False),
 ("   own regulator output. Never link them.", False),
 ("3  One common ground, at TB1. Floating grounds give drifting readings and", False),
 ("   you will lose days to it in software.", False),
 ("", False),
 ("Parts that bite", True),
 ("4  RC522 is 3.3 V only. 5 V on VCC destroys it. Only SPI device on the model.", False),
 ("5  ESP32-CAM pulls 300 mA peaks: 470 uF at its own pins, fed from the 5 V", False),
 ("   rail, never from another board's 3V3 regulator.", False),
 ("6  Each DS18B20 bus needs one 4.7 kOhm pull-up, not one per sensor.", False),
 ("7  I2C addresses: BME280 0x76 / 0x77, BH1750 0x23, INA219 0x40. Only two", False),
 ("   BME280 can share a bus - the address pin has two states and no third.", False),
 ("8  GPIO 6-11 are the flash chip. GPIO 34-39 are input-only: no LED, no", False),
 ("   buzzer, no output of any kind on those.", False),
 ("9  100 nF from VCC to GND at every sensor (W8). Not drawn per part here;", False),
 ("   fit them anyway.", False),
 ("", False),
 ("Not on this sheet", True),
 ("S9 LD2410 radar, S10 MH-Z19C CO2, S11 LD2450 and A2 WS2812B are could-haves.", False),
 ("A5 relay and the fourth BME280 are spares. Door contacts, strikes and a", False),
 ("per-room RC522 are building-level parts, excluded from the model (BOM 1b).", False),
 ("", False),
 ("Wiring", True),
 ("Silicone 26 AWG for every run inside the model (W4). Dupont jumper wire is", False),
 ("solid-core and snaps where it leaves a printed channel - that is the single", False),
 ("most common way a demo dies on the day. JST-XH at every room (W5).", False),
]
_y = 278.0
for txt, bold in NOTES:
    if txt:
        sh.text(txt, 490, _y, 2.2 if bold else 1.9, "left top", bold)
    _y += 5.2 if bold else 4.6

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
       '    (title "HouseMe! - wiring of the 1:25 model")',
       '    (date "2026-11-11")',
       '    (rev "A")',
       '    (company "Challenge 3 - PR.Student Housing BV - Fontys ICT")',
       '    (comment 1 "Nets from docs/DESIGN.md 4.2; parts from docs/HARDWARE-BOM.md")',
       '    (comment 2 "Board symbols show only the pins used on that node")',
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
