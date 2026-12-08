# HouseMe! – Realization Document

Intelligent Technologies: common area and entrance nodes, the printed model, and the GitHub setup

Josip · Challenge 3 – Student Housing BV case · 7 December 2026

Project: HouseMe! – affordable smart housing from refurbished shipping containers

Part: Intelligent Technologies – common-area node, entrance node, the 3D models, project organisation on GitHub

Author: Josip

Team: Adam, Andrei, Joensley, Josip, Kaloyan, Vivien

Coach: Jeroen Heuvel, Amalia

Version: 1.0 – 7 December 2026

## Table of contents

1. Introduction
2. Project context and requirements
3. Design work: the 3D models
4. Hardware: components and wiring
5. Firmware implementation
6. Communication with the platform
7. Testing and troubleshooting
8. Project organisation on GitHub
9. Results

## 1. Introduction

### 1.1 Purpose

This document describes what I realized for the Intelligent Technologies part of HouseMe!: the 3D model that gets printed and the model that is displayed on the website, the common-area and entrance sensor nodes, the shared firmware my nodes run, and the GitHub setup the six of us work in.

### 1.2 Scope

The document covers the common-area node (`A-common`), the entrance node (`A-entrance`), the Blender work behind the printed parts and the website model, and the five repositories plus the project board. The Room 1 node is Kaloyan's and is described only where the three boards share code. The broker, database, dashboard and network are owned by other team members and appear only as far as my nodes depend on them.

### 1.3 How to read

Chapter 2 gives the context and what was asked of my two nodes. Chapter 3 is the models: how the printed parts are made, and the one that goes on the website. Chapters 4 and 5 are the build and the firmware, chapter 6 the integration with the platform, chapter 7 the testing and the parts that failed, chapter 8 the GitHub setup, and chapter 9 the results and what is still open.

## 2. Project context and requirements

### 2.1 The project

HouseMe! is a concept for affordable housing: comfortable living conditions in facilities that are affordable, modern, sustainable, compact and energy-efficient. The idea is a smart building made from refurbished shipping containers. The deliverable is a scaled physical model built with a 3D printer, with sensors, lighting and wiring, plus a website with a dashboard that displays the data. The project started on 2 November 2026 as part of Challenge 3 (Student Housing BV case).

### 2.2 My role

My focus is Intelligent Technologies, shared with Kaloyan. He took Room 1; I took the common area and the entrance, which are the two spaces where the interesting decisions live. The common area is the only room where nobody has a reason to switch the lights off, so it is where motion-driven lighting has to prove itself. The entrance is where the building decides whether to let somebody in, which is the one decision that cannot wait for a server.

Next to the two nodes I made the printed model — the common area in particular, and the bottom floor in general — I did the group's GitHub setup, and I wrote the firmware for my nodes.

### 2.3 Architecture

Each node reads its own sensors, decides its own lights and door, and pushes readings over MQTT. The server side runs on virtual servers in Fontys EDUCloud, reached over the school VPN. The ingest service saves the messages to MySQL and the dashboard shows them. Nothing in a room waits for the server: if the broker is gone, the lights still work and the readings are kept.

### 2.4 Requirements for my two nodes

From `DESIGN.md` 3.3, 4.2 and 6.1:

| Item                    | Common area                                                 | Entrance                                          |
| ----------------------- | ----------------------------------------------------------- | ------------------------------------------------- |
| Room ID                 | `A-common`                                                | `A-entrance`                                    |
| Topic prefix            | `houseme/blockA/common/`                                  | `houseme/blockA/entrance/`                      |
| Read interval           | 2 s                                                         | 2 s                                               |
| Send interval           | 10 s                                                        | 10 s                                              |
| Sensors                 | climate, floor temperature, light, CO₂, motion, leak probe | outdoor climate, card reader, solar panel, camera |
| Actuators               | KY-016 ceiling light                                        | red/green door LED, KY-012 buzzer                 |
| Decisions taken locally | lighting                                                    | access                                            |

The requirement IDs these cover are `M5` (local lighting loop), `M6` (per-space controller), `S7` (keycard entry), `S11` (power measurement) and `C1`/`C8` (air quality and solar).

### 2.5 Requirements added during development

- A reading that fails its range check must be left out of the message and listed under `faults`, never replaced by a plausible number. A dashboard that cannot tell a missing value from a wrong one is worse than one with a gap in it.
- The door must open on a known card with the broker down. Access is decided on the board, not on the server.
- A denied card must produce pictures, not only a log line.
- Readings must survive a connection loss and carry the time they were measured.
- No credential, Wi-Fi key or card UID may enter git (`M17`).

## 3. Design work: the 3D models

### 3.1 How the parts are made

The first containers were drawn in Fusion 360 and printed five times before the fits were right (`model/print/FirstTry.3mf` through `FIFTHHHTRY.gcode.3mf`). Every time a wall thickness or a door width changed, every part that touched it had to be redrawn, and one of them always got forgotten.

