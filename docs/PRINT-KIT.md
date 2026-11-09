# HouseMe! — the printable kit

Owner: Josip. Written 9 Nov 2026 (week 2). Covers the 3D-printing side only;
the electronics live in `HARDWARE-BOM.md`, the reasoning in `ADVICE.md` 1.1.

Everything here is generated from one script, `model/gen/housekit.py`. There is
no CAD file to lose and no hand-edited mesh to re-fix. Change a number, re-run,
get a new kit at any scale.

---

## 0. Where the files are

| Path | What |
| --- | --- |
| `model/gen/housekit.py` | the parametric source: every part, both scales |
| `model/gen/blkit.py` | thin CSG layer over Blender's exact boolean solver |
| `model/gen/pack3mf.py` | packs STLs onto 256 mm plates, writes one 3MF per plate |
| `model/gen/check.py` | independent audit: manifoldness, size, volume, overhangs |
| `model/gen/preview.py` | renders the whole building assembled from a kit |
| `model/gen/meshtools.py` | STL reader, mesh checks and a software renderer |
| `model/print/kit_1-25/` | 22 STLs at 1:25, plus `kit.json` with sizes and mesh checks |
| `model/print/kit_1-50/` | the same 22 parts at 1:50 |
| `model/print/plates_1-25/` | 18 ready-to-slice plates |
| `model/print/plates_1-50/` | the one-plate test set |
| `model/print/assembly_1-25.png` | what it all adds up to |

Regenerate:

```sh
cd model/gen
blender --background --factory-startup --python housekit.py -- --scale 25 --out ../print/kit_1-25
python3 check.py ../print/kit_1-25
python3 pack3mf.py --kit ../print/kit_1-25 --out ../print/plates_1-25 --tag roomA \
  --parts room_shell,room_tray,roof_tile
python3 preview.py ../print/kit_1-25 ../print/assembly_1-25.png 25
```

`check.py` reads the STLs back and re-derives everything from the triangles, so
it catches a boolean that failed quietly. Run it after every regeneration.

The 3MFs are plain core-spec 3MF: each part is a separate `<object>` with its own
build item. Open one, pick the P1S / 0.20 mm Standard profile, slice. A slicer
cannot weld two parts together the way a multi-part Bambu object can — which is
exactly what went wrong last time.

---

## 1. Review of `SecondTry.3mf`

Measured from the file, not eyeballed. The meshes themselves are fine: all three
are watertight, consistently wound, no degenerate facets, positive volume. The
problems are all in how the parts relate to each other.

**The roof tile is buried inside the shell.** On the plate the 2 mm tile sits at
x 48.79–134.84, y 5.23–251.65, z 0–2 — the shell's interior footprint, at the
shell's floor. All three bodies are parts of one Bambu object (`model_settings.config`
object id 4), so Bambu unions them and never warns. Sliced as-is you get a shell
with a slab fused across its bottom and no separate tile.

**The tile is the unchanged FirstTry part.** Same dimensions and the same 212
faces in both files, while the shell gained end-wall notches (1108 → 1140 faces)
and the insert was added. It fits nothing:

- shell interior is 86.0 × 246.0, tile is 86.045 × 246.42 — interference of
  0.045 mm and 0.42 mm, before any print tolerance
- the insert's lid rebate is 75.5 × 244.5, so the tile is 10.5 mm too wide for it
- the tile's two Ø7.4 holes are concentric with the corner posts, but the posts
  are 8 × 8 **square** — 1.96 mm of interference at each post corner

**Zero-clearance mating features.** Insert tab 60.0 wide × 1.0 thick; shell notch
60.0 wide × 1.0 deep. Nominal clearance 0.000 mm in both axes, and the profile has
`xy_hole_compensation` and `xy_contour_compensation` both at 0.

**Overhanging tabs with supports off.** `enable_support = 0`, and the insert has
1325 mm² of >45° overhang between z 6.77 and 9.0, including the two 60 × 5 × 1 mm
tabs with flat undersides in free air. Those tabs *are* the mating feature.

**No margin on the plate.** The object group spans y 0.228 → 255.728 on a 256 mm
bed: 0.23 mm from the front edge, 0.27 from the back, with `brim_type = auto_brim`
and `brim_width = 5`.

