# HouseMe! — Advice

**Recommendations on the choices the analysis left open, and the reasoning behind each one.**

|           |                                                                           |
| --------- | ------------------------------------------------------------------------- |
| Project   | HouseMe! — affordable smart housing from refurbished shipping containers |
| Challenge | Challenge 3, group challenge, PR.Student Housing BV case                  |
| Team      | Adam, Andrei, Joensley, Josip, Kaloyan, Vivien                            |
| Written   | 3 November 2026, revised 6 November 2026                                  |
| Version   | 1.1 — adds 1.4 (EDUCloud) and 1.5 (push or pull)                         |

> The problem statement, requirements, architecture, quality criteria and risks are in the companion document, **`ANALYSIS.md`**.
> Requirement IDs (M1, S2, C3, W4) refer to its section 6.

---

## 1. Decisions behind the scope

### 1.1 Scale and container size

**1:25, two rooms instrumented, plain shells printed last.**

At 1:25 a 20 ft container prints as **242 × 98 × 104 mm** — one per Bambu P1S plate with about 7 mm of
margin each side, and a room interior of roughly 240 × 94 × 100 mm after 1.6 mm walls. Every sensor
fits comfortably; the RC522 at 60 × 39 mm is no longer a tight squeeze. A six-room building is about
293 × 581 mm in plan, so floors print as tiles.

The honest cost: roughly **1.2–1.5 kg of filament and 60–90 printer hours**, against about 600 g and
30 hours for the same building at 1:50. That is the price of a model that is pleasant to wire rather
than fiddly, and with only two rooms instrumented it is worth paying. Dropping wall thickness to
1.2 mm on the plain shells recovers a good part of it.

**Print order matters more than print quality.** Two instrumented rooms, then floor tiles, then the
common area, then the plain shells. The plain shells are cosmetic; if four are missing in week 6 the
demo still works.

### 1.2 Power: battery first, solar as the charger

**One battery in the service void powers the whole model. Solar panels on the container roofs charge
it. For the model the battery charges over USB.**

The model draws roughly **3–4 W** at peak. A 2 W panel makes about 300 mA at 6 V in full sun, less inside a classrooom
and a couple of mA under ceiling LEDs. So the panels cannot run the building live,
and nothing in the design pretends they do — they trickle into the battery, and the battery runs
the building. With an INA219 on the rail we can state the model's actual draw rather than estimate it,
which turns problem A in ANALYSIS.md section 2 from an assertion into a measurement.

### 1.3 Presence detection: a research question, not a feature

The wish is for a room to know that *the resident* is inside, driven by their own phone and a list of
trusted devices. **We do not promise this.** Recognising a phone by its Wi-Fi MAC no longer works
reliably: modern iOS and Android randomise MAC per network, so today's address may not be next week's.
Building on it produces a feature that demos once and then quietly stops.

| Approach                                     | Works?                                 | Cost      | Privacy exposure                      |
| -------------------------------------------- | -------------------------------------- | --------- | ------------------------------------- |
| Phone Wi-Fi MAC                              | Unreliable — randomisation            | €0       | Tracks a person's device              |
| BLE tag on a keyring                         | Reliable, but a tag is not a phone     | ~€5      | Tracks an object they chose to carry  |
| The RFID tag already in the BOM              | Reliable, but it is entry not presence | €0 extra | Logs entries, not continuous location |
| Wi-Fi association events at the access point | Workable, needs Joensley's layer       | €0       | Same exposure, moved to the network   |

**Advice: RC522 for authorised entry, the room's PIR for "somebody is here", and continuous identity
explicitly out of scope with the reasoning written down.** That combination already answers the real
question — a presence event in a room with no preceding authorised entry is the interesting event, and
it needs no phone at all.

This belongs to Adam and Andrei rather than to us. Device tracking inside a rented room is a privacy
decision before it is a technical one.

### 1.4 Where the servers run: EDUCloud, not GNS3

**All four servers move to Fontys EDUCloud. GNS3 comes out of the plan.**

The original plan emulated the whole server side in GNS3. The problem is simple: a GNS3 server is only
reachable from the laptop running the simulation. Vivien cannot build a website against a web server
she cannot open. An ESP32 cannot publish into a simulation — it has no way in. Adam and Andrei would be
testing a model of a system rather than the system. Four of the six of us would be blocked on one
person's laptop being switched on.

