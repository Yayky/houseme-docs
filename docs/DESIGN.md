# HouseMe! — Design

**How the solution in `ANALYSIS.md` and `ADVICE.md` actually works.**

|           |                                                                           |
| --------- | ------------------------------------------------------------------------- |
| Project   | HouseMe! — affordable smart housing from refurbished shipping containers |
| Challenge | Challenge 3, group challenge, PR.Student Housing BV case                  |
| Team      | Adam, Andrei, Joensley, Josip, Kaloyan, Vivien                            |
| Written   | 4 November 2026, revised 6 November 2026                                   |
| Version   | 1.1 — servers on EDUCloud, own DNS, admin dashboard                      |

> `ANALYSIS.md` states the problem, the requirements (M/S/C/W) and the quality criteria.
> `ADVICE.md` states what we recommend about the open choices and why.
> This document states **how it is built**. Requirement IDs refer to `ANALYSIS.md` section 6, functionality IDs to section 7.

---

## 1. Design decisions at a glance

| #   | Decision          | Choice                                                                                     | Why                                                                                                            | Requirement       |
| --- | ----------------- | ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- | ----------------- |
| D1  | Scale             | 1:25, 20 ft containers, six rooms, two instrumented                                        | A 242 mm container fits one P1S plate and gives a 94 mm interior that is pleasant to wire                      | M1, W5            |
| D2  | Control locality  | **Lighting is decided on the node, not in the cloud**                                | Lights must work when the broker is down. Telemetry is remote, control is local                                | M5, F6            |
| D3  | Transport         | MQTT over Wi-Fi to self-hosted Mosquitto, QoS 1. **Push, confirmed 6 November**       | The node pushes; a server in EDUCloud cannot reach a node on campus Wi-Fi to poll it. QoS 1 survives a brief drop without us writing retry logic | M7, M11           |
| D4  | Publish cadence   | Every 10 s, all nodes, unsynchronised                                                      | Joensley's number. Unsynchronised so three nodes do not hit the broker in the same millisecond                 | M7                |
| D5  | Buffering         | 360-record ring buffer in RAM, 16 bytes per record, 5.8 KB                                 | One hour deep, oldest discarded first. Covers any realistic interruption without touching flash                | M8                |
| D6  | Clock             | NTP at boot, **no RTC module**. A reading with no valid time is flagged, not guessed | Nodes are always on, so reboots are rare. The flag makes the rare case visible instead of silently wrong       | M9                |
| D7  | Damp model        | Magnus dew point against a measured surface temperature — the wall in a real building, the **floor** in the model | The risk is surface condensation, so air data alone cannot answer it. A 1.6 mm PLA wall has no cold side behind it, so the floor is the only surface here with a real gradient | S2, M4, F10, 6.2 |
| D8  | Occupancy profile | 168 hour-of-week buckets, EWMA with α = 0.2, computed server-side                         | A node should not hold a week of history. The server already has the data                                      | S3, F11           |
| D9  | Node power        | All three nodes always on, 5 V rail from the battery in the service void                   | The battery powers the model and charges over USB, so deep sleep buys nothing                                  | S11               |
| D10 | Database          | Relational, one table per event kind, 7-day retention by scheduled delete                  | Joensley's choice. ~180,000 rows a week is tens of megabytes                                                   | M11               |
| D11 | API               | Public read, authenticated write                                                           | A public dashboard means public reads; everything that changes state still needs auth                          | M18, W9           |
| D12 | Dashboard refresh | Poll every 5 s with `ETag`                                                               | Half a publish interval. One request per second was ten times faster than the data changes                     | M13               |
| D13 | Roles             | Public site open to all; operator view moved to the admin dashboard (D18)                  | Superseded in version 1.1. Two places beat one page pretending to be two                                       | W9                |
| D14 | Hosting           | **Four virtual servers in Fontys EDUCloud**, two networks, default deny between them | Real servers everyone can reach. GNS3 is only reachable from the laptop running it, which blocks four of us | M14, M15, M16, S6 |
| D15 | WAF               | ModSecurity + OWASP CRS on the web server, detection mode first                            | A packet filter cannot read an HTTP body, so it cannot stop SQL injection                                      | S13               |
| D16 | Secrets           | `config.h` excluded from git, credentials injected at flash time                         | A credential in git history is unrecoverable                                                                   | M17               |
| D17 | Naming            | **Our own DNS server**; nothing addresses anything by IP                               | The broker address is compiled into the firmware. A name change is one DNS record, not three reflashes         | M20, F17          |
| D18 | Admin access      | **Separate admin dashboard behind one shared operator password**                       | A real access boundary rather than a demonstrated one, and still not per-user accounts, so W9 holds             | M21, M18, W9      |
| D19 | Doors             | **No moving doors in the model.** One keycard reader at the front door, and a green/red LED pair showing entry state | Hinges, a latch and an actuator at 1:25 is a mechanism project. The LEDs show the state the system holds, without claiming we built a door | M6, S7, W11 |

