# HouseMe! Risk Assessment Matrix

| Project     | HouseMe!                                                              |
| ----------- | --------------------------------------------------------------------- |
| **Based on** | `ANALYSIS.md` section 10 (risks 1–18), `DESIGN.md` sections 4 and 10 (risks 19–20) |
| **Date**    | 19 November 2026                                                      |

## How to read it

Every risk from the risk log is placed on a grid by **impact** (how bad it is if it happens) and
**probability** (how likely it is to happen). The ratings for risks 1–18 are the ones already in
`ANALYSIS.md`; nothing was re-rated. Risks 19 and 20 come from `DESIGN.md`, which describes them but
gives no rating, so their ratings are a proposal for the group to confirm at the next check-in.

Each level gets a number, and the score is impact × probability:

| Rating | Value |
| ------ | ----- |
| Low    | 1     |
| Medium | 2     |
| High   | 3     |

| Score | Level        | What we do about it                                              |
| ----- | ------------ | ---------------------------------------------------------------- |
| 9     | **Critical** | Act now. Mitigation runs this week, owner reports at every check-in |
| 6     | **High**     | Mitigation planned with a date, watch the warning sign closely   |
| 3–4   | **Medium**   | Mitigation in place, owner checks at check-ins                   |
| 1–2   | **Low**      | Accept and monitor                                               |

## The matrix

Numbers in the cells refer to the register below.

| Impact ↓ / Probability → | **Low**             | **Medium**                                                                  | **High**                          |
| ------------------------ | ------------------- | --------------------------------------------------------------------------- | --------------------------------- |
| **High**                 | Medium (3)<br>4, 20 | High (6)<br>1, 2, 6, 8, 17, 18                                              | Critical (9)<br>3                 |
| **Medium**               | Low (2)<br>15       | Medium (4)<br>5, 9, 10, 12, 13, 14, 16, 19                                  | High (6)<br>7, 11                 |
| **Low**                  | Low (1)<br>—        | Low (2)<br>—                                                                | Medium (3)<br>—                   |

The bottom row is empty, and that is worth noticing: the log only holds risks that would actually
hurt the project. Small annoyances never made it in, which is fine for a six-week block.

## Risk register, highest score first

