# HouseMe! — Analysis

**Affordable smart housing from refurbished shipping containers.**

|           |                                                                                         |
| --------- | --------------------------------------------------------------------------------------- |
| Project   | HouseMe!                                                                                |
| Challenge | Challenge 3, group challenge, PR.Student Housing BV case                                |
| Team      | Adam, Andrei, Joensley, Josip, Kaloyan, Vivien                                          |
| Coaches   | Amalia, Jeroen, Tulin, Ceryl, Vladimir                                                  |
| Course    | Fontys ICT, semester 1, block 3                                                         |
| Start     | 2 November 2026                                                                         |
| Version   | 2.0 — merge of Josip's `ANALYSE-ADVISE.md` and the team's `Analysis HouseMe!.docx` |

---

> Advice and recommendations live in a companion document, **`ADVICE.md`**. This one states what the problem is, what we are building, and how we will know it works.
> That one states what we recommend doing about the open choices, and why.

---

## 0. About this document

This is the group's analysis. Six of us share it, and its job is to hold **one** MVP together rather
than six that happen to sit on the same table.

It is also individual evidence. A group result does not prove any one person's learning, so every
section names its owner, and section 12 breaks the work down per person.

### 0.1 Who owns what

| Person   | Topic                    | Scope                                                                      |
| -------- | ------------------------ | -------------------------------------------------------------------------- |
| Kaloyan  | Intelligent Technologies | Shared with Josip. Leads CAD, printing, wiring, occupancy logic            |
| Josip    | Intelligent Technologies | Shared with Kaloyan. Leads firmware, message contract, condensation model  |
| Adam     | Cyber Security           | Threat model, firewall rules, authentication and authorisation             |
| Andrei   | Cyber Security           | Privacy of camera and entry data, secrets handling, testing our own system |
| Joensley | Network & Cloud          | Broker, ingest, database, hosting, GNS3 network                            |
| Vivien   | Interactive Media        | Website, dashboard, REST API                                               |

### 0.2 Four focus topics, not six

The case is tagged with six Fontys topics, but this group is **four disciplines**: Intelligent
Technologies (2 people), Cyber Security (2), Network & Cloud (1), Interactive Media (1). Those four
are what we are assessed on.

Process Data in Organisations and Software Design & Engineering get touched because the system cannot
work without them — there is a database, there is an API, there are design decisions written down —
but we do not claim them as focus areas. Covering them partially does not hurt. Claiming them as a
focus we cannot evidence would.

The assignment asks for an MVP covering **at least two of Student Housing BV's challenges**, not at
least two topics. Those are different things, and the first is still open — item 1 in section 14.

### 0.3 Status

Every section is written, and all four disciplines have now answered their own questions — Joensley,
Adam and Andrei, and Vivien all on 3 November 2026. Their answers are in section 12. Where somebody
asked us to fill a gap on best practice, the proposal is marked as ours rather than theirs, and it
lives in the companion `ADVICE.md`.

**Section 13 lists seven places where the two source documents contradicted each other.** One is now
resolved — the resident login. The rest are the first thing to settle as a group.

---

## 1. Introduction

HouseMe! aims to provide affordable housing by building comfortable, modern, energy-efficient living
spaces out of refurbished shipping containers.

The project has three parts:

1. A scaled physical model of a smart container building, 3D printed, with sensors, lighting and wiring.
2. A website with a dashboard showing the building's live sensor data.
3. A hosting and network layer — a broker, a data server and a web server — with the network design
   built and tested in GNS3.

This document describes the problem, the scope, the requirements, the architecture and the risks, and
forms the basis for the design phase.

---

## 2. Problem analysis

Housing is unaffordable for many people, and traditional construction is slow, costly and
resource-intensive. Shipping containers are a plausible answer because they are:

- **Standardised.** A 20 ft container is 6058 × 2438 × 2591 mm; a 40 ft is 12,192 mm long, about 28 m²
  of floor space.
- **Structurally strong and stackable**, so the primary structure already exists.
- **Widely available as surplus**, so reusing them diverts construction waste.

Low cost must not mean low comfort, and that is where the ICT problem starts. A steel box is poorly
insulated, overheats, and holds moisture. Two specific problems follow, and they are the two this MVP
targets:

