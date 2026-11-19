# HouseMe! — Product flow

One flow per part of the system. Requirement IDs refer to `ANALYSIS.md` section 6, design sections to
`DESIGN.md`.

The diagrams describe the **intended** product as designed on 4 November 2026. Nothing is built yet, so
every box is planned behaviour, not observed behaviour. When the firmware exists, the flows that turn
out to be wrong get corrected here rather than quietly dropped.

---

## 1. End to end: one reading, sensor to screen

The whole system in one path. Everything after this is a zoom into one box.

```mermaid
flowchart TD
    S([Sensor in a room]) --> Read[Node reads BME280 and DS18B20<br/>every 2 s, averaged]
    Read --> Name[Resolve broker.houseme.local<br/>via our own DNS server]
    Name --> Pub{Broker reachable?}
    Pub -->|No| Buf[Hold in the 360-slot ring buffer<br/>lighting keeps working locally]
    Buf --> Pub
    Pub -->|Yes| Send[Publish to houseme/blockA/room/climate<br/>QoS 1, every 10 s]
    Send --> Broker[Mosquitto broker<br/>EDUCloud, front network]
    Broker --> Ingest[Ingest service]
    Ingest --> Valid{Reading inside its plausible band?}
    Valid -->|No| Err[Write to ingest_error<br/>field omitted, never substituted]
    Valid -->|Yes| Store[Insert into reading table]
    Store --> Derive[Compute dew point and risk level<br/>update the occupancy profile]
    Derive --> DB[(Relational database<br/>7-day retention)]
    DB --> API[REST API on the web server<br/>public read, read-only database user]
    API --> Dash[Dashboard polls every 5 s<br/>with ETag]
    Dash --> User([Visitor sees the room])
    Err --> DB
```

---

## 2. Node firmware — Kaloyan and Josip

### 2.1 States

`LOCAL_CONTROL` is not a state. It runs in every state, including when boot fails, so the lights work
even if the network never comes up. That is design decision D2.

```mermaid
stateDiagram-v2
    [*] --> BOOT
    BOOT --> WIFI: hardware ok
    BOOT --> LOCAL_ONLY: no network configured
    WIFI --> NTP: associated
    WIFI --> WIFI: retry, backoff 5 s to 60 s
    NTP --> RUN: time valid
    NTP --> RUN: no NTP after 30 s<br/>ts_valid stays false
    RUN --> BUFFER: publish failed
    BUFFER --> DRAIN: reconnected
    DRAIN --> RUN: buffer empty
    DRAIN --> BUFFER: publish failed again
    RUN --> WIFI: connection lost
    LOCAL_ONLY --> LOCAL_ONLY: lighting only, no telemetry
    note right of LOCAL_ONLY
        Lighting runs here too.
        A node with no network
        is still a working light switch.
    end note
```

### 2.2 The 10-second publish cycle

```mermaid
flowchart TD
    Tick([Publish timer fires<br/>10 s plus 0 to 900 ms jitter]) --> Avg[Average the climate samples<br/>taken every 2 s since last publish]
    Avg --> Band{Every value inside its accept band?}
    Band -->|No| Flag[Omit the bad field<br/>set the sensor fault bit]
    Band -->|Yes| Build
    Flag --> Build[Build the JSON message<br/>ts is the moment of measurement]
    Build --> Time{NTP ever synced?}
    Time -->|No| Mark[Set ts_valid false<br/>server will stamp arrival]
    Time -->|Yes| Try
    Mark --> Try{Publish succeeds?}
    Try -->|Yes| Done([Message on the broker])
    Try -->|No| Store[Append to the ring buffer]
    Store --> Full{Buffer already full?}
    Full -->|Yes| Drop[Overwrite the oldest slot<br/>increment dropped_count]
    Full -->|No| Wait
    Drop --> Wait([Wait for the next tick])
```

Jitter exists so four nodes on a 10 s timer do not all hit the broker in the same millisecond.

### 2.3 Lighting decision, every 200 ms

Two thresholds, not one. A single threshold at 150 lux makes the lamp oscillate at dusk, because
switching it on raises the measured lux past its own trigger.

```mermaid
flowchart TD
    Loop([Every 200 ms]) --> M{Motion detected now?}
    M -->|Yes| Reset[Reset the hold timer]
    Reset --> Dark{Lux below 150?}
    Dark -->|Yes| On[Lamp on<br/>duty = clamp of 100 minus lux/3<br/>between 30 and 100 percent]
    Dark -->|No| Bright{Lux above 250?}
    Bright -->|Yes| Off[Lamp off<br/>daylight is enough]
    Bright -->|No| Hold[Leave the lamp as it is<br/>inside the hysteresis gap]
    M -->|No| Timer{Hold timer expired?}
    Timer -->|No| Hold
    Timer -->|Yes| Off
    On --> Loop
    Off --> Loop
    Hold --> Loop
```

Hold is 120 s in the design and **20 s in demo mode**, so a visitor sees the room go dark without
standing there for two minutes.

### 2.4 Wi-Fi drops, then comes back

