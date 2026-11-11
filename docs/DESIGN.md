# HouseMe! — Design

**How the thing described in `ANALYSIS.md` and `ADVICE.md` actually works.**

|           |                                                               |
| --------- | ------------------------------------------------------------- |
| Project   | HouseMe! — affordable smart housing from shipping containers |
| Challenge | Challenge 3, group challenge, PR.Student Housing BV case      |
| Team      | Adam, Andrei, Joensley, Josip, Kaloyan, Vivien                |

---

## 1. The decisions, in one table

| #   | Decision              | What we chose                                                                                                            | Why                                                                                                             | Requirement  |
| --- | --------------------- | ------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------- | ------------ |
| D1  | Scale                 | 1:25, 40 ft containers, six rooms, two with sensors                                                                      | A 242 mm container fits one printer plate and leaves an interior that is pleasant to wire                       | M1, W5       |
| D2  | Where control happens | **The lights are decided on the device, never in the cloud**                                                       | The lights must work when the broker is down. Data goes out; control stays local                                | M5, F6       |
| D3  | How data travels      | The device sends to our own message broker over Wi-Fi. **Sending, not being asked**                                | A server in EDUCloud cannot reach a sensor on the campus Wi-Fi to ask it anything                               | M7, M11      |
| D4  | How often             | Every 10 seconds, all devices, not synchronised with each other                                                          | Joensley's number. Unsynchronised so three devices do not all hit the broker in the same instant                | M7           |
| D5  | During an outage      | Keep the last hour of readings in memory, dropping the oldest first                                                      | Covers any realistic interruption without needing to write to storage                                           | M8           |
| D6  | The clock             | Get the time from the internet at startup. **No clock chip.** A reading with no valid time is flagged, not guessed | The devices are always on, so restarts are rare. The flag makes the rare case visible instead of silently wrong | M9           |
| D7  | The damp model        | Work out the dew point from temperature and humidity, then compare it with the measured surface temperature              | The risk is water forming on a surface, so air data alone cannot answer it                                      | S2, M4, F10  |
| D8  | The usage profile     | One figure per hour of the week, worked out on the server                                                                | A sensor should not have to hold a week of history. The server already has the data                             | S3, F11      |
| D9  | Power                 | All three devices always on, running off the battery under the floor                                                     | The battery powers the model and charges over USB, so power saving buys us nothing                              | S11          |
| D10 | The database          | Relational, one table per kind of event, data older than a week deleted automatically                                    | Joensley's choice. About 180,000 rows a week is tens of megabytes                                               | M11          |
| D11 | The API               | Reading is public, writing needs a login                                                                                 | A public dashboard means public reads; anything that changes something still needs a login                      | M18, W9      |
| D12 | Dashboard refresh     | Every 5 seconds                                                                                                          | Half a sending interval. Once a second was ten times faster than the data changes                               | M13          |
| D13 | Roles                 | Public site open to all; the manager's view lives on the admin dashboard                                                 | Replaced an earlier plan for a pretend role switch on one page                                                  | W9           |
| D14 | Hosting               | **A virtual server in Fontys EDUCloud**                                                                            | Real server everyone can reach.                                                                                 | M14–M16, S6 |
| D15 | The web firewall      | ModSecurity with the OWASP rules on the web server, watch-only mode first                                                | A network firewall cannot read inside a web request, so it cannot stop SQL injection                            | S13          |
| D16 | Passwords             | The config file with the passwords in it is kept out of git, and they are put onto the device when it is flashed         | A password in git history cannot be removed, only changed                                                       | M17          |
| D17 | Names                 | **Our own DNS server.** Nothing addresses anything by number                                                       | The broker address is built into the firmware. A name change is one record, not three reflashes                 | M20, F17     |
| D18 | Admin access          | **A separate admin dashboard behind one shared operator password**                                                 | A real boundary rather than a pretend one, and still not personal accounts, so W9 holds                         | M21, M18, W9 |
| D19 | Doors                 | **No moving doors in the model.** One card reader at the front door and a green/red LED pair                       | Hinges, a latch and a motor at 1:25 is a mechanical project. The LEDs show what the system knows                | M6, S7, W11  |

---

## 2. How it all fits together