So I rebuilt the whole kit in Blender, in one file: `model/print/HouseMe.blend`. Every printable part is its own object in it — the room shells and liners, the end and side panels with their door, window and reader openings, the corridor parts, the foundation deck, sides and hatch, the trays, tiles, the stair and the alignment pins. Having them in one file instead of one file per part is what keeps them consistent: a panel and the tray it drops into sit next to each other on screen, at the same scale, so a changed thickness is visible instead of something I have to remember.

Units are millimetres of the printed model: one Blender unit is 1 mm, and the scale is 1:25.

Alongside the Blender file I keep a CAD export of the same parts:

- `model/print/cad/step/` — 28 STEP files, one per part, for anybody who wants to open a part in a real CAD package rather than in Blender
- `model/print/cad/HouseMe-all-parts.step` — all of them in one file
- `model/print/cad/layout.json` — each part's bounding size, its position on the print grid, and its 4×4 matrix in the assembled building, so the plate layout and the assembly can be rebuilt without opening Blender
- `model/print/ASSEMBLY-GUIDE.pdf` — the build order for whoever puts the printed parts together

### 3.2 The sizes I built to

A 40 ft container is 6058 × 2438 × 2591 mm, which at 1:25 is 242 × 98 × 104 mm. The printer plate is 256 mm, so a container fits on it whole. The numbers the parts are built to:

| Dimension                       | Value               | What it is                               |
| ------------------------------- | ------------------- | ---------------------------------------- |
| bay                             | 98 × 240 × 112 mm | one container bay at 1:25                |
| plinth                          | 48 mm               | the service space under the ground floor |
| wall                            | 1.6 mm              | wall thickness on the rooms with sensors |
| clearance                       | 0.3 mm              | on every mating surface                  |
| cable chase                     | 8 mm                | enough for a four-wire bundle            |
| internal door                   | 36 × 80 mm         | door opening                             |
| front entrance                  | 44 × 84 mm         | entrance opening                         |
| window                          | 58 × 38 mm         | window opening                           |
| widest unsupported flat ceiling | 14 mm               | above this it needs support or a rib     |

The whole set is written down in `model/print/kit.json` next to the exported parts, so the file that went to the slicer and the sizes it was built to travel together.

### 3.3 Two variants

The kit exists twice, because the printer time did not.

- `model/print/kit_1-25/` — 28 parts printed as solids: whole room shells, lounge and kitchen blocks, hall decks, plinths, roof tiles, stair, trays.
- `model/print/flat_1-25/` — the same building split into panels that lie flat on the plate. It prints in a fraction of the time and needs almost no support, which is why the parts that actually got printed came from this set.

`model/print/plates_1-25/` and `flatplates_1-25/` hold the eleven plate arrangements that went into Bambu Studio for the P1S.

### 3.4 Checking before printing, not after

A part that looks right in Blender can still be unprintable, and finding that out after four hours on the plate is expensive. So every export goes through two checks before it is sliced, and both are deliberately independent of how the part was made:

- `model/gen/check.py` audits each exported mesh for manifoldness, boundary and flipped edges, bounding size, volume, estimated weight and print time, and unsupported overhangs.
- `model/gen/dfm.py` is the printability gate and exits non-zero, so a bad export cannot quietly become a plate of confident-looking files. Its checks are the ones that actually bit us, in the order they bit us: manifold, one solid per file, material in a layer with nothing underneath it, flat ceilings wider than 14 mm, features thinner than two extrusion beads, and first-layer bed contact.

Before a whole wall went on the plate I printed small coupons of the pin-and-socket fits, which is how the 0.3 mm clearance was settled.

### 3.5 The electronics assembly

`model/kit_assembly_electronics.blend` is the one I use most in reviews. It takes the printed parts and places every board, sensor and cable where it will actually sit, and then tests each cable against the plastic: where a cable has to pass through a part that has no opening for it, the spot is marked in red in an `OPENINGS TO ADD` collection. That list, not the render, is the useful output — it goes straight back into the part it belongs to.

Outputs from it:

- `model/kit_assembly_electronics.mp4` — the model assembling itself, part by part
- `model/electronics_views/` — nine stills: the whole model, the foundation with the breadboard, the ground-floor reader and leak probe, the ceiling nodes on both floors, the entrance with reader, camera and outdoor sensor, and two wiring-only views with the plastic hidden

### 3.6 The model on the website

The printed kit and the model on the website are not the same model, and they should not be. The print file carries clearances, ribs and pin sockets that are there for the printer; the website model carries materials, light and surroundings and nothing that exists only for manufacturing.

`model/student_housing_realistic.blend` is that second model. It exports to `model/student_housing_realistic.glb` and `model/student_housing_realistic_environment.glb` for Vivien to load on the site. `model/student_housing.glb`, exported from the earlier and much simpler `model/student_housing.blend`, is the fallback for a slow connection. `model/student_housing_rotation.mp4` and the environment version are the turntable renders for the pages where a 3D viewer would be too much.

Stills for the documents come from the same file: `model/preview_iso.png`, `preview_top.png`, `preview_front.png`, `plan_ground.png` and `Room_Dimensions .png`.