---

## 2. System architecture

```
  ┌──────────────── the printed model ─────────────────┐
  │  Node A  common area   BME280 BH1750 PIR×2 MQ-2    │
  │  Node B  corridor+room2 RC522 LED×2 BME280 DS18B20│   local control
  │  Node C  room 1        BME280 DS18B20 floor LED    │   never leaves the node
  │                                                     │
  │  service void: battery · INA219 · 5 V rail · wiring│
  └────────────────────────┬────────────────────────────┘
                           │  MQTT, QoS 1, every 10 s, TLS
                           │  to broker.houseme.local  (resolved by our DNS)
   ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ │ ─ ─ ─ ─ ─ ─  campus Wi-Fi ends here
  ╔════════════════════════▼═══════════════ Fontys EDUCloud ══════╗
  ║  front network                                                 ║
  ║  ┌───────────────────────┐   ┌──────────────────────────────┐  ║
  ║  │ broker + ingest       │   │ DNS server                   │  ║
  ║  │ Mosquitto             │   │ our own zone: web, api,      │  ║
  ║  │ validate → derive     │   │ broker, db                   │  ║
  ║  └───────────┬───────────┘   └──────────────────────────────┘  ║
  ║              │ writes        ┌──────────────────────────────┐  ║
  ║              │               │ web server                   │  ║
  ║              │               │ Nginx · public site          │  ║
  ║              │               │       · admin dashboard 🔒   │  ║
  ║              │               │       · REST API             │  ║
  ║              │               └───────────┬──────────────────┘  ║
  ║ ─ ─ ─ ─ ─ ─ ─│─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─│─ ─ default deny ─  ║
  ║  data network│                           │ reads, read-only    ║
  ║  ┌───────────▼───────────────────────────▼──────────────────┐  ║
  ║  │ database server    relational · 7-day retention          │  ║
  ║  └──────────────────────────────────────────────────────────┘  ║
  ╚════════════════════════════════════════════════════════════════╝
         ▲                                    ▲
         │ SSH, management laptop only        │ HTTPS, anyone on the
         │                                    │ Fontys network or VPN
```

The dashed line across the top is the part that is new and the part that can fail: the nodes are on the
campus Wi-Fi and the broker is in EDUCloud, so that hop crosses a network we do not control. Section 12
item 3 is the test, and `ADVICE.md` 1.4 has the fallback.

### Responsibility split

| Component                                  | Owner                 | Repository           |
| ------------------------------------------ | --------------------- | -------------------- |
| Printed model, enclosure, wiring           | Kaloyan (lead), Josip | `houseme-model`    |
| Firmware, buffer, local control            | Josip (lead), Kaloyan | `houseme-firmware` |
| Broker, ingest, database, DNS, EDUCloud servers | Joensley         | `houseme-platform` |
| REST API, website, dashboard               | Vivien                | `houseme-web`      |
| Network rules, WAF, threat model, testing  | Adam, Andrei          | `houseme-security` |

Separate repositories joined by the message contract in section 6.1. Nobody edits anyone else's files.

---

## 3. Physical design

Why there is a ground-floor common area at all, and why the sensors go there rather than in a bedroom,
is in `ANALYSIS.md` 2.1. Short version: sharing the kitchen and lounge is what keeps a 14 m² private
room affordable, and a shared room is the one place where nobody has a reason to switch the lights off.

### 3.1 Dimensions

|                                     | Real                    | At 1:25             |
| ----------------------------------- | ----------------------- | ------------------- |
| 20 ft container                     | 6058 × 2438 × 2591 mm | 242 × 98 × 104 mm |
| Room interior, 1.6 mm walls         | —                      | 239 × 94 × 100 mm |
| Building footprint, 3 bays per side | 7314 × 14,516 mm       | 293 × 581 mm       |
| Total height incl. plinth           | 7250 mm                 | 290 mm              |
| Service void (plinth)               | 1200 mm                 | 48 mm               |

The P1S plate is 256 mm, so each container prints whole and **each floor prints as six tiles** that key together. 
Print order: the two instrumented rooms, floor tiles, common area, then the four plain shells.
The plain shells are cosmetic — if two are missing in week 6 the demo still works.

