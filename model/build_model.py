"""
Student Housing BV - simple massing model, v2.

Layout, per Josip's description:
  - Ground floor is the common area. Entrance in the middle of the long front
    facade. A hall runs straight in from the door to a U-shaped stair directly
    opposite, which arrives upstairs facing back toward the entrance.
  - Halfway along that hall, a double door left into the kitchen / dining zone
    and a double door right into the lounge zone.
  - First floor is an enclosed corridor with container rooms either side. No
    external stair and no door to the outside: you get upstairs only by coming
    in through the front door, so nobody can see or reach a room door from
    outside the building.
  - Every room has its door on the short side facing the corridor and a window
    on the short side opposite.
  - Solar panels on the container roofs. Service void under the ground floor
    for the battery and the wiring.

Run headless:
    blender --background --python build_model.py

Writes student_housing.blend plus four preview renders next to this file.
Modelled at real-world scale in metres. Scale by 1/50 for the printable split.
"""

import math
import os

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- dimensions
CONT_L = 6.058          # 20 ft container; depth, runs along Y
CONT_W = 2.438          # width, runs along X
CONT_H = 2.591
CONT_GAP = 0.12         # reveal between neighbouring containers

BAYS = 7                # container bays along the length
HALL_W = 2.4            # first floor corridor, also the ground floor hall

BW = BAYS * CONT_W              # 17.07 m long (X) - the long facade
BD = 2 * CONT_L + HALL_W        # 14.52 m deep (Y)

PLINTH_T = 1.2          # service void: battery, breadboard, wiring
FLOOR_T = 0.2           # ground floor plate
GF_H = 3.0              # ground floor, plate top to slab underside
SLAB_T = 0.3
Z_DECK = GF_H + SLAB_T  # 3.30, corridor and container floor level
Z_ROOF = Z_DECK + CONT_H
COL = 0.35
BEAM = 0.3

HALL_HALF = HALL_W / 2          # corridor edge at y = +-1.2
HALL_WALL = 1.4                 # ground floor hall wall line, x = +-1.4

# U-stair inside the core, which occupies the centre bay on the far side
CORE_BAY = BAYS // 2            # bay index 3 of 0..6, centred on x = 0
STAIR_FLIGHT_W = 1.1
STAIR_RISERS = 8                # per flight, two flights
STAIR_RISE = Z_DECK / (2 * STAIR_RISERS)
STAIR_TREAD = 0.28
STAIR_RUN = STAIR_RISERS * STAIR_TREAD
STAIR_Y0 = HALL_HALF + 0.2      # first riser of the lower flight
LANDING_D = 1.2
VOID_Y0 = HALL_HALF + 0.05
VOID_Y1 = STAIR_Y0 + STAIR_RUN + LANDING_D + 0.1
VOID_X = 1.3

ENTRY_W = 2.4
DOOR_W = 1.8            # the two double doors off the hall
DOOR_Y = -3.0           # roughly halfway along the hall

STEP_N = 6              # entrance steps up over the plinth
STEP_RISE = (PLINTH_T + FLOOR_T) / STEP_N
STEP_TREAD = 0.3


# ---------------------------------------------------------------- utilities
def srgb(hex_str):
    h = hex_str.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def mat(name, hex_str, rough=0.65, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = srgb(hex_str)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*rgb, 1.0)
    return m


def coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def box(name, dx, dy, dz, loc, material=None, into=None):
    hx, hy, hz = dx / 2.0, dy / 2.0, dz / 2.0
    verts = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
             (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
             (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    (into or bpy.context.scene.collection).objects.link(ob)
    if material:
        ob.data.materials.append(material)
    return ob


def span(name, x0, x1, y0, y1, z0, z1, material=None, into=None):
    """Box from two opposite corners - easier to reason about than centres."""
    return box(name, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0),
               ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), material, into)


def parent_keep(child, parent):
    child.parent = parent
    child.matrix_parent_inverse = Matrix.Translation(-parent.location)


# ---------------------------------------------------------------- scene prep
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "METERS"