### 3.7 Wiring diagrams

The bench diagram (`electronics/bench_wiring.svg`) and the model diagram (`electronics/housing_wiring.png`) come from KiCad sources with a netlist check (`electronics/exclude/check_netlist.py`), so the diagram and the pin table cannot drift apart. `electronics/common_area_breadboard.png` is the layout I actually wired the common-area board from, and the test sketch's pin comments point at it by name.

## 4. Hardware: components and wiring

### 4.1 Components in the common area

| Component                   | Purpose                              | Interface         |
| --------------------------- | ------------------------------------ | ----------------- |
| ESP32 DevKit (ESP-WROOM-32) | controller                           | –                |
| BME280                      | air temperature, humidity, pressure  | I2C, 0x76 or 0x77 |
| Water level sensor          | leak detection in the kitchen corner | analog (ADC1)     |
| KY-016 RGB LED module       | ceiling light, warm white            | three PWM pins    |
| HC-SR501 PIR                | motion for the lighting rule         | digital, G13 — **not fitted**, see 7.2 |

The common-area board is the only one of the three wired without a breadboard. After the CO₂ and light sensors dropped out it has three parts left, and three parts go straight onto the ESP32's own header pins with less to come loose than a breadboard adds.

### 4.2 Components in the entrance

| Component                           | Purpose                                  | Interface         |
| ----------------------------------- | ---------------------------------------- | ----------------- |
| ESP32 DevKit                        | controller                               | –                |
| BME280                              | outdoor climate, for the damp comparison | I2C               |
| RC522                               | card reader, **3.3 V only**        | SPI               |
| 4-leg RGB LED + 2 × 220 Ω         | red/green door feedback                  | two PWM pins      |
| KY-012 buzzer                       | audible feedback                         | digital, G33      |
| 5.5 V solar panel + 220 Ω load + divider | panel voltage and power            | analog (ADC1)     |
| VC0706 serial camera                | picture on a denied card                 | UART2, 38400 baud |

### 4.3 Pin map

Every board gives the same job the same GPIO, so a sketch moves between boards without a pin hunt. The map lives in `firmware/houseme_node/node_config.h`:

| Signal                               | GPIO              | Boards                                |
| ------------------------------------ | ----------------- | ------------------------------------- |
| I2C SDA / SCL                        | 21 / 22           | all three                             |
| 1-Wire (DS18B20), 4.7 kΩ pull-up    | 4                 | rooms                                 |
| Leak probe power / reading           | 32 / 34           | rooms, common area                    |
| Solar divider tap                    | 34                | entrance                              |
| Light R / G / B                      | 25 / 26 / 27      | all three (entrance: R and G only)    |
| Motion                               | 13                | common area                           |
| UART2 RX / TX                        | 16 / 17           | common area (CO₂), entrance (camera) |
| Card reader SS, SCK, MOSI, MISO, RST | 5, 18, 23, 19, 14 | entrance                              |
| Buzzer                               | 33                | entrance                              |

G34 is input-only and does double duty: leak reading on the room and common boards, solar on the entrance board. No board needs both.

### 4.4 Wiring principles

- Power rails first, then one component at a time, testing after each step.
- Only the PIR runs on 5 V. The RC522 runs on 3.3 V and nothing else — 5 V kills it, and it is the one part on the entrance board that cannot be swapped for a spare we have.
- The leak probe's supply pin is driven from G32 and is only high for the 20 ms of the reading, so the traces corrode slowly instead of quickly.
- The door LED is a single four-leg RGB part with 220 Ω in each used leg. Its longest leg goes to the − rail (common cathode, which is what the one I have turned out to be); the firmware has a flag for the common-anode version.
- Solar: the panel's + goes through a 220 Ω load to GND, and a 10 k + 10 k over 10 k divider taps a third of the panel voltage to G34. The load matters — an open-circuit panel reads its full voltage at no current, which says nothing about what it delivers.
- Camera: grey to 5 V, purple to GND, brown (its TX) to G16, red (its RX) to G17. I named the wires by colour in the firmware comments after wiring it backwards once.
- One common ground for every board, the panel and the camera.

### 4.5 Build order

Power rails, LED, PIR, leak sensor, I2C bus, then each I2C device on its own with an I2C scan after it, then the UART device, then everything together. On the entrance board the card reader went last, because it is the part most likely to be destroyed by a mistake earlier in the chain.

## 5. Firmware implementation

### 5.1 One sketch, three boards

`firmware/houseme_node/houseme_node.ino` is the firmware for all three nodes. The board is chosen by one line in `node_config.h`:

```c
#define NODE NODE_COMMON          // <-- change this line per board
```

That sets the room ID, the topic prefix and a `HAS_*` flag per part. Everything the board does not have compiles out. The alternative was three sketches that would have drifted apart inside a week: the buffer, the clock handling and the reconnect logic are the same problem on every board, and they were the parts with bugs in them.