**A. Shared space that nobody owns.** In a building where the common area belongs to everyone, no
single tenant has a reason to switch anything off. Lights and heating run in a room that is empty most
of the day and the operator pays for it. This is a measurement problem before it is a control problem:
nobody currently knows how empty the space actually is.

**B. Damp discovered too late.** Warm, humid indoor air meets a cold steel wall and condenses on it.
Mould follows. Today the operator finds out when a tenant complains, which is after the damage. The
physics is well understood and measurable, which is exactly why it is worth measuring.

A third problem sits behind both: nobody can see the building's behaviour. Residents have no view of
the space they live in, and an operator has no overview across units. The dashboard answers that from
data the building already produces. Taking in rental applications was considered and dropped — there is
no form and no stored personal data in this version (W10).

A smart building also produces data that has to be collected, stored, shown over a network, and
secured. That is not a side effect — it is half the project.

---

## 3. Goal and scope

**Goal:** demonstrate how a refurbished-container building can be made smart, with sensor data
collected, hosted and displayed securely, using a scaled prototype and a designed network.

### In scope

- Scaled 3D-printed model, **1:25**, two storeys: common area below, container rooms off an enclosed
  corridor above
- Sensors: temperature, humidity, air pressure, wall surface temperature, light, occupancy, door state,
  water leak, gas (smoke stand-in), current
- Controlled lighting, driven by occupancy and daylight
- ESP32 nodes, wiring, and a service void under the model for the electronics
- Battery power, charged by solar panels on the container roofs
- Website with a dashboard showing live and historical data
- A broker, a data server and a web server, with the network design built in GNS3
- Firewalls separating internet, DMZ and internal zones

### Out of scope, this version

- Remote control of lights or climate from the dashboard. **Display only.**
- Real construction, structural calculations, building permits
- Real internet hosting or real public IP addresses
- Instrumenting all six rooms. Two rooms plus the common area are wired (see 6.1)
- Actual ventilation hardware. A 1:25 room is 94 mm wide

### On simulating the network

A real deployment needs a public IP range, an internet provider, hardware firewalls and several
physical servers. We have none of those, and testing firewall rules against a real public network
would be unsafe and unrealistic for a student project. GNS3 lets us emulate each device and test
connectivity and rules safely. For the "random internet user" we use an address from
**203.0.113.0/24**, the range reserved for documentation, which is never routed on the real internet.

---

## 4. Stakeholders and target users

| Stakeholder                            | Interest                                                                       | How we involve them                                             |
| -------------------------------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------- |
| Residents                              | Comfortable, affordable, low energy bills; a dry room                          | Represented through the quality criteria in section 10          |
| Building managers / owners             | Overview of performance, lower running costs, damp found before it is a repair | The damp risk score and the occupancy profile are aimed at them |
| System administrators                  | A secure, manageable network and servers                                       | The GNS3 design and the firewall rule table                     |
| Internet users / visitors              | Access to the public website and the data behind it                            | Everything is public; no login exists (W9)                      |
| Municipalities / housing organisations | Affordable, fast-to-build, modular housing                                     | Modularity is a Should (S1)                                     |
| Construction workers                   | Units that arrive ready to place and connect                                   | **Open — nobody has written their interest yet**         |
| Fontys teachers                        | Reasoning visible, individual contribution visible                             | This document plus a personal decision log each                 |
| Project team                           | A working prototype, learning, good documentation                              | Weekly validation rather than one push at the deadline          |

---

## 5. User stories

| As a…               | I want…                                               | So that…                                               |
| -------------------- | ------------------------------------------------------ | ------------------------------------------------------- |
| Resident             | the building to hold a comfortable temperature         | I can live comfortably                                  |
| Resident             | lights to switch off in empty rooms                    | my energy bill stays low                                |
| Resident             | my room not to grow mould                              | I am not living in a damp box                           |
| Building manager     | live sensor data on a dashboard                        | I can spot problems early                               |
| Building manager     | to see energy consumption                              | I can reduce waste                                      |
| Building manager     | to be warned before condensation forms, not after      | a repair becomes a ventilation setting                  |
| System administrator | a management PC with controlled access to the servers  | I can maintain the system safely                        |
| System administrator | firewalls between internet, web server and data server | an attack on the website cannot reach the building data |
| Internet user        | to open the HouseMe! website from anywhere             | I can learn about the concept                           |
| Housing organisation | a modular design                                       | units can be added or relocated                         |
| Construction worker  | *(to be written)*                                    |                                                         |

