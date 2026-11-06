# HouseMe! — Sprint plan

**Board:** <https://github.com/users/Yayky/projects/1>
**Written:** 4 November 2026 · covers the rest of sprint 1, then sprints 2 and 3.

One-week sprints, Monday to Friday, matching the meeting rhythm already agreed in `GROUP_RULES.md`:
Monday plans the sprint, Wednesday is the FeedPulse check-in, Friday reviews it.

| Sprint | Dates | Gate |
| --- | --- | --- |
| 1 | Mon 2 – Fri 6 Nov | Analysis, advice, design and product flow documents exist |
| **2** | **Mon 9 – Fri 13 Nov** | **Every blocking decision closed. All four week-2 tests run** |
| **3** | **Mon 16 – Fri 20 Nov** | **First real reading from the model reaches the website.** Retrospective Friday |
| 4 | Mon 23 – Fri 27 Nov | Dashboard with history, threat model done, first security findings fed back |
| 5 | Mon 30 Nov – Fri 4 Dec | Integration and validation. Damp model tested against a forced-humidity room |
| 6 | Mon 7 – Fri 11 Dec | Demo rehearsed, documentation finished. Portfolio review Thu 11 Dec 16:00 |

Sprint dates are inferred from block 2 ending 23 October. Confirm with a teacher — open item 16.

---

## Rest of sprint 1 — by Friday 6 November

Four things, all small, all blocking somebody else.

| # | Task | Owner | Why it cannot wait |
| --- | --- | --- | --- |
| 1 | Read the Canvas case text, write the two challenges we cover into `ANALYSIS.md` 1.6 | Josip | Everything is reasoned against a gap. One hour of work |
| 2 | Publish the message contract from `DESIGN.md` 6.1 where all six can see it | Josip | M10 says week 1. Four people are waiting on it |
| 3 | Create the five repositories | Josip | Nobody can commit anything yet |
| 4 | Fill `GROUP_RULES.md` rules 5 to 10 | Group, Monday | Teachers read working agreements as LO3 evidence |

---

## Sprint 2 — Mon 9 to Fri 13 November

**Theme: close every decision, run every test that could change the design.**

Nothing in sprint 3 is safe to start until the four decisions below are settled, and the four tests
tell us whether the design survives contact with PLA and the campus network.

### Decisions — Monday 9 November, at the planning meeting

| # | Decision | Owner | If it goes the other way |
| --- | --- | --- | --- |
| D-1 | **Resolved: push.** The node publishes to Mosquitto. Pull was rejected because a server in EDUCloud has no route to a node on the campus Wi-Fi | Group | Settled. `DESIGN.md` sections 5 and 6.1 stand |
| D-2 | **Resolved: Fontys EDUCloud.** What is left is how many servers and external addresses the quota gives us | Joensley | Decides whether the nodes can reach the broker at all |
| D-3 | **20 ft or 40 ft containers, and six rooms or thirteen** | Group | At 1:25 a 40 ft container is 488 mm and does not fit a plate. The Blender model needs rebuilding either way |
| D-4 | **Camera: keep it.** Confirm the teachers accept the reduced privacy position in `ADVICE.md` | Group | If they refuse, the camera comes out of the hardware list this week, not in week 4 |

### Tests — before Friday

| # | Test | Owner | Fallback if it fails |
| --- | --- | --- | --- |
| T-1 | An ESP32 associates with the demo network and publishes to the broker, from the actual room | Josip + Joensley | Broker on a laptop or a Pi, chosen deliberately, not in week 6 |
| T-2 | DS18B20 against a chilled PLA wall shows at least 2 °C below room air | Josip | The damp model falls back to air dew point only, with the reason written down |
| T-3 | RC522 reads a tag through 1.6 mm PLA at 2 to 3 cm | Kaloyan | Reader moves into the corridor floor, or S7 is dropped with a reason |
| T-4 | Test coupon: corrugation depth, cable channel, sensor pocket tolerances | Kaloyan | Adjust the CAD before committing 60 printer-hours |

T-1 and T-2 can change the design rather than just fill it in. They are the two to do first.

### Build work, in parallel