### 3.2 Print rules

| Item           | Setting                                        | Reason                                                              |
| -------------- | ---------------------------------------------- | ------------------------------------------------------------------- |
| Wall thickness | 1.6 mm instrumented rooms, 1.2 mm plain shells | Rigidity where parts are handled; filament saved where they are not |
| Infill         | 0 %                                            | Walls carry everything at this scale                                |
| Orientation    | Floor on the bed, opening up                   | No supports anywhere                                                |
| Corrugation    | 5.6 mm pitch, 1.4 mm depth                     | Real rib pitch scaled. Makes it read as a container                 |
| Roof           | Separate press-fit part, 0.25 mm clearance     | Never glue. Wiring has to stay reachable                            |
| Cable channel  | 6 × 4 mm minimum                              | Passes a 4-wire 26 AWG bundle                                       |
| Sensor pockets | Datasheet size + 0.5 mm                        | Press fit, no glue on the DS18B20                                   |

### 3.3 Sensor placement

| Where                    | Sensor        | Mounting note                                                                               |
| ------------------------ | ------------- | ------------------------------------------------------------------------------------------- |
| Room 1 and 2, inside     | BME280        | Ceiling corner, away from the LED, which self-heats                                         |
| Room 1 and 2, floor      | DS18B20       | **Kapton tape flat against the underside of the floor tile.** Floor, not wall — see ANALYSIS.md 6.2. Hot glue insulates and ruins the reading |
| Front door, outside face | RC522         | Flat behind the entrance wall, reads through 1.6 mm PLA |
| Front door, inside face  | LED pair      | Green and red, 3 mm, in the entrance wall beside the door opening |
| Common area, ceiling     | AM312 PIR ×2 | Opposite corners, overlapping cones                                                         |
| Common area, ceiling     | BH1750        | Facing the window wall, not the LED                                                         |
| Common area, ceiling     | MQ-2          | Needs airflow; do not bury it in the slab                                                   |
| Kitchen, floor           | Leak probe    | Two stainless screws, 8 mm apart                                                            |
| Service void             | INA219        | In series on the 5 V rail, battery side of the distribution block                           |
| Entrance, outside corner | ESP32-CAM     | Own board, own Wi-Fi connection                                                             |

---

## 4. Electrical design

### 4.1 Power

```
 solar panel 6 V 2 W ─► CN3065 charger ─► Li-ion cell ─► 2 A polyfuse ─┐
                                                                        │
                        USB 5 V (demo charging) ─────────────────────────┤
                                                                        ▼
                                          INA219 ─► 5 V distribution block
                                                     │       │       │
                                                  Node A  Node B  Node C   (+ cameras)
                                                     └── onboard 3.3 V LDO each
```

Budget: three ESP32 nodes at ~0.5 W, two cameras at ~1.2 W peak, lighting at ~0.7 W dimmed.
**3–4 W peak.** The INA219 makes that a measured figure rather than this estimate (S11).

**Do not use TP4056 on the solar input.** It is a constant-current USB charger; when the panel sags it
keeps demanding full current, the voltage collapses, and it brown-out loops. CN3065 or CN3791 limit
input current to what the panel can give.

### 4.2 Pin assignment

Constraints honoured throughout: GPIO 6–11 are flash and unusable; GPIO 34–39 are input-only; the MQ-2
analog line must sit on ADC1 (32–39) because ADC2 does not work while Wi-Fi is on.

**Node A — common area**

| Signal         | GPIO    | Note                                              |
| -------------- | ------- | ------------------------------------------------- |
| I²C SDA / SCL | 21 / 22 | BME280 0x76, BH1750 0x23, INA219 0x40             |
| PIR 1 / PIR 2  | 27 / 26 | AM312, 3.3 V logic                                |
| DS18B20        | 4       | 4.7 kΩ pull-up to 3.3 V, one per bus             |
| MQ-2 analog    | 34      | ADC1, **through a 10 kΩ / 20 kΩ divider** |
| Leak probe     | 35      | ADC1, 1 MΩ pull-up                               |
| LED group PWM  | 25      | Through a MOSFET                                  |
| Buzzer         | 33      | Active, 3.3 V                                     |

**Node B — corridor and room 2**