EDUCloud gives us real virtual servers that we install and administer ourselves, reachable from the
Fontys network and over the school VPN. Everyone can work against the same thing at the same time.

**The network part of the project survives the change intact, which is the point worth making to an
assessor.** M14–M16 were never about GNS3 specifically; they were about separate zones and a written
rule set that stops the website reaching the building data. EDUCloud does that with separate networks
and rules on what may talk to what. The difference is that we can now *try* the thing we claim is
blocked, from a real machine, instead of demonstrating it inside an emulator.

Two honest costs:

- **Not reachable from the open internet.** W2 is unchanged — no public IP. The "random internet user"
  in M16 becomes a laptop on the school VPN that is deliberately not on our admin allowlist. That is a
  weaker story than a real stranger on the internet, and the document should say so rather than imply
  otherwise.
- **The sensor nodes are outside.** They sit on the campus Wi-Fi, not inside EDUCloud, so the hop from
  node to broker crosses a network we do not control. Whether that works is now the single biggest
  technical unknown in the project — risk 1 in `ANALYSIS.md` section 11, and a week-2 test.

**Fallback if the nodes cannot reach EDUCloud, decided now rather than in week 6:** run a small
Mosquitto on a laptop or a Pi next to the model and have it forward everything up to the EDUCloud
broker. Mosquitto does this out of the box, the firmware does not change at all, and the dashboard
never knows the difference. It is one config file, and having it written down means a failed week-2
test costs an afternoon instead of a redesign.

### 1.5 Our own DNS server is worth the extra machine

Joensley's list includes a DNS server, and it earns its place for a reason that is easy to state: the
broker address is compiled into the firmware. Address by IP, and one EDUCloud change means reflashing
three ESP32s by hand. Address by name, and it is one DNS record.

It also gives the website, the API and the broker names a human can read, which is what makes the
whole thing look like a system rather than a collection of addresses. And it is a service of our own
that everything else depends on — a better demonstration of Joensley's topic than another VM running
somebody else's software.

One thing to get right: the nodes have to use our DNS server, or the names will not resolve for them.
If the campus Wi-Fi hands out its own resolver and will not accept ours, the firmware falls back to the
broker's address with the name written next to it in a comment. Worth testing in the same week-2 test
as reachability.

### 1.6 Push, not pull — decided 6 November

The team document had the data server polling each ESP32. Everything else assumes the node publishes to
Mosquitto. **The group settled it on push.** The reasons, strongest first:

**1. Pull cannot work now that the servers are in EDUCloud.** To poll a node, the server has to open a
connection *to* that node. The nodes sit on the campus Wi-Fi with addresses EDUCloud cannot route to,
behind network equipment we do not administer and cannot put a port forward on. There is nothing for
the server to connect to. This is not "pull costs more" — it is "pull has no path".

**2. A server cannot poll Mosquitto.** MQTT is publish/subscribe: a publisher pushes, subscribers
receive. Choosing pull means removing the broker, and the broker is the centre of Joensley's work on
this project.

**3. Buffer and replay only exist under push.** M8 says a node holds an hour of readings through a
Wi-Fi drop and replays them with their original timestamps. That works because the node decides when
to send its backlog. Under pull, whatever happened during the outage is simply gone — nobody was asking
at the time, and by the time anybody asks again the moment has passed.

**4. It costs nothing in responsiveness.** Lighting is decided on the node and never involves the
network (D2 in `DESIGN.md`), so nothing a resident can see waits on a publish either way.

Pull's one genuine advantage is that the server controls the cadence. At a fixed 10-second interval
that is worth nothing.

**Worth writing down as considered and rejected, not just left out.** A requirement dropped with a
stated reason is better evidence than one that quietly disappears, and "we understood why the other
option fails" is the part an assessor is actually looking for.

### 1.7 Two materials lists: the building and the model

The sensor list was doing two jobs at once — specifying a real container building and specifying a
plastic model — and the two do not want the same parts. `ANALYSIS.md` 6.2 now splits them. The three
changes that came out of it, and the reasoning:

**Surface temperature moves from the wall to the floor.** In a real container the cold steel wall is
exactly where condensation forms, so that is where the sensor belongs. At 1:25 the wall is 1.6 mm of
PLA with warm room air on both sides — a reasonable insulator with nothing cold behind it. A reading
from it would be a number we could plot and could not defend. The floor sits against the service void,
which is a different thermal mass, so it has a gradient that actually exists. It also gives the metric
a purpose of its own: floor heating is a sensible thing for a container building to have, and knowing
the slab temperature is how you run it.

