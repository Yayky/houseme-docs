

HouseMe!

Analysis

Affordable smart housing from refurbished shipping containers

Project

HouseMe!

Challenge

Challenge 3, group challenge, PR.Student Housing BV case

Team

Adam, Andrei, Joensley, Josip, Kaloyan, Vivien

Coaches

Amalia, Jeroen, Tulin, Ceryl, Vladimir

Course

Fontys ICT, semester 1, block 3

Start

2 November 2026

Version

2.2 — contradictions in section 13 resolved; polling fixed at 5 s; stack decided; gas and water-leak requirement added (C8, F19); numbering and cross-references fixed; risk log with owners; “what we will and will not build” box; repository section. 

Version 2.1 moved the server stack from GNS3 to Fontys EDUCloud and added the DNS server and admin dashboard

Date

10 November 2026



Contents

0. About this document3

0.1 Who owns what3

0.2 Four focus topics, not six3

1. Introduction4

2. Problem analysis4

2.1 Why the building has a common area4

2.2 The two problems this MVP targets4

2.3 What each feature is for5

3. Goal and scope5

4. Stakeholders and target users6

5. User stories7

6. Requirements7

6.1 On instrumenting two rooms of six9

7. Functionalities9

8. System architecture10

8.1 Layers10

8.2 Data Format10

9. Quality criteria10

10. Risk assessment11

11. Scope and answers per discipline12

11.1 Intelligent Technologies — Kaloyan and Josip12

11.2 Cyber Security — Adam and Andrei13

11.3 Network & Cloud — Joensley13

11.4 Interactive Media — Vivien13

12. Conclusion14

13. Repository and related documents14



At a glance: what we will and will not build

We will build: a 1:25, two-storey 3D-printed model of a container building (common area below, rooms off an enclosed corridor above), with two of the six rooms and the common area instrumented. Sensors measure temperature, humidity, pressure, wall surface temperature, light, motion, door state and current. Lighting reacts to occupancy and daylight. ESP32 nodes publish a reading every 10 s over Wi-Fi and keep working through a Wi-Fi drop. Four servers in Fontys EDUCloud (web, database, DNS, broker with ingest) sit on separate networks, with only the connections we have written down allowed. A public dashboard and an admin dashboard show live and historical data, including a condensation risk score and an occupancy profile.

We will not build: remote control of lights or climate, real construction or permits, hosting reachable from the open internet, all six rooms instrumented, certified smoke detection, a mobile app, resident accounts or any stored personal data, a rental application form, or real ventilation hardware.



Advice and recommendations are documented separately in the Advice document (ADVICE). This Analysis document defines the problem, describes what we intend to build, and explains how we will evaluate whether it works. The Advice document records our recommendations for the open decisions and explains the reasoning behind them.

0. About this document

This is the group’s analysis. Six of us share it, and its main task is to hold one MVP together rather than six that happen to sit on the same table.

It is also individual evidence. A group result does not prove any one person’s learning, so every requirement and deliverable names its owner (sections 0.1, 6, 12 and 14), and section 12 breaks the work down per person. The sections describing the shared problem and concept belong to the whole group.

0.1 Who owns what

Person

Topic

Scope

Kaloyan

Intelligent Technologies

Shared with Josip. Leads CAD, printing, wiring, occupancy logic

Josip

Intelligent Technologies

Shared with Kaloyan. Leads firmware, message contract, condensation model

Adam

Cyber Security

Threat model, firewall rules, authentication and authorisation

Andrei

Cyber Security

Privacy of camera and entry data, secrets handling, testing our own system

Joensley

Network & Cloud

Broker, ingest, database, DNS, EDUCloud servers and their networks

Vivien

Interactive Media

Website, dashboard, REST API



0.2 Four focus topics, not six

The case is associated with the six suggested topics, but our group focuses on four disciplines: Intelligent Technologies (2 people), Cyber Security (2), Network & Cloud (1), and Interactive Media (1). These are the four disciplines on which our work is assessed.

Process Data in Organisations and Software Design & Engineering are also relevant, because the system requires a database, an API, and documented design decisions. However, we do not treat them as separate focus areas for this group.The assignment asks for an MVP covering at least two of Student Housing BV’s challenges, not at least two topics. Those are different things, and the first is still open — item 1 in section 14.