**Filament slot 2.** The object is set to extruder 1 but all three parts override
to extruder 2, with two filaments defined. The prime tower sits at x 165, y 220.7 —
on top of the insert. If the Fontys P1S has no AMS, or slot 2 is empty, the file
asks for filament the printer may not have.

Smaller things: insert corner notch 1 is 0.5 mm short, giving 0.25 mm of
interference with post 1; the tabs stick 3 mm outside the building; pin Ø5.97 in
socket Ø7.46 leaves 0.74 mm of radial slop; a 0.8 × 218 mm slot with
`detect_thin_wall = 0`; 15 % infill where `DESIGN.md` 3.2 says 0 %; 2.0 mm walls
where it says 1.6.

What is genuinely good and is kept in the new kit: the three-part idea, the
8 mm cable chase behind a rib, corner posts with pin-and-socket stacking, and
the recessed door and window reveals from `Room_Dimensions .png` (the 26 × 70 and
60 × 40 on the sheet are the outer frames; the 22 × 66 and 58 × 38 holes behind
them are deliberate, not an error).

---

## 2. The kit

One rule runs through all of it:

> **Every vertical part is a floorless tube, printed open end up. Every horizontal
> part is a flat plate that drops in on brackets.**

Tubes have no ceilings to bridge and no flanges to droop, so nothing needs
support anywhere in the kit. Plates print flat. The heaviest overhang in any
part is a 2 mm bracket shelf, except the stair, which is discussed below.

### 2.1 The container room, three parts

| Part | Size at 1:25 | Role |
| --- | --- | --- |
| `room_shell` | 98 × 240 × 104 | the box: walls, door, window, chase, corner posts |
| `room_tray` | 85.1 × 236.3 × 8 | ceiling cassette, drops in, carries the wiring |
| `roof_tile` | 81.8 × 233.0 × 2 | lid, drops into the tray's rebate, hides the cables |

The shell is open top and bottom; its floor is the deck of the storey below. Four
8 × 8 mm corner posts run full height with a Ø5.5 × 4.8 socket at the bottom and a
Ø5.0 × 4.0 pin on top, so containers stack the way real corner castings do. An
8 mm cable chase runs the length of one long wall behind a 1.2 mm rib, with a
24 × 5 mm slot near the top where cables cross into the ceiling cavity.

The tray rests on four corner shoulders and six wall brackets 8 mm below the top,
notched around the two room-side posts. Its floor has three Ø4 drop holes for
sensor leads. The tile sits in a 2 mm rebate in the tray rim, flush with the top,
with a Ø7 finger notch at each end so it lifts out without a tool.

To swap a room: lift the tile, lift the tray, unplug the JST at the chase, lift
the shell off its pins. No glue anywhere, which is the written criterion in
`ANALYSIS.md` section 10.

### 2.2 The common area

The ground floor is **294 × 576 mm** at 1:25 — three bays of 98 mm across, two rows
of 240 mm deep with a 96 mm corridor between them. Assembled the model is
294 × 576 × 260 mm.
It is built as modules rather than as one tiled slab, because you asked to be able
to start small and add pieces later.

**Layout.** Entrance in the middle of the long façade, at X=0, y 26–70 of the
corridor strip, 44 × 84 mm. Walk straight in and the hallway runs the width of the
building to a U-stair at the far end, directly opposite the door, its flights
parallel to the door leaf. Double doors 72 × 80 mm open left into the
kitchen/dining room and right into the lounge, both off the middle bay of the
hallway. The hallway owns both of its long walls, so the kitchen and lounge are
each one open 292.6 × 242.3 room rather than three cells.

Nobody standing outside can see a room door: the room doors are on the first
floor, opening onto the internal corridor, reached only through the entrance and
up the stair. The stair is inside the building.

**Module types.** Each module carries one or two containers on top, as asked.