This does **not** weaken S2. The dew-point calculation is unchanged and the comparison is still
surface-against-dew-point; only the surface is different, and the model still demonstrates the method.
What we must not do is call the model's number a wall temperature. Open item 4 in the design document
asked whether a PLA wall shows a usable gradient — this answers it in advance with "no", which is
better than discovering it in week 5.

**One keycard reader, at the front door.** The RC522 board is 60 × 39 mm. A room's end wall at 1:25 is
98 mm wide and 104 mm tall, so a reader per room door would be the largest object in the room and would
not fit behind the wall at all. One at the front door is also the better story: it is the boundary that
matters, and it is the one place a real building would definitely have one.

**No doors, and an LED pair instead.** Printing a hinged leaf, a latch, and something to drive it is a
mechanism project. It would eat Kaloyan's CAD time, and none of it is Intelligent Technologies. What we
actually want to show is that the system **knows and decides** — the scan is accepted, the door is
released, a timer runs, the door closes. That is a state machine, and a green and a red LED show a state
machine perfectly well: green for open or opening, red for closing. Honest, cheap, and it is the logic
rather than the hardware that is being assessed.

W11 and W12 record both of these as deliberately out of scope rather than unfinished, which is the
difference between a decision and a gap.

---

---

## 2. Advice to Cyber Security — Adam and Andrei

### Threat model: which sources to research against

"Research the relevant threats" is the right instinct for a first-year project — a formal STRIDE pass
on six components produces a lot of paper and little insight. But it needs a named starting point, or
the research has no boundary. For this stack there are two obvious ones, and between them they cover
the whole system:

- **OWASP Top 10** for the website, the API and the dashboard.
- **OWASP IoT Top 10** for the ESP32 nodes and the broker — it covers weak default credentials,
  insecure network services, lack of transport encryption, and insecure firmware update, which is
  exactly the list that applies to a sensor node.

Using those two as the frame turns "we researched threats" into "we worked through two published
threat lists and wrote down which items apply to us and which do not". The second is assessable. The
first is not.

### Must and Should, filled in by us

They accepted all four controls but did not tier them, so here is the split, with reasoning:

| Control                                     | Tier             | Why                                                                                                                       |
| ------------------------------------------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Secrets kept out of the repository          | **Must**   | Free to do, and a credential in git history is the single most common real-world failure. Also unrecoverable once pushed  |
| Authentication and authorisation on the API | **Must**   | Without it the "which rooms are empty" feed is public. This is the control that actually protects residents               |
| Separate networks, public-facing / internal | **Must**   | Already M14–M16. It is the project's clearest security story and it is demonstrable                                      |
| Default credentials changed on every device | **Must**   | The servers, the broker and the database all ship with known defaults. Free, and the first thing any attacker tries       |
| TLS on the broker                           | **Should** | Correct, but it means certificate management on an ESP32, which is real work. Worth doing after the Musts hold            |
| HTTPS on the website                        | **Should** | C3 already. On EDUCloud a self-signed certificate is fine, since the site is not public — the demo still makes the point |
| WAF in front of the web server              | **Should** | See below                                                                                                                 |

### On the firewall and the WAF — they are different layers

Worth being precise about, because it is easy to claim a WAF and ship a packet filter.

**The first layer is the network filter.** On EDUCloud this is the rules attached to each server saying
which addresses and ports may reach it, plus a firewall on the server itself. It filters by address,
port and protocol, which is exactly what M15 and M16 need. It does not read HTTP request bodies, so it
cannot stop SQL injection or cross-site scripting.

Doing this in EDUCloud rather than on a pfSense box is, if anything, closer to how real hosting works.
If the group wants pfSense on the CV, a pfSense VM can still sit between two EDUCloud networks as the
router — but it is extra work for the same requirement, so it belongs in Could, not Must. Our advice
is EDUCloud rules plus a host firewall, with the full table written down the way a pfSense ruleset
would have been. The written rule table is the assessed artefact, not the brand of firewall.

**The second layer is the web application firewall**, and that is the one that reads request bodies.
The usual pairing, and the one we recommend:

- **EDUCloud network rules plus `nftables` or `ufw` on each server**, default deny, as the packet
  filter between the four servers.
- **ModSecurity with the OWASP Core Rule Set**, running on the web server itself (Nginx or Apache), as
  the WAF. The CRS ships rules for the OWASP Top 10, so it connects directly to the threat research
  above.

**Expect false positives.** The Core Rule Set in blocking mode will reject legitimate dashboard
requests until it is tuned. Run it in detection-only mode first, watch the log, then switch to blocking
once the dashboard is stable. Starting in blocking mode during integration week is how a working site
appears broken.

### Testing: scope and tools

"Have a user try different methods against the deployed website" is black-box testing, which is a fair
approach and produces a readable report. Two things still need writing down:

**Rules of engagement, in one paragraph.** Testing covers only our own site and our own four EDUCloud
servers. No other EDUCloud project, no Fontys infrastructure outside our own servers, no third-party
service, no network we do not own. This matters more now than it did under GNS3: a simulation on a
laptop has no neighbours, and EDUCloud does. Scanning a subnet rather than a named host is the one
mistake that turns a good report into a conversation with the service desk, so the rule table lists
our own addresses explicitly and nothing is pointed at a range.

**Tools, so the report says what was actually run:** OWASP ZAP for an automated baseline scan, Burp
Suite Community for manual request tampering, nmap for the port and service surface, and sqlmap only
against our own database-backed endpoints. A scan log with timestamps is itself evidence.

### The camera: keeping it and cutting the privacy work is defensible, but only for one reason

The answer "cut the privacy work" reads as: keep the camera, drop the GDPR workstream. **That
combination needs its reasoning written down, because on the face of it, keeping a camera pointed at
an entrance while explicitly skipping the privacy analysis is the thing an assessor will go straight
for** — especially with Cyber Security as a focus topic.

There is a good reason available, and it is specific to this project: **the camera films a 1:25 plastic
model. No identifiable person appears in the footage, so no personal data is processed, so there is no
DPIA to do.** That is a complete and honest answer. What it is not is a general position, and the
document should say so.

Our advice, which costs about half a page rather than a workstream:

1. State in the design document that the prototype processes no personal data, and why.
2. State what *would* be required in a real deployment — lawful basis, retention period, who may view
   footage, signage at the entrance, and a DPIA — without doing any of it.
3. Keep the technical controls regardless: the camera stream still needs authentication, because an
   unauthenticated stream is a vulnerability whether or not it films anyone.

That way the privacy question is answered rather than skipped, and the group still spends its time on
firewalls and testing. If the teachers push back in week 1, the camera comes out — which is why open
item 4 stays open until someone asks them.

### Device-based presence: moved to future work

Accepted. C7 is withdrawn from Could and becomes **W8, future expansion**, with the comparison in
section 1.3 kept as the reasoning for why. A requirement dropped with a written reason is better
evidence than one quietly left unfinished.

### Proposed quality criteria — ours, for them to accept or replace

| Criterion                                   | Target                                                                      | How measured                                                               |
| ------------------------------------------- | --------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| No secrets in the repository                | A secret scanner finds nothing in the full history                          | `gitleaks detect` on the repo, output saved                              |
| API rejects anonymous access                | Every endpoint returns 401 or 403 without credentials                       | Enumerate endpoints, test each one, table of results                       |
| Network isolation holds                     | An outside laptop reaches the website and is refused by the database server | Demonstrated live, both directions                                         |
| Deployed ruleset matches the documented one | No difference between the rule table and what the servers enforce           | Export the EDUCloud rules and `nft list ruleset`, diff against the table |
| No default credentials anywhere             | Every server, the broker and the database have changed passwords            | Checklist, signed off                                                      |
| No High findings on the site                | OWASP ZAP baseline scan reports no High severity items                      | Scan log with timestamp                                                    |
| WAF is tuned, not just installed            | The dashboard works with the Core Rule Set in blocking mode                 | Click through every page with blocking on                                  |

### What they need from us, and when — our proposal

| From     | What                                                          | When   |
| -------- | ------------------------------------------------------------- | ------ |
| Josip    | Node list, topic namespace, and the credential model          | Week 2 |
| Josip    | A broker instance they can attack, separate from the demo one | Week 2 |
| Vivien   | The API endpoint list, before the API is finished             | Week 2 |
| Joensley | The EDUCloud network diagram and the current rule table       | Week 2 |
| Everyone | A deployed site stable enough to scan                         | Week 4 |