| Signal                             | GPIO                  | Note                                  |
| ---------------------------------- | --------------------- | ------------------------------------- |
| RC522 SCK / MISO / MOSI / SS / RST | 18 / 19 / 23 / 5 / 17 | **3.3 V only.** 5 V destroys it |
| I²C SDA / SCL                     | 21 / 22               | BME280 at 0x77                        |
| DS18B20                            | 4                     | 4.7 kΩ pull-up                       |
| Entry LED green / red              | 16 / 13               | 3 mm, 220 Ω series resistor each     |
| PIR, corridor                      | 27                    |                                       |
| LED group PWM                      | 25                    |                                       |

**Node C — room 1**

| Signal         | GPIO    | Note             |
| -------------- | ------- | ---------------- |
| I²C SDA / SCL | 21 / 22 | BME280 at 0x76   |
| DS18B20        | 4       | 4.7 kΩ pull-up, on the floor tile |
| LED PWM        | 25      |                  |

**Only two BME280s can share one I²C bus** — the address pin selects 0x76 or 0x77 and there is no third
option. One per node keeps us inside that limit with room to spare.

---

## 5. Firmware design

### 5.1 States

```
BOOT ──► WIFI ──► NTP ──► RUN ◄──────────────┐
           ▲       │        │                 │
           │       │        │ publish fails   │
           │       ▼        ▼                 │
           └── (retry)   BUFFER ──► DRAIN ────┘
                                (on reconnect)

LOCAL_CONTROL runs in every state, including BOOT failure.
```

**The lighting loop never waits on the network.** If Wi-Fi never comes up, the room still lights when
somebody walks in. That is D2, and it is the design decision most likely to save the live demo.

### 5.2 Timing

| Task                    | Period                                        | Note                             |
| ----------------------- | --------------------------------------------- | -------------------------------- |
| Read PIR, card reader   | 50 ms                                         | Edge-detected, debounced 30 ms   |
| Read BME280, DS18B20    | 2 s                                           | Averaged over the publish window |
| Lighting decision       | 200 ms                                        |                                  |
| Publish                 | 10 s ± a per-node random offset of 0–900 ms | So three nodes do not collide    |
| Wi-Fi reconnect attempt | 5 s, backing off to 60 s                      |                                  |
| NTP resync              | 1 h                                           |                                  |

### 5.3 Lighting rule (F6)

```
on  if  motion_now  AND  lux < 150
off if  no motion for HOLD seconds  OR  lux > 250
PWM duty = clamp(100% − lux/3, 30%, 100%)
```

Two separate thresholds on purpose. A single threshold at 150 lux makes the lamp oscillate at dusk,
because switching the lamp on raises the measured lux past its own trigger. `HOLD` is 120 s in the
design and **20 s in demo mode**, so a visitor sees the room go dark without waiting two minutes.

### 5.4 Buffer (D5, M8)

Ring buffer, 360 slots, oldest overwritten first.

| Field            | Type   | Bytes | Note                                                 |
| ---------------- | ------ | ----- | ---------------------------------------------------- |
| `ts`           | uint32 | 4     | Unix seconds, time of measurement                    |
| `temp_c`       | int16  | 2     | ×100                                                |
| `rh_pct`       | uint16 | 2     | ×100                                                |
| `pressure_hpa` | uint16 | 2     | ×10. 870–1085 hPa fits                             |
| `surface_c`    | int16  | 2     | ×100                                                |
| `flags`        | uint8  | 1     | bit 0 time valid, bit 1 sensor fault, bit 2 replayed |
| padding          | —     | 3     | Aligns to 16                                         |

360 × 16 = **5.76 KB**, against roughly 320 KB of usable RAM. Six hours would still fit at 43 KB; one
hour is the deliberate choice because anything longer is covering for a problem we should fix instead.

On reconnect the node drains oldest-first at up to 20 messages per second, with `replayed` set. The
first message after reconnect carries `dropped_count`, so a silent overflow is impossible (quality
criterion "buffer does not overflow silently").

### 5.5 Sensor faults

No fake values, ever. A reading outside its plausible band is dropped and flagged, not substituted.

| Sensor      | Accept range                                         | On failure                |
| ----------- | ---------------------------------------------------- | ------------------------- |
| BME280 temp | −10 to 60 °C                                       | Omit field, set fault bit |
| BME280 RH   | 0 to 100 %                                           | Omit field, set fault bit |
| DS18B20     | −20 to 60 °C, and 85.0 °C means "never converted" | Omit, set fault bit       |
| MQ-2        | 0 to 4095 raw                                        | Omit                      |
| INA219      | 0 to 3 A                                             | Omit                      |

---

## 6. Data design

### 6.1 Message contract

```
houseme/blockA/<room>/climate     every 10 s
houseme/blockA/<room>/door        on change
houseme/blockA/common/motion      on change
houseme/blockA/common/power       every 10 s
houseme/blockA/<node>/status      retained, LWT
```

