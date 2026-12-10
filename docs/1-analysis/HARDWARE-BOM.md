# Hardware bill of materials — Student Housing BV model

Challenge 3, intelligent technologies part. Owners: Kaloyan and Josip.
Written 2 Nov 2026 (week 1). Revise when Fontys tells us what they will actually lend.

Status column: **Have** = already owned from block 1 · **Borrow** = ask Fontys ·
**Buy** = we pay, cheap enough not to wait on a loan.

---

## 0. Power: read this before ordering anything

Two separate decisions got conflated in the first conversation, so they are split here.

**The model runs on mains.** 5 V from a USB supply, distributed on a rail under the
raised ground-floor slab. Three ESP32 nodes, two cameras and the lighting draw roughly
3–4 W at peak. Nothing about solar changes that.

**Solar is one demonstrated subsystem, not the power source.** A 2 W panel in full sun
makes about 300 mA at 6 V. Behind classroom glass that collapses to 10–25 mA, and under
classroom LED lighting to a couple of mA. It cannot run a WiFi node continuously, and any
slide that claims it does will be wrong.

What it *can* do, honestly:

- One room node that deep-sleeps and publishes every 5 minutes.
- Wake, read sensors, connect, publish, sleep ≈ 5 s at 120 mA ≈ 0.17 mAh per cycle.
- 12 cycles/hour → ~48 mAh/day, plus ~5 mAh/day of sleep current → **~53 mAh/day**.
- A 1000 mAh cell therefore runs ~19 days with no sun at all.
- Harvesting at 20 mA, the panel replaces a day's use in **under 3 hours** of window light.

That is a real energy-harvesting result with real numbers, and it is a much better story
than a panel glued to a roof for decoration. It is also the honest answer to the case's
energy angle: measure it, do not claim it.

**Deep sleep only works on the right board.** An ESP32 DevKitC sleeps at 1–10 mA because
of its USB-serial chip and LDO — that alone is 240 mAh/day and the battery dies in four
days. Use a board with an onboard LiPo charger and real sleep current (FireBeetle ESP32-E
is ~13 µA, LOLIN32 and Adafruit Feather ESP32 are comparable). This matters more than the
panel does.

---

## 1. Sensors

| # | Part | Qty | Bus | Volts | Where | Status | ~€ ea |
|---|---|---|---|---|---|---|---|
| S1 | BME280 — temperature, humidity, pressure | 4 | I²C | 3.3 | 2 rooms, common area, hallway | Borrow | 4 |
| S2 | DS18B20 — **wall surface temperature** | 3 | 1-Wire | 3.3 | one per instrumented room + common area | Borrow | 3 |
| S3 | AM312 PIR motion | 3 | digital | 3.3 | common area ×2, hallway ×1 | Have | 2 |
| S4 | BH1750 ambient light | 2 | I²C | 3.3 | common area, one room | Borrow | 3 |
| S5 | Reed switch + magnet — door open/closed | 4 | digital | 3.3 | 2 room doors, entrance, one spare | Buy | 1 |
| S6 | RC522 RFID reader + 2 tags | 1 | SPI | **3.3 only** | hallway, under the slab by room 1 | Borrow | 5 |
| S7 | MQ-2 gas sensor (stands in for smoke) | 1 | analog | **5 V heater** | common area ceiling | Borrow | 4 |
| S8 | Water-leak probe (2 stainless screws + 1 MΩ) | 2 | analog | 3.3 | under kitchen sink, one room floor | Buy | 1 |
| S9 | INA219 current/voltage monitor | 2 | I²C | 3.3 | one on the lighting rail, one on the battery | Buy | 4 |
| S10 | ESP32-CAM (AI-Thinker) | 2 | own board | **5 V** | entrance, container hallway | Borrow | 8 |

### Could-have, only if the Musts are done

| # | Part | Qty | Bus | Volts | Note | Status |
|---|---|---|---|---|---|---|
| S11 | HLK-LD2410 / LD2412 radar presence | 1 | UART | 3.3 | detects a motionless person; fixes the known PIR blind spot | Have |
| S12 | MH-Z19C CO₂ | 1 | UART | 5 V | ventilation story for the common area. ~€25 and 150 mA — the only genuinely expensive sensor on this list | Borrow |
| S13 | HLK-LD2450 radar tracking | 1 | UART | 3.3 | overkill for a scale model, listed because we own it | Have |

### Why S2 is on the Must list and was not in the first draft

The condensation model needs two numbers, not one. Air temperature and humidity give a
**dew point**; condensation happens when a *surface* is at or below that dew point. A
BME280 measures the air, so on its own it cannot tell us whether water is forming on the
wall. The DS18B20 taped to the inside of the container wall gives the surface temperature,
and the difference between the two is the actual risk signal.

