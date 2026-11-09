"""HouseMe! printable kit — parametric source for every printed part.

One source, any scale. Run with:
    blender --background --factory-startup --python housekit.py -- --scale 25 --out DIR

Design rules baked in (see docs/DESIGN.md 3.2):
  * every vertical part is a floorless tube, printed open end up -> zero supports
  * every horizontal part is a flat plate that drops in on brackets
  * fit clearances, cable chase and minimum wall are ABSOLUTE: they never scale,
    because 26 AWG wire and a JST-XH plug do not get smaller when the model does.
"""
import sys, os, math, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blkit as K


class P:
    """Parameter set. Real-world millimetres divided by `scale`, except where noted."""

    def __init__(self, scale=25.0, wall=None):
        self.scale = s = scale
        r = lambda real: round(real / s, 3)          # scaled from real building mm

        # ---- scaled: the building itself ------------------------------------
        # Base figures are the agreed 1:25 module, rounded off the real
        # 20 ft container (6058 x 2438 x 2591 mm) so that every dimension in
        # the kit is a whole number of millimetres at 1:25. Other scales are
        # derived from these, not from the real building, so a 1:50 part is
        # exactly half a 1:25 part.
        k = 25.0 / s
        r = lambda at25: round(at25 * k, 3)

        self.BX   = r(98)            # container width   (real 2438)
        self.BY   = r(240)           # container length  (real 6058)
        self.H    = r(104)           # storey pitch      (real 2600)
        self.PLINTH = r(48)          # service void      (real 1200)
        self.CORR = r(96)            # corridor width    (real 2400)
        self.DOOR_W, self.DOOR_H = r(36), r(80)
        self.DDOOR_W = r(72)         # double door, common area
        self.WIN_W, self.WIN_H, self.WIN_SILL = r(58), r(38), r(31)
        self.ENTR_W, self.ENTR_H = r(44), r(84)

        # ---- absolute: printer and hardware, never scaled --------------------
        self.CLR   = 0.25            # clearance per side on every sliding fit
        self.WALL  = wall if wall else max(1.2, r(1.6))  # 1.6 @1:25, floored at 1.2
        self.CHASE = 8.0             # must pass a crimped JST-XH 4-pin plug
        self.RIB   = max(1.2, r(1.2))
        self.PLATE = max(1.2, r(2.0))   # deck / tile thickness, 2.0 @1:25
        self.POST  = max(6.0, r(8.0))   # corner post, square, 8.0 @1:25
        self.PIN_D = self.POST - 3.0   # 5.0 @1:25
        self.PIN_H = max(3.0, r(4.0))
        self.SOCK_D = self.PIN_D + 2 * self.CLR
        self.SOCK_H = self.PIN_H + 0.8
        self.BRK   = 2.0             # tray/deck support bracket, square section
        self.TRAY_H = max(6.0, r(8.0))   # ceiling cavity depth, 8.0 @1:25
        self.REVEAL = 0.8            # recessed door/window frame depth

        # derived
        self.rib_x0 = self.BX - self.WALL - self.CHASE - self.RIB
        self.rib_x1 = self.rib_x0 + self.RIB
        self.room_x0, self.room_x1 = self.WALL, self.rib_x0
        self.room_y0, self.room_y1 = self.WALL, self.BY - self.WALL
        self.room_cx = (self.room_x0 + self.room_x1) / 2

    def posts(self):
        """Four corner posts, at the module's outer corners."""
        p, W, BX, BY = self.POST, self.WALL, self.BX, self.BY
        return [(W, W), (BX - W - p, W), (W, BY - W - p), (BX - W - p, BY - W - p)]


# --------------------------------------------------------------------------- #
#  shared sub-assemblies
# --------------------------------------------------------------------------- #

def _tube_walls(p, h, ops):
    W, BX, BY = p.WALL, p.BX, p.BY
    ops += [("+", K.box(0, 0, 0, W, BY, h)),
            ("+", K.box(BX - W, 0, 0, BX, BY, h)),
            ("+", K.box(0, 0, 0, BX, W, h)),
            ("+", K.box(0, BY - W, 0, BX, BY, h))]