M_CONCRETE = mat("Concrete", "BFBCB4", rough=0.85)
M_SLAB = mat("Slab", "908D86", rough=0.9)
M_PLINTH = mat("Plinth", "41464C", rough=0.9)
M_GLASS = mat("Glazing", "9FC2CE", rough=0.18)
M_RUST = mat("ContainerRust", "C14B22", rough=0.55, metal=0.25)
M_TEAL = mat("ContainerTeal", "0E7C86", rough=0.55, metal=0.25)
M_AMBER = mat("ContainerAmber", "D9892B", rough=0.55, metal=0.25)
M_CORE = mat("StairCore", "A9A49A", rough=0.85)
M_DARK = mat("Opening", "22262A", rough=0.4)
M_STEEL = mat("Steel", "6E757C", rough=0.45, metal=0.6)
M_SOLAR = mat("SolarPanel", "1B2A4A", rough=0.2, metal=0.4)
M_WOOD = mat("Wood", "8A5A33", rough=0.7)
M_FABRIC = mat("Fabric", "3F5660", rough=0.9)
M_GROUND = mat("Ground", "6E7B6A", rough=1.0)

C_BASE = coll("Base")
C_GF = coll("GroundFloor_Shell")
C_HALL = coll("GroundFloor_Hall")
C_INT = coll("GroundFloor_Interior")
C_STAIR = coll("Stair")
C_DECK = coll("FirstFloorSlab")
C_CONT = coll("Containers")
C_CORR = coll("Corridor")
C_SOLAR = coll("SolarPanels")

X0, X1 = -BW / 2, BW / 2
Y0, Y1 = -BD / 2, BD / 2

# ---------------------------------------------------------------- base
box("Ground", 240, 240, 0.2, (0, 0, -PLINTH_T - 0.1), M_GROUND, C_BASE)
span("Plinth", X0 - 0.5, X1 + 0.5, Y0 - 0.5, Y1 + 0.5, -PLINTH_T, -0.12,
     M_PLINTH, C_BASE)
# capping slab, so the plinth reads as a service void and not a thick floor
span("PlinthCap", X0 - 0.35, X1 + 0.35, Y0 - 0.35, Y1 + 0.35, -0.12, 0.0,
     M_SLAB, C_BASE)

# entrance steps up over the plinth
for i in range(STEP_N):
    h = (i + 1) * STEP_RISE
    y = Y0 - STEP_TREAD * (STEP_N - i - 0.5)
    span(f"EntryStep_{i}", -ENTRY_W / 2 - 0.5, ENTRY_W / 2 + 0.5,
         y - STEP_TREAD / 2, y + STEP_TREAD / 2,
         -PLINTH_T, h - PLINTH_T, M_SLAB, C_BASE)

# ---------------------------------------------------------------- ground floor shell
span("GF_FloorPlate", X0, X1, Y0, Y1, 0.0, FLOOR_T, M_CONCRETE, C_GF)

wall_h0, wall_h1 = FLOOR_T, GF_H - BEAM

for sx in (-1, 1):
    for sy in (-1, 1):
        span(f"GF_Column_{sx}_{sy}",
             sx * BW / 2, sx * (BW / 2 - COL),
             sy * BD / 2, sy * (BD / 2 - COL),
             FLOOR_T, GF_H, M_CONCRETE, C_GF)

for sy in (-1, 1):
    span(f"GF_BeamY_{sy}", X0, X1, sy * BD / 2, sy * (BD / 2 - COL),
         GF_H - BEAM, GF_H, M_CONCRETE, C_GF)
for sx in (-1, 1):
    span(f"GF_BeamX_{sx}", sx * BW / 2, sx * (BW / 2 - COL),
         Y0 + COL, Y1 - COL, GF_H - BEAM, GF_H, M_CONCRETE, C_GF)


def glazed_run(tag, x0, x1, y0, y1, horizontal):
    """Glass infill plus mullions roughly every 2 m."""
    span(f"Glass_{tag}", x0, x1, y0, y1, wall_h0, wall_h1, M_GLASS, C_GF)
    length = abs(x1 - x0) if horizontal else abs(y1 - y0)
    bays = max(1, round(length / 2.0))
    for b in range(bays + 1):
        f = b / bays
        if horizontal:
            x = x0 + (x1 - x0) * f
            span(f"Mullion_{tag}_{b}", x - 0.05, x + 0.05,
                 (y0 + y1) / 2 - 0.09, (y0 + y1) / 2 + 0.09,
                 wall_h0, wall_h1, M_STEEL, C_GF)
        else:
            y = y0 + (y1 - y0) * f
            span(f"Mullion_{tag}_{b}", (x0 + x1) / 2 - 0.09,
                 (x0 + x1) / 2 + 0.09, y - 0.05, y + 0.05,
                 wall_h0, wall_h1, M_STEEL, C_GF)