| Part | Size at 1:25 | Carries |
| --- | --- | --- |
| `plinth_2bay` / `plinth_1bay` | 196 / 98 × 240 × 48 | service void, battery, INA219, wiring |
| `plinth_hall2` / `plinth_hall1` | 196 / 98 × 96 × 48 | service void under the hallway |
| `gf_kitchen_2bay` / `_1bay` | 196 / 98 × 240 × 104 | kitchen/dining, 2 or 1 container above |
| `gf_lounge_2bay` / `_1bay` | 196 / 98 × 240 × 104 | lounge, 2 or 1 container above |
| `gf_hall_2bay` | 196 × 96 × 104 | entrance + both double doors |
| `gf_hall_1bay` | 98 × 96 × 104 | stair bay |
| `stair` | 94.8 × 92.8 × 104 | 16 risers at 6.5 mm, two flights and a landing |
| `ff_corr_2bay` / `_1bay` | 196 / 98 × 96 × 104 | first-floor corridor gable walls |
| `base_deck` ×4 sizes | 2 mm plates | floors and ceilings |

Walls exist only where the plan has them. Where a module is open to its neighbour
there is an 8 mm edge beam at the top tying the posts together, so the module is
still one rigid printed piece — container buildings have exactly these beams, so
it reads correctly as well as printing correctly. Windows are 58 × 38 mm at a
31 mm sill on every outer wall of the kitchen, lounge, stair bay and corridor,
which is what the BH1750 in `DESIGN.md` 3.3 needs to face.

Each bay has a 8 × 17.6 mm vertical cable duct standing against its +X wall,
lining up with the container chase above and the service void below, with a
matching hole in every deck plate. The deck over the stair bay has a stairwell
opening.

**Adding to it.** Modules are interchangeable: pin-and-socket vertically, posts
butting horizontally. To grow the building, print another `plinth_*` + `gf_*` +
deck and set it alongside. To start, print one bay and put a container on it.

### 2.3 Fits and tolerances

Every sliding fit is **0.25 mm per side**, chosen once and applied everywhere.
That number does not scale: it is a property of the printer, not the building.

| Fit | Nominal | Clearance |
| --- | --- | --- |
| tray in shell | 85.6 → 85.1 | 0.25 / side |
| tile in tray rebate | 82.3 → 81.8 | 0.25 / side |
| deck in tube | 94.8 → 94.3 | 0.25 / side |
| pin in socket | Ø5.0 → Ø5.5 | 0.25 radial |
| pin depth in socket | 4.0 → 4.8 | 0.8 bottom clearance |
| post notches in tray and deck | post + 0.25 | 0.25 / side |

If the first test plate comes out tight, change `CLR` in `housekit.py` and
regenerate — that is the whole point of the generator.

### 2.4 Mesh and printability audit

Every one of the 22 parts, at both scales, was checked independently of Blender:
**zero boundary edges, zero non-manifold edges, zero reversed windings, zero
degenerate facets, positive signed volume.**

Overhang audit (facets more than 45° from vertical, not resting on the plate):

| Part | Overhang area | What it is |
| --- | --- | --- |
| `room_shell` | 698 mm² | four Ø5.5 socket ceilings, 2 mm bracket shelves, a 58 mm window-head bridge |
| plinth and ground-floor tubes | 412–1605 mm² | bracket shelves and door/window heads |
| trays, tiles, decks | 0 mm² | — |
| `stair` | 6488 mm² | every step soffit |

The stair is the one part that deserves a look before you commit to it. It is a
hollow stepped shell, open underneath, so each soffit is a bridge one going long
across the 45 mm flight width. The landing is deliberately left solid, because
hollowing it would make its soffit bridge the full width of the bay. Print it
once at 1:50 first and see whether the soffits are acceptable; if not, the fix is
to turn supports on for that part alone.

---

## 3. Scale: what 1:50 actually costs

`ADVICE.md` 1.1 justifies 1:25 by the RC522 at 60 × 39 mm. **That is the wrong
part to hang the argument on.** At 1:50 a room floor is 118 × 45 mm and the
corridor is 48 mm wide, so the RC522 still fits under the corridor floor with
3 mm to spare each side. Four other things break first.

1. **Cable infrastructure does not scale.** 26 AWG silicone is about 1.6 mm OD
   whatever the model is, and a crimped JST-XH 4-pin plug needs roughly 7 × 13 mm
   to pass. The 8 mm chase passes one at 1:25. Halve it to 4 mm and you cannot
   pull a terminated cable through — which breaks "a room can be unplugged" in
   `ANALYSIS.md` section 10 directly. **So the chase stays 8 mm at every scale**,
   where it eats 16 % of a 49 mm container width.