---

## 3. Advice to Network & Cloud — Joensley

### Which server gets what

Four servers, and the split that follows from who needs to reach what:

| Server          | Runs                                                 | Why not somewhere else                                                                               |
| --------------- | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Web             | Nginx, the public site, the admin dashboard, the API | The only server anything outside the project talks to. Keeping it alone is what makes M16 meaningful |
| Broker + ingest | Mosquitto and the service that validates and stores  | They talk constantly and only to each other. Two servers for one conversation buys nothing           |
| Database        | The relational database                              | The one thing both the web server and the ingest service need, and the one thing an attacker wants   |
| DNS             | Our own zone                                         | Small, and everything depends on it, so it should not share a reboot with anything else              |

Putting the broker and the ingest service together is the one place we would merge rather than split.
If EDUCloud turns out to be stingier than expected, the next merge is DNS onto the broker server — not
the database onto the web server, which would undo M16.

**Two credentials, not one.** The ingest service writes to the database and the API only reads from it.
Give them separate database users with separate rights. It costs two `GRANT` statements and it means a
hole in Vivien's API cannot be used to write rows, which is the difference between a leak and a
takeover. This is also the cleanest answer to "Vivien needs database access" below.

**What 10 s costs.** Six messages a minute per node is 8,640 readings per node per day, roughly 26,000
a day across three nodes, about 180,000 rows over the one-week window. Tens of megabytes. Relational is
comfortably right at this volume, and now we can say *why* rather than leaving it as taste.

**Buffering needs a depth or it is unbounded.** An ESP32 has about 320 KB of usable RAM. At 10 s and
~20 bytes a record: one hour is 7 KB, six hours 43 KB, twenty-four hours 173 KB. **We propose a
one-hour RAM ring buffer**, oldest discarded first, with MQTT QoS 1 and a persistent session so the
protocol handles short drops. An hour covers any realistic interruption in a six-week demo. Longer
needs LittleFS or an SD card, which costs a Should elsewhere.

**Replay forces a clock decision.** For replayed readings, `ts` must be the moment of measurement. NTP
at boot covers it unless the node reboots mid-outage, in which case it has no idea what time it is.
Either a DS3231 RTC (~€3) or server-side reconciliation against arrival time. Ours to decide in week 2.

**The database schema now has no single owner.** The path is MQTT → ingest → database (Joensley) →
REST API (Vivien) → website (Vivien), so Vivien's API reads Joensley's database directly. Shared
ownership of an interface is how a week gets lost. **Advice: the schema belongs to Joensley, written
down in week 1 and changed deliberately, the same way we treat the message contract.** It also means
Vivien needs database credentials and network access — answered by the read-only database user above,
and by one rule allowing the web server to reach the database server and nothing else to.

**One thing to decide early, because it is annoying late: who administers what.** Four servers means
four sets of updates, four sets of logs and four chances for a wrong password. Write down which of our
laptops is the management machine, allow SSH from that one place, and keep the server passwords
somewhere the group can get at them that is not the repository. That last part is M17, and four servers
is four times the opportunity to break it.

---

## 4. Advice to Interactive Media — Vivien

### Three of these answers need a second pass

**1. "No login" and "a resident sees their own house data" cannot both be true.** Without some form of
access control the site cannot tell a resident from an operator from a passer-by. One of the two has
to give.

The good news is that at model scale this is cheap to resolve, because there is no real resident and
no real data to protect — the building is plastic. Four ways out:

| Option                                                                 | Satisfies "no login"?       | Gives per-resident view? | Honest?                                     |
| ---------------------------------------------------------------------- | --------------------------- | ------------------------ | ------------------------------------------- |
| Everything public, one dashboard, all rooms                            | Yes                         | No                       | Yes                                         |
| Unguessable per-room URL with a random key                             | Yes, literally              | Yes                      | Only if labelled as not real access control |
| One shared password on the operator view                               | Mostly — not user accounts | Yes                      | Yes                                         |
| Public dashboard with a "view as resident / view as operator" selector | Yes                         | Yes, as a demonstration  | Yes, if labelled a demonstration            |

**Our advice, revised 6 November: option three, now that there is an admin dashboard.** The group's
server list has a separate management dashboard on it, and that changes the answer. A view selector
pretending to be two roles is no longer the best we can do — we can simply have two places:

- **The public site and dashboard**, open to anyone who can reach it. It shows the building, the rooms
  and their data. No login, exactly as Vivien asked.
- **The admin dashboard**, behind **one shared operator password** — HTTP basic authentication over
  HTTPS is enough. It shows every room at once, damp flags first, and which nodes are offline.

One shared password is not user accounts, so W9 still holds as written: nobody registers, nothing about
a person is stored, and there is no account database to leak. What it does give us is a real access
boundary instead of a demonstrated one, which is a better answer to Adam's M18 and a thing Adam and
Andrei can actually test — a request to the admin dashboard without the password must come back 401,
and that is a line in a test report.

The design document still has to say what a real deployment would need: per-resident accounts, so a
resident sees their own room and not their neighbour's. We are not building that, and saying why is
worth more than pretending otherwise.

**2. A public dashboard contradicts M18.** Adam's requirement is that every API endpoint rejects an
unauthenticated request. A dashboard with no login means the API has to serve anonymous reads. Both
cannot stand as written.

**Resolution: split the API.** Read-only sensor endpoints are public, because they expose readings
from a plastic model. Anything that writes, configures or administers requires authentication. M18 is
narrowed to that, which keeps it meaningful instead of quietly dropping it. The "which rooms are empty
is a burglary aid" argument from section 2 does not apply to a model, but it should still be written down
as the reason a real deployment would need authentication on reads too.

Worth noting that this does not weaken the project's main security demonstration at all. M16 — the
outside laptop reaches the website and is refused by the database server — is unaffected, and it is
the clearest security story we have. The admin dashboard adds a second, smaller one.

**3. Polling every second is ten times faster than the data changes.** Nodes publish every 10 s, so ten
of every eleven responses would be identical. One request per second per open browser tab is also
86,400 requests a day per tab against a student VM, for no extra information.

**Our advice: poll every 5 s**, which is fast enough to feel live and still catches a new reading
within half a publish interval. If Vivien wants genuinely live updating, websockets cost one dependency
and remove the polling question entirely — but that is a framework decision, so it belongs with the
stack choice rather than being forced now. Either way, an `ETag` or `Last-Modified` header on the
readings endpoint makes repeat polls cheap.

### "Living costs" and "environmental friendliness" are derived, not measured

Neither is a sensor reading, so both need a written formula and stated assumptions. That is a good
thing — it is exactly the kind of artefact LO2 asks for — but it has to be written rather than
implied.

| Metric                     | What it can honestly be built from                                                                                                               | Assumption that must be stated                                                                                                |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| Living costs               | Measured current from the INA219 → power → energy over time → multiplied by a tariff                                                          | The model's own draw is not a building's heating bill. Either present it as the model's cost, or scale it and say exactly how |
| Environmental friendliness | **Measured kWh with occupancy-driven lighting, against a baseline of the lights left on.** A real before-and-after we can run on the model | Baseline period length, and that lighting is only part of a building's footprint                                              |

The second one is the stronger of the two, because it is a measurement rather than a conversion, and it
evidences problem A in ANALYSIS.md section 2 directly: we can state how much of the day the shared space is empty
and what leaving the lights on through that costs.

**One question back to Vivien:** she named only those two graph families, and neither covers
temperature, humidity or the damp risk — which is the most valuable output the hardware produces and
the whole of problem B. Our assumption is that climate shows as live values and a damp flag on the
operator view, with the two named graph families as the charts. Confirm or correct.

### Proposed usability criteria — ours, for her to accept or replace

"Accessible, easy to navigate, easy to read" is the right intent; these make it checkable.

| Criterion                 | Target                                                      | How measured                                                                   |
| ------------------------- | ----------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Readable contrast         | Text meets WCAG 2.1 AA, 4.5:1 for body text                 | Automated contrast check, plus a Lighthouse accessibility score of 90 or above |
| Keyboard navigable        | Every page and control reachable without a mouse            | Tab through the whole site once, recorded                                      |
| Shallow navigation        | Any page reachable in two clicks from the landing page      | Click-path map                                                                 |
| Legible on a phone        | No horizontal scrolling at 320 px width                     | Browser device emulation                                                       |
| Understandable unprompted | Two peers find the data for one room without being told how | Watch them try, do not help                                                    |