# front facade: glazing either side of the entrance
glazed_run("FrontL", X0 + COL, -ENTRY_W / 2, Y0, Y0 + 0.09, True)
glazed_run("FrontR", ENTRY_W / 2, X1 - COL, Y0, Y0 + 0.09, True)
span("GF_EntryHead", -ENTRY_W / 2, ENTRY_W / 2, Y0, Y0 + 0.25,
     FLOOR_T + 2.3, wall_h1, M_CONCRETE, C_GF)
for sx in (-1, 1):
    span(f"GF_EntryDoor_{sx}", sx * 0.02, sx * (ENTRY_W / 2 - 0.08),
         Y0 - 0.02, Y0 + 0.06, FLOOR_T, FLOOR_T + 2.3, M_DARK, C_GF)
span("GF_EntryCanopy", -ENTRY_W / 2 - 0.9, ENTRY_W / 2 + 0.9,
     Y0 - 1.6, Y0 + 0.1, wall_h1 - 0.16, wall_h1, M_SLAB, C_GF)

# back facade and both ends
glazed_run("Back", X0 + COL, X1 - COL, Y1 - 0.09, Y1, True)
for sx in (-1, 1):
    glazed_run(f"End_{'n' if sx < 0 else 'p'}",
               sx * (BW / 2 - 0.09), sx * BW / 2, Y0 + COL, Y1 - COL, False)

# ---------------------------------------------------------------- ground floor hall
# Walls down both sides of the hall, broken by one double door each side.
for sx in (-1, 1):
    xw = sx * HALL_WALL
    tag = "n" if sx < 0 else "p"
    segs = [(Y0, DOOR_Y - DOOR_W / 2), (DOOR_Y + DOOR_W / 2, HALL_HALF)]
    for n, (ya, yb) in enumerate(segs):
        span(f"HallWall_{tag}_{n}", xw, xw - sx * 0.12, ya, yb,
             FLOOR_T, GF_H - BEAM, M_CONCRETE, C_HALL)
    span(f"HallDoorHead_{tag}", xw, xw - sx * 0.12,
         DOOR_Y - DOOR_W / 2, DOOR_Y + DOOR_W / 2,
         FLOOR_T + 2.25, GF_H - BEAM, M_CONCRETE, C_HALL)
    for d, sy in enumerate((-1, 1)):
        span(f"HallDoorLeaf_{tag}_{d}", xw - sx * 0.13, xw - sx * 0.07,
             DOOR_Y + sy * 0.02, DOOR_Y + sy * (DOOR_W / 2 - 0.04),
             FLOOR_T, FLOOR_T + 2.25, M_DARK, C_HALL)

# ---------------------------------------------------------------- stair core
core_x = (CORE_BAY - (BAYS - 1) / 2) * CONT_W      # 0.0 by construction
cx0 = core_x - (CONT_W - CONT_GAP) / 2
cx1 = core_x + (CONT_W - CONT_GAP) / 2
span("StairCore", cx0, cx1, HALL_HALF, Y1, Z_DECK, Z_ROOF, M_CORE, C_CONT)
span("StairCore_Door", cx0 + 0.6, cx1 - 0.6, HALL_HALF - 0.05, HALL_HALF + 0.05,
     Z_DECK + 0.08, Z_DECK + 2.18, M_DARK, C_CONT)

# ground floor shaft walls, so the stair sits in a core and not in the open
span("Core_WallL", cx0 - 0.12, cx0, HALL_HALF, VOID_Y1 + 0.42,
     FLOOR_T, GF_H, M_CONCRETE, C_STAIR)
span("Core_WallR", cx1, cx1 + 0.12, HALL_HALF, VOID_Y1 + 0.42,
     FLOOR_T, GF_H, M_CONCRETE, C_STAIR)
span("Core_WallBack", cx0 - 0.12, cx1 + 0.12, VOID_Y1 + 0.3, VOID_Y1 + 0.42,
     FLOOR_T, GF_H, M_CONCRETE, C_STAIR)

# lower flight: climbs in +Y on the left half
for i in range(STAIR_RISERS):
    h = (i + 1) * STAIR_RISE
    y = STAIR_Y0 + STAIR_TREAD * (i + 0.5)
    span(f"StepA_{i}", -STAIR_FLIGHT_W - 0.05, -0.05,
         y - STAIR_TREAD / 2, y + STAIR_TREAD / 2, FLOOR_T, FLOOR_T + h,
         M_SLAB, C_STAIR)