```json
{
  "room": "A-102",
  "node": "nodeC",
  "ts": "2026-11-04T10:15:00Z",
  "ts_valid": true,
  "temp_c": 21.4,
  "rh_pct": 58.2,
  "pressure_hpa": 1012.3,
  "surface_c": 17.8,
  "replayed": false,
  "dropped_count": 0
}
```

Rules: QoS 1, not retained, `ts` is **always the moment of measurement**. The `status` topic is retained
with a Last Will and Testament of `{"online": false}`, so the broker announces a dead node without the
dashboard polling for it.

### 6.2 Database schema

```sql
room(id TEXT PK, name TEXT, floor INT, side TEXT, instrumented BOOL)
node(id TEXT PK, room_id TEXT FK, fw_version TEXT, last_seen TIMESTAMPTZ)

reading(id BIGSERIAL PK, room_id TEXT FK, ts TIMESTAMPTZ NOT NULL,
        temp_c NUMERIC(5,2), rh_pct NUMERIC(5,2),
        pressure_hpa NUMERIC(6,1), surface_c NUMERIC(5,2),
        received_at TIMESTAMPTZ, replayed BOOL, ts_valid BOOL)

door_event(id BIGSERIAL PK, room_id TEXT FK, ts TIMESTAMPTZ, state TEXT)
motion_event(id BIGSERIAL PK, zone TEXT, ts TIMESTAMPTZ, duration_s INT)
power_sample(id BIGSERIAL PK, ts TIMESTAMPTZ, volts NUMERIC(4,2),
             amps NUMERIC(5,3), watts NUMERIC(5,2))
risk(room_id TEXT FK, ts TIMESTAMPTZ, dew_point_c NUMERIC(5,2),
     margin_c NUMERIC(5,2), level TEXT, PRIMARY KEY (room_id, ts))
occupancy_profile(zone TEXT, hour_of_week SMALLINT, fraction NUMERIC(4,3),
                  PRIMARY KEY (zone, hour_of_week))
ingest_error(id BIGSERIAL PK, ts TIMESTAMPTZ, topic TEXT, payload TEXT, reason TEXT)
```

Index `reading(room_id, ts DESC)`. Retention: a daily job deletes rows older than seven days from
`reading`, `door_event`, `motion_event` and `power_sample`. `occupancy_profile` is not deleted — it is
the aggregate, and losing it would throw away the only thing that improves with time.

**The schema belongs to Joensley.** Vivien's API reads it; changes are published, not improvised.

### 6.3 Condensation risk (D7, S2, F10)

Dew point by the Magnus formula, with a = 17.62 and b = 243.12 °C:

```
γ  = ln(RH / 100) + (a · T) / (b + T)
Td = (b · γ) / (a − γ)

margin = surface_c − Td
```


| Margin         | Level          | Meaning                                      |
| -------------- | -------------- | -------------------------------------------- |
| > 3.0 °C      | `ok`         | Comfortable distance from condensation       |
| 1.0 to 3.0 °C | `watch`      | Trending the wrong way                       |
| 0 to 1.0 °C   | `risk`       | Condensation imminent on the coldest surface |
| ≤ 0 °C       | `condensing` | Water is forming now                         |

Computed in the ingest service, once per reading, stored in `risk`. Not computed on the node: the
thresholds will be tuned after the week-2 test and we would rather re-run a server query than re-flash
three boards.

**This is the quantity that makes the project Intelligent Technologies rather than automation.** It
cannot be read off any single sensor, and it is why the DS18B20 is a Must and not a nice-to-have.

### 6.4 Occupancy profile (D8, S3, F11)

168 buckets, one per hour of the week. Each bucket holds an occupied fraction, updated with an
exponentially weighted moving average so the profile follows a changing pattern instead of averaging
it away:

```
fraction_new = α · occupied_fraction_this_hour + (1 − α) · fraction_old,   α = 0.2
```

At α = 0.2 a bucket is roughly 90 % replaced after ten weeks of the same hour. Over a six-week project
we will see the profile forming rather than converging, and that is honest to report.

### 6.5 Derived dashboard metrics

Both of Vivien's graph families are derived, not measured, so each needs its formula on the page.

| Metric                     | Formula                                                                                     | Stated assumption                                                                                                                          |
| -------------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Living costs               | `Σ(watts × Δt) / 3600 / 1000 × tariff` from `power_sample`                          | This is the **model's** consumption, not a building's bill. Shown as the model's cost, with the scaling factor named if it is scaled |
| Environmental friendliness | kWh measured with occupancy-driven lighting, against a baseline run with the lights left on | Baseline length, and that lighting is one part of a building's footprint                                                                   |

