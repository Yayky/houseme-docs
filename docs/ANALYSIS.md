# HouseMe! Analysis

Affordable smart housing from refurbished shipping containers

| Project             | HouseMe!                                                                                                                                                                                                                                                                                                                                                           |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Challenge** | Challenge 3, group challenge, PR.Student Housing BV case                                                                                                                                                                                                                                                                                                           |
| **Team**      | Adam, Andrei, Joensley, Josip, Kaloyan, Vivien                                                                                                                                                                                                                                                                                                                     |
| **Coaches**   | Amalia, Jeroen, Tulin, Ceryl, Vladimir                                                                                                                                                                                                                                                                                                                             |
| **Course**    | Fontys ICT, semester 1, block 3                                                                                                                                                                                                                                                                                                                                    |
| **Start**     | 2 November 2026                                                                                                                                                                                                                                                                                                                                                    |
| **Version**   | 2.2 — contradictions in section 13 resolved; polling fixed at 5 s; stack decided; gasand water-leak requirement added (C8, F19); numbering and cross-references fixed;risk log with owners; "what we will and will not build" box; repository section.Version 2.1 moved the server stack from GNS3 to Fontys EDUCloud and added theDNS server and admin dashboard |
| **Date**      | 10 November 2026                                                                                                                                                                                                                                                                                                                                                   |

## Contents