---

## 6. Requirements

MoSCoW. IDs carry across to the design and validation documents.

### Must

| ID  | Requirement                                                                                                                                     | Owner                  |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| M1  | The model is a scaled, 3D-printed container building, two storeys, enclosed corridor, internal stair                                            | Kaloyan                |
| M2  | The model has wired LED lighting                                                                                                                | Kaloyan                |
| M3  | Temperature, relative humidity and air pressure measured per instrumented space                                                                 | Josip                  |
| M4  | Wall surface temperature measured per instrumented room                                                                                         | Josip                  |
| M5  | Motion and ambient light measured in the common area, and they drive the lighting                                                               | Kaloyan                |
| M6  | Door open/closed state on both instrumented rooms                                                                                               | Josip                  |
| M7  | The ESP32 publishes readings over Wi-Fi every 10 s                                                                                              | Josip                  |
| M8  | Readings are buffered on the node and replayed after a Wi-Fi drop, one hour deep                                                                | Josip                  |
| M9  | Timestamps record the moment of measurement, not the moment of publish                                                                          | Josip                  |
| M10 | One documented message contract, published in week 1, before any hardware works                                                                 | Josip                  |
| M11 | A data server receives, validates and stores readings                                                                                           | Joensley               |
| M12 | A web server hosts the website and dashboard                                                                                                    | Vivien                 |
| M13 | The dashboard displays live sensor data, and history as charts                                                                                  | Vivien                 |
| M14 | The GNS3 network contains web server, data server, firewall(s), management PC and internet user PC                                              | Joensley, Adam, Andrei |
| M15 | Firewalls allow only the necessary traffic                                                                                                      | Adam                   |
| M16 | The internet user PC can reach the website but not the data server                                                                              | Adam, Andrei           |
| M17 | No credential or secret appears in the repository or its history                                                                                | Adam                   |
| M18 | Every API endpoint that writes, configures or administers rejects an unauthenticated request. Read-only sensor endpoints are public (ADVICE.md) | Adam, Vivien           |
| M19 | Default credentials changed on pfSense, the broker and the database                                                                             | Adam, Joensley         |

### Should

| ID  | Requirement                                                                                 | Owner          |
| --- | ------------------------------------------------------------------------------------------- | -------------- |
| S1  | The model is modular — units can be combined or relocated                                  | Kaloyan        |
| S2  | Condensation risk score per room, from dew point against surface temperature                | Josip          |
| S3  | Occupancy profile of the common area, by hour of week                                       | Kaloyan        |
| S4  | Invalid or missing sensor data is detected and logged                                       | Joensley       |
| S5  | Dashboard shows history as charts as well as live values                                    | Vivien         |
| S6  | The network is divided into separate zones: internet, DMZ, internal                         | Adam, Joensley |
| S7  | Keycard entry on one room                                                                   | Josip          |
| S8  | Camera at the front entrance                                                                | Andrei         |
| S9  | A written threat model                                                                      | Adam, Andrei   |
| S10 | TLS on the broker                                                                           | Adam           |
| S11 | A measured power budget for the whole model, not an estimated one                           | Josip          |
| S12 | The management PC can administer both servers                                               | Adam           |
| S13 | ModSecurity with the OWASP Core Rule Set in front of the web server, tuned to blocking mode | Adam           |

### Could

| ID | Requirement                                                                         | Owner        |
| -- | ----------------------------------------------------------------------------------- | ------------ |
| C1 | Air quality measured in the common area                                             | Josip        |
| C2 | Energy consumption shown on the dashboard                                           | Vivien       |
| C3 | HTTPS on the website                                                                | Vivien, Adam |
| C4 | Firewall logging shown live during the demo                                         | Adam         |
| C5 | Alerts when a value leaves a set range                                              | Vivien       |
| C6 | Radar presence sensing, carried over from Challenge 1, to catch a motionless person | Josip        |
| C8 | Solar charging demonstrated rather than simulated                                   | Josip        |

### Won't, this version