Development was incremental: `firmware/pincheck`, `firmware/selftest`, `firmware/ow_diag` and `firmware/ow_presence` for single-pin and single-sensor checks, then `firmware/common_test` and `firmware/entrance_test` for a whole board, then the combined firmware. Environment: Arduino IDE with the ESP32 board package. Libraries: Adafruit BME280, Adafruit Unified Sensor, OneWire, DallasTemperature, MFRC522, PubSubClient.

### 5.2 Timing

`READ_MS` 2000, `SEND_MS` 10000, `LIGHT_MS` 200, `POLL_MS` 50. Sensors are read every 2 s and averaged; a reading goes out every 10 s. The light loop runs five times a second and the card reader is polled twenty times a second, because a resident waving a card at a door notices 200 ms.

### 5.3 The lighting rule in the common area

Motion sets a timestamp and turns the light on; `PIR_HOLD_MS` (5 s for the demo) after the last motion it goes off. The light is warm white, `{255, 170, 80}` on the KY-016, and the colour and state are published on a retained `light` topic so the dashboard shows the real state after a page reload.

The dashboard can also command it, on `houseme/blockA/common/light/set`, with `on`, `off` or `#RRGGBB`. A manual `on` gets the full hold time, so somebody who turns the light on from the website does not have it go dark two seconds later.

The rule is on the board, not on the server. A resident in the common area cannot tell whether the broker is up (`D2`), and that was the point of the requirement.

There is no light sensor wired to the node, so "is it dark enough" is currently always true. That is a stated gap, not a silent one: see 7.2 and 9.3.

### 5.4 Access control in the entrance

A card swipe produces a UID, which is matched against `ALLOWED_UIDS`. The list is compiled in from `allowed_cards.local.h`, which is gitignored; an unknown card prints its UID on the serial monitor so it can be added.

- **Granted:** green for 2 s, one beep, one short beep 250 ms before it closes, then back to red.
- **Denied:** red, six flashes at 120 ms, one beep, and the camera takes three pictures.
- The same card held against the reader is ignored for 3 s, otherwise one swipe becomes twenty events.

The decision is taken on the board before anything is published. The `entry` message is evidence of what happened, not a request for permission.

### 5.5 The camera without blocking the loop

A VC0706 picture is tens of kilobytes over a 38400-baud line, which is far too slow to do inside `loop()` — the first version stalled the door for several seconds, which is exactly the wrong moment to stall. The capture now runs in its own FreeRTOS task, fed by a queue: `captureFrames()` waits on a request, takes one frame for a preview or three for a card event, and hands the JPEG to a second queue. The main loop drains that queue in 48-byte pieces between its other work. A denied card jumps the queue (`xQueueSendToFront`), and every frame carries the `event_id` of the swipe that caused it, so the dashboard can put the pictures next to the right event.

A preview frame is taken every 10 s when nothing else is happening.

### 5.6 Buffer with measurement time

Readings are kept in a ring buffer of 760 samples, which is about an hour at two messages per 10 s plus room for card swipes. Each sample stores the time it was taken, from NTP, and seconds since boot as a fallback.

- When the connection is back, the oldest samples go first, at most 20 per pass so the loop keeps running.
- If a publish fails, the sample stays in the buffer and is retried.
- If the clock was not set when the sample was taken, the message carries `"ts":null` and `uptime_s`, and the server records the arrival time. A guessed timestamp is worse than an admitted gap.
- When the buffer is full the oldest sample is dropped and the count of dropped samples is reported, so a gap in the dashboard has a number behind it.
- Limitations: the buffer is in RAM, so a reset clears it, and PubSubClient publishes at QoS 0, so a message interrupted halfway can arrive twice.

### 5.7 When a sensor misbehaves

Every value is range-checked before it is sent: temperature −20 to 60 °C, humidity 0 to 100 %, pressure 870 to 1085 hPa. A value that fails is left out of the JSON and the sensor's name is added to a `faults` array. The message is still sent, because "the board is alive and the BME280 is not" is useful information.

The solar reading has its own floor. The ESP32 ADC cannot measure below roughly 0.15 V on the pin and reports about 0.14 V for anything lower, which through the divider looks like a steady 0.43 V panel. Anything under 0.16 V on the pin is therefore reported as 0 V, not as a plausible-looking number.

### 5.8 Connection handling

Wi-Fi is retried every 10 s and MQTT every 5 s, with a 10 s keep-alive and a 5 s socket timeout, and the MQTT state code is printed on every failure. The client ID is `houseme-<node>-<last three MAC bytes>`, so two boards flashed from the same sketch never fight over one session. A retained `status` message marks the node online, and the last will sets `"online":false` when it disappears.

## 6. Communication with the platform

### 6.1 The message format

Topics are `houseme/blockA/<node>/<reading>`, with `<node>` being `room1`, `common` or `entrance`. Each message is one JSON object with the room, the measurement time, and the values that passed their range check.