The baseline is a real measurement: run the model for an hour with the control disabled, log it, then an
hour with control enabled. The difference is the claim, and it evidences problem A directly.

---

## 7. Network design

### 7.1 Servers, networks and names

Everything runs in one EDUCloud project, split into two networks. Addresses inside the project are ours
to choose; the externally reachable addresses are assigned by EDUCloud and go into our DNS zone, which
is why nothing anywhere in the repositories contains a literal IP address.

| Network       | Subnet        | Servers                                                   | Reachable from                                 |
| ------------- | ------------- | --------------------------------------------------------- | ---------------------------------------------- |
| Front         | 10.20.10.0/24 | Web `.10`, broker + ingest `.20`, DNS `.30`         | Fontys network and school VPN; nodes to the broker |
| Data          | 10.20.20.0/24 | Database `.10`                                          | The web and broker servers only                |

**Management is a rule, not a third network.** Our laptops are not in EDUCloud, so there is nothing to
put a management subnet around. SSH to all four servers is allowed from one address — the management
laptop on the VPN — and refused from everywhere else. That is S12, and it is honest about what we have
rather than drawing a zone we do not own.

**The DNS zone.** One zone of our own, `houseme.local` or whatever EDUCloud permits, with four records:

| Name                   | Points at              | Who uses it                     |
| ---------------------- | ---------------------- | ------------------------------- |
| `www.houseme.local`  | web server             | Visitors, the dashboard         |
| `api.houseme.local`  | web server             | The dashboard's fetch calls     |
| `broker.houseme.local` | broker server          | The three ESP32 nodes           |
| `db.houseme.local`   | database server        | The ingest service and the API  |

`broker.houseme.local` is the one that earns the server. It is compiled into the firmware, so without a
name an address change means reflashing three nodes by hand.

**If EDUCloud gives us fewer externally reachable addresses than servers**, the merge order is: DNS onto
the broker server first, then the broker onto the web server. The database never moves. M16 is the claim
that the database is unreachable from outside, and that survives every merge in that list.

### 7.2 What may talk to what

Default policy **deny**, both in the EDUCloud network rules and in `nftables` on each server. Only these
pass:

| #  | From                         | To                     | Port             | Why                                                               |
| -- | ---------------------------- | ---------------------- | ---------------- | ----------------------------------------------------------------- |
| R1 | Fontys network / school VPN  | web                    | tcp 443, 80      | The public site and the API. 80 redirects to 443                  |
| R2 | Fontys network / school VPN  | web `/admin`         | tcp 443          | Admin dashboard. The password is checked by the web server, not here |
| R3 | Campus Wi-Fi (the nodes)     | broker                 | tcp 8883         | Nodes publish over TLS                                            |
| R4 | Fontys network / school VPN  | DNS                    | udp 53, tcp 53   | Name resolution, including for the nodes                          |
| R5 | web                          | database               | tcp 5432         | The API reads, as a **read-only** database user               |
| R6 | broker (ingest)              | database               | tcp 5432         | Ingest writes, as a separate user with insert rights              |
| R7 | management laptop            | all four servers       | tcp 22           | Administration, S12                                               |
| R8 | **anything else**      | database               | any              | **Explicit deny, logged. This is M16**                      |
| R9 | broker                       | web                    | any              | **Explicit deny.** A compromised node cannot reach the site |

R8 and R9 are deny rules written down on purpose. Default deny would block them anyway, but a logged
explicit deny is demonstrable, and M16 is a requirement we have to *show*, not assert.

Two database users rather than one is the cheapest control in the whole design. A hole in the API can
read rows; it cannot write them.

### 7.3 The demonstration

The clearest security story the project has, and it takes a minute. From the outside-user laptop — on
the VPN, not on the management allowlist:

1. Open `www.houseme.local`. The site loads, the dashboard updates.
2. Try to reach the database server on 5432. Refused.
3. Try to SSH into any server. Refused.
4. Open `/admin`. 401 until the operator password is given.
5. Show the denied connections in the log.

Under GNS3 this was a demonstration inside an emulator. Here it is a real laptop, failing to reach a
real server.

---

## 8. Security design