def _posts_and_pins(p, h, ops, socket=True, pin=True):
    for (x, y) in p.posts():
        ops.append(("+", K.box(x, y, 0, x + p.POST, y + p.POST, h)))
    for (x, y) in p.posts():
        cx, cy = x + p.POST / 2, y + p.POST / 2
        if pin:
            ops.append(("+", K.cyl(cx, cy, h, h + p.PIN_H, p.PIN_D)))
        if socket:
            ops.append(("-", K.cyl(cx, cy, -0.1, p.SOCK_H, p.SOCK_D)))


def _chase_rib(p, z0, z1, ops):
    ops.append(("+", K.box(p.rib_x0, p.WALL, z0, p.rib_x1, p.BY - p.WALL, z1)))


def _shelf(p, z_top, ops, span_chase=False):
    """Brackets whose top face is at z_top: 4 corner shoulders + wall pads.
    Shoulders only ever grow inwards, so nothing pokes outside the module."""
    b, t = p.BRK, z_top
    x1 = p.BX - p.WALL if span_chase else p.rib_x0
    x0 = p.WALL
    cy = p.BY / 2
    for (x, y) in p.posts():
        if not span_chase and x > p.room_cx:
            x = p.rib_x0 - p.POST
        ax0, ax1 = x, x + p.POST
        ay0, ay1 = y, y + p.POST
        if ax0 <= (x0 + x1) / 2: ax1 += b
        else: ax0 -= b
        if ay0 <= cy: ay1 += b
        else: ay0 -= b
        ops.append(("+", K.box(ax0, ay0, t - b, ax1, ay1, t)))
    L = 6 * p.BRK
    for fy in (0.3, 0.7):
        y = p.WALL + (p.BY - 2 * p.WALL) * fy
        ops.append(("+", K.box(p.WALL, y, t - b, p.WALL + b, y + L, t)))
        ops.append(("+", K.box(x1 - b, y, t - b, x1, y + L, t)))
    for fx in (0.5,):
        x = min(p.room_x0 + (x1 - p.room_x0) * fx, x1 - L)
        ops.append(("+", K.box(x, p.WALL, t - b, x + L, p.WALL + b, t)))
        ops.append(("+", K.box(x, p.BY - p.WALL - b, t - b, x + L, p.BY - p.WALL, t)))


def _opening(p, ops, wall, cx, z0, w, h, reveal=True):
    """Cut an opening with a recessed outer frame so the module stays in-grid."""
    W, BX, BY, R = p.WALL, p.BX, p.BY, p.REVEAL
    z0 = z0 if z0 > 0 else -1.0
    if wall == "y0":
        ops.append(("-", K.box(cx - w / 2, -1, z0, cx + w / 2, W + 1, max(z0, 0) + h)))
        if reveal:
            ops.append(("-", K.box(cx - w / 2 - 2, -1, z0 - 2 if z0 > 0 else -1.5,
                                   cx + w / 2 + 2, R, max(z0, 0) + h + 2)))
    elif wall == "y1":
        ops.append(("-", K.box(cx - w / 2, BY - W - 1, z0, cx + w / 2, BY + 1, max(z0, 0) + h)))
        if reveal:
            ops.append(("-", K.box(cx - w / 2 - 2, BY - R, z0 - 2 if z0 > 0 else -1.5,
                                   cx + w / 2 + 2, BY + 1, max(z0, 0) + h + 2)))
    elif wall == "x0":
        ops.append(("-", K.box(-1, cx - w / 2, z0, W + 1, cx + w / 2, max(z0, 0) + h)))
        if reveal:
            ops.append(("-", K.box(-1, cx - w / 2 - 2, z0 - 2 if z0 > 0 else -1.5,
                                   R, cx + w / 2 + 2, max(z0, 0) + h + 2)))
    elif wall == "x1":
        ops.append(("-", K.box(BX - W - 1, cx - w / 2, z0, BX + 1, cx + w / 2, max(z0, 0) + h)))
        if reveal:
            ops.append(("-", K.box(BX - R, cx - w / 2 - 2, z0 - 2 if z0 > 0 else -1.5,
                                   BX + 1, cx + w / 2 + 2, max(z0, 0) + h + 2)))