| Topic                        | Payload                                                                             | Node          |
| ---------------------------- | ----------------------------------------------------------------------------------- | ------------- |
| `climate`                  | `{"room","ts","temp_c","rh_pct","pressure_hpa"}`, plus `surface_c` on the rooms | all           |
| `leak`                     | `{"room","ts","leak_raw","wet"}`                                                  | rooms, common |
| `motion`                   | `{"room","ts","motion":true}`                                                     | common        |
| `light`                    | `{"room","ts","on","rgb"}` (retained)                                             | rooms, common |
| `entry`                    | `{"room","ts","uid","granted","event_id"}`                                        | entrance      |
| `solar`                    | `{"room","ts","panel_v","panel_mw"}`                                              | entrance      |
| `camera/meta` + `camera` | metadata, then the JPEG itself                                                      | entrance      |
| `status`                   | `{"room","online",...}` (retained, last will)                                     | all           |
| `light/set`                | `"on"`, `"off"` or `"#RRGGBB"` (incoming)                                     | rooms, common |

Examples as they appear on the broker:

```
houseme/blockA/common/climate  {"room":"A-common","ts":"2026-12-05T14:22:10Z","temp_c":21.44,"rh_pct":41.2,"pressure_hpa":1018.6}
houseme/blockA/common/motion   {"room":"A-common","ts":"2026-12-05T14:22:12Z","motion":true}
houseme/blockA/entrance/entry  {"room":"A-entrance","ts":"2026-12-05T14:23:01Z","uid":"A4:1C:7B:22","granted":true,"event_id":3881204517}
houseme/blockA/entrance/solar  {"room":"A-entrance","ts":"2026-12-05T14:23:10Z","panel_v":0.00,"panel_mw":0.0,"faults":["solar"]}
```

The server stores the messages itself, so the nodes need no database login.

### 6.2 The sensor registry on the server

Joensley keeps a registry on the server that gives every value its own `sensor_id`, tied to a device and a room. That is the contract my two nodes have to land in, and the IDs for them are:

| `sensor_id` | Type                  | Unit  | Device     | Room        | Where it comes from in my messages |
| ------------- | --------------------- | ----- | ---------- | ----------- | ---------------------------------- |
| 12            | `Temperature`       | C     | `ESP32_02` | Common area | `climate.temp_c`                 |
| 13            | `Humidity`          | %     | `ESP32_02` | Common area | `climate.rh_pct`                 |
| 14            | `Pressure`          | hPa   | `ESP32_02` | Common area | `climate.pressure_hpa`           |
| 20            | `Water_Level`       | –    | `ESP32_02` | Common area | `leak.leak_raw`                  |
| 21            | `Lighting_Level`    | %     | `ESP32_02` | Common area | `light.on` / `light.rgb`       |
| 15            | `Outdoor_Temperature` | C     | `ESP32_03` | Entrance    | `climate.temp_c`                 |
| 16            | `Outdoor_Humidity`  | %     | `ESP32_03` | Entrance    | `climate.rh_pct`                 |
| 17            | `Outdoor_Pressure`  | hPa   | `ESP32_03` | Entrance    | `climate.pressure_hpa`           |
| 22            | `Red_LED`           | bool  | `ESP32_03` | Entrance    | the door state, not yet published  |
| 23            | `Green_LED`         | bool  | `ESP32_03` | Entrance    | the door state, not yet published  |
| 24            | `Buzzer`            | bool  | `ESP32_03` | Entrance    | the beep, not yet published        |
| 25            | `Solar_Voltage`     | V     | `ESP32_03` | Entrance    | `solar.panel_v`                  |

The registry is per value, my messages are per topic with named fields, so the ingest service does the mapping. That is the right place for it: a node that has to know its own database IDs cannot be moved to another room without reflashing.

Three things are worth writing down about the fit, because they are where it does not line up exactly:

- **`Water_Level` has no unit.** I send `leak_raw`, the raw ADC count out of 4095, and a `wet` boolean next to it. Room 1 sends a percentage. One of the two has to give, and since the dashboard shows a bar, the percentage is the better choice — it is a one-line change on my side once we agree.
- **`Lighting_Level` is a percentage, my `light` message is an on/off plus a hex colour.** The lamp is either off or at its warm-white setting, so the honest value is 0 or 100 until there is something to dim it with.
- **`Red_LED`, `Green_LED` and `Buzzer` are outputs, not sensors.** The entrance board drives all three and publishes the `entry` event that caused them; it does not publish the three states themselves. Everything needed to derive them is in the event, but if the dashboard wants to show the door's own state, the board should send it rather than have the server guess.

Four things my nodes publish have no `sensor_id` at all: motion, CO₂, the card event (`uid`, `granted`) and the camera. CO₂ is dead hardware and motion has no sensor, so neither is urgent. The card event is the one that matters, because `S7` is a requirement and the entry log is its evidence. It currently lives on the broker and in the serial log, not in the registry.

### 6.3 Why the room decides, not the server

Lighting and access are the two things a resident notices immediately, and both are decided on the board. The message that follows is a record. This cost nothing in code and it is the difference between a demo that survives the broker being restarted during a review and one that does not.