| #  | Risk                                                        | Impact | Prob.  | Score | Level        | Owner              | Early-warning sign                                       | Mitigation                                                                                                   |
| -- | ----------------------------------------------------------- | ------ | ------ | ----- | ------------ | ------------------ | -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| 3  | Print errors, wrong dimensions or print queue contention    | High   | High   | 9     | **Critical** | Kaloyan            | Test coupon fails, or no printer slot for 2 days         | Test coupon first, leave tolerances. Print order: instrumented rooms, floor tiles, common area, plain shells |
| 1  | ESP32 cannot reach the EDUCloud broker from the campus Wi-Fi | High   | Medium | 6     | **High**     | Josip, Joensley    | No message from a node in the week-3 test                | Test one node in week 3. Fallback: local Mosquitto on a laptop or Pi, bridged to EDUCloud                     |
| 2  | Network & Cloud depends on one person                       | High   | Medium | 6     | **High**     | Joensley (backup to be named) | Another member waits more than 2 days for a server or broker | Fake publisher and mock API from week 1; a second person gets admin access                         |
| 6  | Integration left to week 6                                  | High   | Medium | 6     | **High**     | Josip, Vivien      | No real reading on the website by the end of week 4      | First real reading on the website in week 3; if not, raise it at the retrospective and re-plan               |
| 8  | MQ-2 output damages an ESP32                                | High   | Medium | 6     | **High**     | Josip              | Sensor connected before the divider is built             | 10 kΩ / 20 kΩ divider built before the sensor is ever connected                                              |
| 17 | Time shortage in group work                                 | High   | Medium | 6     | **High**     | Whole group        | A blocker raised late or a missed check-in               | Clear task division, three check-ins a week                                                                  |
| 18 | Individual contribution invisible in a group result         | High   | Medium | 6     | **High**     | Whole group        | A section or commit history with no named author         | Named lead per deliverable; weekly validation in FeedPulse                                                   |
| 7  | Scope creep through sensors                                 | Medium | High   | 6     | **High**     | Whole group        | A sensor or feature added without a Won't-list check     | Check the Won't list before adding anything                                                                  |
| 11 | WAF rule set blocks the dashboard                           | Medium | High   | 6     | **High**     | Adam               | 403 errors in the dashboard logs                         | ModSecurity in detection-only mode first, tune against the log, then switch to blocking                      |
| 5  | PLA does not behave thermally like steel                    | Medium | Medium | 4     | Medium       | Josip              | No temperature gradient in the week-3 DS18B20 test       | If no gradient, measure air dew point only and report why                                                    |
| 9  | EDUCloud quota or VPN access smaller than we assume         | Medium | Medium | 4     | Medium       | Joensley           | Fewer than four servers granted                          | Request the project and servers in week 3, before anything depends on them                                   |
| 10 | Firewall misconfiguration blocks needed traffic             | Medium | Medium | 4     | Medium       | Adam               | A service becomes unreachable after a rule change        | Test each rule step by step; keep a rule table                                                               |
| 12 | Node reboots mid-outage and loses the time                  | Medium | Medium | 4     | Medium       | Josip              | Replayed readings carry wrong timestamps                 | DS3231 RTC (~€3) in week 3, or server-side reconciliation                                                    |
| 13 | Database schema shared with no owner                        | Medium | Medium | 4     | Medium       | Joensley           | Two people change a table without telling each other     | Schema belongs to Joensley, published and changed deliberately                                               |
| 14 | Derived metrics presented without stated assumptions        | Medium | Medium | 4     | Medium       | Vivien             | A chart with no written formula                          | Living costs and environmental friendliness get a written formula before a chart                             |
| 16 | Sensor or hardware failure                                  | Medium | Medium | 4     | Medium       | Kaloyan, Josip     | A component fails its individual test                    | Spare parts; test each component on its own                                                                  |
| 19 | Card reader connected to 5 V and destroyed *(proposed rating)* | Medium | Medium | 4     | Medium       | Josip              | Reader wired to a rail that has not been measured        | Reader goes on the 3.3 V rail only; check the rail with a multimeter before connecting                       |
| 4  | No space for wiring inside the model                        | High   | Low    | 3     | Medium       | Kaloyan            | A cable does not fit the channel in a test fit           | Wire channels in the CAD; 8 mm wire cavity in the back wall of the 86 mm interior                            |
| 20 | Battery goes flat and the whole model stops *(proposed rating)* | High   | Low    | 3     | Medium       | Josip              | Battery level dropping faster than the power budget says | Accepted single point of failure. Charge before the demo; USB charging available on the day                  |
| 15 | Dashboard not finished in time                              | Medium | Low    | 2     | Low          | Vivien             | No working live view by the end of week 4                | Minimal version first, then extend                                                                           |

## Summary

- **1 critical, 8 high, 10 medium, 1 low.**
- The one critical risk is printing (3). It is the only risk rated high on both axes, and the
  printed model is the thing every other part of the project gets mounted on. If the test coupon
  has not passed yet, that comes before anything else in the model stream.
- Four of the eight high risks (2, 6, 17, 18) are about how the group works, not about the
  technology. The cheapest way to lower them is the same for all four: show up to the check-ins and
  raise blockers on the day they appear.
- Two high risks (1, 8) have a fixed test date or a fixed rule. Once the week-3 broker test passes
  and the MQ-2 divider is built, both can be re-rated down.
- Nobody is named as backup for Joensley yet (risk 2). Until somebody is, that risk cannot move.

## Keeping it current

The owner updates the rating whenever a warning sign appears or a mitigation lands, and the change
goes into both this matrix and the table in `ANALYSIS.md` section 10, so the two never disagree.
