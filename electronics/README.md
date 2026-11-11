# Wiring of the 1:25 model

A real KiCad schematic, not a picture of one. Open `housing_wiring.kicad_pro` in
KiCad 8 or newer; `housing_wiring.pdf` is the same sheet if you only want to read it.

| File | What it is |
| --- | --- |
| `housing_wiring.kicad_sch` | the sheet, A1, one page |
| `housing_wiring.kicad_pro` | project file, open this one |
| `housing.kicad_sym` | the symbol library the sheet uses |
| `sym-lib-table` | points KiCad at that library |
| `housing_wiring.pdf` / `.svg` | exports, for the report and for printing |
| `gen_sch.py` | the generator that writes all of the above |

**Edit the script, not the sheet.** Re-running `gen_sch.py` overwrites
`housing_wiring.kicad_sch` and `housing.kicad_sym`. Hand edits in Eeschema survive
exactly until the next run. If you prefer to work in Eeschema from here on, say so and
delete the script — but do not keep both.

```sh
python3 gen_sch.py
kicad-cli sch erc  housing_wiring.kicad_sch      # must stay at 0 violations
kicad-cli sch export pdf -o housing_wiring.pdf housing_wiring.kicad_sch
```

## Where the content comes from

Pin numbers are `docs/DESIGN.md` §4.2. Parts, quantities and the warnings are
`docs/HARDWARE-BOM.md`. Nothing here is invented: where the two documents disagree, the
sheet follows the BOM and says so on the sheet.

## What it is checked against

- KiCad ERC: 0 errors, 0 warnings.
- A generator-side check that no two collinear wire runs overlap. That check exists
  because the first version shorted GPIO16 to GPIO13 — two entry-LED stubs routed at the
  same Y and KiCad silently merged them. Worth knowing that a schematic that *looks*
  right can be wrong in exactly that way.
- The exported netlist was read back net by net against §4.2.

## Three things on the sheet that are decisions, not drawing

**`+3V3_A`, `+3V3_B` and `+3V3_C` are three separate nets.** Each one is a single
board's own regulator output. They are not one 3.3 V rail and must never be linked.

**Node C is not on the 5 V rail.** `DESIGN.md` §4.1 still shows the older merged rail
where everything hangs off one supply. The BOM of 9 November splits them: mains for
Nodes A and B and both cameras, cell for Node C. The sheet follows the BOM.

**GPIO34 and GPIO35 on Node A are free.** `DESIGN.md` §4.2 gives them to an MQ-2 gas
sensor and a leak probe; `HARDWARE-BOM.md` §1 lists neither part. Both are ADC1 pins, so
the assignment still works if someone decides to buy them — resolve it in week 2, before
firmware depends on it.

## Deliberately not drawn

The 100 nF per sensor supply pin (W8) — fit them anyway, there would be twenty of them
on the sheet and they would hide the signals. The could-haves: LD2410, MH-Z19C, LD2450,
WS2812B, the relay, the spare fourth BME280. Everything in BOM §1b, which is building-level
and excluded from the model on purpose.

D11, the Schottky on the panel input, is drawn but marked DNP: fit it only if the CN3065
you end up with has no reverse blocking of its own.
