# HouseMe! — Analysis

**Affordable smart housing from refurbished shipping containers.**

|           |                                                                                              |
| --------- | -------------------------------------------------------------------------------------------- |
| Project   | HouseMe!                                                                                     |
| Challenge | Challenge 3, group challenge, PR.Student Housing BV case                                     |
| Team      | Adam, Andrei, Joensley, Josip, Kaloyan, Vivien                                               |
| Coaches   | Amalia, Jeroen, Tulin, Ceryl, Vladimir                                                       |
| Course    | Fontys ICT, semester 1, block 3                                                              |
| Start     | 2 November 2026                                                                              |
| Version   | 2.1 — server stack moved from GNS3 to Fontys EDUCloud; DNS server and admin dashboard added |

---

> Advice and recommendations live in a companion document, **`ADVICE.md`**.
> This one states what the problem is, what we are building, and how we will know it works.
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
| Joensley | Network & Cloud          | Broker, ingest, database, DNS, EDUCloud servers and their networks         |
| Vivien   | Interactive Media        | Website, dashboard, REST API                                               |

### 0.2 Four focus topics, not six

The case is tagged with six Fontys topics, but this group is **four disciplines**: Intelligent
Technologies (2 people), Cyber Security (2), Network & Cloud (1), Interactive Media (1). Those four
are what we are assessed on.

Process Data in Organisations and Software Design & Engineering get touched because the system cannot
work without them — there is a database, there is an API, there are design decisions written down —
but we do not claim them as focus areas.

The assignment asks for an MVP covering **at least two of Student Housing BV's challenges**, not at
least two topics. Those are different things, and the first is still open — item 1 in section 14.

### 0.3 Status

Every section is written, and all four disciplines have now answered their own questions — Joensley,
Adam and Andrei, and Vivien all on 3 November 2026. Their answers are in section 12. Where somebody
asked us to fill a gap on best practice, the proposal is marked as ours rather than theirs, and it
lives in the companion `ADVICE.md`.

Section 13 lists the places where the two source documents contradicted each other. Two are now
resolved: the resident login, and where the servers run.

**Changed in version 2.1.** The server side was going to be built entirely in GNS3. It is now four real
virtual servers in **Fontys EDUCloud**, because GNS3 only simulates and nobody outside the laptop
running it can reach anything inside. The reasoning is in section 3 and in `ADVICE.md` 1.4. The same
change adds two things the group asked for: our own **DNS server**, and a separate **admin dashboard**
for the building manager next to the public site.

---

## 1. Introduction

HouseMe! aims to provide affordable housing by building comfortable, modern, energy-efficient living
spaces out of refurbished shipping containers.

The project has three parts:

1. A scaled physical model of a smart container building, 3D printed, with sensors, lighting and wiring.
2. A website with a dashboard showing the building's live sensor data.
3. A hosting and network layer: the website, the admin dashboard, the database, the MQTT broker and
   our own DNS server, running as real virtual servers in **Fontys EDUCloud** and reached over the
   school VPN.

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

### 2.1 Why the building has a common area

This is the question the whole concept rests on, so it is worth answering plainly rather than assuming
it is obvious.

**A 20 ft container gives about 14 m² of floor.** That is a perfectly normal size for a room to live in
— but only if the kitchen and the living space are somewhere else. Put a kitchen and a sitting area
inside every unit and one of two things happens: either the unit has to grow, and the cost per resident
grows with it, or the kitchen takes a third of the room and nobody wants to live there. Either way the
affordability argument is gone, and affordability is the entire point.

So the common area is **not an amenity added on top. It is what lets the private rooms be small enough
to be cheap.** Six rooms share one kitchen, one dining table and one lounge on the ground floor, and
each resident gets a 14 m² room rather than a 14 m² room with a hob in the corner of it. Shared student
housing already works exactly this way. Containers only make it sharper, because a container is a fixed
size — you cannot widen it by half a metre when the layout does not fit.

That trade is also what creates our ICT problem, which is the part that matters here. **In a private
room the resident is their own switch:** they pay for the electricity, they are standing next to the
light, and they have every reason to turn it off. **A shared room has neither of those things.** Its
electricity goes into the service charge, which everyone pays and no one controls, so no resident has a
reason to switch anything off on the way out — and if one of them did, there would be no way to see
that it made any difference.

That is why the common area, and not a bedroom, is where this project puts its sensors.

### 2.2 The two problems this MVP targets