# --------------------------------------------------------------------------- #
#  parts
# --------------------------------------------------------------------------- #

def room_shell(p, plain=False):
    """Container room: floorless tube, door one end, window the other, cable chase."""
    h = p.H
    ops = []
    _tube_walls(p, h, ops)
    _chase_rib(p, 0, h, ops)
    _posts_and_pins(p, h, ops)
    _shelf(p, h - p.TRAY_H, ops)
    _opening(p, ops, "y0", p.room_cx, 0, p.DOOR_W, p.DOOR_H)
    _opening(p, ops, "y1", p.room_cx, p.WIN_SILL, p.WIN_W, p.WIN_H)
    # cable slot: chase -> ceiling cavity
    sy, sh = p.BY / 2, p.TRAY_H - p.PLATE - 1.0
    ops.append(("-", K.box(p.rib_x0 - 1, sy - 12, h - p.TRAY_H + p.PLATE + 0.5,
                           p.rib_x1 + 1, sy + 12, h - p.TRAY_H + p.PLATE + 0.5 + sh)))
    return K.build(ops, "room_shell" + ("_plain" if plain else ""))


def room_tray(p):
    """Ceiling cassette: drops in on the shelf, carries the wiring, open on top.

    Built subtractively from one solid block so no two boolean operands ever
    share a coplanar face -- interleaved unions of touching boxes are what
    broke the first attempt.
    """
    c, h = p.CLR, p.TRAY_H
    x0, x1 = p.room_x0 + c, p.room_x1 - c
    y0, y1 = p.room_y0 + c, p.room_y1 - c
    tw = max(2.0, 3.0 * 25.0 / p.scale) if p.scale > 25 else 3.0
    tw = min(tw, (x1 - x0) / 6)
    lip = max(1.0, tw - 1.4)
    ops = [("+", K.box(x0, y0, 0, x1, y1, h))]
    # cavity
    ops.append(("-", K.box(x0 + tw, y0 + tw, p.PLATE, x1 - tw, y1 - tw, h + 1)))
    # rebate for the roof tile, flush with the tray top
    ops.append(("-", K.box(x0 + tw - lip, y0 + tw - lip, h - p.PLATE,
                           x1 - tw + lip, y1 - tw + lip, h + 1)))
    # corner notches clearing the two room-side posts
    for (px, py) in p.posts():
        if px > p.room_cx:
            continue
        ops.append(("-", K.box(px - c - 2, py - c - 2, -1,
                               px + p.POST + c, py + p.POST + c, h + 1)))
    # cable notch facing the chase
    sy = p.BY / 2
    ops.append(("-", K.box(x1 - tw - 1, sy - 11, p.PLATE + 0.01,
                           x1 + 1, sy + 11, h + 1)))
    # sensor drop holes through the tray floor
    for fy in (0.25, 0.5, 0.75):
        ops.append(("-", K.cyl((x0 + x1) / 2, y0 + (y1 - y0) * fy, -1, p.PLATE + 1, 4.0)))
    return K.build(ops, "room_tray")


def roof_tile(p):
    """Thin lid that drops into the tray rebate and hides the wiring."""
    c, h = p.CLR, p.TRAY_H
    x0r, x1r = p.room_x0 + c, p.room_x1 - c
    tw = max(2.0, 3.0 * 25.0 / p.scale) if p.scale > 25 else 3.0
    tw = min(tw, (x1r - x0r) / 6)
    lip = max(1.0, tw - 1.4)
    x0 = p.room_x0 + c + tw - lip + c
    x1 = p.room_x1 - c - tw + lip - c
    y0 = p.room_y0 + c + tw - lip + c
    y1 = p.room_y1 - c - tw + lip - c
    ops = [("+", K.box(x0, y0, 0, x1, y1, p.PLATE))]
    # finger notch at each end so it lifts out without a tool
    for yy in (y0, y1):
        ops.append(("-", K.cyl((x0 + x1) / 2, yy, -1, p.PLATE + 1, 7.0)))
    return K.build(ops, "roof_tile")