1. Introduction

HouseMe! aims to provide affordable housing by building comfortable, modern, energy-efficient living spaces out of refurbished shipping containers.

The project has three parts:

A scaled physical model of a smart container building, 3D printed, with sensors, lighting and wiring.

A website with a dashboard showing the building’s live sensor data.

A hosting and network layer: the website, the admin dashboard, the database, the MQTT broker and our own DNS server, running as real virtual servers in Fontys EDUCloud and reached over the school VPN.

This document describes the problem, the scope, the requirements, the architecture and the risks, and forms the basis for the design phase.

2. Problem analysis

Housing is unaffordable for many people, and traditional construction is slow, costly and resource-intensive. Shipping containers are a plausible answer because they are:

Standardised. A 20 ft container is 6058 × 2438 × 2591 mm; a 40 ft is 12,192 mm long, about 28 m² of floor space.

Structurally strong and stackable, so the primary structure already exists.

Widely available as surplus, so reusing them diverts construction waste.

2.1 Why the building has a common area

This is the question the whole concept rests on, so it is worth answering plainly rather than assuming it is obvious.

A 20 ft container gives about 14 m² of floor. That is a perfectly normal size for a room to live in — but only if the kitchen and the living space are somewhere else. Put a kitchen and a sitting area inside every unit and one of two things happens: either the unit has to grow, and the cost per resident grows with it, or the kitchen takes a third of the room and nobody wants to live there. Either way the affordability argument is gone, and affordability is the entire point.

So the common area is not an amenity added on top. It is what lets the private rooms be small enough to be cheap. Six rooms share one kitchen, one dining table and one lounge on the ground floor, and each resident gets a 14 m² room rather than a 14 m² room with a hob in the corner of it. Shared student housing already works exactly this way. Containers only make it sharper, because a container is a fixed size — you cannot widen it by half a metre when the layout does not fit.

That trade is also what creates our ICT problem, which is the part that matters here. In a private room the resident is their own switch: they pay for the electricity, they are standing next to the light, and they have every reason to turn it off. A shared room has neither of those things. Its electricity goes into the service charge, which everyone pays and no one controls, so no resident has a reason to switch anything off on the way out — and if one of them did, there would be no way to see that it made any difference.

That is why the common area, and not a bedroom, is where this project puts its sensors.

2.2 The two problems this MVP targets

Low cost must not mean low comfort, and that is where the ICT problem starts. A steel box is poorly insulated, overheats, and holds moisture. Two specific problems follow:

A. Shared space that nobody owns. Lights run in a room that is empty most of the day, and the operator pays for it. The reason is in 2.1: the incentive to switch off and the ability to see the effect both sit with the wrong person. But before it is a control problem it is a measurement problem — right now nobody, operator included, knows what share of the day that space is actually empty. Nobody has ever counted. So we measure it first, then act on it, and then measure what acting on it saved.

B. Damp discovered too late. Warm, humid indoor air meets a cold steel wall and condenses on it. Mould follows. Today the operator finds out when a tenant complains, which is after the damage. The physics is well understood and measurable, which is exactly why it is worth measuring.

A third problem sits behind both: nobody can see the building’s behaviour. Residents have no view of the space they live in, and an operator has no overview across units. The dashboard answers that from data the building already produces. Taking in rental applications was considered and dropped — there is no form and no stored personal data in this version (W10).

A smart building also produces data that has to be collected, stored, shown over a network, and secured. That is not a side effect — it is half the project.

2.3 What each feature is for

Every sensor in this project is here to answer one of the problems above. Nothing is in the model because it was available.

Feature

The problem it answers

How we show it worked

Motion sensing in the common area 

Nobody knows what share of the day the shared space is empty, because it has never been counted

An hour-of-week occupancy profile. We can state the figure instead of guessing it

Lighting from occupancy and daylight 

Lights run in an empty shared room because nobody owns the switch — and run in bright daylight, because a timer cannot see sun

Two scripted tests: nothing switches on in daylight, nothing switches off with somebody sitting still