```
  ┌──────────────── the printed model ──────────────────┐
  │  Device A  common area    climate, light, motion    │
  │  Device B  corridor       card reader, entry LEDs   │   the lights are decided
  │  Device C  room 1         climate, floor temp, LED  │   here and never leave
  │                                                     │
  │  under the floor and in the wall:                   |
  |	 battery, current sensor, wiring                    │
  └────────────────────────┬────────────────────────────┘
                           │  every 10 s, encrypted
                           │  to broker.houseme.local
   ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ │ ─ ─ ─ ─  the campus Wi-Fi ends here
  ╔════════════════════════▼═══════════════ Fontys EDUCloud ═══════╗
  ║  front network                                                 ║
  ║   broker + ingest          DNS server                          ║
  ║   checks and stores        our own names                       ║
  ║         │                                                      ║
  ║         │                  web server                          ║
  ║         │                  the public site                     ║
  ║         │                  the admin dashboard  (password)     ║
  ║         │                  the API                             ║
  ║         │                        │                             ║
  ║ ─ ─ ─ ─ │─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ │ ─ ─ nothing else allowed ─  ║
  ║  data network                    │                             ║
  ║   database server   one week of readings                       ║
  ╚════════════════════════════════════════════════════════════════╝
```

The dashed line near the top is the new part and the part that can fail: the sensors are on the campus
Wi-Fi and the broker is in EDUCloud, so that step crosses a network we do not control. Section 12 item 2
is the test, and `ADVICE.md` 1.4 has the fallback.

### Who owns what

| Part                                   | Owner                 | Repository           |
| -------------------------------------- | --------------------- | -------------------- |
| The printed model and its wiring       | Kaloyan (lead), Josip | `houseme-model`    |
| Firmware                               | Josip (lead), Kaloyan | `houseme-firmware` |
| Broker, ingest, database, DNS, servers | Joensley              | `houseme-platform` |
| API, website, dashboard                | Vivien                | `houseme-web`      |
| Network rules, web firewall, testing   | Adam, Andrei          | `houseme-security` |

Separate repositories, joined by the message format in section 6. Nobody edits anybody else's files.

---

## 3. The model

Why there is a common area at all, and why the sensors go there instead of in a bedroom, is in
`ANALYSIS.md` 2.1. Short version: sharing the kitchen and lounge is what keeps a 14 m² private room
affordable, and a shared room is the one place where nobody has a reason to switch the lights off.

### 3.1 Sizes

|                                    | Real size               | At 1:25             |
| ---------------------------------- | ----------------------- | ------------------- |
| A 40 ft container                  | 6058 × 2438 × 2591 mm | 242 × 98 × 104 mm |
| Room inside, after 1.6 mm walls    | —                      | 239 × 94 × 100 mm |
| Building footprint, 3 rooms a side | 7314 × 14,516 mm       | 293 × 581 mm       |
| Total height including the plinth  | 7250 mm                 | 290 mm              |
| The service space under the floor  | 1200 mm                 | 48 mm               |

The printer plate is 256 mm, so each container prints whole and each floor prints as six tiles that key
together.

**Print order:** the two rooms with sensors, then the floor tiles, then the common area, then the four
plain rooms. The plain ones are decoration — if two are missing in week 6 the demo still works.

### 3.2 Printing rules

- Walls 1.6 mm on the rooms with sensors, 1.2 mm on the plain ones to save filament and time
- Sensor pockets printed to the sensor's size plus half a millimetre, so parts press-fit and need no glue
- Cable channels designed in from the start, wide enough for a four-wire bundle
- Nothing glued. The building has to come apart so a room can be swapped out (a quality criterion, not
  a preference)

### 3.3 Where the sensors go

| Where                    | What               | Note                                                                              |
| ------------------------ | ------------------ | --------------------------------------------------------------------------------- |
| Rooms 1 and 2, inside    | Climate sensor     | Ceiling corner, away from the LED, which heats itself                             |
| Rooms 1 and 2, floor     | Temperature sensor | Taped flat under the floor tile. **Floor, not wall** — `ANALYSIS.md` 6.2 |
| Front door, outside      | Card reader        | Flat behind the entrance wall; it reads through 1.6 mm of plastic                 |
| Front door, inside       | Green and red LEDs | In the entrance wall beside the door opening                                      |
| Common area, ceiling     | Two motion sensors | Opposite corners, with overlapping coverage                                       |
| Common area, ceiling     | Light sensor       | Facing the window wall, not the lamp                                              |
| Under the floor          | Current sensor     | In line with the supply, on the battery side                                      |
| Entrance, outside corner | Camera             | Its own board and its own Wi-Fi connection                                        |

---

## 4. Power and wiring

A single battery in the service space under the ground floor powers everything. Solar panels on the
container roofs trickle-charge it, and it can also charge over USB during the demo. The model needs
roughly 3 to 4 watts at peak.

A current sensor sits in line with the supply so we can **measure** what the model actually uses
instead of estimating it. That is S11, and it is what turns "this saves energy" into a number.