| Control                         | Where it lives                                                                         | Requirement       |
| ------------------------------- | -------------------------------------------------------------------------------------- | ----------------- |
| Network segmentation, default deny | EDUCloud network rules plus `nftables` on each server                            | M14, M15, M16, S6 |
| WAF, OWASP Core Rule Set        | ModSecurity on the web server                                                          | S13               |
| API authentication              | Write, configure and admin endpoints only; reads are public                            | M18, W9           |
| Admin dashboard                 | One shared operator password, HTTP basic over HTTPS. Not per-user accounts             | M21, W9           |
| Least-privilege database users  | API reads with a read-only user; only the ingest service may insert                    | M18               |
| SSH from one place              | Management laptop only, rule R7                                                        | S12               |
| Secrets out of git              | `config.h` in `.gitignore`, credentials injected at flash time; `gitleaks` in CI | M17               |
| No default credentials          | All four servers, the broker and the database changed; checklist signed off             | M19               |
| TLS on the broker               | Mosquitto on 8883, node holds the CA certificate                                       | S10               |
| Camera stream auth              | Required even though the footage is of a plastic model                                 | S8                |

**Privacy position.** The camera films a 1:25 model. No identifiable person appears, so no personal data
is processed and there is no DPIA to do. The design document states what a real deployment *would*
need — lawful basis, retention period, who may view footage, signage — without doing it. The technical
control stays regardless: an unauthenticated stream is a vulnerability whether or not anyone is in it.

**ModSecurity runs in detection-only mode first.** The Core Rule Set will reject legitimate dashboard
requests until it is tuned. Watch the log, tune, then switch to blocking. Starting in blocking mode
during integration week makes a working site look broken.

---

## 9. Website design

### 9.1 Pages

| Page           | Contents                                                        | Audience                        |
| -------------- | --------------------------------------------------------------- | ------------------------------- |
| Home           | What HouseMe! is, the container concept, the model              | Everyone                        |
| Dashboard      | Live values per room, the two graph families, room status tiles | Everyone                        |
| Room detail    | One room: climate now, damp level, door state, 24 h chart       | Everyone                        |
| Admin dashboard | All rooms at once, damp flags first, node online status, ingest errors | Building manager, behind the operator password |
| About the data | Where the numbers come from, and the two derived formulas       | Everyone                        |

### 9.2 Two places, not one page with a switch (D18, W9)

**The public site** is open to anyone who can reach the server: the building, the rooms, their current
climate, and the two graph families. No login, exactly as asked.

**The admin dashboard** lives at `/admin` behind **one shared operator password**, HTTP basic
authentication over HTTPS. It shows every room at once, damp flags sorted first, which nodes are
offline, and the ingest error count.

One shared password is not a user account. Nobody registers, nothing is stored about any person, and
there is no account table to leak — so W9 stands as written. What it buys over the view selector in
version 1.0 is a real boundary: a request without the password comes back 401, which Adam and Andrei can
test and put in a report, where a view selector could only be described.

The site states in plain words that a real deployment needs per-resident accounts, so a resident sees
their own room and not their neighbour's. We are not building that, and saying so is worth more than
pretending the selector was the same thing.

### 9.3 API

| Method | Path                                   | Auth               | Purpose                             |
| ------ | -------------------------------------- | ------------------ | ----------------------------------- |
| GET    | `/api/rooms`                         | public             | Room list and instrumented flag     |
| GET    | `/api/rooms/{id}/latest`             | public             | Most recent reading and risk level  |
| GET    | `/api/rooms/{id}/readings?from=&to=` | public             | History for a chart                 |
| GET    | `/api/risk`                          | public             | Current risk level for every room   |
| GET    | `/api/energy?from=&to=`              | public             | Power samples and derived kWh       |
| GET    | `/api/occupancy/common`              | public             | The 168-bucket profile              |
| GET    | `/api/nodes`                         | public             | Online status from the retained LWT |
| GET    | `/api/nodes/errors`                  | **required** | Ingest errors, for the admin dashboard |
| POST   | `/api/admin/*`                       | **required** | Anything that changes state         |

Reads carry `ETag` and `Cache-Control: max-age=5`. The dashboard polls every 5 s, which is half a
publish interval — fast enough to feel live, and a tenth of the traffic of polling every second.

### 9.4 Usability targets

Body text at WCAG 2.1 AA contrast (4.5:1), Lighthouse accessibility ≥ 90, every control keyboard
reachable, any page within two clicks of home, no horizontal scrolling at 320 px.

---

## 10. Failure behaviour