Current measurement on the supply rail 

“This saves energy” stays a claim until somebody measures it

Measured kWh with the lighting rule running, against a baseline of the lights simply left on

Wall surface temperature (M4) and a dew-point risk score 

Damp is found when a tenant complains, which is after the damage is done

The risk score rises before visible condensation in a forced-humidity test

Enclosed corridor, keycard at the entrance

Nobody should be able to stand at a resident’s door without entering the building first

The printed layout, plus door and entry events in the database

Door state

The door at the entrance stops intruders

LEDs display door state

Dashboard

Residents cannot see the space they live in, and an operator has no overview across units

The running dashboard, live values and history



3. Goal and scope

Goal: demonstrate how a refurbished-container building can be made smart, with sensor data collected, hosted and displayed securely, using a scaled prototype and a designed network.

In scope

Scaled 3D-printed model, 1:25, two storeys: common area below, container rooms off an enclosed corridor above

Sensors: temperature, humidity, air pressure, wall surface temperature, light, occupancy, current

Controlled lighting, driven by occupancy and daylight

ESP32 nodes, wiring, and a service void under the model for the electronics

Battery power, charged by solar panels on the container roofs

A separate admin dashboard for the building manager, behind the operator password

Our own DNS server, so every part of the system is reached by name rather than by IP address

The servers split across separate networks, with only the connections we have written down allowed

Out of scope, this version

Remote control of lights or climate from the dashboard. Display only.

Real construction, structural calculations, building permits

Hosting reachable from the open internet. EDUCloud is reachable from the Fontys network and over the school VPN, which is enough for the demo

Instrumenting all six rooms. Two rooms plus the common area are wired (see 6.1)

Actual ventilation hardware. A 1:25 room is 86 mm wide

On where the servers run: EDUCloud, not GNS3

The first version of this plan built the whole server side in GNS3 and emulated every device. We changed it to Fontys EDUCloud.

GNS3 only simulates. The servers inside it exist on one laptop, and nobody outside that laptop can open the website, administer a server, or point a sensor at the broker. As a network exercise that is fine. As the thing the rest of the group has to build on, it is a dead end: Vivien cannot develop against a web server she cannot reach, and an ESP32 cannot publish into a simulation.

EDUCloud gives us real virtual servers. We install and administer them ourselves, and anyone on the Fontys network or on the school VPN can reach them. The network design does not go away — EDUCloud lets us put the servers on separate networks and write down what may talk to what, which is what M14–M16 were always about. The difference is that the rules now apply to real traffic, and we can prove it by trying.

Two things it costs us, both stated rather than hidden. The servers are not reachable from the open internet, so “a random internet user” becomes someone on the school VPN who is not on our admin allowlist. And the sensor nodes sit outside EDUCloud, on the campus Wi-Fi, so whether they can reach the broker at all is the first thing we test — risk 1 in section 11.

4. Stakeholders and target users

Stakeholder

Interest

How we involve them

Residents

Comfortable, affordable, low energy bills; a dry room

Represented through the quality criteria in section 10

Building managers / owners

Overview of performance, lower running costs, damp found before it is a repair

The damp risk score and the occupancy profile are aimed at them

System administrators

A secure, manageable network and servers

The EDUCloud network layout and the firewall rule table

Internet users / visitors

Access to the public website and the data behind it

Everything is public; no login exists 

Municipalities / housing organisations

Affordable, fast-to-build, modular housing

Modularity is a Should 

Construction workers

Units that arrive ready to place and connect

They are the ones who make the building

Fontys teachers

Reasoning visible, individual contribution visible

This document plus a personal decision log for each member

Project team

A working prototype, learning, good documentation

Weekly validation rather than one push at the deadline



5. User stories

As a…

I want…

So that…

Resident

the building to hold a comfortable temperature

I can live comfortably

Resident

lights to switch off in empty rooms

my energy bill stays low

Resident

my room not to grow mold

I am not living in a damp box

Building manager

live sensor data on a dashboard

I can spot problems early

Building manager

to see energy consumption

I can reduce waste

Building manager

to be warned before condensation forms, not after