| ID  | Requirement                                                                                                                                  |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| W1  | Remote control of lights or climate from the dashboard                                                                                       |
| W2  | Real internet hosting with a public IP address                                                                                               |
| W3  | A mobile app                                                                                                                                 |
| W4  | Certified smoke detection. The MQ-2 is a gas sensor                                                                                          |
| W5  | All six rooms instrumented                                                                                                                   |
| W6  | Real resident data of any kind                                                                                                               |
| W7  | Anything requiring a paid cloud account                                                                                                      |
| W8  | Presence tied to the resident's own device. Withdrawn to future work by Adam and Andrei; the reasoning is in ADVICE.md                       |
| W9  | User accounts and login of any kind. The dashboard is public, with a view selector demonstrating the resident and operator views (ADVICE.md) |
| W10 | A rental application form, and any stored personal data                                                                                      |

### 6.1 On instrumenting two rooms of six

This is the single line keeping the project inside six weeks, and it is a choice rather than a compromise. Four more identical rooms would add wiring hours and nothing to the argument.
Two instrumented rooms give a comparison — one on the cold side, one on the warm side — which is more interesting than six rooms of the same reading.

---

## 7. Functionalities

| ID  | Functionality               | Description                                                                          |
| --- | --------------------------- | ------------------------------------------------------------------------------------ |
| F1  | Measure climate             | Temperature, humidity and pressure in the model                                      |
| F2  | Measure surface temperature | Wall temperature, the input the damp model needs                                     |
| F3  | Measure light               | Daylight level in the common area                                                    |
| F4  | Detect occupancy            | PIR detects presence in a room or the common area                                    |
| F5  | Detect door state           | Reed switch reports open or closed                                                   |
| F6  | Control lighting            | Lights switch and dim on occupancy *and* daylight together                         |
| F7  | Publish data                | ESP32 transmits readings every 10 s over Wi-Fi                                       |
| F8  | Buffer and replay           | Readings are held on the node during an outage and replayed with original timestamps |
| F9  | Validate and store          | Data server checks readings and saves them; errors are logged                        |
| F10 | Compute risk                | Condensation risk per room derived from F1 and F2                                    |
| F11 | Profile occupancy           | Motion events accumulate into an hour-of-week usage profile                          |
| F12 | Host website                | Web server serves the site and dashboard                                             |
| F13 | Display data                | Dashboard shows live and historical values, read-only                                |
| F14 | Filter traffic              | Firewalls permit only allowed connections between zones                              |
| F15 | Administer                  | Management PC reaches the servers for maintenance                                    |
| F16 | Simulate internet user      | A PC on 203.0.113.0/24 reaches the public website only                               |

---

## 8. System architecture

### 8.1 Layers

| Layer        | What it is                                                 | Owner          |
| ------------ | ---------------------------------------------------------- | -------------- |
| Physical     | The printed model: sensors in, LEDs out                    | Kaloyan, Josip |
| Control      | ESP32 nodes read sensors, drive lighting, publish readings | Josip, Kaloyan |
| Transport    | Broker, and the network between it and the nodes           | Joensley       |
| Server       | Data collection, validation, database                      | Joensley       |
| Presentation | REST API, website, dashboard                               | Vivien         |
| Security     | Across all five, not a layer of its own                    | Adam, Andrei   |

### 8.2 The message contract

Agreed in week 1, before any sensor works, and published where all six of us can see it.

```
topic:  houseme/blockA/<room>/<reading>

{
  "room": "A-102",
  "ts": "2026-11-03T10:15:00Z",
  "temp_c": 21.4,
  "rh_pct": 58.2,
  "pressure_hpa": 1012.3,
  "surface_c": 17.8
}
```

Two rules attached: publish every 10 seconds, and `ts` is always the moment the reading was taken,
never the moment it was sent. The second only matters when a node replays a buffer after a drop —
which is exactly when getting it wrong would be invisible.

This is the most useful thing the hardware half can hand the other four people, and it costs an hour:

1. **It unblocks everyone immediately.** Joensley can stand up a broker and database, and Vivien can
   build the dashboard against a fake publisher, while the building is still on the print bed.
2. **It gives the security pair a target in week 2 instead of week 6.** A topic namespace, an API and a
   credential are things you can attack. "We will add auth later" is not.
3. **It decouples the repositories.** Six first-years editing one codebase produces merge chaos. Six
   publishing to one documented contract produces a system.

### 8.3 Network design

Built and tested in GNS3, for the reasons in section 3:

- **Web server** — hosts the website and dashboard, in the DMZ
- **Data server** — receives and stores readings, internal zone
- **Perimeter firewall** — between the internet and the DMZ
- **Internal firewall** — between the DMZ and the data server
- **Management PC** — administers both servers, internal zone
- **User PC** — 203.0.113.0/24, represents an average internet user

The rule that matters, and the one worth demonstrating: **an attack that lands on the website must not
reach the building data.** That is M16, and it is the clearest security story the project has.

---

## 9. Technologies and components

Full part list, quantities and wiring warnings live in `HARDWARE-BOM.md`. Summary:

| Component                              | Purpose                                                    | Status                 |
| -------------------------------------- | ---------------------------------------------------------- | ---------------------- |
| ESP32 dev board                        | Microcontroller with Wi-Fi, one per node                   | Have                   |
| ESP32-CAM                              | Entrance and corridor cameras                              | Borrow                 |
| BME280                                 | Temperature, humidity, pressure                            | Borrow                 |
| DS18B20                                | Wall surface temperature                                   | Borrow                 |
| AM312 PIR                              | Occupancy                                                  | Have                   |
| BH1750                                 | Light level                                                | Borrow                 |
| Reed switch                            | Door open/closed                                           | Buy                    |
| RC522 + tags                           | Keycard entry                                              | Borrow                 |
| MQ-2                                   | Gas, standing in for smoke                                 | Borrow                 |
| INA219                                 | Current and voltage, for the power budget                  | Buy                    |
| LEDs + MOSFETs, or WS2812B             | Lighting                                                   | Buy / borrow           |
| Battery + solar panel + CN3065 charger | Power, in the service void                                 | Mixed — see 11.2      |
| 3D printer, PLA                        | The model                                                  | Fontys P1S             |
| Mosquitto                              | MQTT broker                                                | Joensley               |
| Relational database                    | Reading storage, one week retention                        | Joensley               |
| GNS3 + Docker/QEMU                     | Network simulation                                         | Joensley, Adam, Andrei |
| pfSense                                | Perimeter and internal firewalls                           | Adam                   |
| ModSecurity + OWASP Core Rule Set      | Web application firewall — a different layer from pfSense | Adam                   |
| OWASP ZAP, Burp Community, nmap        | Testing our own deployed site                              | Adam, Andrei           |
| Nginx or similar                       | Web server — Nginx                                         | Vivien                 |
| HTML/JS dashboard                      | Display — plain JavaScript with Chart.js                   | Vivien                 |
| To be decided                          | REST API between the database and the dashboard            | Vivien                 |

---

## 10. Quality criteria

Requirements say what we build. These say how we know it works.

| Criterion                         | Target                                                                                                 | How measured                                                    |
| --------------------------------- | ------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------- |
| Readings are real                 | No synthetic values anywhere in the Must set                                                           | Unplug a sensor, confirm the dashboard notices                  |
| End-to-end latency                | A reading reaches the website within 10 s of being taken                                               | Timestamped at the node, compared in the browser                |
| Damp model has signal             | Surface temperature reads ≥ 2 °C below air temperature when the room is warm and the outside is cold | Logged over one cold evening, both sensors side by side         |
| Damp model is honest              | Risk score rises *before* visible condensation in a deliberately humid test room                     | Forced test: humid air into a chilled room, photograph the wall |
| Lighting logic is correct         | No switching on in daylight; no switching off with somebody sitting still                              | Two scripted tests, recorded                                    |
| Replay preserves time             | After a 10-minute Wi-Fi cut, replayed readings land at their original timestamps, not bunched          | Cut the router, compare timestamps in the database              |
| Buffer does not overflow silently | A node reports how many readings it dropped, if any                                                    | Field in the first message after reconnect                      |
| Nodes reach the broker            | An ESP32 publishes to the real broker from the actual demo network                                     | Week-2 test, documented either way                              |
| Power budget is measured          | Whole-model draw known to ±10 %                                                                       | INA219 on the supply rail, logged over an hour                  |
| Firewall rules do what we claim   | The user PC reaches the website and is refused by the data server                                      | Demonstrated live, both directions                              |
| Contract is usable                | Vivien and Joensley build against it with no questions to us                                           | They do it in week 2, before the hardware works                 |
| Model is presentable              | Assembles and disassembles without glue; a room can be unplugged                                       | Reprint one room in week 5 and swap it                          |
| Individual contribution visible   | A teacher can say what each of us did without asking the group                                         | This document, decision logs, commit history                    |