| Failure                  | Detected by                             | What happens                                                                                    |
| ------------------------ | --------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Wi-Fi drops              | Publish returns an error                | Buffer, keep lighting local, reconnect with backoff. Nothing visible in the room                |
| Broker down              | Connect fails                           | Same as above. Dashboard greys the room after 30 s of no data                                   |
| Node dies                | Retained LWT flips to `online: false` | Dashboard marks the room offline. It does not keep showing the last value as if it were current |
| Buffer fills             | Slot counter wraps                      | Oldest dropped, `dropped_count` reported on the next successful publish                       |
| NTP never synced         | No valid time at boot                   | Publish with `ts_valid: false`; the ingest service stamps `received_at` and marks the row   |
| Sensor out of range      | Band check in section 5.5               | Field omitted, fault bit set. **Never substituted with a plausible number**               |
| Database unreachable     | Ingest write fails                      | Ingest retries, then writes to `ingest_error`. The broker keeps queueing                      |
| WAF blocks the dashboard | Page breaks in testing                  | Detection-only mode during integration; blocking only once tuned                                |
| Battery flat             | Everything stops                        | Accepted single point of failure. USB charging is available during the demo                     |

---

## 11. Traceability

| Requirement       | Design section | Evidence it will produce                                  |
| ----------------- | -------------- | --------------------------------------------------------- |
| M1 model          | 3.1, 3.2       | The printed building, photographed                        |
| M2 lighting       | 4.2, 5.3       | Wiring diagram, demo of the hysteresis rule               |
| M3 climate        | 3.3, 5.5       | Readings in the database                                  |
| M4 surface temp   | 3.3, 6.3       | DS18B20 trace beside the air trace                        |
| M5 motion + light | 5.3            | Two scripted tests, recorded                              |
| M6 door state     | 4.2            | Door event rows                                           |
| M7 10 s publish   | 5.2            | Broker log with timestamps                                |
| M8 buffer         | 5.4            | Router cut, then replayed rows with original timestamps   |
| M9 timestamps     | 5.4, 6.1       | `ts` versus `received_at` in the same row             |
| M10 contract      | 6.1            | Published in week 1, before any hardware works            |
| M11 ingest        | 6.2            | Row counts and `ingest_error` entries                   |
| M12, M13 website  | 9.1, 9.3       | The running dashboard                                     |
| M14–M16 hosting  | 7.1, 7.2, 7.3  | EDUCloud server list, rule table, the denied-connection log |
| M20 DNS           | 7.1            | `dig` output, and no literal IP in any repository       |
| M21 admin         | 9.1, 9.2       | 401 without the password, from the outside-user laptop    |
| M17 secrets       | 8              | `gitleaks` output over full history                     |
| M18 API auth      | 9.3            | Endpoint table with response codes                        |
| M19 credentials   | 8              | Signed checklist                                          |
| S2 damp model     | 6.3            | Forced-humidity test, photographed against the risk trace |
| S3 occupancy      | 6.4            | The hour-of-week profile                                  |
| S11 power budget  | 4.1            | INA219 log over an hour                                   |
| S13 WAF           | 8              | CRS in blocking mode with the dashboard working           |

---

## 12. What this design does not settle

| # | Open                                                                                                                       | Resolves by                                                                    |
| - | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| 1 | **Resolved 6 November: push.** A server in EDUCloud has no route to a node on the campus Wi-Fi, so pull has no path at all. Sections 5 and 6.1 stand as written | Done. Reasoning in `ADVICE.md` 1.6 |
| 2 | **Resolved in version 1.1: Fontys EDUCloud.** What is still open is how many servers and external addresses the quota allows | Joensley, week 2. Merge order is in 7.1 |
| 3 | Can an ESP32 on the campus Wi-Fi reach the broker inside EDUCloud? The single biggest unknown in the project    | One node, one publish, the real room, week 2. Fallback in `ADVICE.md` 1.4 |
| 3b | Will the campus Wi-Fi let the nodes use our DNS server, or do they need the broker's address with the name in a comment | Same test, same week |
| 4 | Does a 1.6 mm PLA wall show a usable gradient against room air? If not, 6.3 falls back to air dew point alone              | DS18B20 test, week 2                                                           |
| 5 | RC522 read range through 1.6 mm PLA                                                                                        | Printed test coupon, week 2                                                    |
| 6 | Battery capacity and chemistry                                                                                             | Fontys component catalogue                                                     |
| 7 | Web framework, and therefore polling versus websockets                                                                     | Vivien, week 2                                                                 |
| 8 | Whether the dashboard shows climate and damp at all, or only the two named graph families                                  | Vivien, week 1                                                                 |

Items 3 and 4 can change this design rather than just fill it in, which is why both are week-2 tests
and not week-five surprises.