a repair becomes a ventilation setting

System administrator

a management PC with controlled access to the servers

I can maintain the system safely

System administrator

the database server unreachable from outside

an attack on the website cannot reach the building data

Internet user

to open the HouseMe! website from anywhere

I can learn about the concept

Construction worker

to make the construction as fast and easy as possible

more buildings could be built



6. Requirements

Must

ID

Requirement

Owner

M1

The model is a scaled, 3D-printed container building: two storeys, enclosed corridor, internal stair. It is built in three stages: (1) one instrumented room, (2) the common area, (3) corridor and stair

Kaloyan

M2

The model has wired LED lighting

Kaloyan

M3

Temperature, relative humidity and air pressure measured per instrumented space

Josip

M4

Wall surface temperature measured per instrumented room

Josip

M5

Motion and ambient light measured in the common area, and they drive the lighting

Kaloyan

M6

The ESP32 publishes readings over Wi-Fi every 10 s

Josip

M7

Timestamps record the moment of measurement, not the moment of publish

Josip

M8

One documented message contract, before any hardware works

Josip

M9

The ingest service receives and validates readings and stores them in the database

Joensley

M10

A web server hosts the website and dashboard

Vivien

M11

The dashboard displays live sensor data, and history as charts

Vivien

M12

The system runs on four EDUCloud servers — web, database, DNS, and broker with ingest — plus a management workstation and an outside user for testing

Joensley, Adam, Andrei

M13

Firewalls allow only the necessary traffic

Adam

M14

A machine on the school VPN that is not on the admin allowlist reaches the website but not the database server

Adam, Andrei

M15

No credential or secret appears in the repository or its history

Adam

M16

Every API endpoint that writes, configures or administers rejects an unauthenticated request. Read-only sensor endpoints are public (ADVICE)

Adam, Vivien

M17

Default credentials changed on every server, the broker and the database

Adam, Joensley

M18

A separate admin dashboard for the building manager, reachable only with the operator password

Vivien, Adam



Should

ID

Requirement

Owner

S1

The model is modular — units can be combined or relocated

Kaloyan

S2

Condensation risk score per room, from dew point against surface temperature

Josip

S3

Occupancy profile of the common area, by hour of week

Kaloyan

S4

Invalid or missing sensor data is detected and logged

Joensley

S5

Dashboard shows history as charts as well as live values

Vivien

S6

The servers sit on separate networks — public-facing, internal, management — not all on one

Adam, Joensley

S7

Keycard entry at the entrance

Josip

S8

Camera at the front entrance

Andrei

S9

A written threat model

Adam, Andrei

S10

TLS on the broker

Adam

S11

A measured power budget for the whole model, not an estimated one

Josip

S12

The management PC can administer both servers

Adam

S13

ModSecurity with the OWASP Core Rule Set in front of the web server, tuned to blocking mode

Adam

S14

Readings are buffered on the node and replayed after a Wi-Fi drop, one hour deep (was M8)

Josip

S15

Our own DNS server resolves the website, the API and the broker by name (was M20)

Joensley

S16

Door state detection

Josip



Could

ID

Requirement

Owner

C1

Air quality measured in the common area

Josip

C2

Energy consumption shown on the dashboard

Vivien

C3

HTTPS on the website

Vivien, Adam

C4

Firewall logging shown live during the demo

Adam

C5

Alerts when a value leaves a set range

Vivien

C6

Radar presence sensing, carried over from Challenge 1, to catch a motionless person

Josip

C7

Solar charging demonstrated rather than simulated

Josip



Won’t, this version

ID

Requirement

W1

Remote control of lights or climate from the dashboard

W2

Hosting reachable from the open internet. EDUCloud is reachable over the Fontys network and the school VPN

W3

A mobile app

W4

Smoke detection.

W5

All six rooms instrumented

W6

Real resident data of any kind

W7

Anything requiring a paid cloud account

W8

Presence tied to the resident’s own device. Withdrawn to future work by Adam and Andrei; the reasoning is in ADVICE

W9

Per-user accounts of any kind. The public site needs no login; the admin dashboard is behind one shared operator password (ADVICE)

W10

A rental application form, and any stored personal data