### 6.4 Network path during development

The ESP32 cannot join the school VPN. During the realization phase we ran it through a laptop hotspot with a port forward to the broker, as described in Kaloyan's document for Room 1; my two nodes use the same path and the same credentials file (`secrets.h`, gitignored, with `secrets.example.h` committed in its place).

For bench work without a broker I added a USB telemetry build (`HOUSEME_USB_TELEMETRY`). The node prints the same JSON on the serial line prefixed with `HOUSEME`, takes the time from a `TIME <epoch_ms>` line, and streams camera frames as base64. `firmware/houseme_node/usb_relay.py` reads that and republishes it. It made the firmware testable at home, away from the hotspot and the VPN, which is where most of it was written.

## 7. Testing and troubleshooting

### 7.1 Test approach

Each board got a test sketch that checks every part on its own and prints `PASS` or `FAIL` with the reason and the wire to check, once per round:

- `firmware/common_test/common_test.ino` — I2C scan, BME280, TSL2561 (with the datasheet lux formula), DS18B20, MH-Z19C (with its checksum verified), leak probe, and the KY-016 cycling red → green → blue → purple so a wrong colour means a wrong pin.
- `firmware/entrance_test/entrance_test.ino` — BME280, RC522 (via its version register, which answers whenever power and SPI are right), door LED cycling red → green → both → off, buzzer, solar, and the camera's version string and frame size.

A `FAIL` line names the wires to check, so the sketch is useful to somebody who did not write it. `firmware/entrance_test/cam_view.py` goes one step further: with the serial monitor closed it sends `p`, the board answers `JPEG <n>`, `n` raw bytes and `END`, and the picture lands on the laptop as a file. That is how the camera was proved, over the same single cable that carries the logs.

The common-area board was tested part by part on 27 November and the entrance board on 30 November.

### 7.2 Problems and solutions

| Problem                                                                     | Cause                                                            | Solution                                                                                                                                                                                                     |
| --------------------------------------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| MH-Z19C never replied, then replied with garbage                            | the module was shorted internally                                | checked the UART both ways and the checksum path against a known-good command, confirmed the module was dead, no replacement at ISSC; CO₂ dropped from the node and `C1` marked "Cant do" with the reason |
| TSL2561 missing from the I2C scan while the BME280 on the same bus answered | the sensor's SCL pin was dead                                    | proved the bus with the scan and by moving the sensor, then dropped the light sensor from the build; the lighting rule treats the room as always dark enough, which is documented in 5.3 instead of hidden. A replacement digital light sensor is on the bench but not wired, for the reason in 9.3 |
| No PIR and no INA226 available                                              | not in stock at ISSC                                             | the firmware keeps motion behind `HAS_PIR` so the node is complete as soon as one exists; `S11` and `open-6` marked "Cant do" with the reason                                                          |
| ESP32-CAM would not hold a Wi-Fi connection on the bench                    | board and antenna                                                | dropped the ESP32-CAM, moved to a VC0706 serial camera on the entrance board's UART2; the picture now arrives over the same cable as the logs and there is one less board to power                           |
| The door stalled for seconds while a picture was taken                      | the capture ran inside `loop()`                                | capture moved to its own FreeRTOS task with request and frame queues; the loop drains frames in 48-byte pieces                                                                                               |
| One leg of the door LED much brighter than the other at the same duty       | different dies in one package                                    | the green leg has its own PWM constant (`DOOR_GREEN_LEVEL`) so the two can be matched by eye                                                                                                               |
| The LED lit when it should have been dark                                   | that package was common anode, an earlier one was common cathode | `DOOR_COMMON_ANODE` flag; the level is inverted in one place instead of in every call                                                                                                                      |
| Solar never read below about 0.43 V, even in a dark room                    | the ESP32 ADC cannot measure under roughly 0.15 V on the pin     | anything under 0.16 V on the pin is reported as 0 V, with the limit written in the code comment                                                                                                              |
| No powerbank to borrow                                                      | none available                                                   | the model runs from a USB charger; the panel's output is still measured and reported, but charging cannot be demonstrated, so `C8` is "Cant do"                                                            |
| Parts that fitted in Blender did not fit when printed                       | clearance assumed, not measured                                  | 0.3 mm clearance on every mating surface, proved with small printed fit coupons before a whole wall went on the plate                                                                                        |
| Parts that looked right in Blender were unprintable once sliced             | no check between exporting and slicing                           | `dfm.py` as a gate on every export that exits non-zero, plus `check.py` for the mesh audit                                                                                                               |

### 7.3 What the test output looks like

One round of the entrance test, with the solar panel on a desk indoors (values illustrative):

```
--- round 7 (14s) ---
  PASS BME280   19.8 C  44 %RH  1021 hPa  (breathe on it: %RH goes up)
  PASS RC522    chip 0x92  CARD A4:1C:7B:22
  PASS LED      should be GREEN now (cycles red -> green -> both -> off)
  PASS BUZZER   should click/beep once per round
  PASS SOLAR    under 0.45 V (too little light for the 220 ohm load, or G34 wire loose).
                Hold a phone torch on the panel: the volts should jump
  PASS CAMERA   VC0703 1.00  picture 23104 bytes
```