Without S2 the damp alert is a guess dressed up as a model. With it, it is a measurement.

---

## 2. Actuators and output

| # | Part | Qty | Volts | Note | Status |
|---|---|---|---|---|---|
| A1 | White 3 mm LED + 220 Ω | 8 | 3.3 | room and common-area lighting. Boring and reliable | Buy |
| A2 | WS2812B strip, 30 LED/m, 0.5 m | 1 | **5 V** | only if we want per-room colour. See the warning below | Borrow |
| A3 | IRLZ44N or AO3400 MOSFET + 10 kΩ | 4 | — | PWM dimming of the plain LED groups | Buy |
| A4 | Piezo buzzer (active, 3.3 V) | 1 | 3.3 | the smoke-alarm demo needs to make a noise | Buy |
| A5 | 1-channel relay module (opto-isolated) | 1 | 5 V | optional, to show switching a "real" load | Borrow |

---

## 3. Controllers

| # | Part | Qty | Role | Status |
|---|---|---|---|---|
| C1 | ESP32 DevKitC (or WROOM-32 board) | 2 | Node A common area, Node B hallway + room 2. Mains powered | Have |
| C2 | **FireBeetle ESP32-E** (or LOLIN32 / Feather ESP32) | 1 | Node C, room 1. Onboard LiPo charger, ~13 µA deep sleep | Buy |
| C3 | ESP32-CAM | 2 | counted above as S10; they are their own nodes | Borrow |

---

## 4. Solar and battery subsystem (Node C only)

| # | Part | Qty | Spec | Status | ~€ |
|---|---|---|---|---|---|
| P1 | Solar panel | 1 | 6 V 2 W, ~110 × 136 mm | Borrow | 8 |
| P2 | Solar charge module | 1 | **CN3065 or CN3791** preferred | Buy | 4 |
| P3 | LiPo cell | 1 | 1000–2000 mAh, JST-PH 2-pin, with protection circuit | Buy | 8 |
| P4 | Schottky diode 1N5819 | 2 | reverse-current block, if not already on P2 | Buy | 0.2 |
| P5 | JST-PH 2-pin pigtails | 2 | so the cell can be unplugged | Buy | 1 |

**On TP4056.** It is the module the school will probably hand you, and it is the wrong one
for solar. It is a constant-current USB charger: when the panel's output sags under cloud
or shade, it keeps demanding its full charge current, the panel voltage collapses, the
module browns out and restarts, and the cycle repeats. The CN3065 and CN3791 limit input
current to what the panel can actually deliver instead. If TP4056 is all we can get, say
so in the report and show the brownout — a measured failure is still evidence.

**Never charge a LiPo unattended on a desk full of 3D-printed PLA.** Charge it while
someone is in the room, and do not leave the model powered overnight in week one.

---

## 5. Wiring and consumables

| # | Part | Qty | Note | Status |
|---|---|---|---|---|
| W1 | Breadboard 830-point | 2 | one under the ground-floor slab, one under the first floor | Borrow |
| W2 | Breadboard 400-point | 1 | Node C, lives inside the solar room | Borrow |
| W3 | Dupont jumpers M-M / M-F / F-F | 40 each | bench work only — see W4 | Borrow |
| W4 | Silicone stranded wire 26 AWG, 4 colours | 5 m each | **for every run inside the model.** Dupont jumper wire is solid-core and snaps at the bend where it leaves a printed channel. This is the single most common cause of a demo dying on the day | Buy |
| W5 | JST-XH connectors, 2/3/4-pin | 6 each | every room plugs in. We will reprint a part, and unsoldering a glued-in sensor is how a week gets lost | Buy |
| W6 | Resistor kit | 1 | needs 10 kΩ (pull-ups), 4.7 kΩ (1-Wire), 330 Ω (LED data line), 220 Ω (LEDs), 1 MΩ (leak probe), and 10 kΩ + 20 kΩ for the MQ-2 divider | Borrow |
| W7 | Electrolytic caps 1000 µF and 470 µF 16 V | 2 each | one across the 5 V rail, one beside each ESP32-CAM | Borrow |
| W8 | Ceramic caps 100 nF | 10 | one per sensor supply pin | Borrow |
| W9 | Screw terminal blocks | 4 | the 5 V and GND distribution bus | Buy |
| W10 | Header pins, male and female | 1 strip each | — | Borrow |
| W11 | Heat-shrink assortment | 1 | — | Buy |
| W12 | 5 V 3 A USB supply + USB-C breakout | 1 | 15 W against a 4 W load. Headroom stops the cameras browning out | Borrow |
| W13 | Multimeter | 1 | non-negotiable. Half of what goes wrong here is a continuity question | Borrow |
| W14 | Soldering iron, solder, flux, side cutters, tweezers | 1 set | — | Borrow |
| W15 | Kapton tape and hot glue | 1 each | sensors into printed pockets. Kapton for the DS18B20 against the wall — hot glue insulates and ruins the surface-temperature reading | Buy |
| W16 | PLA filament | ~1 kg | ~600 g of parts plus failures | Borrow |

