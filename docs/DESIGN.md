# HouseMe! — Design

**How the solution in `ANALYSIS.md` and `ADVICE.md` actually works.**

|           |                                                                           |
| --------- | ------------------------------------------------------------------------- |
| Project   | HouseMe! — affordable smart housing from refurbished shipping containers |
| Challenge | Challenge 3, group challenge, PR.Student Housing BV case                  |
| Team      | Adam, Andrei, Joensley, Josip, Kaloyan, Vivien                            |
| Written   | 4 November 2026                                                           |
| Version   | 1.0                                                                       |

> `ANALYSIS.md` states the problem, the requirements (M/S/C/W) and the quality criteria.
> `ADVICE.md` states what we recommend about the open choices and why.
> This document states **how it is built**. Requirement IDs refer to `ANALYSIS.md` section 6, functionality IDs to section 7.

---

## 1. Design decisions at a glance

| #   | Decision          | Choice                                                                                     | Why                                                                                                            | Requirement       |
| --- | ----------------- | ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- | ----------------- |
| D1  | Scale             | 1:25, 20 ft containers, six rooms, two instrumented                                        | A 242 mm container fits one P1S plate and gives a 94 mm interior that is pleasant to wire                      | M1, W5            |
| D2  | Control locality  | **Lighting is decided on the node, not in the cloud**                                | Lights must work when the broker is down. Telemetry is remote, control is local                                | M5, F6            |
| D3  | Transport         | MQTT over Wi-Fi to self-hosted Mosquitto, QoS 1                                            | Publish/subscribe matches "node pushes every 10 s". QoS 1 survives a brief drop without us writing retry logic | M7, M11           |
| D4  | Publish cadence   | Every 10 s, all nodes, unsynchronised                                                      | Joensley's number. Unsynchronised so three nodes do not hit the broker in the same millisecond                 | M7                |
| D5  | Buffering         | 360-record ring buffer in RAM, 16 bytes per record, 5.8 KB                                 | One hour deep, oldest discarded first. Covers any realistic interruption without touching flash                | M8                |
| D6  | Clock             | NTP at boot, **no RTC module**. A reading with no valid time is flagged, not guessed | Nodes are always on, so reboots are rare. The flag makes the rare case visible instead of silently wrong       | M9                |
| D7  | Damp model        | Magnus dew point, compared against measured wall surface temperature                       | The risk is surface condensation, so air data alone cannot answer it                                           | S2, M4, F10       |
| D8  | Occupancy profile | 168 hour-of-week buckets, EWMA with α = 0.2, computed server-side                         | A node should not hold a week of history. The server already has the data                                      | S3, F11           |
| D9  | Node power        | All three nodes always on, 5 V rail from the battery in the service void                   | The battery powers the model and charges over USB, so deep sleep buys nothing                                  | S11               |
| D10 | Database          | Relational, one table per event kind, 7-day retention by scheduled delete                  | Joensley's choice. ~180,000 rows a week is tens of megabytes                                                   | M11               |
| D11 | API               | Public read, authenticated write                                                           | A public dashboard means public reads; everything that changes state still needs auth                          | M18, W9           |
| D12 | Dashboard refresh | Poll every 5 s with `ETag`                                                               | Half a publish interval. One request per second was ten times faster than the data changes                     | M13               |
| D13 | Roles             | Public dashboard with a view selector, no accounts                                         | Satisfies "no login" and still demonstrates the resident and operator views                                    | W9                |
| D14 | Network           | Three zones behind two pfSense firewalls, built in GNS3                                    | An attack landing on the website must not reach the building data                                              | M14, M15, M16, S6 |
| D15 | WAF               | ModSecurity + OWASP CRS on the web server, detection mode first                            | pfSense filters packets; it does not read HTTP bodies                                                          | S13               |
| D16 | Secrets           | `config.h` excluded from git, credentials injected at flash time                         | A credential in git history is unrecoverable                                                                   | M17               |

---

## 2. System architecture