This is M8 and M9 together, and it is the flow most likely to be wrong in a way nobody notices.

```mermaid
flowchart TD
    Cut([Wi-Fi drops]) --> Keep[Lighting carries on<br/>nothing visible in the room]
    Keep --> Fill[Each reading goes to the ring buffer<br/>with its own measurement timestamp]
    Fill --> Cap{More than 360 readings buffered?}
    Cap -->|Yes| Oldest[Oldest slot overwritten<br/>dropped_count plus one]
    Cap -->|No| Fill
    Oldest --> Fill
    Fill --> Back{Connection restored?}
    Back -->|No| Fill
    Back -->|Yes| Drain[Drain oldest first<br/>up to 20 messages per second]
    Drain --> Mark[Each replayed message carries<br/>replayed true and its original ts]
    Mark --> First[First message also carries dropped_count]
    First --> Empty{Buffer empty?}
    Empty -->|No| Drain
    Empty -->|Yes| Normal([Back to the 10 s cycle])
```

The thing to get right: `ts` is when the reading was *taken*. If it were the moment of sending, an hour
of buffered data would land looking like it all happened in one second, and the damp model would see a
flat line.

---

## 3. Data — Joensley

### 3.1 Ingest and validation

```mermaid
flowchart TD
    Msg([Message arrives on the broker]) --> Parse{Valid JSON and known topic?}
    Parse -->|No| Rej[Write to ingest_error with the raw payload]
    Parse -->|Yes| Room{Room id exists in the room table?}
    Room -->|No| Rej
    Room -->|Yes| TS{ts_valid true?}
    TS -->|No| Stamp[Use received_at as the time<br/>mark the row ts_valid false]
    TS -->|Yes| Range
    Stamp --> Range{Values inside their bands?}
    Range -->|No| Partial[Store the fields that passed<br/>log the rest to ingest_error]
    Range -->|Yes| Insert[Insert into reading]
    Partial --> Insert
    Insert --> Risk[Compute dew point and margin<br/>insert into risk]
    Risk --> Occ{Motion message?}
    Occ -->|Yes| Profile[Update the hour-of-week bucket<br/>EWMA, alpha 0.2]
    Occ -->|No| Done
    Profile --> Done([Row visible to the API])
    Rej --> Done
```

A partially valid message is stored partially. Dropping the whole reading because the pressure sensor
hiccuped would lose good temperature data for no reason.

### 3.2 Condensation risk level

The decision that turns two numbers into something an operator acts on, from `DESIGN.md` 6.3.

```mermaid
flowchart TD
    In([temp_c, rh_pct, surface_c]) --> Have{All three present?}
    Have -->|No| None[level = unknown<br/>no risk row written]
    Have -->|Yes| Gamma[gamma = ln of rh/100<br/>plus 17.62 times T over 243.12 plus T]
    Gamma --> Td[dew point = 243.12 times gamma<br/>over 17.62 minus gamma]
    Td --> Margin[margin = surface_c minus dew point]
    Margin --> B1{margin above 3.0 C?}
    B1 -->|Yes| OK[level = ok]
    B1 -->|No| B2{margin above 1.0 C?}
    B2 -->|Yes| Watch[level = watch<br/>trending the wrong way]
    B2 -->|No| B3{margin above 0 C?}
    B3 -->|Yes| Risk[level = risk<br/>condensation imminent]
    B3 -->|No| Cond[level = condensing<br/>water is forming now]
    OK --> Store([Insert into risk table])
    Watch --> Store
    Risk --> Store
    Cond --> Store
```

### 3.3 Data lifecycle

```mermaid
flowchart LR
    P[Published] --> S[Stored in reading]
    S --> D[Derived into risk<br/>and occupancy_profile]
    D --> V[Served by the API]
    V --> X{Older than 7 days?}
    X -->|No| V
    X -->|Yes| Del[Daily job deletes the raw row]
    Del --> Keep[occupancy_profile survives<br/>it is the aggregate]
```

Raw readings expire. The occupancy profile does not, because it is the only thing in the system that
improves with time.

---

## 4. Network and security — Joensley, Adam, Andrei

### 4.1 Request path, allowed and denied

M16 in one picture. The deny branches are the thing we have to *show*, not assert — and since the
servers are real EDUCloud machines now, showing it means a real laptop failing to connect.

```mermaid
flowchart TD
    U([Outside laptop<br/>on the school VPN]) --> DNS[Ask our DNS server<br/>for www.houseme.local]
    DNS --> Choice{What is it asking for?}
    Choice -->|Public site, port 443| Rule1[Rule R1 allows it]
    Choice -->|Admin dashboard| Rule2[Rule R2 allows it<br/>to the web server]
    Choice -->|Database, port 5432| Rule8[Rule R8<br/>explicit deny, logged]
    Choice -->|SSH, port 22| Rule7[Rule R7<br/>not the management laptop]
    Rule8 --> Deny[Refused<br/>never reaches the data network]
    Rule7 --> Deny
    Deny --> Show([Shown live in the log])
    Rule2 --> Pass{Operator password?}
    Pass -->|No| R401[401 refused]
    Pass -->|Yes| Web
    Rule1 --> WAF[ModSecurity, OWASP Core Rule Set]
    WAF --> Clean{Matches an attack rule?}
    Clean -->|Yes| Block[Blocked and logged<br/>detection-only until tuned]
    Clean -->|No| Web[Web server<br/>Nginx and the REST API]
    Web --> Auth{Does it write or administer?}
    Auth -->|Yes| Cred{Authenticated?}
    Cred -->|No| R401
    Cred -->|Yes| Admin[Admin action<br/>its own database user]
    Auth -->|No| RO[Read-only database user<br/>rule R5]
    RO --> DB[(Database server<br/>data network)]
    Admin --> DB
    DB --> Resp([Response])
```