And the common-area board on 27 November, with the two broken sensors still attached (values illustrative, the two `FAIL` lines are the ones that mattered):

```
--- round 3 (6s) ---
  PASS BME280   21.4 C  41 %RH  1019 hPa  (0x76)
  FAIL TSL2561  not found at 0x39/0x29/0x49 (check VIN 3V3, GND, SDA, SCL)
  FAIL MH-Z19C  no reply (check green->G16, blue->G17, red 5V, black GND)
  PASS LEAK     12 / 4095  dry  (dip the tip in water: number should jump)
  PASS KY-016   should be BLUE now (cycles red -> green -> blue -> purple)
```

## 8. Project organisation on GitHub

### 8.1 Five repositories, one board

Six people editing one repository produces merge conflicts all day. Six people publishing to one agreed message format produces a system. So I split the work by discipline and joined it with the message contract in `DESIGN.md` 6.1, which means nobody waits for anybody else's code to compile.

| Repository           | Who works in it | What is in it                                                  |
| -------------------- | --------------- | -------------------------------------------------------------- |
| `houseme-docs`     | everyone        | analysis, advice, design, product flow, sprint plan, the model |
| `houseme-firmware` | Josip, Kaloyan  | ESP32 code for the nodes and the camera                        |
| `houseme-platform` | Joensley        | broker, ingest service, database, DNS, the EDUCloud servers    |
| `houseme-web`      | Vivien          | website, dashboard, REST API                                   |
| `houseme-security` | Adam, Andrei    | threat model, firewall rules, WAF, test reports                |