```
  ┌──────────────── the printed model ─────────────────┐
  │  Node A  common area   BME280 BH1750 PIR×2 MQ-2    │
  │  Node B  corridor+room2 RC522 reed×2 BME280 DS18B20│   local control
  │  Node C  room 1        BME280 DS18B20 reed  LED    │   never leaves the node
  │                                                     │
  │  service void: battery · INA219 · 5 V rail · wiring│
  └────────────────────────┬────────────────────────────┘
                           │  MQTT, QoS 1, every 10 s
                           │  houseme/blockA/<room>/<kind>
  ┌────────────────────────▼────────────────────────────┐
  │  Mosquitto broker          internal zone            │
  └────────────────────────┬────────────────────────────┘
                           │
  ┌────────────────────────▼────────────────────────────┐
  │  ingest service   validate → store → derive         │
  │                   dew point, risk level, occupancy  │
  └────────────────────────┬────────────────────────────┘
                           │
  ┌────────────────────────▼────────────────────────────┐
  │  relational database      7-day retention           │
  └────────────────────────┬────────────────────────────┘
                           │ read-only queries
  ┌────────────────────────▼────────────────────────────┐
  │  REST API  →  web server  →  dashboard   DMZ        │
  └─────────────────────────────────────────────────────┘
```

### Responsibility split

| Component                                  | Owner                 | Repository           |
| ------------------------------------------ | --------------------- | -------------------- |
| Printed model, enclosure, wiring           | Kaloyan (lead), Josip | `houseme-model`    |
| Firmware, buffer, local control            | Josip (lead), Kaloyan | `houseme-firmware` |
| Broker, ingest, database, GNS3             | Joensley              | `houseme-platform` |
| REST API, website, dashboard               | Vivien                | `houseme-web`      |
| Firewall rules, WAF, threat model, testing | Adam, Andrei          | `houseme-security` |

Separate repositories joined by the message contract in section 6.1. Nobody edits anyone else's files.

---

## 3. Physical design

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
| Room 1 and 2, outer wall | DS18B20       | **Kapton tape against the inner wall face.** Hot glue insulates and ruins the reading |
| Room 1 and 2, door       | Reed switch   | Frame side, magnet in the door leaf                                                         |
| Room 1, hallway side     | RC522         | Flat under the corridor floor tile, reads through 1.6 mm PLA                                |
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
| Reed, room 2 / entrance            | 16 / 13               | `INPUT_PULLUP`, switch to ground    |
| PIR, corridor                      | 27                    |                                       |
| LED group PWM                      | 25                    |                                       |

**Node C — room 1**

| Signal         | GPIO    | Note             |
| -------------- | ------- | ---------------- |
| I²C SDA / SCL | 21 / 22 | BME280 at 0x76   |
| DS18B20        | 4       | 4.7 kΩ pull-up  |
| Reed           | 27      | `INPUT_PULLUP` |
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
| Read PIR, reed          | 50 ms                                         | Edge-detected, debounced 30 ms   |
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

### 7.1 Zones and addressing

| Zone     | Subnet         | Hosts                                                                                |
| -------- | -------------- | ------------------------------------------------------------------------------------ |
| Internet | 203.0.113.0/24 | User PC `.10`, perimeter firewall outside `.1`                                   |
| DMZ      | 10.10.10.0/24  | Web server `.10`, perimeter inside `.1`, internal firewall outside `.2`        |
| Internal | 10.10.20.0/24  | Data server `.10`, broker `.11`, management PC `.50`, internal firewall `.1` |
| Sensors  | 10.10.30.0/24  | ESP32 nodes `.11`–`.13`, cameras `.21`–`.22`                               |

203.0.113.0/24 is the reserved documentation range (TEST-NET-3). It is never routed on the real
internet, which is exactly why it is the right choice for a simulated public user.

### 7.2 Firewall rules

Default policy **deny** on every interface. Only these pass:

| #  | From           | To                         | Port        | Firewall  | Why                                                                     |
| -- | -------------- | -------------------------- | ----------- | --------- | ----------------------------------------------------------------------- |
| R1 | 203.0.113.0/24 | 10.10.10.10                | tcp 80, 443 | Perimeter | The public website                                                      |
| R2 | 203.0.113.0/24 | 10.10.20.0/24              | any         | Perimeter | **Explicit deny, logged.** This is M16                            |
| R3 | 10.10.10.10    | 10.10.20.10                | tcp 5432    | Internal  | API reads the database                                                  |
| R4 | 10.10.30.0/24  | 10.10.20.11                | tcp 8883    | Internal  | Nodes publish to the broker over TLS                                    |
| R5 | 10.10.20.11    | 10.10.20.10                | tcp 5432    | Internal  | Ingest writes readings                                                  |
| R6 | 10.10.20.50    | 10.10.10.10, 10.10.20.0/24 | tcp 22, 443 | Both      | Management PC                                                           |
| R7 | 10.10.30.0/24  | 10.10.10.0/24              | any         | Internal  | **Explicit deny.** A compromised node cannot reach the web server |

R2 and R7 are deny rules written down on purpose. A default-deny policy would block them anyway, but a
logged explicit deny is demonstrable, and M16 is a requirement we have to *show*, not assert.

### 7.3 The demonstration

The clearest security story the project has, and it takes thirty seconds:

1. From the user PC, open the website. It works.
2. From the user PC, try to reach the data server. Refused.
3. Show the perimeter firewall log with the denied packet in it.

---

## 8. Security design

| Control                         | Where it lives                                                                         | Requirement       |
| ------------------------------- | -------------------------------------------------------------------------------------- | ----------------- |
| Zone segmentation, default deny | pfSense ×2 in GNS3                                                                    | M14, M15, M16, S6 |
| WAF, OWASP Core Rule Set        | ModSecurity on the web server                                                          | S13               |
| API authentication              | Write, configure and admin endpoints only; reads are public                            | M18, W9           |
| Secrets out of git              | `config.h` in `.gitignore`, credentials injected at flash time; `gitleaks` in CI | M17               |
| No default credentials          | pfSense, broker, database all changed; checklist signed off                            | M19               |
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
| Operator view  | All rooms at once, damp flags first, node online status         | Everyone, via the view selector |
| About the data | Where the numbers come from, and the two derived formulas       | Everyone                        |

### 9.2 The view selector (D13, W9)

No accounts exist. A control in the header switches between **resident view** (one room, the one
selected) and **operator view** (all rooms). The page states in plain words that this demonstrates
role-based views rather than implementing them, and that a real deployment needs authentication.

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
| M14–M16 network  | 7.1, 7.2, 7.3  | GNS3 topology, rule table, the denied-packet log          |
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
| 1 | **Push or pull** (conflict 1). This design assumes push, because Mosquitto is publish/subscribe and cannot be polled | The group, at the next meeting. If pull wins, sections 5 and 6.1 are rewritten |
| 2 | **Fontys VM or GNS3, or both** (conflict 2). Section 7 is the GNS3 topology; where it physically runs is unresolved  | Joensley, week 2                                                               |
| 3 | Can an ESP32 associate with the demo network and reach the broker?                                                         | One node, one publish, the real room, week 2                                   |
| 4 | Does a 1.6 mm PLA wall show a usable gradient against room air? If not, 6.3 falls back to air dew point alone              | DS18B20 test, week 2                                                           |
| 5 | RC522 read range through 1.6 mm PLA                                                                                        | Printed test coupon, week 2                                                    |
| 6 | Battery capacity and chemistry                                                                                             | Fontys component catalogue                                                     |
| 7 | Web framework, and therefore polling versus websockets                                                                     | Vivien, week 2                                                                 |
| 8 | Whether the dashboard shows climate and damp at all, or only the two named graph families                                  | Vivien, week 1                                                                 |

Items 3 and 4 can change this design rather than just fill it in, which is why both are week-2 tests
and not week-five surprises.
