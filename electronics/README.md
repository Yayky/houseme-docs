# Wiring of the 1:25 model

Two diagrams, one pin map.

| File | What it is |
| --- | --- |
| `bench_wiring.png` / `.svg` | **Bench:** one ESP32 DevKit and one of every part on a breadboard, for testing |
| `housing_wiring.pdf` / `.png` / `.svg` | **Final model:** four ESP32 DevKits and the ESP32-CAM, as a KiCad schematic |
| `housing_wiring.kicad_pro` | KiCad project; open this one (KiCad 8 or newer) |
| `housing_wiring.kicad_sch` | the final sheet, A1, one page |
| `housing.kicad_sym`, `sym-lib-table` | the symbol library the sheet uses |
| `gen_sch.py` | writes the KiCad files |
| `gen_bench.py` | writes the bench diagram |
| `check_netlist.py` | reads the exported netlist back and checks every connection |

Each part uses the same GPIO on the bench as on its board in the final model. Code that works on
the bench runs unchanged on the room, common-area and entrance boards.

**Edit the scripts, not the outputs.** Re-running `gen_sch.py` overwrites the `.kicad_sch` and
`.kicad_sym`, so hand edits in Eeschema last only until the next run.

```sh
python3 gen_sch.py
kicad-cli sch erc --exit-code-violations housing_wiring.kicad_sch           # must stay at 0 violations
kicad-cli sch export netlist --format kicadsexpr -o housing_wiring.net housing_wiring.kicad_sch
python3 check_netlist.py                                                    # must report 0 failures
kicad-cli sch export pdf -o housing_wiring.pdf housing_wiring.kicad_sch
kicad-cli sch export svg -o . housing_wiring.kicad_sch
python3 gen_bench.py && rsvg-convert -w 4000 -b white bench_wiring.svg -o bench_wiring.png   # refuses overlapping wires
```

On this laptop KiCad is the Flatpak. Run it with a clean environment, otherwise it looks for its
libraries inside the T3 Code AppImage:
`env -i HOME=$HOME PATH=/usr/bin:/bin flatpak run --filesystem=$PWD --command=kicad-cli org.kicad.KiCad ...`

## The boards

| Board | Parts |
| --- | --- |
| Room 1, Room 2 | BME280, DS18B20 under the floor, leak probe in the bathroom, KY-016 light, INA226 on the room's 5 V feed |
| Common area | BME280, TSL2561, INA226 for the whole model, DS18B20, 2 × HC-SR501, MH-Z19 CO₂, leak probe in the kitchen, KY-016 light |
| Entrance | RC522, KY-012 buzzer, KY-016 red/green, outdoor BME280, INA226 on the solar panel |
| ESP32-CAM | outside, aimed at the reader; only 5 V and GND |

## Pin map (all boards)

| Job | GPIO |
| --- | --- |
| I²C SDA / SCL | 21 / 22 |
| 1-Wire, 4.7 kΩ pull-up to 3V3 | 4 |
| Leak probe power / reading | 32 / 34 |
| Light R / G / B | 25 / 26 / 27 |
| PIR 1 / PIR 2 | 35 / 13 |
| MH-Z19 RX2 / TX2 (cross over: sensor TX to GPIO16) | 16 / 17 |
| RC522 SS, SCK, MOSI, MISO, RST | 5, 18, 23, 19, 14 |
| Buzzer | 33 |

I²C addresses: BME280 0x76, TSL2561 0x29, INA226 0x40. No board has two of the same part.

Pin numbers on the schematic are GPIO numbers, not header positions. The Aura board ("ESP32 WiFi en
Bluetooth Board - CP2102") comes in 30- and 38-pin versions with different header layouts. The bench
diagram draws the 38-pin DevKitC, so on a 30-pin board, wire by the GPIO label.

## Power

Powerbank (Intenso XS5000, Aura "Powerbank Arduino Auto") → USB-A to C cable → USB-C breakout →
INA226 (whole model) → +5V rail → every board. Each room gets its own INA226 between the rail and
the room, so that INA226 is the room's electricity meter. Solar panel → INA226 → the powerbank's
charge input.

`+3V3_R1`, `+3V3_R2`, `+3V3_C` and `+3V3_E` are four separate nets, each one board's own regulator.
Never link them. Everything shares one ground.

## What it is checked against

- KiCad ERC: 0 errors, 0 warnings.
- `gen_sch.py` refuses to stay quiet about collinear wire runs that overlap. The first version of the
  old sheet shorted two GPIOs that way, and KiCad merged them without a word.
- `check_netlist.py`: 48 groups of pins, each must be exactly one net and no two may share one. It
  also checks that the RC522 is not on 5 V and that every board and the panel share the one ground.

## Choices on the sheet

**Only borrowable parts.** Everything is in the Fontys Aura catalogue (checked 19 November 2026):
ESP32 boards, HC-SR501 instead of the AM312 (not in the catalogue), KY-016 modules as the lights (they
have 150 Ω per colour on the board, so no extra resistors), a water level sensor as the leak probe,
MH-Z19, a powerbank as the battery. The S3 tech kit has 10 kΩ but no 4.7 kΩ, so the 1-Wire pull-up
is two 10 kΩ in parallel, or the one already on a KY-001.

**The leak probe is powered from a GPIO** and switched on only while it is read. Left powered, the
exposed traces corrode within weeks.

**The INA226 module needs checking when it arrives.** "20 A" usually means a 2 mΩ shunt and steps of
about 1.25 mA. That is fine for a room and coarse for the panel indoors.

## Deliberately not drawn

The 100 nF decoupling capacitor per sensor (fit them if you have them). Programming headers: flash
each board over its own USB with the rail disconnected. The ESP32-CAM is flashed on its own adapter.