6.1 On instrumenting two rooms of six

This is the single line keeping the project inside six weeks, and it is a choice rather than a compromise. Four more identical rooms would add wiring hours and nothing to the argument.

7. Functionalities

ID

Functionality

Description

F1

Measure climate

Temperature, humidity and pressure in the model

F2

Measure surface temperature

Wall temperature, the input the damp model needs

F3

Measure light

Daylight level in the common area

F4

Detect occupancy

PIR detects presence in a room or the common area

F5

Detect door state

Reed switch reports open or closed

F6

Control lighting

Lights switch and dim on occupancy and daylight together

F7

Publish data

ESP32 transmits readings every 10 s over Wi-Fi

F8

Buffer and replay

Readings are held on the node during an outage and replayed with original timestamps

F9

Validate and store

Ingest service checks readings and saves them; errors are logged

F10

Compute risk

Condensation risk per room derived from F1 and F2

F11

Profile occupancy

Motion events accumulate into an hour-of-week usage profile

F12

Host website

Web server serves the site and dashboard

F13

Display data

Dashboard shows live and historical values, read-only

F14

Filter traffic

Only the connections we have written down are allowed between the servers

F15

Administer

Management PC reaches the servers for maintenance

F16

Represent an outside user

A machine on the school VPN, not on the admin allowlist, reaches the public site only

F17

Resolve names

Our DNS server answers for the website, the API and the broker

F18

Administer the building

Admin dashboard shows all rooms and node status, behind the operator password







8. System architecture

8.1 Layers

Layer

What it is

Owner

Physical

The printed model: sensors in, LEDs out

Kaloyan, Josip

Control

ESP32 nodes read sensors, drive lighting, publish readings

Josip, Kaloyan

Transport

Broker, and the network between it and the nodes

Joensley

Server

Data collection, validation, database

Joensley

Presentation

REST API, website, dashboard

Vivien

Security

Across all five, not a layer of its own

Adam, Andrei



8.2 Data Format





9. Quality criteria

Requirements say what we build. These say how we know it works.

Criterion

Target

How measured

Readings are real

No synthetic values anywhere in the Must set

Unplug a sensor, confirm the dashboard notices

End-to-end latency

A reading reaches the website within 10 s of being taken

Timestamped at the node, compared in the browser

Damp model has signal

Surface temperature reads ≥ 2 °C below air temperature when the room is warm and the outside is cold

Logged over one cold evening, both sensors side by side

Damp model is honest

Risk score rises before visible condensation in a deliberately humid test room

Forced test: humid air into a chilled room, photograph the wall

Lighting logic is correct

No switching on in daylight; no switching off with somebody sitting still

Two scripted tests, recorded

Replay preserves time

After a 10-minute Wi-Fi cut, replayed readings land at their original timestamps, not bunched

Cut the router, compare timestamps in the database

Buffer does not overflow silently

A node reports how many readings it dropped, if any

Field in the first message after reconnect

Nodes reach the broker

An ESP32 on the campus Wi-Fi publishes to the EDUCloud broker

Week-2 test, documented either way

Names resolve

Website, API and broker all reachable by name, with no IP address written in any config

dig output plus a grep of the repositories for literal IPs

Admin dashboard is not public

The operator view returns 401 without the password, from a machine on the VPN

Tried live from the outside-user laptop

Power budget is measured

Whole-model draw known to ±10 %

INA219 on the supply rail, logged over an hour

Network rules do what we claim

An outside laptop reaches the website and is refused by the database server

Demonstrated live, both directions

Contract is usable

Vivien and Joensley build against it with no questions to us

They do it in week 2, before the hardware works

Model is presentable

Assembles and disassembles without glue; a room can be unplugged

Reprint one room in week 5 and swap it

Individual contribution visible

A teacher can say what each of us did without asking the group

This document, decision logs, commit history



10. Risk assessment

Each risk has an owner and an early-warning sign. Whoever sees a warning sign tells the group the same day. The owner updates the status at every check-in. Impact and probability are shown as impact / probability.

Risk

Impact / prob.

Owner

Early-warning sign

Mitigation