---

## 6. Electrical warnings, in the order they will bite us

1. **MQ-2 outputs up to 5 V into a 3.3 V ADC pin.** It will damage the ESP32. It needs a
   divider — 10 kΩ from the sensor output to the ADC pin, 20 kΩ from that pin to ground,
   giving 5 V → 3.3 V. Build this before the sensor is ever connected.
2. **MQ-2 must sit on an ADC1 pin (GPIO 32–39).** ADC2 is unusable while WiFi is on. This
   is a documented ESP32 limitation, not a bug in our code, and it has cost people days.
3. **RC522 is 3.3 V only.** 5 V on its VCC destroys it. It is also the only SPI device, so
   it gets the SPI bus to itself.
4. **Only two BME280s can share one I²C bus** — the address pin selects 0x76 or 0x77 and
   there is no third option. Our layout puts at most two per node, which is exactly the
   limit. Adding a third room means a second bus or a TCA9548A multiplexer.
5. **I²C address map, so nothing collides:** BME280 0x76/0x77, BH1750 0x23 or 0x5C,
   INA219 0x40–0x45. No conflicts, but check with an address scanner before assuming.
6. **DS18B20 needs a 4.7 kΩ pull-up** from data to 3.3 V. One resistor per bus, not per
   sensor.
7. **ESP32-CAM browns out on a weak supply.** It pulls 300 mA peaks. Give it a 470 µF
   capacitor at its own power pins and never run it off another board's 3.3 V regulator.
8. **WS2812B wants 5 V logic and the ESP32 gives 3.3 V.** It usually works and
   intermittently does not. If we use A2, add a 330 Ω resistor in series on the data line,
   a 1000 µF capacitor across its supply, and accept that a 74AHCT125 level shifter may
   turn out to be necessary. The plain LEDs in A1 avoid the whole problem.
9. **GPIO 6–11 are wired to the flash chip.** Using them bricks the boot. GPIO 34–39 are
   input-only, so no LED or buzzer on those.
10. **One common ground.** Three boards, a 5 V rail, a 3.3 V rail and a battery — every
    ground must meet at the terminal block in W9. Floating grounds produce sensor readings
    that drift for no visible reason, and we will waste days on it in software.

---

## 7. Node layout and pin budget

| Node | Board | Power | Sensors | GPIO used |
|---|---|---|---|---|
| A — common area | C1 ESP32 DevKitC | 5 V mains | BME280, BH1750, INA219 (shared I²C), 2× AM312, DS18B20, MQ-2, leak probe, LED group, buzzer | ~10 |
| B — hallway + room 2 | C1 ESP32 DevKitC | 5 V mains | RC522 (SPI ×5), BME280, 2× reed, AM312, DS18B20, LED group | ~11 |
| C — room 1 | C2 FireBeetle | **solar + LiPo** | BME280, DS18B20, reed, LED, INA219 on the battery | ~6 |
| D, E — cameras | ESP32-CAM | 5 V mains | — | — |

Plenty of headroom on all three. The constraint is the I²C address limit in warning 4, not
the pin count.

---

## 8. Rough cost of the Buy column

| Group | ~€ |
|---|---|
| FireBeetle ESP32-E | 10 |
| LiPo cell, charge module, connectors, diodes | 15 |
| Silicone wire, JST connectors, terminal blocks | 15 |
| LEDs, MOSFETs, buzzer, reed switches, leak probes | 10 |
| Heat-shrink, Kapton, consumables | 8 |
| **Total we pay** | **~€58** |

Under €10 a head. Everything over €5 per item is in the Borrow column deliberately — if
Fontys cannot lend an item, it comes off the Must list this week, not in week five.

---

## 9. What to verify in week 2, before committing to prints

These are assumptions, not facts, and each one invalidates part of the design if wrong.

- [ ] RC522 reads a tag through 1.6 mm of PLA at 2–3 cm. Print one flat test coupon.
- [ ] 0.7 mm corrugation depth prints legibly at 1:50 on the P1S.
- [ ] A 6 × 4 mm printed channel actually passes a 4-wire 26 AWG bundle.
- [ ] Measured deep-sleep current of C2 with our firmware and sensors attached — the 13 µA
      figure is the datasheet's, not ours.
- [ ] Measured panel output at the window we will actually demo at, at the time of day we
      will demo. Not in full sun on the balcony.
- [ ] DS18B20 against the wall reads meaningfully lower than the BME280's air temperature
      when the room is warmed and the outside is cold. If it does not, the whole
      condensation model has nothing to measure.