# half landing across the full shaft
land_y0 = STAIR_Y0 + STAIR_RUN
land_y1 = land_y0 + LANDING_D
z_half = FLOOR_T + Z_DECK / 2
span("StairHalfLanding", -STAIR_FLIGHT_W - 0.05, STAIR_FLIGHT_W + 0.05,
     land_y0, land_y1, z_half - 0.18, z_half, M_SLAB, C_STAIR)

# upper flight: climbs back in -Y on the right half, arriving facing the door
for i in range(STAIR_RISERS):
    h = Z_DECK / 2 + (i + 1) * STAIR_RISE
    y = land_y0 - STAIR_TREAD * (i + 0.5)
    span(f"StepB_{i}", 0.05, STAIR_FLIGHT_W + 0.05,
         y - STAIR_TREAD / 2, y + STAIR_TREAD / 2,
         z_half - 0.18, FLOOR_T + h, M_SLAB, C_STAIR)

span("StairSpine", -0.05, 0.05, STAIR_Y0, land_y0,
     FLOOR_T, z_half, M_CONCRETE, C_STAIR)
span("VoidRail_Back", cx0, cx1, VOID_Y1 - 0.08, VOID_Y1,
     Z_DECK, Z_DECK + 0.95, M_STEEL, C_STAIR)

# ---------------------------------------------------------------- first floor slab
# Solid everywhere except the stairwell void.
span("Slab_Front", X0, X1, Y0, VOID_Y0, GF_H, Z_DECK, M_SLAB, C_DECK)
span("Slab_Back", X0, X1, VOID_Y1, Y1, GF_H, Z_DECK, M_SLAB, C_DECK)
span("Slab_Left", X0, -VOID_X, VOID_Y0, VOID_Y1, GF_H, Z_DECK, M_SLAB, C_DECK)
span("Slab_Right", VOID_X, X1, VOID_Y0, VOID_Y1, GF_H, Z_DECK, M_SLAB, C_DECK)

# ---------------------------------------------------------------- containers
CONT_COLOURS = [M_RUST, M_TEAL, M_AMBER]
rooms = 0

for bay in range(BAYS):
    x = (bay - (BAYS - 1) / 2) * CONT_W
    for side in (-1, 1):                     # -1 = front row, +1 = back row
        if side > 0 and bay == CORE_BAY:
            continue                         # that bay is the stair core
        rooms += 1
        tag = f"{'F' if side < 0 else 'B'}{bay + 1}"
        colour = CONT_COLOURS[(bay + (0 if side < 0 else 1)) % 3]
        y_in = side * HALL_HALF              # short side facing the corridor
        y_out = side * BD / 2                # short side with the window
        yc = (y_in + y_out) / 2
        bx0 = x - (CONT_W - CONT_GAP) / 2
        bx1 = x + (CONT_W - CONT_GAP) / 2

        body = span(f"Container_{tag}", bx0, bx1, y_in, y_out,
                    Z_DECK, Z_ROOF, colour, C_CONT)

        # corrugation on both long faces
        for sx in (-1, 1):
            e = bx1 if sx > 0 else bx0
            rib = span(f"Rib_{tag}_{'n' if sx < 0 else 'p'}",
                       e, e + sx * 0.05,
                       yc - CONT_L / 2 + 0.18, yc - CONT_L / 2 + 0.27,
                       Z_DECK + 0.13, Z_ROOF - 0.13, colour, C_CONT)
            a = rib.modifiers.new("Array", "ARRAY")
            a.use_relative_offset = False
            a.use_constant_offset = True
            a.constant_offset_displace = (0.0, 0.295, 0.0)
            a.count = int((CONT_L - 0.4) / 0.295)
            parent_keep(rib, body)

        # door onto the corridor
        door = span(f"Door_{tag}", x - 0.5, x + 0.5,
                    y_in, y_in + side * 0.08,
                    Z_DECK + 0.08, Z_DECK + 2.18, M_DARK, C_CONT)
        parent_keep(door, body)
        handle = span(f"Handle_{tag}", x + 0.36, x + 0.44,
                      y_in + side * 0.08, y_in + side * 0.14,
                      Z_DECK + 0.85, Z_DECK + 1.55, M_STEEL, C_CONT)
        parent_keep(handle, body)

        # window: a dark reveal with the glass sitting inside it
        rev = span(f"WindowReveal_{tag}", x - 0.72, x + 0.72,
                   y_out - side * 0.03, y_out - side * 0.16,
                   Z_DECK + 0.98, Z_DECK + 2.12, M_DARK, C_CONT)
        parent_keep(rev, body)
        win = span(f"Window_{tag}", x - 0.66, x + 0.66,
                   y_out + side * 0.01, y_out - side * 0.03,
                   Z_DECK + 1.04, Z_DECK + 2.06, M_GLASS, C_CONT)
        parent_keep(win, body)

        # vent grille over the door, the ventilation intake
        vent = span(f"Vent_{tag}", x - 0.78, x - 0.56,
                    y_in, y_in + side * 0.06,
                    Z_DECK + 2.26, Z_DECK + 2.44, M_STEEL, C_CONT)
        parent_keep(vent, body)

        # roof lip
        for sx in (-1, 1):
            e = bx1 if sx > 0 else bx0
            lip = span(f"RoofLip_{tag}_{'n' if sx < 0 else 'p'}",
                       e, e - sx * 0.08, y_in, y_out,
                       Z_ROOF - 0.12, Z_ROOF, M_STEEL, C_CONT)
            parent_keep(lip, body)

        # solar panel on the roof
        span(f"Solar_{tag}", bx0 + 0.18, bx1 - 0.18,
             yc - CONT_L / 2 + 0.5, yc + CONT_L / 2 - 0.5,
             Z_ROOF, Z_ROOF + 0.07, M_SOLAR, C_SOLAR)