1. ESP32 cannot reach the EDUCloud broker from the campus Wi-Fi

High / Medium

Josip, Joensley

No message from a node in the week-3 test

Test one node in week 3. Fallback: a small Mosquitto beside the model on a laptop or Pi, bridging up to the EDUCloud broker — chosen deliberately, not in week 6

2. Network & Cloud depends on one person

High / Medium

Joensley (backup to be named)

Another member’s task waits more than 2 days for a server or broker

Fake publisher and mock API from week 1; a second person gets admin access

3. Print errors, wrong dimensions or print queue contention

High / High

Kaloyan

Test coupon fails, or no printer slot for 2 days

Print a test coupon first and leave tolerances. Priority order: two instrumented rooms, floor tiles, common area, then the plain shells, which are expendable

4. No space for wiring inside the model

High / Low

Kaloyan

A cable does not fit the channel in a test fit

Wire channels designed into the CAD; the interior is 86 mm wide, with an 8 mm wire cavity in the back wall

5. PLA does not behave thermally like steel

Medium / Medium

Josip

No temperature gradient in the week-3 DS18B20 test

If no gradient, measure air dew point only and report why

6. Integration left to week 6

High / Medium

Josip, Vivien

No real reading on the website by the end of week 4

First real reading must reach the website in week 3. If it does not, say so at the retrospective and re-plan

7. Scope creep through sensors

Medium / High

Whole group

A new sensor or feature added without a Won’t-list check

The Won’t list. “Any sensor you can think of” is how this project dies

8. MQ-2 output damages an ESP32

High / Medium

Josip

Sensor connected before the divider is built

10 kΩ / 20 kΩ divider built before the sensor is ever connected

9. EDUCloud quota or VPN access smaller than we assume

Medium / Medium

Joensley

Fewer than four servers granted

Request the project and the server in week 3, before anything depends on it. 

10. Firewall misconfiguration blocks needed traffic

Medium / Medium

Adam

A service becomes unreachable after a rule change

Test each rule step by step; keep a rule table

11. WAF rule set blocks the dashboard

Medium / High

Adam

403 errors in the dashboard logs

Run ModSecurity in detection-only mode first, tune against the log, switch to blocking once the dashboard is stable

12. Camera kept while the privacy work is cut, or cut late

Medium / Medium

Adam, Andrei

No answer from the teachers by the end of week 1

State in writing that the prototype films a plastic model and processes no personal data, plus what a real deployment would need. Ask the teachers in week 1, not week 4

13. Node reboots mid-outage and loses the time

Medium / Medium

Josip

Replayed readings carry wrong timestamps

Week 3: DS3231 RTC (~€3) or server-side reconciliation

14. Database schema shared with no owner

Medium / Medium

Joensley

Two people change a table without telling each other

Schema belongs to Joensley, published and changed deliberately

15. Derived metrics presented without stated assumptions

Medium / Medium

Vivien

A chart with no written formula

Living costs and environmental friendliness get a written formula before they get a chart (ADVICE)

16. Dashboard not finished in time

Medium / Low

Vivien

No working live view by the end of week 4

Minimal version first, then extend

17. Sensor or hardware failure

Medium / Medium

Kaloyan, Josip

A component fails its individual test

Spare parts; test each component individually

18. Time shortage in group work

High / Medium

Whole group

A blocker raised late or a missed check-in

Clear task division, three check-ins a week

19. Individual contribution invisible in a group result

High / Medium

Whole group

A section or commit history with no named author

Named lead per deliverable; weekly validation in FeedPulse



11. Scope and answers per discipline

11.1 Intelligent Technologies — Kaloyan and Josip

We are deliberately sharing every part of it — model, sensors, firmware, data — so that both of us come out of this block having actually done CAD, actually written firmware, and actually looked at the data. Specialising would be faster and would teach each of us half as much.

What we keep is a named lead per deliverable: responsible for it being finished, and author of record. The other still works on it.

Deliverable

Lead

Also

Done when

Printed building: rooms, corridor, common area, internal stair

Kaloyan

Josip

Assembles and disassembles without glue

Sensor pockets and cable channels in the printed parts

Kaloyan

Josip

