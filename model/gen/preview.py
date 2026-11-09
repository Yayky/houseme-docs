"""Render the whole building assembled from a generated kit.

    python3 preview.py ../print/kit_1-25 ../print/assembly_1-25.png 25
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from meshtools import read_stl, weld, render
kit, out, scale = sys.argv[1], sys.argv[2], float(sys.argv[3])
r = lambda at25: round(at25*25.0/scale, 3)
BX, BY, CORR, PL, H = r(98), r(240), r(96), r(48), r(104)
PLATE = max(1.2, r(2.0)); TRAY = max(6.0, r(8.0))
YA, YC, YB = 0.0, BY, BY + CORR
Z0, Z1 = PL, PL + H
cache = {}
def place(name, x, y, z, rot180=False):
    if name not in cache:
        V, F = read_stl(os.path.join(kit, name + '.stl')); V, F, _ = weld(V, F, 1e-5)
        V[:, 2] -= V[:, 2].min()   # keep x/y: parts are drawn in module coordinates
        cache[name] = (V, F)
    V, F = cache[name]
    V = V.copy()
    if rot180:
        V = np.column_stack([BX - V[:,0], BY - V[:,1], V[:,2]])
    return (V + np.array([x, y, z]), F)
P = []
# plinths + their decks
for (nm, dk, x, y) in [("plinth_2bay","gf_deck_2bay",0,YA), ("plinth_1bay","gf_deck_1bay",2*BX,YA),
                       ("plinth_hall2","gf_deck_hall2",0,YC), ("plinth_hall1","gf_deck_hall1",2*BX,YC),
                       ("plinth_2bay","gf_deck_2bay",0,YB), ("plinth_1bay","gf_deck_1bay",2*BX,YB)]:
    P.append(place(nm, x, y, 0)); P.append(place(dk, x, y, PL - PLATE))
# ground floor + ceiling decks
for (nm, dk, x, y) in [("gf_kitchen_2bay","gf_deck_2bay",0,YA), ("gf_kitchen_1bay","gf_deck_1bay",2*BX,YA),
                       ("gf_hall_2bay","gf_deck_hall2",0,YC), ("gf_hall_1bay","gf_deck_hall1",2*BX,YC),
                       ("gf_lounge_2bay","gf_deck_2bay",0,YB), ("gf_lounge_1bay","gf_deck_1bay",2*BX,YB)]:
    P.append(place(nm, x, y, Z0)); P.append(place(dk, x, y, Z0 + H - PLATE))
P.append(place("stair", 2*BX, YC, Z0))
# first floor: six rooms, doors facing the corridor
for b in range(3):
    P.append(place("room_shell" if b == 0 else "room_shell_plain", b*BX, YA, Z1, rot180=True))
    P.append(place("room_shell" if b == 0 else "room_shell_plain", b*BX, YB, Z1))
    for y in (YA, YB):
        P.append(place("room_tray", b*BX, y, Z1 + H - TRAY))
        P.append(place("roof_tile", b*BX, y, Z1 + H - PLATE))
P.append(place("ff_corr_2bay", 0, YC, Z1)); P.append(place("ff_corr_1bay", 2*BX, YC, Z1))
P.append(place("gf_deck_hall2", 0, YC, Z1 + H - PLATE)); P.append(place("gf_deck_hall1", 2*BX, YC, Z1 + H - PLATE))
off = 0; VS = []; FS = []
for V, F in P:
    VS.append(V); FS.append(F + off); off += len(V)
V = np.vstack(VS); F = np.vstack(FS)
print('assembly bbox', np.round(V.max(0)-V.min(0), 1), 'tris', len(F))
views = [('iso front-left', (-1,-1.1,-0.55)), ('iso entrance side', (-1.3,0.25,-0.45)),
         ('top', (0,0,-1)), ('long facade', (1,0,-0.001))]
W, Hh = 900, 760
sheet = Image.new('L', (W*2, Hh*2), 255)
for k,(lab,d) in enumerate(views):
    img,_ = render(V, F, d, W, Hh)
    sheet.paste(Image.fromarray(img), ((k%2)*W, (k//2)*Hh))
sheet.save(out); print(out)