Seven further criteria covering secrets, API authentication, zone isolation and the firewall ruleset are in ADVICE.md, where their owners can accept or replace them.

---

## 11. Risk assessment

| Risk                                                   | Impact | Likelihood | Mitigation                                                                                                                                                   |
| ------------------------------------------------------ | ------ | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| ESP32 cannot join the demo network or reach the broker | High   | Medium     | Test one node against the real network in week 2. Fallback: broker on a laptop or Pi, chosen deliberately, not in week 6                                     |
| Print errors or wrong dimensions                       | High   | Medium     | Print a test coupon first; leave tolerances                                                                                                                  |
| Print queue contention on shared printers              | High   | High       | Priority order: two instrumented rooms, floor tiles, common area, then the plain shells. The plain shells are expendable                                     |
| No space for wiring inside the model                   | High   | Low        | Wire channels designed into the CAD; 1:25 gives a 94 mm interior                                                                                             |
| PLA does not behave thermally like steel               | Medium | Medium     | Week-2 DS18B20 test. If no gradient, measure air dew point only and report why                                                                               |
| Integration left to week 6                             | High   | Medium     | First real reading must reach the website in week 3. If it does not, say so at the retrospective                                                             |
| Scope creep through sensors                            | Medium | High       | The Won't list. "Any sensor you can think of" is how this project dies                                                                                       |
| MQ-2 output damages an ESP32                           | High   | Medium     | 10 kΩ / 20 kΩ divider built before the sensor is ever connected                                                                                            |
| GNS3 too heavy for our laptops                         | Medium | Medium     | Lightweight Docker nodes; limit the number of VMs                                                                                                            |
| Firewall misconfiguration blocks needed traffic        | Medium | Medium     | Test each rule step by step; keep a rule table                                                                                                               |
| WAF rule set blocks the dashboard                      | Medium | High       | Run ModSecurity in detection-only mode first, tune against the log, switch to blocking once the dashboard is stable                                          |
| Camera kept while the privacy work is cut              | Medium | Medium     | State in writing that the prototype films a plastic model and processes no personal data, plus what a real deployment would need. Ask the teachers in week 1 |
| Node reboots mid-outage and loses the time             | Medium | Medium     | Week 2: DS3231 RTC (~€3) or server-side reconciliation                                                                                                      |
| Database schema shared with no owner                   | Medium | Medium     | Schema belongs to Joensley, published and changed deliberately                                                                                               |
| Camera cut late on privacy grounds                     | Medium | Medium     | Ask the teachers in week 1, not week 4                                                                                                                       |
| Derived metrics presented without stated assumptions   | Medium | Medium     | Living costs and environmental friendliness get a written formula before they get a chart (ADVICE.md)                                                        |
| Polling every second against a student VM              | Low    | High       | Poll every 5 s, with `ETag` on the readings endpoint, or move to websockets with the framework choice                                                      |
| Dashboard not finished in time                         | Medium | Low        | Minimal version first, then extend                                                                                                                           |
| Sensor or hardware failure                             | Medium | Medium     | Spare parts; test each component individually                                                                                                                |
| Time shortage in group work                            | High   | Medium     | Clear task division, three check-ins a week                                                                                                                  |
| Individual contribution invisible in a group result    | High   | Medium     | Named lead per deliverable; weekly validation in FeedPulse                                                                                                   |

---

## 12. Scope and answers per discipline

### 12.1 Intelligent Technologies — Kaloyan and Josip

We are deliberately sharing every part of it — model, sensors, firmware, data — so that both of us
come out of this block having actually done CAD, actually written firmware, and actually looked at the
data. Specialising would be faster and would teach each of us half as much.

What we keep is a **named lead per deliverable**: responsible for it being finished, and author of
record. The other still works on it.