Low cost must not mean low comfort, and that is where the ICT problem starts. A steel box is poorly
insulated, overheats, and holds moisture. Two specific problems follow:

**A. Shared space that nobody owns.** Lights run in a room that is empty most of the day, and the
operator pays for it. The reason is in 2.1: the incentive to switch off and the ability to see the
effect both sit with the wrong person. But before it is a control problem it is a **measurement**
problem — right now nobody, operator included, knows what share of the day that space is actually
empty. Nobody has ever counted. So we measure it first, then act on it, and then measure what acting
on it saved.

**B. Damp discovered too late.** Warm, humid indoor air meets a cold steel wall and condenses on it.
Mould follows. Today the operator finds out when a tenant complains, which is after the damage. The
physics is well understood and measurable, which is exactly why it is worth measuring.

A third problem sits behind both: nobody can see the building's behaviour. Residents have no view of
the space they live in, and an operator has no overview across units. The dashboard answers that from
data the building already produces. Taking in rental applications was considered and dropped — there is
no form and no stored personal data in this version (W10).

A smart building also produces data that has to be collected, stored, shown over a network, and
secured. That is not a side effect — it is half the project.

### 2.3 What each feature is for

Every sensor in this project is here to answer one of the problems above. Nothing is in the model
because it was available.

| Feature                                                       | The problem it answers                                                                                                                                  | How we show it worked                                                                                                      |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Motion sensing in the common area (M5, F4)                    | Nobody knows what share of the day the shared space is empty, because it has never been counted                                                         | An hour-of-week occupancy profile (S3). We can state the figure instead of guessing it                                     |
| Lighting from occupancy **and** daylight (M5, F6)       | Lights run in an empty shared room because nobody owns the switch — and run in bright daylight, because a timer cannot see sun                         | Two scripted tests: nothing switches on in daylight, nothing switches off with somebody sitting still                      |
| Current measurement on the supply rail (S11)                  | "This saves energy" stays a claim until somebody measures it                                                                                            | Measured kWh with the lighting rule running, against a baseline of the lights simply left on                               |
| Surface temperature (M4) and a dew-point risk score (S2) | Damp is found when a tenant complains, which is after the damage is done. In a real building the cold surface is the steel wall; in the model it is the floor — 6.2 | The risk score rises *before* visible condensation in a forced-humidity test |
| Enclosed corridor, keycard at the front door (S7), entry-state LEDs (M6) | In the first sketch a room door opened straight to the outside. Nobody should be able to stand at a resident's door without entering the building first | The printed layout, plus entry events in the database and the LED pair changing on a scan |
| Gas and water-leak sensors (`HARDWARE-BOM.md`)              | In a shared space a hazard nobody owns is a hazard nobody reports                                                                                       | A triggered reading arriving on the dashboard. W4 limits what we may call it — the MQ-2 is not a certified smoke detector |
| Dashboard (M13, F13)                                          | Residents cannot see the space they live in, and an operator has no overview across units                                                               | The running dashboard, live values and history                                                                             |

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
- Public website with a dashboard showing live and historical data
- A separate admin dashboard for the building manager, behind the operator password
- Four servers in **Fontys EDUCloud**: web, database, DNS, and the broker with the ingest service
- Our own DNS server, so every part of the system is reached by name rather than by IP address
- The servers split across separate networks, with only the connections we have written down allowed

### Out of scope, this version

- Remote control of lights or climate from the dashboard. **Display only.**
- Real construction, structural calculations, building permits
- Hosting reachable from the open internet. EDUCloud is reachable from the Fontys network and over the school VPN, which is enough for the demo
- Instrumenting all six rooms. Two rooms plus the common area are wired (see 6.1)
- Actual ventilation hardware. A 1:25 room is 94 mm wide

### On where the servers run: EDUCloud, not GNS3

The first version of this plan built the whole server side in GNS3 and emulated every device. **We
changed it to Fontys EDUCloud.**

GNS3 only simulates. The servers inside it exist on one laptop, and nobody outside that laptop can
open the website, administer a server, or point a sensor at the broker. As a network exercise that is
fine. As the thing the rest of the group has to build on, it is a dead end: Vivien cannot develop
against a web server she cannot reach, and an ESP32 cannot publish into a simulation.