2. **Room 1, the solar room, runs out of floor.** FireBeetle 58 × 29, a 1000 mAh
   LiPo around 60 × 36, BME280, INA219 and wiring come to roughly 4600 mm² in a
   5310 mm² floor. 87 % occupancy, with no room to get fingers in. At 1:25 it is
   20 %.
3. **Breadboards stop fitting.** W2's 400-point board is 83 × 55 mm, wider than a
   45 mm room. W1's 830-point board is 165 × 55 and needs about 20 mm of height
   with dupont plugged in, against a 24 mm service void at 1:50 — and only 15 mm
   if the void is scaled from Kaloyan's 30 mm foundation rather than `DESIGN.md`'s
   48 mm. Hold the plinth at 24 mm or more and it just works.
4. **Hand access.** Reprinting a room in week 5 and swapping it means reaching
   into a 116 × 42 mm opening with tweezers. Possible, fiddly.

Also worth knowing: **1:50 does not make the building print in one piece either.**
A floor plate at 1:50 is 147 × 288 mm, still over the 256 mm bed. One piece per
floor needs about 1:60.

The saving is real but smaller than the geometry suggests. Walls cannot go below
about 1.2 mm and the chase cannot shrink at all, so material scales as roughly
(¼ area) × (1.2/1.6 thickness) ≈ **5× less, not 8×**.

**Recommendation: keep 1:25 for the instrumented build, and use 1:50 as the
printer shakedown and joint test.** Trying to fit the BOM into 1:50 costs the
no-glue criterion to save around €15 of filament.

---

## 4. What it costs

Volume-based estimates at 95 % effective fill, PLA at 1.24 g/cm³, and 8 mm³/s
average extrusion on a P1S. PrusaSlicer is broken on my machine (missing
`libboost_log.so.1.92.0`), so **these are not slicer figures — confirm them in
Bambu Studio before anyone orders filament.**

| | parts | PLA | printer hours |
| --- | --- | --- | --- |
| Full building at 1:25 | 41 | **3.48 kg** | ~97 |
| Full building at 1:50 | 41 | **0.72 kg** | ~20 |
| One-plate test set at 1:50 | 9 | **146 g** | ~4.1 |
| One instrumented room at 1:25 | 3 | 291 g | ~8.2 |

The 1:25 figure is worth noticing: `ADVICE.md` 1.1 estimates 1.2–1.5 kg, and the
real number for a model that can actually be wired and taken apart is about two
and a half times that. Its 1:50 estimate of ~600 g is close. Someone should
either update the figure in `ADVICE.md` or decide to print less of the building.

The four biggest line items at 1:25 are the four plain room shells (634 g), the
two instrumented shells (377 g), six trays (343 g) and six roof tiles (269 g).
If the budget is the binding constraint, the plain shells are the place to cut —
they are cosmetic, exactly as `ADVICE.md` 1.1 says.

---

## 5. Print order

### Plate 1 — the shakedown, at 1:50

`plates_1-50/test50_1.3mf`. Nine parts on one plate, 244 × 247 mm, 146 g, about
4 hours: a complete container (shell, tray, tile), a ground-floor bay with its
plinth and deck, the stair bay, and the stair. It exercises every joint in the
system at once — pin and socket, tray on brackets, tile in rebate, deck in tube,
stair against posts, cable duct lining up — for the price of one evening.

Check, in this order:

1. Does the tray drop into the shell without force, and lift out again?
2. Does the tile sit flush in the tray rebate and lift out by the finger notches?
3. Do two parts stack on their pins without rocking?
4. Does a deck drop onto its brackets and sit flush?
5. Will a 4-wire 26 AWG bundle thread the duct? (It is 8 mm at this scale too.)
6. Are the stair soffits acceptable, or does that part need supports?

If 1–4 are tight, raise `CLR` from 0.25 and regenerate. If they are loose, lower it.
**Do not print anything at 1:25 until this plate has passed.**

### Then, at 1:25, in this order

Following the logic in `ADVICE.md` 1.1 — the parts the demo depends on first, the
cosmetic ones last.