| Deliverable                                                    | Lead    | Also    | Done when                                            |
| -------------------------------------------------------------- | ------- | ------- | ---------------------------------------------------- |
| Printed building: rooms, corridor, common area, internal stair | Kaloyan | Josip   | Assembles and disassembles without glue              |
| Sensor pockets and cable channels in the printed parts         | Kaloyan | Josip   | A 4-wire 26 AWG bundle passes through                |
| Node wiring in the service void                                | Kaloyan | Josip   | Continuity checked with a multimeter, documented     |
| Firmware: read, buffer, publish                                | Josip   | Kaloyan | Publishes to the contract, survives a 60 s Wi-Fi cut |
| Message contract, published                                    | Josip   | Kaloyan | Week 1, before any hardware works                    |
| Condensation risk score                                        | Josip   | Kaloyan | Validated against a forced-humidity test             |
| Occupancy profile                                              | Kaloyan | Josip   | An hour-of-week profile from real motion data        |
| Measured power budget                                          | Josip   | Kaloyan | INA219 on the rail, known to ±10 %                  |

**Why this is Intelligent Technologies and not just automation.** A motion sensor switching a light is
automation; we are building that and it is not the assessed part. The assessed part is turning a
stream of readings into a quantity nobody could read off any single sensor — a condensation risk from
dew point against surface temperature, a usage profile from accumulated motion. That is why DS18B20 is
a Must (M4) and not a nice-to-have.

### 12.2 Cyber Security — Adam and Andrei

| Question               | Answer                                                                                                                                               |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| Threat model method    | Research the common and relevant threats for this type of application, rather than applying a formal method top-down                                 |
| Controls               | TLS on the broker, authn/authz on the API, secrets out of the repository, zone segmentation — all accepted. Must/Should split filled in below by us |
| Firewall platform      | **pfSense**, plus a **WAF recommendation** for the web server                                                                            |
| Testing                | Have a user try different methods against the deployed website. Agreed that testing stops at our own system                                          |
| Camera                 | **Keep the camera, cut the privacy workstream**                                                                                                |
| Device-based presence  | **Leave it as a future expansion**                                                                                                             |
| Quality criteria       | Not supplied — proposed by us below                                                                                                                 |
| What they need from us | Not supplied — proposed by us below                                                                                                                 |

### 12.3 Network & Cloud — Joensley

| Question                          | Answer                                                                                      |
| --------------------------------- | ------------------------------------------------------------------------------------------- |
| Hosting                           | A **Fontys virtual machine** — see conflict 2 in section 14                          |
| Broker                            | **Self-hosted Mosquitto**                                                             |
| Database                          | **Relational**, one week retention, since this is a test version                      |
| Publish interval                  | **Every 10 seconds**                                                                  |
| Behaviour on Wi-Fi drop           | **Buffer on the node and replay**, to avoid losing data                               |
| Where his layer ends              | Broker, ingest and database are his. **The REST API is Vivien's**, as web development |
| Network segmentation              | Not known yet; will be known after implementation                                           |
| Uptime, backup, demo-failure plan | Not decided yet                                                                             |
| Quality criteria                  | Not supplied yet                                                                            |

### 12.4 Interactive Media — Vivien

| Question                                                        | Answer                                                                                                                                                       |
| --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Audiences                                                       | Everyone sees information about the smart house design and the data behind it. A resident sees their own house data; an operator sees the data of all houses |
| Graphs                                                          | **Living costs** and **environmental friendliness**                                                                                              |
| Login                                                           | **No user login**                                                                                                                                      |
| Application form                                                | **None, and no user records**                                                                                                                          |
| Stack and framework                                             | To be decided when development starts                                                                                                                        |
| Live push or polling                                            | **Polling, every second**                                                                                                                              |
| Usability                                                       | Accessible, easy to navigate between pages, easy to read                                                                                                     |
| Our delivery plan (fake publisher week 2, real readings week 3) | Accepted                                                                                                                                                     |

## 13. Where the two source documents disagree

Merging Josip's document with the team document surfaced seven real contradictions. Each needs one answer, not two.

| # | Conflict                    | The two positions                                                                                                                               | Why it matters                                                                                                                           |
| - | --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 1 | **Push or pull**      | Team doc: the data server *pulls* readings from the ESP32. Joensley: self-hosted Mosquitto, which is publish/subscribe — the node *pushes* | These are different architectures and different firmware. MQTT cannot be polled by a server                                              |
| 2 | **Fontys VM or GNS3** | Joensley: hosted on a Fontys virtual machine. Team doc: servers emulated in GNS3                                                                | Possibly both — GNS3 running on the VM — but it has to be said out loud. It also decides whether the nodes can reach the broker at all |