Three ESP32 devices, each with its own job:

| Device | Covers                  | What is attached                                    |
| ------ | ----------------------- | --------------------------------------------------- |
| A      | The common area         | Climate, light, two motion sensors, lighting        |
| B      | The corridor and room 2 | Card reader, entry LEDs, climate, floor temperature |
| C      | Room 1                  | Climate, floor temperature, lighting                |

Two things that will cause trouble if ignored, so they are written here as well as in the parts list:

- **The card reader runs on 3.3 V only.** Five volts destroys it.
- **Only two climate sensors can share one connection bus**, which is why there is one per device.

The exact pin numbers are in `DESIGN.md` section 4.2.

---

## 5. How the firmware works

### 5.1 The states it moves through

Starting up → connect to Wi-Fi → get the time → connect to the broker → running. If the Wi-Fi or the
broker drops, it moves to **storing**, keeps measuring, and keeps running the lights. When the
connection comes back it sends the backlog and returns to running.

The important part: **the lights never depend on the network.** They are decided on the device, so a
resident in the common area cannot tell whether the broker is up (D2).

### 5.2 Timing

| What                       | How often                      |
| -------------------------- | ------------------------------ |
| Read the climate sensors   | Every 2 seconds, then averaged |
| Read motion and the reader | Every 50 ms, with debouncing   |
| Decide the lights          | Every 200 ms                   |
| Send a reading             | Every 10 seconds               |

### 5.3 The lighting rule

Lights come on when there is motion **and** it is dark enough to need them. They go off after a delay
with no motion. The delay and the light threshold have a gap built in, so the lights do not flicker
on and off when a reading sits right on the boundary.

Two things it must get right, and both are tested: it must not switch on in daylight, and it must not
switch off while somebody is sitting still.

### 5.4 Storing readings during an outage

The device keeps the last hour of readings in memory. When it is full, the oldest is dropped. When the
connection returns, the readings are sent with **their original times**, not the time they were sent.

If any were dropped, the first message after reconnecting says how many. A device that silently loses
data is worse than one that admits it.

### 5.5 When a sensor misbehaves

Every reading is checked against a sensible range. If it falls outside, the field is left out and a
fault flag is set. **It is never replaced with a plausible-looking number.** A gap in a chart is
honest; an invented value is not.

---

## 6. The data

### 6.1 The data format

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

`ts` is always when the reading was **taken**. `surface_c` is the floor in our model and would be the wall in a real building (`ANALYSIS` 6.2).

### 6.2 What is stored

One table per kind of event — climate readings, motion events, entry events, power samples, and a
table for anything that failed its checks. Each row keeps both the time the reading was taken and the
time it arrived, so a resent backlog can be told apart from live data.

Anything older than a week is deleted automatically. This is a test version and a week is plenty.

### 6.3 Working out the damp risk

Warm air holds more moisture than cold air. If warm, damp air touches a cold enough surface, the
moisture turns into water on it. The temperature at which that starts is called the **dew point**.

So the calculation is:

1. From the air temperature and the humidity, work out the dew point.
2. Compare it with the measured surface temperature.
3. The gap between the two is the risk. A big gap is fine. A small gap means water is about to form.

We turn that gap into three levels — fine, watch, and act — so the dashboard can show something a
person can read instead of a number they have to interpret.

The exact formula is in `DESIGN.md` 6.3. The point is that **two measurements are needed, not one**: a
climate sensor alone tells you about the air, not about the surface, so it cannot answer the question.

### 6.4 The usage profile

Every hour of the week gets its own slot — 168 of them. Each time motion is detected, the figure for
that slot goes up a little, and older weeks count for less than recent ones. After a week or two of
data, that gives a picture of when the common area is actually used.

This is what lets us say "the shared space is empty X% of the day", which is the whole of problem A.

### 6.5 The two calculated dashboard numbers

Neither **living costs** nor **environmental friendliness** is a sensor reading, so both need a written
formula and stated assumptions.

- **Living costs:** measured current → power → energy over time → multiplied by a price per kWh. The
  assumption that has to be stated: the model's own power use is not a building's heating bill.
- **Environmental friendliness:** measured energy with the motion-controlled lights, compared against a
  baseline of the lights simply left on. This is the stronger of the two, because it is a real
  before-and-after we can run on the model.

---

## 7. The servers and the network

### 7.1 What runs where

Everything is in one EDUCloud project, split into two networks:

| Network | Servers                          | Reachable from                                                      |
| ------- | -------------------------------- | ------------------------------------------------------------------- |
| Front   | Web server, broker + ingest, DNS | The Fontys network and the school VPN; the sensors reach the broker |
| Data    | Database server                  | The web and broker servers only                                     |