Board: [https://github.com/users/Yayky/projects/1](https://github.com/users/Yayky/projects/1). Everyone has push access to all five and opens a pull request on somebody else's.

### 8.2 The board

Every item is one piece of work with one named owner. Next to GitHub's own fields I added:

| Field                | What it means                                                                        |
| -------------------- | ------------------------------------------------------------------------------------ |
| **Owner**      | who is responsible — a person, not "the group", except for the four group decisions |
| **Discipline** | which of our four topics it belongs to                                               |
| **Iteration**  | which sprint, Monday to Friday                                                       |
| **Priority**   | P0 blocks somebody else, P1 is this sprint, P2 is nice to have                       |
| **Size**       | rough effort, XS to XL                                                               |
| **Req ID**     | the requirement from `ANALYSIS.md`, e.g. `M8`                                    |
| **Evidence**   | a link to the thing that proves it is finished                                       |

`Evidence` is the field that matters. An item is not done because the code runs; it is done when something exists that a teacher can look at — a pull request, a photo of the wired board, a scan log, a dashboard screenshot. That is what turns the board from a to-do list into assessable material for LO3, because GitHub timestamps every move.

I also added a **Cant do** status, which is not in GitHub's default set. Five items ended up there, each with the reason in its title: the shorted CO₂ sensor, the missing batteries, the power measurement that depends on them, and the solar charging that cannot be proved without a battery to charge. A board that quietly deletes the impossible items looks better and tells you less. The reason is the finding.

### 8.3 Setting it up

Two scripts did the setup so it could be re-run and reviewed instead of clicked together once:

- `scripts/invite-team.sh` — validates each teammate's GitHub username against the API, invites them to all five repositories and adds them to the board, and is safe to re-run because GitHub ignores duplicate invitations. The first version happily invited typos; it now skips a username that does not resolve and says so.
- `scripts/fill-project.sh` — seeded the board with the backlog from `ANALYSIS.md` and the schedule from `SPRINT-PLAN.md`, so the requirement IDs on the board match the ones in the analysis instead of being retyped. Unlike the invite script it is not safe to re-run: it would duplicate every item, and its header says so.

Both were removed from the repository once they had been run, since a one-shot setup script that stays around gets run again by accident. They are in the history.

### 8.4 How we work day to day

Documented for the team in `docs/GITHUB-GUIDE.md`, written for somebody whose git experience stops at `clone`:

```bash
git checkout main
git pull                          # get everyone else's work first
git checkout -b M8-buffer-replay  # requirement ID, then a short description
git commit -m "M8: ring buffer stores 360 readings"
git push -u origin M8-buffer-replay
```

Claim the item on the board before starting, branch per requirement, prefix the commit with the requirement ID, open a pull request even on your own repository because that is the link that goes into `Evidence`, then set Status to Done. Six weeks later `git log` is evidence of who did what, and "fixed stuff" proves nothing.

The rules are short: never commit a credential (`M17` — `secrets.h`, `allowed_cards.local.h` and `.env` are gitignored, with `secrets.example.h` committed in place); never push to `main` on somebody else's repository; pull before you start; and if the code and `DESIGN.md` disagree, fix the design too, because a design document nobody updated stops being a design document.

The weekly rhythm from `GROUP_RULES.md` is attached to the board: Monday plan, Wednesday FeedPulse check-in, Friday progress review with an evidence link on everything claimed as done. Wednesday matters most — evidence a teacher has not seen is not graded at all.

### 8.5 Keeping secrets out

`M17` is the one mistake that cannot be undone: a credential pushed to GitHub cannot be deleted, only rotated. So the Wi-Fi key, the broker credentials and the card UIDs live in gitignored files that the firmware includes with `__has_include`, and the repository carries the example instead. A board compiles and runs for somebody who clones it; it just will not let their card in.

## 9. Results

### 9.1 Requirements and status

| Requirement                                                     | Status                                                                                                     |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| One controller per space, common area and entrance (`M6`)     | Done                                                                                                       |
| Local lighting loop, works with the broker down (`M5`)        | Done                                                                                                       |
| Keycard entry, decided on the board (`S7`)                    | Done                                                                                                       |
| Door feedback: red/green LED and buzzer                         | Done                                                                                                       |
| Picture on a denied card                                        | Done, over the serial camera; three shots per event, linked by `event_id`                                |
| Outdoor climate for the damp comparison                         | Done                                                                                                       |
| Leak probe in the common area                                   | Done                                                                                                       |
| Motion-driven light in the common area                          | Firmware done, no PIR available to wire                                                                    |
| Light level drives the lighting rule                            | Not done — the first TSL2561 was dead; a replacement is on the bench, unwired (9.3)                       |
| CO₂ in the common area (`C1`)                                | Cant do — MH-Z19C shorted, none in stock                                                                  |
| Solar panel output measured (`C8`)                            | Measured and published; charging not demonstrable without a battery                                        |
| Power draw per room (`S11`)                                   | Cant do — no INA226, no batteries                                                                         |
| Readings survive a connection loss, with their measurement time | Done, one hour in a 760-sample ring buffer                                                                 |
| Bad readings reported as faults, never invented                 | Done                                                                                                       |
| Printed parts modelled in Blender and checked before printing   | Done — one Blender file, 28 parts, also exported to STEP, eleven plates, every export gated by `dfm.py` |
| Electronics assembly model with cable-clash list                | Done                                                                                                       |
| Website model exported for the dashboard                        | Done — `.glb` for the viewer, turntable renders for the other pages                                     |
| Five repositories, board, team access                           | Done                                                                                                       |
| No credential in git (`M17`)                                  | Done                                                                                                       |
| My values land in the server's sensor registry                  | Done for climate, leak and solar; three unit and format points still to agree (6.2)                        |

Board state at the time of writing: 30 items, 17 Done, 8 In progress, 5 Cant do.

### 9.2 Evidence

- Part-by-part test output from both boards, as in 7.3, and `firmware/entrance_test/cam.jpg` — a picture taken by the entrance camera and downloaded over the serial line by `cam_view.py`.
- MQTT messages on the broker, echoed on the serial monitor as they are published.
- `electronics/common_area_breadboard.png` and `electronics/housing_wiring.png` — the layouts the boards were wired from, generated from the KiCad sources and netlist-checked.
- `model/print/HouseMe.blend` with every printable part in it, the 28 STEP exports and `layout.json` in `model/print/cad/`, `model/print/ASSEMBLY-GUIDE.pdf`, and `model/print/kit.json` with the sizes the printed parts were built to.
- `model/electronics_views/` (nine views), `model/kit_assembly_electronics.mp4`, and the `.glb` exports of the website model.
- `docs/GITHUB-GUIDE.md`, the board with its Owner, Req ID and Evidence fields, and the commit history from 4 November onwards.

### 9.3 Still open

- **Evidence links.** Several of my Done items have the status but not yet the link in the `Evidence` field. The link is the thing being assessed, so this is the first item to clear.
- **Motion.** The common-area node is complete except for a PIR. If one turns up, it is one wire to G13 and no code change.
- **Light level.** A working digital light sensor is on the bench. I am not fitting it before the review, and the reason is the server, not the sensor: the registry has no `sensor_id` for a lux reading, and `Lighting_Level` is the lamp's own level, not what the room measures — the `Red_LED`, `Green_LED` and `Buzzer` entries next to it are output states too. Giving lux an ID means a registry and ingest change three days before the demo, for a value nothing on the dashboard is waiting for. If there is time after the evidence links are done, the sensor is worth wiring for the lighting rule alone, with nothing published: that closes the gap in 5.3 and touches no server code.
- **The three entrance output states.** `Red_LED`, `Green_LED` and `Buzzer` have IDs and nothing publishes them. A few lines next to the existing `entry` message would fill them.
- **The card event has no `sensor_id`.** `S7` is a requirement and the entry log is its evidence, so this is worth asking Joensley for before the light sensor is.
- **The buffer survives an outage, not a reset.** Moving it to flash would fix that, and nobody has needed it yet.
- **Camera over MQTT.** The non-telemetry build publishes the JPEG on `camera`, but a picture taken while the broker is down is dropped rather than buffered. The frame queue is there; the buffer is not.