- [0. About this document](#0-about-this-document)
  - [0.1 Who owns what](#01-who-owns-what)
  - [0.2 Four focus topics, not six](#02-four-focus-topics-not-six)
- [1. Introduction](#1-introduction)
- [2. Problem analysis](#2-problem-analysis)
  - [2.1 Why the building has a common area](#21-why-the-building-has-a-common-area)
  - [2.2 The two problems this MVP targets](#22-the-two-problems-this-mvp-targets)
  - [2.3 What each feature is for](#23-what-each-feature-is-for)
- [3. Goal and scope](#3-goal-and-scope)
  - [In scope](#in-scope)
  - [Out of scope, this version](#out-of-scope-this-version)
  - [On where the servers run: EDUCloud, not GNS3](#on-where-the-servers-run-educloud-not-gns3)
- [4. Stakeholders and target users](#4-stakeholders-and-target-users)
- [5. User stories](#5-user-stories)
- [6. Requirements](#6-requirements)
  - [Must](#must)
  - [Should](#should)
  - [Could](#could)
  - [Won&#39;t, this version](#wont-this-version)
  - [6.1 On instrumenting two rooms of six](#61-on-instrumenting-two-rooms-of-six)
- [7. Functionalities](#7-functionalities)
- [8. System architecture](#8-system-architecture)
  - [8.1 Layers](#81-layers)
  - [8.2 Data Format](#82-data-format)
- [9. Quality criteria](#9-quality-criteria)
- [10. Risk assessment](#10-risk-assessment)
- [11. Scope and answers per discipline](#11-scope-and-answers-per-discipline)
  - [11.1 Intelligent Technologies — Kaloyan and Josip](#111-intelligent-technologies-kaloyan-and-josip)
  - [11.2 Cyber Security — Adam and Andrei](#112-cyber-security-adam-and-andrei)
  - [11.3 Network &amp; Cloud — Joensley](#113-network-cloud-joensley)
  - [11.4 Interactive Media — Vivien](#114-interactive-media-vivien)
- [12. Conclusion](#12-conclusion)
- [13. Repository and related documents](#13-repository-and-related-documents)

## At a glance: what we will and will not build

**We will build:** a 1:25, two-storey 3D-printed model of a container building (common area below,
rooms off an enclosed corridor above), with two of the six rooms and the common area instrumented.
Sensors measure temperature, humidity, pressure, wall surface temperature, light, motion, door state
and current. Lighting reacts to occupancy and daylight. ESP32 nodes publish a reading every 10 s
over Wi-Fi and keep working through a Wi-Fi drop. Four servers in Fontys EDUCloud (web, database,
DNS, broker with ingest) sit on separate networks, with only the connections we have written down
allowed. A public dashboard and an admin dashboard show live and historical data, including a
condensation risk score and an occupancy profile.

**We will not build:** remote control of lights or climate, real construction or permits, hosting
reachable from the open internet, all six rooms instrumented, certified smoke detection, a mobile
app, resident accounts or any stored personal data, a rental application form, or real ventilation
hardware.

**Advice and recommendations are documented separately in the Advice document (ADVICE). This
Analysis document defines the problem, describes what we intend to build, and explains how we will
evaluate whether it works. The Advice document records our recommendations for the open decisions
and explains the reasoning behind them.**

## 0. About this document

This is the group's analysis. Six of us share it, and its main task is to hold one MVP together
rather than six that happen to sit on the same table.

It is also individual evidence. A group result does not prove any one person's learning, so every
requirement and deliverable names its owner (sections 0.1, 6, 12 and 14), and section 12 breaks the
work down per person. The sections describing the shared problem and concept belong to the whole
group.

### 0.1 Who owns what

| Person   | Topic                    | Scope                                                                     |
| -------- | ------------------------ | ------------------------------------------------------------------------- |
| Kaloyan  | Intelligent Technologies | Shared with Josip. Leads CAD, printing, wiring, occupancy logic           |
| Josip    | Intelligent Technologies | Shared with Kaloyan. Leads firmware, message contract,condensation model  |
| Adam     | Cyber Security           | Threat model, firewall rules, authentication and authorisation            |
| Andrei   | Cyber Security           | Privacy of camera and entry data, secrets handling, testing ourown system |
| Joensley | Network & Cloud          | Broker, ingest, database, DNS, EDUCloud servers and theirnetworks         |
| Vivien   | Interactive Media        | Website, dashboard, REST API                                              |

### 0.2 Four focus topics, not six

The case is associated with the six suggested topics, but our group focuses on four disciplines:
Intelligent Technologies (2 people), Cyber Security (2), Network & Cloud (1), and Interactive Media
(1). These are the four disciplines on which our work is assessed.

Process Data in Organisations and Software Design & Engineering are also relevant, because the
system requires a database, an API, and documented design decisions. However, we do not treat them
as separate focus areas for this group.The assignment asks for an MVP covering at least two of
Student Housing BV's

HouseMe! — Analysis v2.2 | Page 3

challenges, not at least two topics. Those are different things, and the first is still open — item
1 in section 14.

## 1. Introduction

HouseMe! aims to provide affordable housing by building comfortable, modern, energy-efficient living
spaces out of refurbished shipping containers.

The project has three parts:

- A scaled physical model of a smart container building, 3D printed, with sensors, lighting and
  wiring.
- A website with a dashboard showing the building's live sensor data.
- A hosting and network layer: the website, the admin dashboard, the database, the MQTT broker and
  our own DNS server, running as real virtual servers in Fontys EDUCloud and reached over the school
  VPN.

This document describes the problem, the scope, the requirements, the architecture and the risks,
and forms the basis for the design phase.

## 2. Problem analysis

Housing is unaffordable for many people, and traditional construction is slow, costly and
resource-intensive. Shipping containers are a plausible answer because they are:

- **Standardised.** A 20 ft container is 6058 × 2438 × 2591 mm; a 40 ft is 12,192 mm long, about 28
  m² of floor space.
- **Structurally strong and stackable** , so the primary structure already exists.
- **Widely available as surplus** , so reusing them diverts construction waste.

### 2.1 Why the building has a common area

This is the question the whole concept rests on, so it is worth answering plainly rather than
assuming it is obvious.

A 20 ft container gives about 14 m² of floor. That is a perfectly normal size for a room to live in
— but only if the kitchen and the living space are somewhere else. Put a kitchen and a sitting area
inside every unit and one of two things happens: either the unit has to grow, and the cost per
resident grows with it, or the kitchen takes a third of the room and nobody wants to live there.
Either way the affordability argument is gone, and affordability is the entire point.

So the common area is not an amenity added on top. It is what lets the private rooms be small enough
to be cheap. Six rooms share one kitchen, one dining table and one lounge on the ground floor, and
each resident gets a 14 m² room rather than a 14 m² room with a hob in the corner of it. Shared
student housing already works exactly this way. Containers only make it sharper, because a container
is a fixed size — you cannot widen it by half a metre when the layout does not fit.

That trade is also what creates our **ICT problem** , which is the part that matters here. In a
private room the resident is their own switch: they pay for the electricity, they are standing next
to the light, and they have every reason to turn it off. A shared room has neither of those things.
Its electricity goes into the service charge, which everyone pays and no one controls, so no
resident has a reason to switch anything off on the way out — and if one of them did, there would be
no way to see that it made any difference.

That is why the common area, and not a bedroom, is where this project puts its sensors.

### 2.2 The two problems this MVP targets

Low cost must not mean low comfort, and that is where the **ICT problem** starts. A steel box is
poorly insulated, overheats, and holds moisture. Two specific problems follow:

HouseMe! — Analysis v2.2 | Page 4

**A. Shared space that nobody owns.** Lights run in a room that is empty most of the day, and the
operator pays for it. The reason is in 2.1: the incentive to switch off and the ability to see the
effect both sit with the wrong person. But before it is a control problem it is a measurement
problem — right now nobody, operator included, knows what share of the day that space is actually
empty. Nobody has ever counted. So we measure it first, then act on it, and then measure what acting
on it saved.

**B. Damp discovered too late.** Warm, humid indoor air meets a cold steel wall and condenses on it.
Mould follows. Today the operator finds out when a tenant complains, which is after the damage. The
physics is well understood and measurable, which is exactly why it is worth measuring.

A third problem sits behind both: nobody can see the building's behaviour. Residents have no view of
the space they live in, and an operator has no overview across units. The dashboard answers that
from data the building already produces. Taking in rental applications was considered and dropped —
there is no form and no stored personal data in this version (W10).

A smart building also produces data that has to be collected, stored, shown over a network, and
secured. That is not a side effect — it is half the project.

### 2.3 What each feature is for

Every sensor in this project is here to answer one of the problems above. Nothing is in the model
because it was available.

| Feature                                                | The problem it answers                                                                                                       | How we show it worked                                                                               |
| ------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Motion sensing in thecommon area                       | Nobody knows what share of the day theshared space is empty, because it hasnever been counted                                | An hour-of-week occupancy profile. Wecan state the figure instead of guessing it                    |
| Lighting from occupancyand daylight                    | Lights run in an empty shared roombecause nobody owns the switch — andrun in bright daylight, because a timercannot see sun | Two scripted tests: nothing switches on indaylight, nothing switches off withsomebody sitting still |
| Current measurement onthe supply rail                  | "This saves energy" stays a claim untilsomebody measures it                                                                  | Measured kWh with the lighting rulerunning, against a baseline of the lightssimply left on          |
| Wall surface temperature(M4) and a dew-point riskscore | Damp is found when a tenant complains,which is after the damage is done                                                      | The risk score rises before visiblecondensation in a forced-humidity test                           |
| Enclosed corridor,keycard at the entrance              | Nobody should be able to stand at aresident's door without entering the buildingfirst                                        | The printed layout, plus door and entryevents in the database                                       |
| Door state                                             | The door at the entrance stops intruders                                                                                     | LEDs display door state                                                                             |
| Dashboard                                              | Residents cannot see the space they livein, and an operator has no overview acrossunits                                      | The running dashboard, live values andhistory                                                       |

## 3. Goal and scope

**Goal:** demonstrate how a refurbished-container building can be made smart, with sensor data
collected, hosted and displayed securely, using a scaled prototype and a designed network.

### In scope

- Scaled 3D-printed model, 1:25, two storeys: common area below, container rooms off an enclosed
  corridor above
- Sensors: temperature, humidity, air pressure, wall surface temperature, light, occupancy, current
- Controlled lighting, driven by occupancy and daylight

HouseMe! — Analysis v2.2 | Page 5

- ESP32 nodes, wiring, and a service void under the model for the electronics
- Battery power, charged by solar panels on the container roofs
- A separate admin dashboard for the building manager, behind the operator password
- Our own DNS server, so every part of the system is reached by name rather than by IP address
- The servers split across separate networks, with only the connections we have written down allowed

### Out of scope, this version

- Remote control of lights or climate from the dashboard. Display only.
- Real construction, structural calculations, building permits
- Hosting reachable from the open internet. EDUCloud is reachable from the Fontys network and over
  the school VPN, which is enough for the demo
- Instrumenting all six rooms. Two rooms plus the common area are wired (see 6.1)
- Actual ventilation hardware. A 1:25 room is 86 mm wide

### On where the servers run: EDUCloud, not GNS3

The first version of this plan built the whole server side in GNS3 and emulated every device. We
changed it to Fontys EDUCloud.

GNS3 only simulates. The servers inside it exist on one laptop, and nobody outside that laptop can
open the website, administer a server, or point a sensor at the broker. As a network exercise that
is fine. As the thing the rest of the group has to build on, it is a dead end: Vivien cannot develop
against a web server she cannot reach, and an ESP32 cannot publish into a simulation.

EDUCloud gives us real virtual servers. We install and administer them ourselves, and anyone on the
Fontys network or on the school VPN can reach them. The network design does not go away — EDUCloud
lets us put the servers on separate networks and write down what may talk to what, which is what
M14–M16 were always about. The difference is that the rules now apply to real traffic, and we can
prove it by trying.

Two things it costs us, both stated rather than hidden. The servers are not reachable from the open
internet, so "a random internet user" becomes someone on the school VPN who is not on our admin
allowlist. And the sensor nodes sit outside EDUCloud, on the campus Wi-Fi, so whether they can reach
the broker at all is the first thing we test — risk 1 in section 11.

## 4. Stakeholders and target users

| Stakeholder                           | Interest                                                                      | How we involve them                                            |
| ------------------------------------- | ----------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Residents                             | Comfortable, affordable, low energy bills; adry room                          | Represented through the quality criteria insection 10          |
| Building managers /owners             | Overview of performance, lower runningcosts, damp found before it is a repair | The damp risk score and the occupancyprofile are aimed at them |
| System administrators                 | A secure, manageable network and servers                                      | The EDUCloud network layout and thefirewall rule table         |
| Internet users / visitors             | Access to the public website and the databehind it                            | Everything is public; no login exists                          |
| Municipalities / housingorganisations | Affordable, fast-to-build, modular housing                                    | Modularity is a Should                                         |
| Construction workers                  | Units that arrive ready to place and connect                                  | They are the ones who make the building                        |
| Fontys teachers                       | Reasoning visible, individual contributionvisible                             | This document plus a personal decisionlog for each member      |
| Project team                          | A working prototype, learning, gooddocumentation                              | Weekly validation rather than one push atthe deadline          |

HouseMe! — Analysis v2.2 | Page 6

## 5. User stories

| As a…               | I want…                                             | So that…                                              |
| -------------------- | ---------------------------------------------------- | ------------------------------------------------------ |
| Resident             | the building to hold a comfortabletemperature        | I can live comfortably                                 |
| Resident             | lights to switch off in empty rooms                  | my energy bill stays low                               |
| Resident             | my room not to grow mold                             | I am not living in a damp box                          |
| Building manager     | live sensor data on a dashboard                      | I can spot problems early                              |
| Building manager     | to see energy consumption                            | I can reduce waste                                     |
| Building manager     | to be warned before condensation forms,not after     | a repair becomes a ventilation setting                 |
| System administrator | a management PC with controlled accessto the servers | I can maintain the system safely                       |
| System administrator | the database server unreachable fromoutside          | an attack on the website cannot reach thebuilding data |
| Internet user        | to open the HouseMe! website fromanywhere            | I can learn about the concept                          |
| Construction worker  | to make the construction as fast and easyas possible | more buildings could be built                          |

## 6. Requirements

### Must

| ID  | Requirement                                                                                                                                                                                             | Owner                 |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------- |
| M1  | The model is a scaled, 3D-printed container building: two storeys, enclosed corridor, internalstair. It is built in three stages: (1) one instrumented room, (2) the common area, (3) corridorand stair | Kaloyan               |
| M2  | The model has wired LED lighting                                                                                                                                                                        | Kaloyan               |
| M3  | Temperature, relative humidity and air pressure measured per instrumented space                                                                                                                         | Josip                 |
| M4  | Wall surface temperature measured per instrumented room                                                                                                                                                 | Josip                 |
| M5  | Motion and ambient light measured in the common area, and they drive the lighting                                                                                                                       | Kaloyan               |
| M6  | The ESP32 publishes readings over Wi-Fi every 10 s                                                                                                                                                      | Josip                 |
| M7  | Timestamps record the moment of measurement, not the moment of publish                                                                                                                                  | Josip                 |
| M8  | One documented message contract, before any hardware works                                                                                                                                              | Josip                 |
| M9  | The ingest service receives and validates readings and stores them in the database                                                                                                                      | Joensley              |
| M10 | A web server hosts the website and dashboard                                                                                                                                                            | Vivien                |
| M11 | The dashboard displays live sensor data, and history as charts                                                                                                                                          | Vivien                |
| M12 | The system runs on four EDUCloud servers — web, database, DNS, and broker with ingest —plus a management workstation and an outside user for testing                                                  | Joensley, Adam,Andrei |
| M13 | Firewalls allow only the necessary traffic                                                                                                                                                              | Adam                  |
| M14 | A machine on the school VPN that is not on the admin allowlist reaches the website but not thedatabase server                                                                                           | Adam, Andrei          |
| M15 | No credential or secret appears in the repository or its history                                                                                                                                        | Adam                  |
| M16 | Every API endpoint that writes, configures or administers rejects an unauthenticated request.Read-only sensor endpoints are public (ADVICE)                                                             | Adam, Vivien          |
| M17 | Default credentials changed on every server, the broker and the database                                                                                                                                | Adam, Joensley        |

HouseMe! — Analysis v2.2 | Page 7

| ID  | Requirement                                                                                   | Owner        |
| --- | --------------------------------------------------------------------------------------------- | ------------ |
| M18 | A separate admin dashboard for the building manager, reachable only with the operatorpassword | Vivien, Adam |

### Should

| ID  | Requirement                                                                                   | Owner          |
| --- | --------------------------------------------------------------------------------------------- | -------------- |
| S1  | The model is modular — units can be combined or relocated                                    | Kaloyan        |
| S2  | Condensation risk score per room, from dew point against surface temperature                  | Josip          |
| S3  | Occupancy profile of the common area, by hour of week                                         | Kaloyan        |
| S4  | Invalid or missing sensor data is detected and logged                                         | Joensley       |
| S5  | Dashboard shows history as charts as well as live values                                      | Vivien         |
| S6  | The servers sit on separate networks — public-facing, internal, management — not all on one | Adam, Joensley |
| S7  | Keycard entry at the entrance                                                                 | Josip          |
| S8  | Camera at the front entrance                                                                  | Andrei         |
| S9  | A written threat model                                                                        | Adam, Andrei   |
| S10 | TLS on the broker                                                                             | Adam           |
| S11 | A measured power budget for the whole model, not an estimated one                             | Josip          |
| S12 | The management PC can administer both servers                                                 | Adam           |
| S13 | ModSecurity with the OWASP Core Rule Set in front of the web server, tuned to blockingmode    | Adam           |
| S14 | Readings are buffered on the node and replayed after a Wi-Fi drop, one hour deep (was M8)     | Josip          |
| S15 | Our own DNS server resolves the website, the API and the broker by name (was M20)             | Joensley       |
| S16 | Door state detection                                                                          | Josip          |

### Could

| ID | Requirement                                                                         | Owner        |
| -- | ----------------------------------------------------------------------------------- | ------------ |
| C1 | Air quality measured in the common area                                             | Josip        |
| C2 | Energy consumption shown on the dashboard                                           | Vivien       |
| C3 | HTTPS on the website                                                                | Vivien, Adam |
| C4 | Firewall logging shown live during the demo                                         | Adam         |
| C5 | Alerts when a value leaves a set range                                              | Vivien       |
| C6 | Radar presence sensing, carried over from Challenge 1, to catch a motionless person | Josip        |
| C7 | Solar charging demonstrated rather than simulated                                   | Josip        |

### Won't, this version

| ID | Requirement                                                                                                |
| -- | ---------------------------------------------------------------------------------------------------------- |
| W1 | Remote control of lights or climate from the dashboard                                                     |
| W2 | Hosting reachable from the open internet. EDUCloud is reachable over the Fontys network and the school VPN |
| W3 | A mobile app                                                                                               |
| W4 | Smoke detection.                                                                                           |
| W5 | All six rooms instrumented                                                                                 |
| W6 | Real resident data of any kind                                                                             |
| W7 | Anything requiring a paid cloud account                                                                    |

HouseMe! — Analysis v2.2 | Page 8

| ID  | Requirement                                                                                                                       |
| --- | --------------------------------------------------------------------------------------------------------------------------------- |
| W8  | Presence tied to the resident's own device. Withdrawn to future work by Adam and Andrei; the reasoning is inADVICE                |
| W9  | Per-user accounts of any kind. The public site needs no login; the admin dashboard is behind one shared operatorpassword (ADVICE) |
| W10 | A rental application form, and any stored personal data                                                                           |

### 6.1 On instrumenting two rooms of six

This is the single line keeping the project inside six weeks, and it is a choice rather than a
compromise. Four more identical rooms would add wiring hours and nothing to the argument.

## 7. Functionalities

| ID  | Functionality              | Description                                                                          |
| --- | -------------------------- | ------------------------------------------------------------------------------------ |
| F1  | Measure climate            | Temperature, humidity and pressure in the model                                      |
| F2  | Measure surfacetemperature | Wall temperature, the input the damp model needs                                     |
| F3  | Measure light              | Daylight level in the common area                                                    |
| F4  | Detect occupancy           | PIR detects presence in a room or the common area                                    |
| F5  | Detect door state          | Reed switch reports open or closed                                                   |
| F6  | Control lighting           | Lights switch and dim on occupancy and daylight together                             |
| F7  | Publish data               | ESP32 transmits readings every 10 s over Wi-Fi                                       |
| F8  | Buffer and replay          | Readings are held on the node during an outage and replayed with originaltimestamps  |
| F9  | Validate and store         | Ingest service checks readings and saves them; errors are logged                     |
| F10 | Compute risk               | Condensation risk per room derived from F1 and F2                                    |
| F11 | Profile occupancy          | Motion events accumulate into an hour-of-week usage profile                          |
| F12 | Host website               | Web server serves the site and dashboard                                             |
| F13 | Display data               | Dashboard shows live and historical values, read-only                                |
| F14 | Filter traffic             | Only the connections we have written down are allowed between the servers            |
| F15 | Administer                 | Management PC reaches the servers for maintenance                                    |
| F16 | Represent an outside user  | A machine on the school VPN, not on the admin allowlist, reaches the publicsite only |
| F17 | Resolve names              | Our DNS server answers for the website, the API and the broker                       |
| F18 | Administer the building    | Admin dashboard shows all rooms and node status, behind the operatorpassword         |

HouseMe! — Analysis v2.2 | Page 9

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

### 8.2 Data Format

This is what the data that is being sent to the server by the ESP32 and all its sensors will look
like:

topic: houseme/blockA/<room></room>/<reading></reading> { "room": "A-102", "ts":
"2026-11-03T10:15:00Z", "temp_c": 21.4, "rh_pct": 58.2, "pressure_hpa": 1012.3, "surface_c": 17.8 }

## 9. Quality criteria

Requirements say what we build. These say how we know it works.

| Criterion                        | Target                                                                                               | How measured                                                   |
| -------------------------------- | ---------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Readings are real                | No synthetic values anywhere in the Must set                                                         | Unplug a sensor, confirm the dashboardnotices                  |
| End-to-end latency               | A reading reaches the website within 10 s ofbeing taken                                              | Timestamped at the node, compared inthe browser                |
| Damp model has signal            | Surface temperature reads ≥ 2 °C below airtemperature when the room is warm and theoutside is cold | Logged over one cold evening, bothsensors side by side         |
| Damp model is honest             | Risk score rises before visible condensation in adeliberately humid test room                        | Forced test: humid air into a chilled room,photograph the wall |
| Lighting logic is correct        | No switching on in daylight; no switching off withsomebody sitting still                             | Two scripted tests, recorded                                   |
| Replay preserves time            | After a 10-minute Wi-Fi cut, replayed readingsland at their original timestamps, not bunched         | Cut the router, compare timestamps in thedatabase              |
| Buffer does not overflowsilently | A node reports how many readings it dropped, ifany                                                   | Field in the first message after reconnect                     |
| Nodes reach the broker           | An ESP32 on the campus Wi-Fi publishes to theEDUCloud broker                                         | Week-2 test, documented either way                             |
| Names resolve                    | Website, API and broker all reachable by name,with no IP address written in any config               | dig output plus a grep of the repositoriesfor literal IPs      |

HouseMe! — Analysis v2.2 | Page 10

| Criterion                      | Target                                                                       | How measured                                   |
| ------------------------------ | ---------------------------------------------------------------------------- | ---------------------------------------------- |
| Admin dashboard is notpublic   | The operator view returns 401 without thepassword, from a machine on the VPN | Tried live from the outside-user laptop        |
| Power budget is measured       | Whole-model draw known to ±10 %                                             | INA219 on the supply rail, logged over anhour  |
| Network rules do what weclaim  | An outside laptop reaches the website and isrefused by the database server   | Demonstrated live, both directions             |
| Contract is usable             | Vivien and Joensley build against it with noquestions to us                  | They do it in week 2, before the hardwareworks |
| Model is presentable           | Assembles and disassembles without glue; aroom can be unplugged              | Reprint one room in week 5 and swap it         |
| Individual contributionvisible | A teacher can say what each of us did withoutasking the group                | This document, decision logs, commithistory    |

## 10. Risk assessment

Each risk has an owner and an early-warning sign. Whoever sees a warning sign tells the group the
same day. The owner updates the status at every check-in. Impact and probability are shown as impact
/ probability.

| Risk                                                          | Impact /****prob. | Owner                       | Early-warning sign                                                | Mitigation                                                                                                                                                     |
| ------------------------------------------------------------- | ----------------- | --------------------------- | ----------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1. ESP32 cannot reachthe EDUCloud brokerfrom the campus Wi-Fi | High /Medium      | Josip,Joensley              | No message from anode in the week-3 test                          | Test one node in week 3. Fallback: a smallMosquitto beside the model on a laptop or Pi,bridging up to the EDUCloud broker — chosendeliberately, not in week 6 |
| 2. Network & Clouddepends on oneperson                        | High /Medium      | Joensley(backup tobe named) | Another member's taskwaits more than 2 daysfor a server or broker | Fake publisher and mock API from week 1; asecond person gets admin access                                                                                      |
| 3. Print errors, wrongdimensions or printqueue contention     | High /High        | Kaloyan                     | Test coupon fails, or noprinter slot for 2 days                   | Print a test coupon first and leave tolerances.Priority order: two instrumented rooms, floor tiles,common area, then the plain shells, which areexpendable     |
| 4. No space for wiringinside the model                        | High /Low         | Kaloyan                     | A cable does not fit thechannel in a test fit                     | Wire channels designed into the CAD; the interior is86 mm wide, with an 8 mm wire cavity in the backwall                                                       |
| 5. PLA does notbehave thermally likesteel                     | Medium /Medium    | Josip                       | No temperature gradientin the week-3 DS18B20test                  | If no gradient, measure air dew point only and reportwhy                                                                                                       |
| 6. Integration left toweek 6                                  | High /Medium      | Josip,Vivien                | No real reading on thewebsite by the end ofweek 4                 | First real reading must reach the website in week 3.If it does not, say so at the retrospective and re-plan                                                    |
| 7. Scope creepthrough sensors                                 | Medium /High      | Wholegroup                  | A new sensor or featureadded without a Won't-list check           | The Won't list. "Any sensor you can think of" is howthis project dies                                                                                          |
| 8. MQ-2 outputdamages an ESP32                                | High /Medium      | Josip                       | Sensor connectedbefore the divider is built                       | 10 kΩ / 20 kΩ divider built before the sensor is everconnected                                                                                               |
| 9. EDUCloud quota orVPN access smallerthan we assume          | Medium /Medium    | Joensley                    | Fewer than four serversgranted                                    | Request the project and the server in week 3, beforeanything depends on it.                                                                                    |
| 10. Firewallmisconfigurationblocks needed traffic             | Medium /Medium    | Adam                        | A service becomesunreachable after a rulechange                   | Test each rule step by step; keep a rule table                                                                                                                 |
| 11. WAF rule setblocks the dashboard                          | Medium /High      | Adam                        | 403 errors in thedashboard logs                                   | Run ModSecurity in detection-only mode first, tuneagainst the log, switch to blocking once thedashboard is stable                                              |

HouseMe! — Analysis v2.2 | Page 11

| Risk                                                     | Impact /****prob. | Owner         | Early-warning sign                                 | Mitigation                                                                                                                                                            |
| -------------------------------------------------------- | ----------------- | ------------- | -------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 12. Camera kept whilethe privacy work is cut,or cut late | Medium /Medium    | Adam,Andrei   | No answer from theteachers by the end ofweek 1     | State in writing that the prototype films a plasticmodel and processes no personal data, plus what areal deployment would need. Ask the teachers inweek 1, not week 4 |
| 13. Node reboots mid-outage and loses thetime            | Medium /Medium    | Josip         | Replayed readings carrywrong timestamps            | Week 3: DS3231 RTC (~€3) or server-sidereconciliation                                                                                                                |
| 14. Database schemashared with no owner                  | Medium /Medium    | Joensley      | Two people change atable without tellingeach other | Schema belongs to Joensley, published andchanged deliberately                                                                                                         |
| 15. Derived metricspresented withoutstated assumptions   | Medium /Medium    | Vivien        | A chart with no writtenformula                     | Living costs and environmental friendliness get awritten formula before they get a chart (ADVICE)                                                                     |
| 16. Dashboard notfinished in time                        | Medium /Low       | Vivien        | No working live view bythe end of week 4           | Minimal version first, then extend                                                                                                                                    |
| 17. Sensor orhardware failure                            | Medium /Medium    | Kaloyan,Josip | A component fails itsindividual test               | Spare parts; test each component individually                                                                                                                         |
| 18. Time shortage ingroup work                           | High /Medium      | Wholegroup    | A blocker raised late ora missed check-in          | Clear task division, three check-ins a week                                                                                                                           |
| 19. Individualcontribution invisible ina group result    | High /Medium      | Wholegroup    | A section or commithistory with no namedauthor     | Named lead per deliverable; weekly validation inFeedPulse                                                                                                             |

## 11. Scope and answers per discipline

### 11.1 Intelligent Technologies — Kaloyan and Josip

We are deliberately sharing every part of it — model, sensors, firmware, data — so that both of us
come out of this block having actually done CAD, actually written firmware, and actually looked at
the data. Specialising would be faster and would teach each of us half as much.

What we keep is a named lead per deliverable: responsible for it being finished, and author of
record. The other still works on it.

| Deliverable                                                   | Lead    | Also    | Done when                                            |
| ------------------------------------------------------------- | ------- | ------- | ---------------------------------------------------- |
| Printed building: rooms, corridor,common area, internal stair | Kaloyan | Josip   | Assembles and disassembles without glue              |
| Sensor pockets and cablechannels in the printed parts         | Kaloyan | Josip   | Everything is wired correctly and functions          |
| Node wiring in the service void                               | Kaloyan | Josip   | Continuity checked with a multimeter, documented     |
| Firmware: read, buffer, publish                               | Josip   | Kaloyan | Publishes to the contract, survives a 60 s Wi-Fi cut |
| Data format, published                                        | Josip   | Kaloyan | Week 2, before any hardware works                    |
| Condensation risk score                                       | Josip   | Kaloyan | Validated against a forced-humidity test             |
| Occupancy profile                                             | Kaloyan | Josip   | An hour-of-week profile from real motion data        |
| Measured power budget                                         | Josip   | Kaloyan | INA219 on the rail, known to ±10 %                  |

**Why this is Intelligent Technologies and not just automation.** A motion sensor switching a light
is automation; we are building that and it is not the assessed part. The assessed part is turning a
stream of readings into a quantity nobody could read off any single sensor — a condensation risk
from dew point against surface temperature, a usage profile from accumulated motion. That is why
DS18B20 is a Must (M4) and not a nice-to-have.

HouseMe! — Analysis v2.2 | Page 12

### 11.2 Cyber Security — Adam and Andrei

| Question              | Answer                                                                                                                                                                     |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Threat model method   | Identify and assess the common threats relevant to this type of application, using apractical, system-focused approach rather than applying a formal method withoutcontext |
| Controls              | TLS on the broker, authentication and authorisation on the API, secrets out of therepository, and zone segmentation are all accepted. The Must/Should split is insection 6 |
| Firewall platform     | pfSense, with ModSecurity and the OWASP Core Rule Set as the WAF in front of theweb server                                                                                 |
| Testing               | A tester attempts relevant attack scenarios against the deployed website. Testing islimited to systems owned or controlled by our project                                  |
| Camera                | Retained as a Should requirement (S8), subject to a basic privacy review beforeimplementation                                                                              |
| Device-based presence | Leave it as a future expansion                                                                                                                                             |
| Quality criteria      | See section 9: "Admin dashboard is not public" and "Network rules do what we claim"                                                                                        |

### 11.3 Network & Cloud — Joensley

| Question                         | Answer                                                                                                                                         |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| Hosting                          | Fontys EDUCloud, four virtual servers reached through the school VPN. Thisreplaces the earlier GNS3 plan (see section 3 for the current scope) |
| Broker                           | Self-hosted Mosquitto                                                                                                                          |
| Database                         | Relational, one week retention, since this is a test version                                                                                   |
| Publish interval                 | Every 10 seconds                                                                                                                               |
| Behaviour on Wi-Fi drop          | Buffer on the node and replay, to avoid losing data                                                                                            |
| Where his layer ends             | Broker, ingest and database are his. The REST API is Vivien's, as web development                                                              |
| Network segmentation             | Separate EDUCloud networks per role                                                                                                            |
| Uptime, backup, demo-failureplan | Review and test the plan weekly                                                                                                                |
| Quality criteria                 | See section 9: "Nodes reach the broker", "Replay preserves time", "Buffer does notoverflow silently", and "Names resolve"                      |

### 11.4 Interactive Media — Vivien

| Question            | Answer                                                                                                                                                                                                                                                                 |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Audiences           | Visitors can view information about the HouseMe! concept. The admin dashboardgives the building manager sensor data for all instrumented spaces. Individualresident-specific views are outside the current scope because the project does notinclude per-user accounts |
| Graphs              | Living costs and environmental friendliness                                                                                                                                                                                                                            |
| Login               | No individual user accounts; the admin dashboard is protected by a shared operatorpassword                                                                                                                                                                             |
| Application form    | None, and no user records                                                                                                                                                                                                                                              |
| Stack and framework | Decided: PHP REST API, Nginx web server, plain JavaScript with Chart.js                                                                                                                                                                                                |

HouseMe! — Analysis v2.2 | Page 13

| Question             | Answer                                                                                                |
| -------------------- | ----------------------------------------------------------------------------------------------------- |
| Live push or polling | Polling; begin with a 5-second interval and validate performance before considering ashorter interval |
| Usability            | Accessible, easy to navigate between pages, easy to read                                              |

## 12. Conclusion

**HouseMe! is built around a simple idea: student housing should be affordable without sacrificing
comfort or quality of life. By reusing shipping containers and designing shared spaces carefully,
the project explores a practical alternative to conventional student accommodation.**

**The smart features support that wider goal. They help make the building's conditions and use more
visible, so that residents and building managers can better understand what is happening in the
spaces they share. Monitoring occupancy, lighting, energy use, and condensation risk can support
more informed decisions and help identify problems earlier.**

**Ultimately, HouseMe! is not just a model of a different kind of building. It is an exploration of
how thoughtful design and accessible technology can make student housing more practical,
sustainable, and responsive to the people who live in it. This analysis establishes the direction
for turning that idea into a working prototype.**

## 13. Repository and related documents

| Item                                                                       | Link / location                                                                                                                                                                                |
| -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Documentation repository — this document, design, hardware list, planning | [https://github.com/Yayky/houseme-docs](https://github.com/Yayky/houseme-docs)                                                                                                                  |
| Firmware — the ESP32 nodes                                                | [https://github.com/Yayky/houseme-firmware](https://github.com/Yayky/houseme-firmware)                                                                                                          |
| Platform — broker, ingest service, database, DNS                          | [https://github.com/Yayky/houseme-platform](https://github.com/Yayky/houseme-platform)                                                                                                          |
| Website, dashboard and API                                                 | [https://github.com/Yayky/houseme-web](https://github.com/Yayky/houseme-web)                                                                                                                    |
| Security — threat model, rules, test reports                              | [https://github.com/Yayky/houseme-security](https://github.com/Yayky/houseme-security)                                                                                                          |
| Project board — tasks, owners and deadlines                               | [https://github.com/users/Yayky/projects/1](https://github.com/users/Yayky/projects/1)                                                                                                          |
| DESIGN.md                                                                  | [https://github.com/Yayky/houseme-docs/blob/main/docs/DESIGN.md](https://github.com/Yayky/houseme-docs/blob/main/docs/DESIGN.md)                                                                |
| HARDWARE-BOM.md                                                            | [https://github.com/Yayky/houseme-docs/blob/main/docs/HARDWARE-BOM.md](https://github.com/Yayky/houseme-docs/blob/main/docs/HARDWARE-BOM.md)                                                    |
| PRODUCT-FLOW.md — the flow charts                                         | [https://github.com/Yayky/houseme-docs/blob/main/docs/PRODUCT-FLOW.md](https://github.com/Yayky/houseme-docs/blob/main/docs/PRODUCT-FLOW.md)                                                    |
| Message contract                                                           | DESIGN.md section 6.1 — [https://github.com/Yayky/houseme-docs/blob/main/docs/DESIGN.md#61-the-data-format](https://github.com/Yayky/houseme-docs/blob/main/docs/DESIGN.md#61-the-data-format) |
| CAD files and technical drawing                                            | [https://github.com/Yayky/houseme-docs/tree/main/model](https://github.com/Yayky/houseme-docs/tree/main/model)                                                                                  |

HouseMe! — Analysis v2.2 | Page 14