The nodes take a different path into the same system: campus Wi-Fi to the broker on port 8883, rule R3,
and nothing else. Rule R9 denies the broker server any route to the web server, so a compromised node
cannot turn into a compromised website.

### 4.2 Security testing loop

Adam and Andrei's working cycle. Scope is our own site and our own four EDUCloud servers, named by
address in the rules of engagement — nothing else, and no scanning of ranges. EDUCloud has neighbours;
a laptop running GNS3 did not.

```mermaid
flowchart TD
    Start([Pick a threat from<br/>OWASP Top 10 or OWASP IoT Top 10]) --> Apply{Does it apply to our system?}
    Apply -->|No| Write[Write down why not<br/>this is also evidence]
    Apply -->|Yes| Tool[Choose the tool<br/>ZAP, Burp, nmap or sqlmap]
    Tool --> Run[Run it against our own target<br/>log with timestamps]
    Run --> Found{Did it get through?}
    Found -->|No| Write
    Found -->|Yes| Sev[Record severity and the exact request]
    Sev --> Fix[Hand it to the owning discipline<br/>firmware, cloud or web]
    Fix --> Retest[Retest after the fix]
    Retest --> Found
    Write --> Next([Next threat])
```

A threat ruled out with a written reason counts as much as one found and fixed. That is the part
students usually skip.

---

## 5. Website — Vivien

Two destinations rather than one page with a role switch. The public site has no login at all; the admin
dashboard is behind one shared operator password. Nobody has an account either way.

```mermaid
flowchart TD
    V([Visitor opens the site]) --> Home[Home: what HouseMe! is]
    Home --> Pick{What do they want?}
    Pick -->|How it works| About[About the data<br/>shows both derived formulas]
    Pick -->|See the building| Dash[Public dashboard<br/>all rooms, climate, the two graph families]
    Pick -->|Manage the building| AdminURL[Open /admin]
    AdminURL --> Pass{Operator password?}
    Pass -->|No| R401[401 refused<br/>no hint about what is behind it]
    Pass -->|Yes| All[Admin dashboard<br/>damp flags first, node status, ingest errors]
    Dash --> Click[Click a room]
    All --> Click
    Click --> One[Room detail<br/>climate now, damp level, door state, 24 h chart]
    One --> Poll[Poll every 5 s with ETag]
    All --> Poll
    Poll --> Fresh{New reading?}
    Fresh -->|No| Poll
    Fresh -->|Yes| Update[Update values and chart]
    Update --> Poll
    All --> Offline{Any node offline?}
    Offline -->|Yes| Grey[Grey that room out<br/>never show a stale value as current]
    Offline -->|No| All
```

The grey-out matters. A dashboard that keeps showing the last known temperature as if it were live is
worse than one that admits it does not know.

The 401 matters for a different reason: it is the one access boundary in the project that an attacker
meets, so it is the one Adam and Andrei can put a test result against.

---

## 6. Building the model — Kaloyan and Josip

Not a runtime flow, but it is the one with a deadline attached.

```mermaid
flowchart TD
    CAD([CAD the container and floor tiles]) --> Test[Print one test coupon<br/>corrugation, cable channel, sensor pocket]
    Test --> Fit{Tolerances correct?}
    Fit -->|No| CAD
    Fit -->|Yes| RFID[Test RC522 through 1.6 mm PLA]
    RFID --> Range{Reads a tag at 2 to 3 cm?}
    Range -->|No| Move[Move the reader into the room floor<br/>or drop S7 and say why]
    Range -->|Yes| P1
    Move --> P1[Print the two instrumented rooms]
    P1 --> P2[Print the floor tiles]
    P2 --> P3[Print the common area]
    P3 --> Wire[Wire the four ESP32 boards in the service void<br/>bench-tested first, continuity checked with a multimeter]
    Wire --> Therm[DS18B20 against a chilled wall<br/>does PLA show a gradient?]
    Therm --> Grad{At least 2 C below room air?}
    Grad -->|No| Fallback[Damp model falls back to air dew point<br/>document the reason]
    Grad -->|Yes| Live
    Fallback --> Live[First real reading to the website]
    Live --> P4[Print the four plain shells<br/>cosmetic, lowest priority]
    P4 --> Done([Model complete])
```

The four plain shells are last on purpose. If they are missing in week 6 the demo still works, and
nothing else on this chart can be said the same way.