**Managing the server is a rule, not a third network.** Our laptops are not in EDUCloud, so there is
nothing to put a management network around. Remote administration is allowed from one laptop and
refused from everywhere else. That is S12, and it is honest about what we actually have.

### 7.2 Our own names

One DNS zone of our own, with four records:

| Name                  | Points at       | Who uses it                    |
| --------------------- | --------------- | ------------------------------ |
| `www.houseme...`    | Web server      | Visitors and the dashboard     |
| `api.houseme...`    | Web server      | The dashboard's data requests  |
| `broker.houseme...` | Broker server   | The three ESP32 devices        |
| `db.houseme...`     | Database server | The ingest service and the API |

The broker's name is the one that earns the server, because it is built into the firmware.

**If EDUCloud gives us fewer public addresses than servers**, we merge in this order: DNS onto the
broker server first, then the broker onto the web server. The database never moves, because M16 is the
claim that the database is unreachable from outside.

### 7.3 What is allowed to talk to what

Everything is denied by default. Only these are allowed:

| From                       | To               | Why                                                           |
| -------------------------- | ---------------- | ------------------------------------------------------------- |
| The Fontys network / VPN   | The web server   | The public site, the API, and the admin dashboard             |
| The campus Wi-Fi (sensors) | The broker       | The devices send their readings, encrypted                    |
| The Fontys network / VPN   | The DNS server   | Looking up our names                                          |
| The web server             | The database     | The API reads, using a **read-only** database login     |
| The broker server          | The database     | The ingest service writes, using its own login                |
| The management laptop      | All four servers | Administration                                                |
| **Anything else**    | The database     | **Refused, and logged. This is M16**                    |
| The broker server          | The web server   | **Refused.** A compromised sensor cannot reach the site |

Those last two are written down on purpose. Default-deny would block them anyway, but a logged refusal
is something we can **show**, and M16 is a requirement we have to demonstrate rather than assert.

Two database logins instead of one is the cheapest control in the whole design: a hole in the API can
read data but cannot write it.

### 7.4 The demonstration

Our clearest security story, and it takes a minute. From the outside laptop — on the VPN, but not the
management machine:

1. Open the website. It loads, the dashboard updates.
2. Try to reach the database server. Refused.
3. Try to log into any server. Refused.
4. Open the admin dashboard. Refused until the operator password is given.
5. Show the refused connections in the log.

Under GNS3 this would have been a demonstration inside a simulator. Here it is a real laptop failing to
reach a real server.

---

## 8. Security

| Control                            | Where it lives                                                      | Requirement  |
| ---------------------------------- | ------------------------------------------------------------------- | ------------ |
| Separate networks, deny by default | EDUCloud network rules plus a firewall on each server               | M14–M16, S6 |
| Web application firewall           | ModSecurity with the OWASP rules, on the web server                 | S13          |
| Logins on the API                  | Only for writing and administering. Reading is public               | M18, W9      |
| The admin dashboard                | One shared operator password, over HTTPS. Not personal accounts     | M21, W9      |
| Least-privilege database logins    | The API reads; only the ingest service writes                       | M18          |
| Administration from one place      | The management laptop only                                          | S12          |
| Passwords out of git               | The config file is ignored by git; a scanner checks the history     | M17          |
| No default passwords               | Every server, the broker and the database changed; signed checklist | M19          |
| Encryption on the broker           | The devices hold the certificate                                    | S10          |
| A login on the camera stream       | Required even though the footage is of a plastic model              | S8           |

**Our privacy position.** The camera films a 1:25 model. Nobody identifiable appears, so no personal
data is processed and there is no privacy assessment to do. This document states what a real deployment
**would** need — a lawful basis, a retention period, who may view footage, signage at the entrance —
without doing any of it. The technical control stays regardless: an open stream is a weakness whether
or not anyone is in the picture.

**The web firewall starts in watch-only mode.** The OWASP rules will block legitimate dashboard
requests until they are tuned. Watch the log, tune, then switch to blocking. Starting in blocking mode
during integration week makes a working site look broken.

---

## 9. The website

### 9.1 The pages

| Page                      | What is on it                                                   | For whom                                |
| ------------------------- | --------------------------------------------------------------- | --------------------------------------- |
| Home                      | What HouseMe! is, the container concept, the model              | Everyone                                |
| Dashboard                 | Live values per room, the two graph families, room status tiles | Everyone                                |
| Room detail               | One room: climate now, damp level, a 24-hour chart              | Everyone                                |
| **Admin dashboard** | All rooms at once, damp warnings first, sensor status, errors   | The building manager, with the password |
| About the data            | Where the numbers come from, and the two calculated formulas    | Everyone                                |