EDUCloud gives us real virtual servers. We install and administer them ourselves, and anyone on the
Fontys network or on the school VPN can reach them. The network design does not go away — EDUCloud
lets us put the servers on separate networks and write down what may talk to what, which is what
M14–M16 were always about. The difference is that the rules now apply to real traffic, and we can
prove it by trying.

Two things it costs us, both stated rather than hidden. The servers are not reachable from the open
internet, so "a random internet user" becomes someone on the school VPN who is not on our admin
allowlist. And the sensor nodes sit **outside** EDUCloud, on the campus Wi-Fi, so whether they can
reach the broker at all is the first thing we test — risk 1 in section 11.

---

## 4. Stakeholders and target users

| Stakeholder                            | Interest                                                                       | How we involve them                                             |
| -------------------------------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------- |
| Residents                              | Comfortable, affordable, low energy bills; a dry room                          | Represented through the quality criteria in section 10          |
| Building managers / owners             | Overview of performance, lower running costs, damp found before it is a repair | The damp risk score and the occupancy profile are aimed at them |
| System administrators                  | A secure, manageable network and servers                                       | The EDUCloud network layout and the firewall rule table         |
| Internet users / visitors              | Access to the public website and the data behind it                            | Everything is public; no login exists (W9)                      |
| Municipalities / housing organisations | Affordable, fast-to-build, modular housing                                     | Modularity is a Should (S1)                                     |
| Construction workers                   | Units that arrive ready to place and connect                                   | **Open — nobody has written their interest yet**         |
| Fontys teachers                        | Reasoning visible, individual contribution visible                             | This document plus a personal decision log each                 |
| Project team                           | A working prototype, learning, good documentation                              | Weekly validation rather than one push at the deadline          |

---

## 5. User stories

| As a…               | I want…                                              | So that…                                               |
| -------------------- | ----------------------------------------------------- | ------------------------------------------------------- |
| Resident             | the building to hold a comfortable temperature        | I can live comfortably                                  |
| Resident             | lights to switch off in empty rooms                   | my energy bill stays low                                |
| Resident             | my room not to grow mould                             | I am not living in a damp box                           |
| Building manager     | live sensor data on a dashboard                       | I can spot problems early                               |
| Building manager     | to see energy consumption                             | I can reduce waste                                      |
| Building manager     | to be warned before condensation forms, not after     | a repair becomes a ventilation setting                  |
| System administrator | a management PC with controlled access to the servers | I can maintain the system safely                        |
| System administrator | the database server unreachable from outside          | an attack on the website cannot reach the building data |
| Internet user        | to open the HouseMe! website from anywhere            | I can learn about the concept                           |
| Housing organisation | a modular design                                      | units can be added or relocated                         |
| Construction worker  | *(to be written)*                                   |                                                         |

---

## 6. Requirements

MoSCoW. IDs carry across to the design and validation documents.

### Must

| ID  | Requirement                                                                                                                                             | Owner                  |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| M1  | The model is a scaled, 3D-printed container building, two storeys, enclosed corridor, internal stair                                                    | Kaloyan                |
| M2  | The model has wired LED lighting                                                                                                                        | Kaloyan                |
| M3  | Temperature, relative humidity and air pressure measured per instrumented space                                                                         | Josip                  |
| M4  | Surface temperature measured per instrumented space. The **wall** in a real building, the **floor** in the model — see 6.2                   | Josip                  |
| M5  | Motion and ambient light measured in the common area, and they drive the lighting                                                                       | Kaloyan                |
| M6  | Entry state is shown at the front door by a green and a red LED: green open or opening, red closing. The model has no moving doors                       | Josip, Kaloyan         |
| M7  | The ESP32 publishes readings over Wi-Fi every 10 s                                                                                                      | Josip                  |
| M8  | Readings are buffered on the node and replayed after a Wi-Fi drop, one hour deep                                                                        | Josip                  |
| M9  | Timestamps record the moment of measurement, not the moment of publish                                                                                  | Josip                  |
| M10 | One documented message contract, published in week 1, before any hardware works                                                                         | Josip                  |
| M11 | The ingest service receives and validates readings and stores them in the database                                                                      | Joensley               |
| M12 | A web server hosts the website and dashboard                                                                                                            | Vivien                 |
| M13 | The dashboard displays live sensor data, and history as charts                                                                                          | Vivien                 |
| M14 | The system runs on four EDUCloud servers — web, database, DNS, and broker with ingest — plus a management workstation and an outside user for testing | Joensley, Adam, Andrei |
| M15 | Firewalls allow only the necessary traffic                                                                                                              | Adam                   |
| M16 | A machine on the school VPN that is not on the admin allowlist reaches the website but not the database server                                          | Adam, Andrei           |
| M17 | No credential or secret appears in the repository or its history                                                                                        | Adam                   |
| M18 | Every API endpoint that writes, configures or administers rejects an unauthenticated request. Read-only sensor endpoints are public (ADVICE.md)         | Adam, Vivien           |
| M19 | Default credentials changed on every server, the broker and the database                                                                                | Adam, Joensley         |
| M20 | Our own DNS server resolves the website, the API and the broker by name                                                                                 | Joensley               |
| M21 | A separate admin dashboard for the building manager, reachable only with the operator password                                                          | Vivien, Adam           |

