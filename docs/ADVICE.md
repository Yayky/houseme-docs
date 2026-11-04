# HouseMe! — Advice

**Recommendations on the choices the analysis left open, and the reasoning behind each one.**

|           |                                                                           |
| --------- | ------------------------------------------------------------------------- |
| Project   | HouseMe! — affordable smart housing from refurbished shipping containers |
| Challenge | Challenge 3, group challenge, PR.Student Housing BV case                  |
| Team      | Adam, Andrei, Joensley, Josip, Kaloyan, Vivien                            |
| Written   | 3 November 2026                                                           |
| Version   | 1.0                                                                       |

> The problem statement, requirements, architecture, quality criteria and risks are in the companion document, **`ANALYSIS.md`**. 
> Requirement IDs (M1, S2, C3, W4) refer to its section 6.

---

## 1. Decisions behind the scope

### 1.1 Scale and container size

**1:25, two rooms instrumented, plain shells printed last.**

At 1:25 a 20 ft container prints as **242 × 98 × 104 mm** — one per Bambu P1S plate with about 7 mm of
margin each side, and a room interior of roughly 239 × 94 × 100 mm after 1.6 mm walls. Every sensor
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

The model draws roughly **3–4 W** at peak. A 2 W panel makes about 300 mA at 6 V in full sun, 10–25 mA
behind classroom glass, and a couple of mA under ceiling LEDs. So the panels cannot run the building
live, and nothing in the design pretends they do — they trickle into the battery, and the battery runs
the building. With an INA219 on the rail we can state the model's actual draw rather than estimate it,
which turns problem A in ANALYSIS.md section 2 from an assertion into a measurement.

One warning for whoever collects parts: **TP4056 is the wrong charge module for a solar input.** It is
a constant-current USB charger — when the panel sags, it keeps demanding full current, the voltage
collapses, and it browns out and restarts in a loop. A CN3065 or CN3791 limits input current to what
the panel can actually deliver. If TP4056 is all Fontys stocks, we measure the brownout and report it.
A measured failure is still evidence.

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

| Control                                      | Tier             | Why                                                                                                                      |
| -------------------------------------------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Secrets kept out of the repository           | **Must**   | Free to do, and a credential in git history is the single most common real-world failure. Also unrecoverable once pushed |
| Authentication and authorisation on the API  | **Must**   | Without it the "which rooms are empty" feed is public. This is the control that actually protects residents              |
| Zone segmentation, internet / DMZ / internal | **Must**   | Already M14–M16. It is the project's clearest security story and it is demonstrable                                     |
| Default credentials changed on every device  | **Must**   | pfSense, broker and database all ship with known defaults. Free, and the first thing any attacker tries                  |
| TLS on the broker                            | **Should** | Correct, but it means certificate management on an ESP32, which is real work. Worth doing after the Musts hold           |
| HTTPS on the website                         | **Should** | C3 already. In a GNS3 environment a self-signed certificate is fine and the demo still makes the point                   |
| WAF in front of the web server               | **Should** | See below                                                                                                                |

### On pfSense and the WAF — they are different layers

Worth being precise about, because it is easy to claim a WAF and ship a packet filter. pfSense is a
network firewall: it filters by address, port and protocol, which is exactly what M15 and M16 need. It
does not inspect HTTP request bodies, so it cannot stop SQL injection or cross-site scripting.

A web application firewall is the layer that does. The usual pairing, and the one we recommend:

- **pfSense** at the perimeter and between the DMZ and the internal zone — the two firewalls already in
  the GNS3 design.
- **ModSecurity with the OWASP Core Rule Set**, running on the web server itself (Nginx or Apache), as
  the WAF. The CRS ships rules for the OWASP Top 10, so it connects directly to the threat research
  above. pfSense can also front it with HAProxy if they prefer it on the firewall rather than the host.

**Expect false positives.** The Core Rule Set in blocking mode will reject legitimate dashboard
requests until it is tuned. Run it in detection-only mode first, watch the log, then switch to blocking
once the dashboard is stable. Starting in blocking mode during integration week is how a working site
appears broken.

### Testing: scope and tools

"Have a user try different methods against the deployed website" is black-box testing, which is a fair
approach and produces a readable report. Two things still need writing down:

**Rules of engagement, in one paragraph.** Testing covers only our own deployed site and our own GNS3
environment. No Fontys infrastructure, no third-party service, no network we do not own. This is worth
writing even though everyone already agrees, because it is the kind of thing an assessor asks about
and a written answer is better than a remembered one.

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

| Criterion                                   | Target                                                            | How measured                                         |
| ------------------------------------------- | ----------------------------------------------------------------- | ---------------------------------------------------- |
| No secrets in the repository                | A secret scanner finds nothing in the full history                | `gitleaks detect` on the repo, output saved        |
| API rejects anonymous access                | Every endpoint returns 401 or 403 without credentials             | Enumerate endpoints, test each one, table of results |
| Zone isolation holds                        | The user PC reaches the website and is refused by the data server | Demonstrated live, both directions                   |
| Deployed ruleset matches the documented one | No difference between the rule table and the running config       | Export the pfSense config, diff against the table    |
| No default credentials anywhere             | pfSense, broker and database all have changed passwords           | Checklist, signed off                                |
| No High findings on the site                | OWASP ZAP baseline scan reports no High severity items            | Scan log with timestamp                              |
| WAF is tuned, not just installed            | The dashboard works with the Core Rule Set in blocking mode       | Click through every page with blocking on            |

### What they need from us, and when — our proposal

| From     | What                                                          | When   |
| -------- | ------------------------------------------------------------- | ------ |
| Josip    | Node list, topic namespace, and the credential model          | Week 2 |
| Josip    | A broker instance they can attack, separate from the demo one | Week 2 |
| Vivien   | The API endpoint list, before the API is finished             | Week 2 |
| Joensley | GNS3 topology and the current firewall rule table             | Week 2 |
| Everyone | A deployed site stable enough to scan                         | Week 4 |

---

## 3. Advice to Network & Cloud — Joensley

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
Vivien needs database credentials and network access, which is a question for Adam and Andrei.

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

**Our advice: the last one.** The dashboard is public, and a view selector shows what each role would
see. It costs nothing, it satisfies "no login" exactly, it gives both the resident and the operator
views Vivien described, and it is honest as long as the document says it demonstrates role-based views
rather than implementing them. The design document then states that a real deployment needs
authentication — which is also where the privacy position in section 2 lands.

**2. A public dashboard contradicts M18.** Adam's requirement is that every API endpoint rejects an
unauthenticated request. A dashboard with no login means the API has to serve anonymous reads. Both
cannot stand as written.

**Resolution: split the API.** Read-only sensor endpoints are public, because they expose readings
from a plastic model. Anything that writes, configures or administers requires authentication. M18 is
narrowed to that, which keeps it meaningful instead of quietly dropping it. The "which rooms are empty
is a burglary aid" argument from section 2 does not apply to a model, but it should still be written down
as the reason a real deployment would need authentication on reads too.

Worth noting that this does not weaken the project's main security demonstration at all. M16 — the
internet user PC reaches the website and is refused by the data server — is unaffected, and it is the
clearest security story we have.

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