| # | Plate | Parts | ~PLA |
| --- | --- | --- | --- |
| 1 | `stairbay_1` | stair bay tube, plinth, deck, stair | 277 g |
| 2 | `entrance_1` + `_2` | hallway tube, plinth, deck | 242 g |
| 3 | `roomA_1` + `_2` | instrumented room 1 | 291 g |
| 4 | `roomA_1` + `_2` | instrumented room 2 | 291 g |
| 5 | `kitchen_1`–`_3` | kitchen plinth, tube, deck | 356 g |
| 6 | `kitchen_end_1` + `_2` | kitchen end bay | 229 g |
| 7 | `lounge_1`–`_3` | lounge plinth, tube, deck | 356 g |
| 8 | `lounge_end_1` + `_2` | lounge end bay | 229 g |
| 9 | `ffcorr_1` | first-floor corridor gables | 121 g |
| 10–13 | `plainroom_1` + `_2` ×4 | the four cosmetic rooms | 4 × 260 g |

Plates 1–4 give a working demo: entrance, stair, hallway and both instrumented
rooms. Everything after that is the building getting bigger. If week 6 arrives
and plates 10–13 have not printed, the demo still works.

### Slicer settings

| Setting | Value | Why |
| --- | --- | --- |
| Profile | P1S 0.4 nozzle, 0.20 mm Standard | — |
| Filament | one PLA, **slot 1** | the old file asked for slot 2 |
| Walls | 2 | a 1.6 mm wall is then solid perimeter |
| Infill | 10 % grid | only the stair and the solid landing use it |
| Supports | **off** | every part is designed not to need them |
| Brim | auto, 5 mm | plates leave 6 mm of margin for it |
| Elephant-foot compensation | 0.15 mm | the fits assume it |
| XY compensation | 0 | the 0.25 mm clearances assume no compensation |

---

## 6. Decisions I made, and what is still open

Taken, and easy to change in `housekit.py`:

- **Container 240 × 98 × 104 at 1:25**, as you asked: `DESIGN.md` 3.1 rounded down
  a little for plate margin. The generator now takes these as its base figures and
  derives other scales from them, so a 1:50 part is exactly half a 1:25 part and
  every dimension stays a whole number of millimetres. The real container
  (6058 × 2438 × 2591 mm) is recorded in a comment, not used in the arithmetic.
  Against true 1:25 this is 0.9 % short on length and 0.5 % on width, which is
  invisible and buys 8 mm of plate margin per side.
- **Door and window frames recessed, not proud.** Kaloyan's protruding frames made
  the overall length 254 mm and left 1 mm of plate margin. Recessing keeps every
  module exactly in grid.
- **Service void 48 mm**, per `DESIGN.md` 3.1, not the 30 mm on
  `Room_Dimensions .png`. The 830-point breadboard with jumpers plugged in needs
  about 20 mm, and 30 mm leaves nothing for the battery and distribution block.
- **Walls 1.6 mm instrumented, 1.2 mm plain**, per `DESIGN.md` 3.2. At 1:50 both
  clamp to 1.2, so the plain variant saves nothing there.
- **Infill 10 %, not the 0 % in `DESIGN.md` 3.2.** At 0 % the stair and the solid
  landing have nothing inside them. Everything else is solid perimeter anyway.

Still open, and I would like a decision before the 1:25 prints start:

1. **Horizontal ties between modules.** Right now modules butt post-to-post and are
   held by the decks above and the pins below. That is enough for a model that sits
   on a table, but there is no positive lateral lock at the plinth level. If it
   wobbles on the test plate, the fix is a small dovetail key — tell me and I will
   add it.
2. **`model/student_housing.blend` does not match `DESIGN.md` 3.1.** The render in
   `plan_ground.png` is roughly 4:3; the documented footprint is 1:2. I built to the
   documented footprint. The Blender file should either be rebuilt to match or
   labelled as a sketch.
3. **`ADVICE.md` 1.1's filament figure** (1.2–1.5 kg) and its RC522 argument both
   need updating against section 3 and section 4 above.
4. **What actually went wrong on the bed last time.** Three separate things in
   `SecondTry.3mf` are each sufficient to ruin the print, and I am not going to
   guess which one it was. Tell me what you saw and I will tell you which.