### Should

| ID  | Requirement                                                                                   | Owner          |
| --- | --------------------------------------------------------------------------------------------- | -------------- |
| S1  | The model is modular — units can be combined or relocated                                    | Kaloyan        |
| S2  | Condensation risk score per space, from dew point against the measured surface temperature    | Josip          |
| S3  | Occupancy profile of the common area, by hour of week                                         | Kaloyan        |
| S4  | Invalid or missing sensor data is detected and logged                                         | Joensley       |
| S5  | Dashboard shows history as charts as well as live values                                      | Vivien         |
| S6  | The servers sit on separate networks — public-facing, internal, management — not all on one | Adam, Joensley |
| S7  | Keycard entry at the front door, with the LED pair of M6 as its output                        | Josip          |
| S8  | Camera at the front entrance                                                                  | Andrei         |
| S9  | A written threat model                                                                        | Adam, Andrei   |
| S10 | TLS on the broker                                                                             | Adam           |
| S11 | A measured power budget for the whole model, not an estimated one                             | Josip          |
| S12 | The management PC can administer both servers                                                 | Adam           |
| S13 | ModSecurity with the OWASP Core Rule Set in front of the web server, tuned to blocking mode   | Adam           |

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

| ID  | Requirement                                                                                                                           |
| --- | ------------------------------------------------------------------------------------------------------------------------------------- |
| W1  | Remote control of lights or climate from the dashboard                                                                                |
| W2  | Hosting reachable from the open internet. EDUCloud is reachable over the Fontys network and the school VPN                            |
| W3  | A mobile app                                                                                                                          |
| W4  | Certified smoke detection. The MQ-2 is a gas sensor                                                                                   |
| W5  | All six rooms instrumented                                                                                                            |
| W6  | Real resident data of any kind                                                                                                        |
| W7  | Anything requiring a paid cloud account                                                                                               |
| W8  | Presence tied to the resident's own device. Withdrawn to future work by Adam and Andrei; the reasoning is in ADVICE.md                |
| W9  | Per-user accounts of any kind. The public site needs no login; the admin dashboard is behind one shared operator password (ADVICE.md) |
| W10 | A rental application form, and any stored personal data                                                                               |
| W11 | Moving doors in the model — hinges, latches, or anything that opens or closes by itself. The LED pair in M6 replaces it             |
| W12 | Wall surface temperature in the model presented as realistic building data. PLA at 1.6 mm is not steel, and 6.2 says so             |

### 6.1 On instrumenting two rooms of six

This is the single line keeping the project inside six weeks, and it is a choice rather than a compromise. Four more identical rooms would add wiring hours and nothing to the argument.
Two instrumented rooms give a comparison — one on the cold side, one on the warm side — which is more interesting than six rooms of the same reading.

### 6.2 The final building versus the 1:25 model

Two different things are being specified in this project, and until now the document mixed them. **What
a real container building would need** is one list. **What a 1:25 plastic model can honestly do** is a
shorter one. Keeping them apart is not an admission of weakness — it is the difference between a
prototype and a toy, and it is the part an assessor can check.