def deck_plate(p, nbays=1, cable_slots=True):
    """Flat floor/ceiling plate; drops onto the shelf of the tube below."""
    c = p.CLR
    x0, x1 = p.WALL + c, p.BX * nbays - p.WALL - c
    y0, y1 = p.WALL + c, p.BY - p.WALL - c
    ops = [("+", K.box(x0, y0, 0, x1, y1, p.PLATE))]
    for b in range(nbays):
        ox = b * p.BX
        for (px, py) in p.posts():
            ops.append(("-", K.box(ox + px - c - 2, py - c - 2, -1,
                                   ox + px + p.POST + c, py + p.POST + c, p.PLATE + 1)))
        if cable_slots:
            ops.append(("-", K.box(ox + p.rib_x1 + 1, p.BY / 2 - 12,
                                   -1, ox + p.BX - p.WALL - 1, p.BY / 2 + 12, p.PLATE + 1)))
    return K.build(ops, f"deck_{nbays}bay")


# --------------------------------------------------------------------------- #
#  ground floor / common area
# --------------------------------------------------------------------------- #

def _duct(p, x0, h, ops, clear=True):
    """Vertical cable duct standing against the +X wall of a bay."""
    w = p.CHASE
    dx0 = p.BX - p.WALL - w - p.RIB + x0
    y0 = 20.0
    y1 = y0 + 2.2 * w
    ops.append(("+", K.box(dx0 - p.RIB, y0 - p.RIB, 0, dx0 + w + p.RIB, y1 + p.RIB, h)))
    if clear:
        ops.append(("-", K.box(dx0, y0, -1, dx0 + w, y1, h + 1)))
    return (dx0, y0, dx0 + w, y1)


def base_tube(p, nbays=1, depth=None, h=None, walls=("x0", "x1", "y0", "y1"),
              openings=(), ducts=(0,), name="base_tube", plinth=False):
    """Ground-floor or plinth module. Floorless tube, walls only where the plan
    has them, 8x8 posts on every bay corner, cable ducts where asked for."""
    W = p.WALL
    LX = p.BX * nbays
    LY = depth if depth is not None else p.BY
    h = h if h is not None else (p.PLINTH if plinth else p.H)
    ops = []
    if "x0" in walls: ops.append(("+", K.box(0, 0, 0, W, LY, h)))
    if "x1" in walls: ops.append(("+", K.box(LX - W, 0, 0, LX, LY, h)))
    if "y0" in walls: ops.append(("+", K.box(0, 0, 0, LX, W, h)))
    if "y1" in walls: ops.append(("+", K.box(0, LY - W, 0, LX, LY, h)))
    # Edge beam on every open side. Without it the posts on that side are
    # free-standing islands and the module is not one printable piece.
    bh = p.POST
    if "x0" not in walls: ops.append(("+", K.box(0, 0, h - bh, W, LY, h)))
    if "x1" not in walls: ops.append(("+", K.box(LX - W, 0, h - bh, LX, LY, h)))
    if "y0" not in walls: ops.append(("+", K.box(0, 0, h - bh, LX, W, h)))
    if "y1" not in walls: ops.append(("+", K.box(0, LY - W, h - bh, LX, LY, h)))
    # posts on every bay corner
    pts = []
    for b in range(nbays + 1):
        px = min(max(b * p.BX - p.POST / 2, W), LX - W - p.POST)
        for py in (W, LY - W - p.POST):
            pts.append((px, py))
    for (x, y) in pts:
        ops.append(("+", K.box(x, y, 0, x + p.POST, y + p.POST, h)))
    for (x, y) in pts:
        cx, cy = x + p.POST / 2, y + p.POST / 2
        ops.append(("+", K.cyl(cx, cy, h, h + p.PIN_H, p.PIN_D)))
        # every module gets a socket, including the plinth: a plinth can then
        # sit on another plinth if the model is ever raised further.
        ops.append(("-", K.cyl(cx, cy, -0.1, p.SOCK_H, p.SOCK_D)))
    for b in ducts:
        _duct(p, b * p.BX, h, ops)
    # shelf for the deck plate
    b2, t = p.BRK, h - p.PLATE
    for (x, y) in pts:
        ax0, ax1 = x, x + p.POST
        ay0, ay1 = y, y + p.POST
        if x + p.POST / 2 <= LX / 2: ax1 += b2
        else: ax0 -= b2
        if y + p.POST / 2 <= LY / 2: ay1 += b2
        else: ay0 -= b2
        ops.append(("+", K.box(ax0, ay0, t - b2, ax1, ay1, t)))
    # pad length is absolute, so clamp it on the short corridor modules
    L = min(8 * p.BRK, (LY - 2 * W) / 3, (LX - 2 * W) / 3)
    for fy in (0.3, 0.7):
        yy = min(W + (LY - 2 * W) * fy, LY - W - L)
        ops.append(("+", K.box(W, yy, t - b2, W + b2, yy + L, t)))
        ops.append(("+", K.box(LX - W - b2, yy, t - b2, LX - W, yy + L, t)))
    for b in range(nbays):
        xx = min(b * p.BX + p.BX / 2, LX - W - L)
        ops.append(("+", K.box(xx, W, t - b2, xx + L, W + b2, t)))
        ops.append(("+", K.box(xx, LY - W - b2, t - b2, xx + L, LY - W, t)))
    # openings: (wall, centre, z0, width, height)
    for (wall, cx, z0, w, hh) in openings:
        _opening(p, ops, wall, cx, z0, w, hh)
    part = K.build(ops, name)
    return part