Everything is wired correctly and functions

Node wiring in the service void

Kaloyan

Josip

Continuity checked with a multimeter, documented

Firmware: read, buffer, publish

Josip

Kaloyan

Publishes to the contract, survives a 60 s Wi-Fi cut

Data format, published

Josip

Kaloyan

Week 2, before any hardware works

Condensation risk score

Josip

Kaloyan

Validated against a forced-humidity test

Occupancy profile

Kaloyan

Josip

An hour-of-week profile from real motion data

Measured power budget

Josip

Kaloyan

INA219 on the rail, known to ±10 %



Why this is Intelligent Technologies and not just automation. A motion sensor switching a light is automation; we are building that and it is not the assessed part. The assessed part is turning a stream of readings into a quantity nobody could read off any single sensor — a condensation risk from dew point against surface temperature, a usage profile from accumulated motion. That is why DS18B20 is a Must (M4) and not a nice-to-have.





11.2 Cyber Security — Adam and Andrei

Question

Answer

Threat model method

Identify and assess the common threats relevant to this type of application, using a practical, system-focused approach rather than applying a formal method without context

Controls

TLS on the broker, authentication and authorisation on the API, secrets out of the repository, and zone segmentation are all accepted. The Must/Should split is in section 6

Firewall platform

pfSense, with ModSecurity and the OWASP Core Rule Set as the WAF in front of the web server

Testing

A tester attempts relevant attack scenarios against the deployed website. Testing is limited to systems owned or controlled by our project

Camera

Retained as a Should requirement (S8), subject to a basic privacy review before implementation

Device-based presence

Leave it as a future expansion

Quality criteria

See section 9: “Admin dashboard is not public” and “Network rules do what we claim”



11.3 Network & Cloud — Joensley

Question

Answer

Hosting

Fontys EDUCloud, four virtual servers reached through the school VPN. This replaces the earlier GNS3 plan (see section 3 for the current scope)

Broker

Self-hosted Mosquitto

Database

Relational, one week retention, since this is a test version

Publish interval

Every 10 seconds

Behaviour on Wi-Fi drop

Buffer on the node and replay, to avoid losing data

Where his layer ends

Broker, ingest and database are his. The REST API is Vivien’s, as web development

Network segmentation

Separate EDUCloud networks per role

Uptime, backup, demo-failure plan

Review and test the plan weekly

Quality criteria

See section 9: “Nodes reach the broker”, “Replay preserves time”, “Buffer does not overflow silently”, and “Names resolve”



11.4 Interactive Media — Vivien

Question

Answer

Audiences

Visitors can view information about the HouseMe! concept. The admin dashboard gives the building manager sensor data for all instrumented spaces. Individual resident-specific views are outside the current scope because the project does not include per-user accounts

Graphs

Living costs and environmental friendliness

Login

No individual user accounts; the admin dashboard is protected by a shared operator password

Application form

None, and no user records

Stack and framework

Decided: PHP REST API, Nginx web server, plain JavaScript with Chart.js

Live push or polling

Polling; begin with a 5-second interval and validate performance before considering a shorter interval

Usability

Accessible, easy to navigate between pages, easy to read





12. Conclusion

HouseMe! is built around a simple idea: student housing should be affordable without sacrificing comfort or quality of life. By reusing shipping containers and designing shared spaces carefully, the project explores a practical alternative to conventional student accommodation.

The smart features support that wider goal. They help make the building’s conditions and use more visible, so that residents and building managers can better understand what is happening in the spaces they share. Monitoring occupancy, lighting, energy use, and condensation risk can support more informed decisions and help identify problems earlier.

Ultimately, HouseMe! is not just a model of a different kind of building. It is an exploration of how thoughtful design and accessible technology can make student housing more practical, sustainable, and responsive to the people who live in it. This analysis establishes the direction for turning that idea into a working prototype.



13. Repository and related documents

Item

Link / location

Code repository (firmware, API, dashboard)

[add link]

ADVICE.md

[add link]

DESIGN.md

[add link]

HARDWARE-BOM.md

[add link]

Message contract

[add link]

CAD files (STEP, STL) and technical drawing

[add link]