| System                | What the final building needs                                                                                                  | What the 1:25 model does                                                                     | Why they differ                                                                                                                             |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| **Air climate** | Temperature, humidity and pressure per unit and in the common area, feeding ventilation and heating                            | The same: BME280 in two rooms and the common area                                            | **Transfers directly.** Air in a small box behaves like air in a big one, so this is the one measurement that is equally real at both scales |
| **Surface temperature** | DS18B20 or equivalent on the **steel wall**, because a cold steel wall is where condensation forms. Plus the floor-heating loop temperature | DS18B20 on the **floor**, not the wall                                                 | A 1.6 mm PLA wall is a fair insulator with no cold outdoor side behind it, so a wall reading at model scale is a number with no physical meaning. The floor sits against the plinth, which is a different thermal mass, so it has a gradient that is at least real. Floor heating is also a plausible thing for a container building to have, which makes it worth measuring in its own right |
| **Door state and closing** | A door contact on every door, plus an electric strike or maglock and a door closer, so the door shuts itself and the system knows it did | **No moving doors at all.** A green and a red LED at the front door: green for open or opening, red for closing | Printed hinges, a latch and an actuator at 1:25 is a mechanism project, not an ICT one. The LED pair shows the same state machine — the information the system holds — without pretending we built a door |
| **Keycard entry**     | One reader per room door, plus the front door                                                                                  | **One reader, at the front door only**                                                 | The RC522 is 60 × 39 mm. A room's whole end wall at 1:25 is 98 mm wide, so a reader per door would not fit and would be the largest object in the room |
| **Occupancy and lighting** | Presence sensing and daylight sensing in every shared space, driving the lights                                           | The same, in the common area                                                                 | **Transfers directly.** This is the core of problem A and it works identically at both scales                                          |
| **Fire and gas**      | Certified smoke and CO detectors on a monitored alarm panel                                                                    | An MQ-2 gas sensor as a stand-in                                                             | W4. The MQ-2 is not a smoke detector and we never call it one                                                                               |
| **Water leak**        | Leak detection with an automatic shut-off valve                                                                                | Two-probe detection only. Nothing is shut off                                                | Display-only is W1 across the whole project                                                                                                 |
| **Camera**            | Cameras plus the full privacy regime: lawful basis, retention, who may view, signage, DPIA                                     | ESP32-CAM filming a plastic model, with authentication on the stream                         | No identifiable person appears, so there is no personal data to protect — but the technical control stays                                   |
| **Power**             | Grid connection, with roof solar feeding the building                                                                          | Battery in the service void, solar trickle-charging it                                       | D9 and ADVICE.md 1.2. A 2 W panel cannot run the model, let alone a building                                                                |

**The pattern worth noticing.** Everything to do with *air* and *people* transfers from the
model to the building unchanged. Everything to do with *the building fabric* — steel walls, real doors,
actual water — does not, because PLA at 1:25 is not what it stands for. So the model is honest evidence
for the sensing and the logic, and a scale drawing for the rest. Section 10's quality criteria are
written against the first of those, not the second.

---


---

## 7. Functionalities

| ID  | Functionality               | Description                                                                           |
| --- | --------------------------- | ------------------------------------------------------------------------------------- |
| F1  | Measure climate             | Temperature, humidity and pressure in the model                                       |
| F2  | Measure surface temperature | Wall temperature, the input the damp model needs                                      |
| F3  | Measure light               | Daylight level in the common area                                                     |
| F4  | Detect occupancy            | PIR detects presence in a room or the common area                                     |
| F5  | Show entry state            | Green LED for open or opening, red for closing, after a keycard scan or a timeout      |
| F6  | Control lighting            | Lights switch and dim on occupancy *and* daylight together                          |
| F7  | Publish data                | ESP32 transmits readings every 10 s over Wi-Fi                                        |
| F8  | Buffer and replay           | Readings are held on the node during an outage and replayed with original timestamps  |
| F9  | Validate and store          | Ingest service checks readings and saves them; errors are logged                      |
| F10 | Compute risk                | Condensation risk per room derived from F1 and F2                                     |
| F11 | Profile occupancy           | Motion events accumulate into an hour-of-week usage profile                           |
| F12 | Host website                | Web server serves the site and dashboard                                              |
| F13 | Display data                | Dashboard shows live and historical values, read-only                                 |
| F14 | Filter traffic              | Only the connections we have written down are allowed between the servers             |
| F15 | Administer                  | Management PC reaches the servers for maintenance                                     |
| F16 | Represent an outside user   | A machine on the school VPN, not on the admin allowlist, reaches the public site only |
| F17 | Resolve names               | Our DNS server answers for the website, the API and the broker                        |
| F18 | Administer the building     | Admin dashboard shows all rooms and node status, behind the operator password         |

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

### 8.2 Server and network design

Four virtual servers in Fontys EDUCloud, for the reasons in section 3:

| Server                    | What runs on it                                      | Reachable from                        |
| ------------------------- | ---------------------------------------------------- | ------------------------------------- |
| **Web**             | Public website, admin dashboard, REST API            | The Fontys network and the school VPN |
| **Database**        | Relational database, 7-day retention                 | The web and broker servers only       |
| **Broker + ingest** | Mosquitto, and the service that validates and stores | The sensor nodes; the database        |
| **DNS**             | Our own zone for the website, the API and the broker | Everything in the project             |

Plus two machines that are part of the setup but not servers: a **management workstation** — one of our
laptops on the VPN, the only place SSH is allowed from — and an **outside user**, another laptop on the
VPN that is deliberately not on that allowlist.

**Why our own DNS server.** Without it everything is addressed by IP, including the broker address
compiled into the firmware. One EDUCloud address change then means reflashing three ESP32s. With a
name, the change is one DNS record. It is also the cleanest demonstration Joensley's topic has: a
service of our own that every other part of the system depends on.

The rule that matters, and the one worth demonstrating: **an attack that lands on the website must not
reach the building data.** That is M16, and it is the clearest security story the project has.
Separate networks make it true; the rule table in `DESIGN.md` 7.2 makes it checkable.

---

## 9. Technologies and components

Full part list, quantities and wiring warnings live in `HARDWARE-BOM.md`. Summary:

| Component                              | Purpose                                                                     | Status            |
| -------------------------------------- | --------------------------------------------------------------------------- | ----------------- |
| ESP32 dev board                        | Microcontroller with Wi-Fi, one per node                                    | Have              |
| ESP32-CAM                              | Entrance and corridor cameras                                               | Borrow            |
| BME280                                 | Temperature, humidity, pressure                                             | Borrow            |
| DS18B20                                | Wall surface temperature                                                    | Borrow            |
| AM312 PIR                              | Occupancy                                                                   | Have              |
| BH1750                                 | Light level                                                                 | Borrow            |
| Green + red 3 mm LEDs                  | Entry state at the front door, standing in for a real door                  | Have / buy        |
| RC522 + tags                           | Keycard entry                                                               | Borrow            |
| MQ-2                                   | Gas, standing in for smoke                                                  | Borrow            |
| INA219                                 | Current and voltage, for the power budget                                   | Buy               |
| LEDs + MOSFETs, or WS2812B             | Lighting                                                                    | Buy / borrow      |
| Battery + solar panel + CN3065 charger | Power, in the service void                                                  | Mixed — see 11.2 |
| 3D printer, PLA                        | The model                                                                   | Fontys P1S        |
| Mosquitto                              | MQTT broker                                                                 | Joensley          |
| Relational database                    | Reading storage, one week retention                                         | Joensley          |
| Fontys EDUCloud                        | Four virtual servers, reached over the school VPN                           | Joensley          |
| BIND9                                  | Our own DNS server                                                          | Joensley          |
| EDUCloud network rules + host firewall | Filtering between the servers, default deny                                 | Adam, Joensley    |
| ModSecurity + OWASP Core Rule Set      | Web application firewall — reads HTTP bodies, which a packet filter cannot | Adam              |
| OWASP ZAP, Burp Community, nmap        | Testing our own deployed site                                               | Adam, Andrei      |
| Nginx or similar                       | Web server — Nginx                                                         | Vivien            |
| HTML/JS dashboard                      | Public display — plain JavaScript with Chart.js                            | Vivien            |
| Admin dashboard                        | Operator view, behind the operator password                                 | Vivien, Adam      |
| PHP                                    | REST API between the database and the dashboard                             | Vivien            |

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
| Nodes reach the broker            | An ESP32 on the campus Wi-Fi publishes to the EDUCloud broker                                          | Week-2 test, documented either way                              |
| Names resolve                     | Website, API and broker all reachable by name, with no IP address written in any config                | `dig` output plus a grep of the repositories for literal IPs  |
| Admin dashboard is not public     | The operator view returns 401 without the password, from a machine on the VPN                          | Tried live from the outside-user laptop                         |
| Power budget is measured          | Whole-model draw known to ±10 %                                                                       | INA219 on the supply rail, logged over an hour                  |
| Network rules do what we claim    | An outside laptop reaches the website and is refused by the database server                            | Demonstrated live, both directions                              |
| Contract is usable                | Vivien and Joensley build against it with no questions to us                                           | They do it in week 2, before the hardware works                 |
| Model is presentable              | Assembles and disassembles without glue; a room can be unplugged                                       | Reprint one room in week 5 and swap it                          |
| Individual contribution visible   | A teacher can say what each of us did without asking the group                                         | This document, decision logs, commit history                    |