# ---------------------------------------------------------------- corridor enclosure
span("Corridor_Roof", X0, X1, -HALL_HALF - 0.1, HALL_HALF + 0.1,
     Z_ROOF, Z_ROOF + 0.16, M_SLAB, C_CORR)
for sx in (-1, 1):
    tag = "n" if sx < 0 else "p"
    span(f"Corridor_EndWall_{tag}", sx * BW / 2, sx * (BW / 2 - 0.2),
         -HALL_HALF, HALL_HALF, Z_DECK, Z_ROOF, M_CONCRETE, C_CORR)
    span(f"Corridor_EndWindow_{tag}", sx * (BW / 2 + 0.02), sx * (BW / 2 - 0.22),
         -0.75, 0.75, Z_DECK + 1.0, Z_ROOF - 0.4, M_GLASS, C_CORR)
span("Solar_Corridor", X0 + 0.4, X1 - 0.4, -HALL_HALF + 0.2, HALL_HALF - 0.2,
     Z_ROOF + 0.16, Z_ROOF + 0.23, M_SOLAR, C_SOLAR)

# ---------------------------------------------------------------- interior fit-out
# kitchen / dining, left of the hall
span("KitchenRun", X0 + COL, X0 + COL + 5.0, Y1 - 0.75, Y1 - COL,
     FLOOR_T, FLOOR_T + 0.9, M_WOOD, C_INT)
span("KitchenTop", X0 + COL, X0 + COL + 5.0, Y1 - 0.8, Y1 - COL,
     FLOOR_T + 0.9, FLOOR_T + 0.96, M_SLAB, C_INT)
span("Island", X0 + 1.4, X0 + 4.4, Y1 - 2.8, Y1 - 1.9,
     FLOOR_T, FLOOR_T + 0.9, M_WOOD, C_INT)
span("IslandTop", X0 + 1.3, X0 + 4.5, Y1 - 2.9, Y1 - 1.8,
     FLOOR_T + 0.9, FLOOR_T + 0.96, M_SLAB, C_INT)

for t in range(2):
    ty = -1.0 - t * 3.0
    span(f"DiningTop_{t}", X0 + 1.6, X0 + 4.0, ty - 0.45, ty + 0.45,
         FLOOR_T + 0.70, FLOOR_T + 0.78, M_WOOD, C_INT)
    for sx in (-1, 1):
        cxp = (X0 + 1.75) if sx < 0 else (X0 + 3.85)
        for sy in (-1, 1):
            span(f"DiningLeg_{t}_{'n' if sx < 0 else 'p'}_{'n' if sy < 0 else 'p'}",
                 cxp - 0.04, cxp + 0.04,
                 ty + sy * 0.34, ty + sy * 0.42, FLOOR_T, FLOOR_T + 0.70,
                 M_STEEL, C_INT)
    for c in range(3):
        cxp = X0 + 1.9 + c * 0.75
        for sy in (-1, 1):
            span(f"Chair_{t}_{c}_{'n' if sy < 0 else 'p'}",
                 cxp - 0.2, cxp + 0.2,
                 ty + sy * 0.6, ty + sy * 1.0, FLOOR_T, FLOOR_T + 0.45,
                 M_FABRIC, C_INT)