| Who | Task | Done when |
| --- | --- | --- |
| Kaloyan | CAD the 20 ft container shell and one floor tile | Slices without supports, coupon tolerances applied |
| Josip | Firmware skeleton: sample every 2 s, publish every 10 s | Publishes to the contract from a bench ESP32 |
| Josip | Local lighting loop with the two-threshold hysteresis | Lamp does not oscillate under a dimmed desk lamp |
| Josip | Fake publisher that emits the real contract | Vivien and Joensley can build against it |
| Joensley | Mosquitto running, reachable, TLS deferred | `mosquitto_pub` from another machine lands |
| Joensley | Database schema from `DESIGN.md` 6.2 created | Tables exist, index on `reading(room_id, ts)` |
| Joensley | Ingest skeleton: subscribe, parse, insert | One hand-published message ends up as a row |
| Joensley + Adam | EDUCloud project requested, four servers up, two networks, addressing from `DESIGN.md` 7.1 | Ping works where it should, and only where it should |
| Vivien | Dashboard skeleton against the fake publisher | One room's live value renders |
| Adam | Threat model: asset list, mapped against OWASP Top 10 and OWASP IoT Top 10 | A table of which items apply and which do not |
| Andrei | Privacy position written: prototype processes no personal data, and what a real deployment needs | Half a page in the design document |
| Adam | `config.h` in `.gitignore`, `gitleaks` in CI | A planted test secret is caught |

**Friday 13 November review asks one question:** are all four decisions closed and all four tests run?
If not, sprint 3 is at risk and we say so on the spot rather than discovering it on 20 November.

---

## Sprint 3 — Mon 16 to Fri 20 November

**Theme: one room, end to end, for real.**

The gate is the first genuine reading travelling from a sensor in a printed room to the website. Not a
simulation, not the fake publisher. One room is enough; the second comes later.

| Who | Task | Requirement |
| --- | --- | --- |
| Kaloyan | Print the two instrumented room shells and the floor tiles they sit on | M1 |
| Kaloyan | Wire the LED lighting in room 1 | M2 |
| Kaloyan + Josip | Mount and wire BME280 and DS18B20 in room 1, Kapton not glue | M3, M4 |
| Josip | Reed switch on the room 1 door | M6 |
| Josip | Buffer and replay, 360-slot ring, with `dropped_count` | M8 |
| Josip | Timestamps at the moment of measurement, `ts_valid` flag when NTP never synced | M9 |
| Josip | INA219 on the 5 V rail, first measured power figure | S11 |
| Joensley | Ingest validates against the bands and stores real messages | M11, S4 |
| Joensley | Dew point, margin and risk level computed and stored | S2 |
| Vivien | Dashboard shows live values from the database, not the fake publisher | M13 |
| Adam | Rule table written, and the rules actually applied on the EDUCloud servers | M15 |
| Adam | The M16 demonstration works: website reachable, database server refused, denial logged | M16 |
| Adam | ModSecurity installed in detection-only mode | S13 |

### The gate — Thursday 19 November

> A sensor in a printed room produces a reading that appears on the website within 10 seconds.

Thursday, not Friday, so there is a day to fix it. If it has not happened by Thursday evening, that is
the single most important thing to put on the retrospective agenda.

### Retrospective — Friday 20 November

Mandated by the challenge after three weeks. Three questions, written down, not just discussed:

1. What went well and should carry into sprints 4 to 6?
2. What did not, and what is the specific change — not "communicate better", but which meeting, which
   artefact, which person?
3. Is the scope still right? The Won't list in `ANALYSIS.md` exists to be defended, and this is the
   moment to defend or revise it.

Write the outcome into this file as a new section. It is LO3 and LO4 evidence, and a retrospective
nobody recorded did not happen as far as assessment is concerned.

---

## Standing rules for every sprint

- **Get work validated weekly.** Evidence a teacher has not seen is not graded. Wednesday's check-in is
  the slot for it.
- **Every item has one named owner.** "The group" owns the four decisions and nothing else.
- **An item is done when its evidence exists**, not when the code runs. The `Evidence` field on the board
  holds the link.
- **Blocked items get said out loud on Wednesday**, not discovered on Friday.