Seven further criteria covering secrets, API authentication, zone isolation and the firewall ruleset are in ADVICE.md, where their owners can accept or replace them.

---

## 11. Risk assessment

| Risk                                                         | Impact | Likelihood | Mitigation                                                                                                                                                        |
| ------------------------------------------------------------ | ------ | ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ESP32 cannot reach the EDUCloud broker from the campus Wi-Fi | High   | Medium     | Test one node in week 2. Fallback: a small Mosquitto beside the model on a laptop or Pi, bridging up to the EDUCloud broker — chosen deliberately, not in week 6 |
| Print errors or wrong dimensions                             | High   | Medium     | Print a test coupon first; leave tolerances                                                                                                                       |
| Print queue contention on shared printers                    | High   | High       | Priority order: two instrumented rooms, floor tiles, common area, then the plain shells. The plain shells are expendable                                          |
| No space for wiring inside the model                         | High   | Low        | Wire channels designed into the CAD; 1:25 gives a 94 mm interior                                                                                                  |
| PLA does not behave thermally like steel                     | Medium | Medium     | Week-2 DS18B20 test. If no gradient, measure air dew point only and report why                                                                                    |
| Integration left to week 6                                   | High   | Medium     | First real reading must reach the website in week 3. If it does not, say so at the retrospective                                                                  |
| Scope creep through sensors                                  | Medium | High       | The Won't list. "Any sensor you can think of" is how this project dies                                                                                            |
| MQ-2 output damages an ESP32                                 | High   | Medium     | 10 kΩ / 20 kΩ divider built before the sensor is ever connected                                                                                                 |
| EDUCloud quota or VPN access smaller than we assume          | Medium | Medium     | Request the project and the four servers in week 2, before anything depends on them. Fewer servers means merging roles onto one, which is not a redesign          |
| Firewall misconfiguration blocks needed traffic              | Medium | Medium     | Test each rule step by step; keep a rule table                                                                                                                    |
| WAF rule set blocks the dashboard                            | Medium | High       | Run ModSecurity in detection-only mode first, tune against the log, switch to blocking once the dashboard is stable                                               |
| Camera kept while the privacy work is cut                    | Medium | Medium     | State in writing that the prototype films a plastic model and processes no personal data, plus what a real deployment would need. Ask the teachers in week 1      |
| Node reboots mid-outage and loses the time                   | Medium | Medium     | Week 2: DS3231 RTC (~€3) or server-side reconciliation                                                                                                           |
| Database schema shared with no owner                         | Medium | Medium     | Schema belongs to Joensley, published and changed deliberately                                                                                                    |
| Camera cut late on privacy grounds                           | Medium | Medium     | Ask the teachers in week 1, not week 4                                                                                                                            |
| Derived metrics presented without stated assumptions         | Medium | Medium     | Living costs and environmental friendliness get a written formula before they get a chart (ADVICE.md)                                                             |
| Polling every second against a student VM                    | Low    | High       | Poll every 5 s, with `ETag` on the readings endpoint, or move to websockets with the framework choice                                                           |
| Dashboard not finished in time                               | Medium | Low        | Minimal version first, then extend                                                                                                                                |
| Sensor or hardware failure                                   | Medium | Medium     | Spare parts; test each component individually                                                                                                                     |
| Time shortage in group work                                  | High   | Medium     | Clear task division, three check-ins a week                                                                                                                       |
| Individual contribution invisible in a group result          | High   | Medium     | Named lead per deliverable; weekly validation in FeedPulse                                                                                                        |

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

| Question               | Answer                                                                                                                                                                                                                                                                    |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Threat model method    | Research the common and relevant threats for this type of application, rather than applying a formal method top-down                                                                                                                                                      |
| Controls               | TLS on the broker, authn/authz on the API, secrets out of the repository, zone segmentation — all accepted. Must/Should split filled in below by us                                                                                                                      |
| Firewall platform      | **pfSense**, plus a **WAF recommendation** for the web server. Since EDUCloud replaced GNS3 there is no pfSense box to configure, so the packet-filtering half moves to EDUCloud network rules plus a host firewall — `ADVICE.md` 2. The WAF is unaffected |
| Testing                | Have a user try different methods against the deployed website. Agreed that testing stops at our own system                                                                                                                                                               |
| Camera                 | **Keep the camera, cut the privacy workstream**                                                                                                                                                                                                                     |
| Device-based presence  | **Leave it as a future expansion**                                                                                                                                                                                                                                  |
| Quality criteria       | Not supplied — proposed by us below                                                                                                                                                                                                                                      |
| What they need from us | Not supplied — proposed by us below                                                                                                                                                                                                                                      |