# lounge, right of the hall
span("Sofa_A", HALL_WALL + 1.2, HALL_WALL + 4.0, -2.6, -1.7,
     FLOOR_T, FLOOR_T + 0.42, M_FABRIC, C_INT)
span("Sofa_A_Back", HALL_WALL + 1.2, HALL_WALL + 4.0, -1.9, -1.7,
     FLOOR_T + 0.42, FLOOR_T + 0.88, M_FABRIC, C_INT)
span("Sofa_B", HALL_WALL + 1.2, HALL_WALL + 2.1, 0.4, 2.8,
     FLOOR_T, FLOOR_T + 0.42, M_FABRIC, C_INT)
span("Sofa_B_Back", HALL_WALL + 1.2, HALL_WALL + 1.4, 0.4, 2.8,
     FLOOR_T + 0.42, FLOOR_T + 0.88, M_FABRIC, C_INT)
span("CoffeeTable", HALL_WALL + 2.2, HALL_WALL + 3.6, 0.0, 0.8,
     FLOOR_T, FLOOR_T + 0.36, M_WOOD, C_INT)
span("TV", X1 - 0.32, X1 - 0.26, -1.6, 0.4,
     FLOOR_T + 1.0, FLOOR_T + 2.1, M_DARK, C_INT)
span("GameTable", HALL_WALL + 1.6, HALL_WALL + 3.4, 4.0, 5.4,
     FLOOR_T, FLOOR_T + 0.78, M_WOOD, C_INT)

span("Reception", -HALL_WALL - 2.2, -HALL_WALL - 0.4, Y0 + 1.0, Y0 + 1.7,
     FLOOR_T, FLOOR_T + 1.05, M_WOOD, C_INT)

# ---------------------------------------------------------------- light + camera
world = bpy.data.worlds.new("World")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.55, 0.62, 0.72, 1.0)
bg.inputs[1].default_value = 1.1
scene.world = world

sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 3.2
sun_data.angle = math.radians(2.0)
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(52), 0.0, math.radians(140))
scene.collection.objects.link(sun)

fill_data = bpy.data.lights.new("Fill", type="SUN")
fill_data.energy = 1.1
fill = bpy.data.objects.new("Fill", fill_data)
fill.rotation_euler = (math.radians(64), 0.0, math.radians(-45))
scene.collection.objects.link(fill)

target = bpy.data.objects.new("CamTarget", None)
target.location = (0, 0, 3.0)
scene.collection.objects.link(target)

cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 45
cam = bpy.data.objects.new("Camera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
track = cam.constraints.new("TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
    try:
        scene.render.engine = engine
        break
    except TypeError:
        continue

scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
scene.render.image_settings.file_format = "PNG"
if scene.render.engine == "CYCLES":
    scene.cycles.samples = 48

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "student_housing.blend"))

VIEWS = {
    "iso": (21.0, -26.0, 15.0),
    "front": (0.0, -32.0, 6.0),
    "top": (12.0, -17.0, 31.0),
}
for name, loc in VIEWS.items():
    cam.location = loc
    scene.render.filepath = os.path.join(HERE, f"preview_{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[model] wrote preview_{name}.png")

# ground floor plan: hide everything above the slab, look straight down
for c in (C_DECK, C_CONT, C_CORR, C_SOLAR):
    for ob in c.objects:
        ob.hide_render = True
cam_data.type = "ORTHO"
cam_data.ortho_scale = max(BW + 4.0, (BD + 4.0) * 1600 / 1000)
cam.location = (0.0, 0.0, 40.0)
scene.render.filepath = os.path.join(HERE, "plan_ground.png")
bpy.ops.render.render(write_still=True)
print("[model] wrote plan_ground.png")

print(f"[model] rooms: {rooms}  objects: {len(bpy.data.objects)}")
print(f"[model] footprint: {BW:.2f} x {BD:.2f} m  ->  1:50 = "
      f"{BW * 1000 / 50:.0f} x {BD * 1000 / 50:.0f} mm")
print("[model] done")