### 9.2 Two places, not one page with a switch

The **public site** is open to anyone who can reach the server. No login.

The **admin dashboard** sits behind one shared operator password. It shows every room, damp warnings
first, which sensors are offline, and the error count.

One shared password is not a user account: nobody registers, nothing is stored about any person, and
there is no account list to leak. So W9 still holds. What it buys over a pretend role switch is a real
boundary — a request without the password is refused, which is something that can be tested and
reported.

The site says in plain words that a real building would need proper accounts, so a resident sees their
own room and not their neighbour's. We are not building that, and saying so is better than pretending
the switch was the same thing.

### 9.3 The API

Reading is public: the room list, the latest reading per room, history for charts, the current damp
level, power use, the usage profile, and which sensors are online.

Writing, configuring and administering all need a login, and so does the admin dashboard's error list.

The dashboard refreshes every 5 seconds — half a sending interval, so it feels live without asking ten
times for data that has not changed.

### 9.4 Usability targets

Body text at the WCAG AA contrast level, a Lighthouse accessibility score of 90 or better, every
control reachable by keyboard, any page within two clicks of home, and no sideways scrolling on a
phone.

---

## 10. What happens when things go wrong

| What fails                            | How we notice                   | What happens                                                                                  |
| ------------------------------------- | ------------------------------- | --------------------------------------------------------------------------------------------- |
| The Wi-Fi drops                       | Sending fails                   | Store the readings, keep the lights working, reconnect. Nothing visible in the room           |
| The broker is down                    | Connecting fails                | Same as above. The dashboard greys the room out after 30 seconds                              |
| A device dies                         | Its "last will" message fires   | The dashboard marks the room offline rather than showing the last value as if it were current |
| The stored readings fill up           | The counter wraps               | The oldest is dropped, and the count is reported in the next message                          |
| The clock never set                   | No valid time at startup        | The reading is sent flagged, and the server records when it arrived                           |
| A sensor reads nonsense               | The range check in 5.5          | The field is left out and a fault flag set. **Never replaced with a made-up number**    |
| The database is unreachable           | The ingest service cannot write | It retries, then logs the error. The broker keeps holding the messages                        |
| The web firewall blocks the dashboard | Pages break during testing      | Watch-only mode during integration; blocking only once it is tuned                            |
| The battery goes flat                 | Everything stops                | Accepted single point of failure. USB charging is available during the demo                   |

---

## 11. Which requirement is proved by what

| Requirement              | Design section | What will prove it                                            |
| ------------------------ | -------------- | ------------------------------------------------------------- |
| M1 the model             | 3.1, 3.2       | The printed building, photographed                            |
| M2 lighting              | 4, 5.3         | Wiring diagram and a demo of the lighting rule                |
| M3 climate               | 3.3, 5.5       | Readings in the database                                      |
| M4 surface temperature   | 3.3, 6.3       | The floor reading beside the air reading                      |
| M5 motion and light      | 5.3            | Two scripted tests, recorded                                  |
| M6 entry LEDs            | 3.3, D19       | The LEDs changing on a card scan, filmed                      |
| M7 10-second sending     | 5.2            | Broker log with timestamps                                    |
| M8 storing and resending | 5.4            | Cut the router, then show the resent rows with original times |
| M9 timestamps            | 5.4, 6.1       | The two time columns in the same row                          |
| M10 message format       | 6.1            | Published in week 1, before any hardware works                |
| M11 ingest               | 6.2            | Row counts and the error table                                |
| M12, M13 website         | 9.1, 9.3       | The running dashboard                                         |
| M14–M16 hosting         | 7.1–7.4       | The server list, the rule table, the refused-connection log   |
| M17 passwords            | 8              | Scanner output over the full history                          |
| M18 API logins           | 9.3            | The endpoint list with the response codes                     |
| M19 default passwords    | 8              | A signed checklist                                            |
| M20 DNS                  | 7.2            | A lookup, plus no IP addresses anywhere in the repositories   |
| M21 admin dashboard      | 9.2            | Refused without the password, from the outside laptop         |
| S2 damp model            | 6.3            | The humid-room test, photographed against the risk chart      |
| S3 usage profile         | 6.4            | The hour-of-week profile                                      |
| S11 power budget         | 4              | Current log over an hour                                      |
| S13 web firewall         | 8              | The rules in blocking mode with the dashboard still working   |