### 12.3 Network & Cloud — Joensley

| Question                          | Answer                                                                                                           |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Hosting                           | **Fontys EDUCloud**, four virtual servers over the school VPN. Replaces the earlier GNS3 plan — section 3 |
| Broker                            | **Self-hosted Mosquitto**                                                                                  |
| Database                          | **Relational**, one week retention, since this is a test version                                           |
| Publish interval                  | **Every 10 seconds**                                                                                       |
| Behaviour on Wi-Fi drop           | **Buffer on the node and replay**, to avoid losing data                                                    |
| Where his layer ends              | Broker, ingest and database are his. **The REST API is Vivien's**, as web development                      |
| Network segmentation              | Separate EDUCloud networks per role; the rule table is `DESIGN.md` 7.2                                         |
| Uptime, backup, demo-failure plan | Not decided yet                                                                                                  |
| Quality criteria                  | Not supplied yet                                                                                                 |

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

| # | Conflict                                          | The two positions                                                                                                                               | Why it matters                                                                                                                                                                                      |
| - | ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 | **Push or pull** — **resolved**      | Team doc: the data server *pulls* readings from the ESP32. Joensley: self-hosted Mosquitto, which is publish/subscribe — the node *pushes* | **Settled 6 November: the node pushes.** A server in EDUCloud has no route to a node on the campus Wi-Fi, so pull does not merely cost more — it cannot work. Reasoning in `ADVICE.md` 1.6 |
| 2 | **Fontys VM or GNS3** — **resolved** | Joensley: hosted on a Fontys virtual machine. Team doc: servers emulated in GNS3                                                                | **Settled: Fontys EDUCloud.** GNS3 cannot be reached from outside the laptop running it, which blocks four of the six of us. Section 3 and `ADVICE.md` 1.4                                  |

---

## 14. Open items

Things nobody has answered yet. Each has an owner and a date, because an open item without either is
just a worry.

| # | Open                                                                                                                                                                                             | Owner           | By     |
| - | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------- | ------ |
| 1 | **Which two of Student Housing BV's challenges we claim to cover.** The assignment asks for at least two and we have not written down which. This is a gap, not an oversight we are hiding | Whole group     | Week 1 |
| 2 | **Resolved 6 November: the node pushes.** Kept in the table so the decision has a date against it. Reasoning in `ADVICE.md` 1.6                                                          | —              | Done   |
| 3 | Can an ESP32 on the campus Wi-Fi reach the broker in EDUCloud?                                                                                                                                   | Josip, Joensley | Week 2 |
| 4 | How many servers EDUCloud actually gives us, and whether the school VPN is enough to administer them                                                                                             | Joensley        | Week 2 |
| 5 | Whether the teachers accept a camera at all, given that the privacy workstream is cut                                                                                                            | Adam, Andrei    | Week 1 |
| 6 | Whether the dashboard shows climate and damp risk, or only the two graph families Vivien named                                                                                                   | Vivien          | Week 1 |
| 7 | The construction worker's interest in section 4 and user story in section 5                                                                                                                      | Whole group     | Week 2 |
| 8 | Battery capacity and chemistry, from whatever Fontys actually stocks                                                                                                                             | Kaloyan         | Week 2 |

Items 3 and 4 can change the design rather than just fill it in. That is why both are week-2 tests and
not week-five surprises.

---

## 15. Conclusion

HouseMe! answers two measurable problems in container housing: a shared space nobody switches off, and
damp that is found after the damage. Both are measurement problems before they are control problems,
which is why this MVP measures first and controls only the lighting.

The scope is deliberately narrow — 1:25, two instrumented rooms of six, display-only dashboard — and
the Won't list in section 6 is as much a part of the plan as the Must list. What makes it a system
rather than six parallel exercises is the message contract in 8.2 and the server stack in 8.3: one
documented format, four real servers, and names instead of addresses. Everything else is each
discipline's own work against those.

The design follows in `DESIGN.md`. The recommendations behind the open choices are in `ADVICE.md`.
