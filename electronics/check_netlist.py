#!/usr/bin/env python3
"""Read the exported KiCad netlist back and check every signal against the pin map.

    kicad-cli sch export netlist --format kicadsexpr -o housing_wiring.net housing_wiring.kicad_sch
    python3 check_netlist.py

ERC only proves the sheet is electrically legal. This proves it is the circuit we meant:
each expected group of pins must share exactly one net, and no two groups may share one.
"""
import re, sys, os

NET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "housing_wiring.net")
txt = open(NET).read()

nets = {}
for block in re.split(r'\(net\s*\(code', txt.split("(nets", 1)[1])[1:]:
    name = re.search(r'\(name "([^"]*)"\)', block).group(1)
    nets[name] = {f"{r}.{p}" for r, p in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', block)}

def net_of(node):
    hits = [n for n, s in nets.items() if node in s]
    return hits[0] if len(hits) == 1 else None

# (ref, pin number) groups that must be one net. Pin numbers: ESP = GPIO number.
EXPECT = {}
def room(n):
    a, p = f"A{n}", f"U{n}0"
    EXPECT.update({
        f"R{n} SDA":  [f"{a}.21", f"{p}1.4", f"{p}2.4"],
        f"R{n} SCL":  [f"{a}.22", f"{p}1.3", f"{p}2.3"],
        f"R{n} 1W":   [f"{a}.4",  f"{p}3.2"],
        f"R{n} leak+": [f"{a}.32", f"{p}4.1"],
        f"R{n} leakS": [f"{a}.34", f"{p}4.2"],
        f"R{n} R":    [f"{a}.25", f"D{n}01.2"],
        f"R{n} G":    [f"{a}.26", f"D{n}01.3"],
        f"R{n} B":    [f"{a}.27", f"D{n}01.4"],
        f"+5V_R{n}":  [f"{a}.5V", f"{p}2.6"],            # room fed through its INA226
        f"+3V3_R{n}": [f"{a}.3V3", f"{p}1.1", f"{p}1.5", f"{p}2.1", f"{p}3.3"],
    })
room(1); room(2)
EXPECT.update({
    "C SDA":  ["A3.21", "U301.4", "U302.3", "U303.4"],
    "C SCL":  ["A3.22", "U301.3", "U302.4", "U303.3"],
    "C 1W":   ["A3.4", "U304.2"],
    "C PIR1": ["A3.35", "U305.2"],
    "C PIR2": ["A3.13", "U306.2"],
    "C CO2 TX->RX2": ["A3.16", "U307.3"],
    "C CO2 RX<-TX2": ["A3.17", "U307.4"],
    "C leak+": ["A3.32", "U308.1"],
    "C leakS": ["A3.34", "U308.2"],
    "C R": ["A3.25", "D301.2"], "C G": ["A3.26", "D301.3"], "C B": ["A3.27", "D301.4"],
    "E SS": ["A4.5", "U401.2"], "E SCK": ["A4.18", "U401.3"], "E MOSI": ["A4.23", "U401.4"],
    "E MISO": ["A4.19", "U401.5"], "E RST": ["A4.14", "U401.7"],
    "E SDA": ["A4.21", "U402.4", "U403.4"], "E SCL": ["A4.22", "U402.3", "U403.3"],
    "E buzzer": ["A4.33", "BZ401.1"],
    "E red": ["A4.25", "D401.2"], "E green": ["A4.26", "D401.3"],
    "+3V3_E": ["A4.3V3", "U401.1", "U402.1", "U403.1", "BZ401.2"],
    "+3V3_C": ["A3.3V3", "U301.1", "U302.2", "U303.1", "U304.3"],
    "+5V":    ["U303.6", "A3.5V", "A4.5V", "A5.1", "U305.1", "U306.1", "U307.1", "U102.5", "U202.5"],
    "VBANK":  ["BT1.3", "J1.1", "U303.5"],
    "PV+":    ["PV1.1", "U403.5"],
    "VCHG":   ["U403.6", "BT1.1"],
})
MUST_NOT_SHARE = ["+5V", "+5V_R1", "+5V_R2", "VBANK", "+3V3_R1", "+3V3_R2", "+3V3_C", "+3V3_E", "PV+", "VCHG"]

fail = 0
seen = {}
for name, group in EXPECT.items():
    ns = {net_of(x) for x in group}
    if None in ns or len(ns) != 1:
        fail += 1
        print(f"FAIL {name}: " + ", ".join(f"{x}->{net_of(x)}" for x in group))
        continue
    n = ns.pop()
    if n in seen:
        fail += 1
        print(f"FAIL {name} shares net {n} with {seen[n]}")
    seen[n] = name
# RC522 must never touch 5 V
for bad in ("+5V", "VBANK"):
    if net_of("U401.1") == net_of(EXPECT[bad][0]):
        fail += 1; print("FAIL RC522 supply is on", bad)
# every listed part's GND pin on the single GND net
gnd = net_of("A1.GND")
for ref, pin in [("A2","GND"),("A3","GND"),("A4","GND"),("A5","2"),("BT1","4"),("J1","2"),("PV1","2"),("BT1","2")]:
    if net_of(f"{ref}.{pin}") != gnd:
        fail += 1; print(f"FAIL {ref}.{pin} not on common GND")
print(f"{len(EXPECT)} groups checked, {len(nets)} nets in file, {fail} failures")
sys.exit(1 if fail else 0)