def base_deck(p, nbays=1, depth=None, ducts=(0,), name="base_deck", stairwell=False):
    c, W = p.CLR, p.WALL
    LX = p.BX * nbays
    LY = depth if depth is not None else p.BY
    ops = [("+", K.box(W + c, W + c, 0, LX - W - c, LY - W - c, p.PLATE))]
    for b in range(nbays + 1):
        px = min(max(b * p.BX - p.POST / 2, W), LX - W - p.POST)
        for py in (W, LY - W - p.POST):
            ops.append(("-", K.box(px - c - 2, py - c - 2, -1,
                                   px + p.POST + c, py + p.POST + c, p.PLATE + 1)))
    for b in ducts:
        dx0 = p.BX - p.WALL - p.CHASE - p.RIB + b * p.BX
        ops.append(("-", K.box(dx0 - c, 20.0 - c, -1,
                               dx0 + p.CHASE + c, 20.0 + 2.2 * p.CHASE + c, p.PLATE + 1)))
    if stairwell:
        # the flight arrives through this hole; the last tread is level with
        # the deck, so the opening stops one going short of the far wall.
        n = max(12, int(round(p.H / (170.0 / p.scale))))
        if n % 2: n += 1
        going = (p.CORR - 3 * p.WALL) / (n // 2 + 1)
        g = 0.6                     # keep the opening clear of the post notches
        ops.append(("-", K.box(p.WALL + p.POST + c + g, p.WALL + p.POST + c + g, -1,
                               LX - p.WALL - p.POST - c - g,
                               LY - p.WALL - p.POST - c - g - going, p.PLATE + 1)))
    return K.build(ops, name)


def stair(p):
    """U-stair, two flights parallel to the entrance door, inside the corridor bay.

    Hollow stepped shell, open underneath: every step soffit becomes a short
    bridge the length of one going, which FDM handles without support.
    """
    rise_total = p.H
    n = max(12, int(round(rise_total / (6.8 * 25.0 / p.scale))))
    if n % 2: n += 1
    rise = rise_total / n
    half = n // 2
    going = (p.CORR - 3 * p.WALL) / (half + 1)
    t = max(2.0, p.PLATE)
    LY = p.CORR
    fw = (p.BX - 3 * p.WALL) / 2 - 1.0            # flight width
    x_a0, x_a1 = p.WALL, p.WALL + fw
    x_b0, x_b1 = p.BX - p.WALL - fw, p.BX - p.WALL
    land_z = half * rise
    ly1 = LY - p.WALL - half * going      # head of flight A / foot of flight B
    ops = []
    # Flight A climbs in -y. Material height falls off with y, so each tread
    # box runs from the head of the flight back to its own riser: the boxes
    # nest instead of abutting, which is what keeps the union manifold.
    for i in range(1, half + 1):
        y_back = LY - p.WALL - (i - 1) * going
        ops.append(("+", K.box(x_a0, ly1, 0, x_a1, y_back, i * rise)))
    # landing, left solid so its soffit never has to bridge the bay
    ops.append(("+", K.box(x_a0, p.WALL, 0, x_b1, ly1, land_z)))
    # flight B climbs back in +y
    for i in range(1, n - half + 1):
        y_front = ly1 + (i - 1) * going
        ops.append(("+", K.box(x_b0, y_front, 0, x_b1, LY - p.WALL, land_z + i * rise)))
    # hollow both flights, open underneath: each soffit becomes one short bridge
    cav = []
    for i in range(1, half + 1):
        y_back = LY - p.WALL - (i - 1) * going
        cav.append(K.box(x_a0 + t, ly1 + t, -1, x_a1 - t, y_back, i * rise - t))
    for i in range(1, n - half + 1):
        y_front = ly1 + (i - 1) * going
        cav.append(K.box(x_b0 + t, y_front, -1, x_b1 - t, LY - p.WALL - t,
                         land_z + i * rise - t))
    for cbox in cav:
        ops.append(("-", cbox))
    # clear the bay's four corner posts
    c = p.CLR
    for px in (p.WALL, p.BX - p.WALL - p.POST):
        for py in (p.WALL, LY - p.WALL - p.POST):
            ops.append(("-", K.box(px - c, py - c, -1,
                                   px + p.POST + c, py + p.POST + c, p.H + 1)))
    return K.build(ops, "stair")


# --------------------------------------------------------------------------- #
#  the building, as a parts list
# --------------------------------------------------------------------------- #

def ground_floor_parts(p):
    """3 bays per side, corridor down the middle, entrance mid long facade."""
    BY, CO, H = p.BY, p.CORR, p.H
    ddx = p.BX / 2                       # double door centred on the middle bay
    W, Hw, SL = p.WIN_W, p.WIN_H, p.WIN_SILL

    def win(wall, *centres):
        return [(wall, c, SL, W, Hw) for c in centres]

    out = {}
    # kitchen / dining row: 2-bay module + 1-bay module, open to the corridor
    out["gf_kitchen_2bay"] = lambda: base_tube(
        p, 2, BY, H, walls=("x0", "y0"), ducts=(0, 1), name="gf_kitchen_2bay",
        openings=win("x0", BY * 0.3, BY * 0.7) + win("y0", p.BX))
    out["gf_kitchen_1bay"] = lambda: base_tube(
        p, 1, BY, H, walls=("x1", "y0"), ducts=(0,), name="gf_kitchen_1bay",
        openings=win("x1", BY * 0.3, BY * 0.7) + win("y0", p.BX / 2))
    # lounge row mirrors it
    out["gf_lounge_2bay"] = lambda: base_tube(
        p, 2, BY, H, walls=("x0", "y1"), ducts=(0, 1), name="gf_lounge_2bay",
        openings=win("x0", BY * 0.3, BY * 0.7) + win("y1", p.BX))
    out["gf_lounge_1bay"] = lambda: base_tube(
        p, 1, BY, H, walls=("x1", "y1"), ducts=(0,), name="gf_lounge_1bay",
        openings=win("x1", BY * 0.3, BY * 0.7) + win("y1", p.BX / 2))
    # hallway: owns both corridor walls; entrance in the x0 facade,
    # double doors left and right in the middle bay
    out["gf_hall_2bay"] = lambda: base_tube(
        p, 2, CO, H, walls=("x0", "y0", "y1"), ducts=(),
        openings=[("x0", CO / 2, 0, p.ENTR_W, p.ENTR_H),
                  ("y0", p.BX + ddx, 0, p.DDOOR_W, p.DOOR_H),
                  ("y1", p.BX + ddx, 0, p.DDOOR_W, p.DOOR_H)],
        name="gf_hall_2bay")
    # stair bay: no cable duct, the stair occupies the whole bay
    out["gf_hall_1bay"] = lambda: base_tube(
        p, 1, CO, H, walls=("x1", "y0", "y1"), ducts=(),
        openings=win("x1", CO / 2), name="gf_hall_1bay")
    out["gf_deck_2bay"] = lambda: base_deck(p, 2, BY, (0, 1), "gf_deck_2bay")
    out["gf_deck_1bay"] = lambda: base_deck(p, 1, BY, (0,), "gf_deck_1bay")
    out["gf_deck_hall2"] = lambda: base_deck(p, 2, CO, (), "gf_deck_hall2")
    out["gf_deck_hall1"] = lambda: base_deck(p, 1, CO, (), "gf_deck_hall1",
                                             stairwell=True)
    out["stair"] = lambda: stair(p)
    # first-floor corridor: the two room rows form its long sides, so it only
    # needs the two gable facades, edge beams and a deck over the top.
    out["ff_corr_2bay"] = lambda: base_tube(
        p, 2, CO, H, walls=("x0",), ducts=(), openings=win("x0", CO / 2),
        name="ff_corr_2bay")
    out["ff_corr_1bay"] = lambda: base_tube(
        p, 1, CO, H, walls=("x1",), ducts=(), openings=win("x1", CO / 2),
        name="ff_corr_1bay")
    # plinth, same plan, half the walls, full perimeter
    out["plinth_2bay"] = lambda: base_tube(
        p, 2, BY, p.PLINTH, walls=("x0", "x1", "y0", "y1"), ducts=(0, 1),
        openings=[("y0", p.BX, p.PLINTH * 0.3, 24.0, 12.0)],
        name="plinth_2bay", plinth=True)
    out["plinth_1bay"] = lambda: base_tube(
        p, 1, BY, p.PLINTH, walls=("x0", "x1", "y0", "y1"), ducts=(0,),
        name="plinth_1bay", plinth=True)
    out["plinth_hall2"] = lambda: base_tube(
        p, 2, CO, p.PLINTH, walls=("x0", "x1", "y0", "y1"), ducts=(),
        name="plinth_hall2", plinth=True)
    out["plinth_hall1"] = lambda: base_tube(
        p, 1, CO, p.PLINTH, walls=("x0", "x1", "y0", "y1"), ducts=(0,),
        name="plinth_hall1", plinth=True)
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    scale = 25.0
    out = "."
    want = None
    i = 0
    while i < len(argv):
        if argv[i] == "--scale": scale = float(argv[i + 1]); i += 2
        elif argv[i] == "--out": out = argv[i + 1]; i += 2
        elif argv[i] == "--parts": want = argv[i + 1].split(","); i += 2
        else: i += 1
    os.makedirs(out, exist_ok=True)
    p = P(scale)
    PARTS = {
        "room_shell": lambda: room_shell(p),
        "room_shell_plain": lambda: room_shell(P(scale, wall=1.2), plain=True),
        "room_tray": lambda: room_tray(p),
        "roof_tile": lambda: roof_tile(p),
        "room_deck": lambda: deck_plate(p, 1),
    }
    PARTS.update(ground_floor_parts(p))
    report = {"scale": scale, "params": {k: v for k, v in vars(p).items()
                                         if isinstance(v, (int, float))}, "parts": {}}
    for name, fn in PARTS.items():
        if want and name not in want:
            continue
        K.reset()
        obj = fn()
        path = os.path.join(out, f"{name}.stl")
        K.export_stl(obj, path)
        lo, hi = K.bbox(obj)
        bnd, non = K.check(obj)
        report["parts"][name] = {"size": [round(hi[i] - lo[i], 3) for i in range(3)],
                                 "tris": len(obj.data.polygons),
                                 "boundary_edges": bnd, "nonmanifold_edges": non}
        flag = "" if (bnd == 0 and non == 0) else f"  <-- BAD bnd={bnd} nonman={non}"
        print(f"  {name:14s} {report['parts'][name]['size']}{flag}")
    with open(os.path.join(out, "kit.json"), "w") as f:
        json.dump(report, f, indent=1)


main()
