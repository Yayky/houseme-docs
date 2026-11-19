# HouseMe! Risk Assessment Matrix

| Project      | HouseMe!                                                                            |
| ------------ | ----------------------------------------------------------------------------------- |
| **Based on** | `ANALYSIS.md` section 10 (risks 1–18), `DESIGN.md` sections 4 and 10 (risks 19–20) |
| **Date**     | 19 November 2026                                                                    |

![HouseMe! risk assessment matrix](risk-matrix/risk-matrix.png)

The image is rendered from [`risk-matrix/risk-matrix.html`](risk-matrix/risk-matrix.html). If a
rating changes, edit the HTML and re-render it (command at the bottom of this page).

## How to read it

Every risk sits in a cell on a 5 × 5 grid. Across the top is **impact**, meaning how bad the outcome
would be. Up the side is **probability**, meaning how likely it is to happen. Score = impact ×
probability.

| Impact            | Meaning for this project                                         |
| ----------------- | ---------------------------------------------------------------- |
| 1 Insignificant   | Nobody outside the owner notices                                 |
| 2 Minor           | Costs a few hours or makes one feature weaker                    |
| 3 Significant     | Costs days, or a Should requirement or quality criterion is lost |
| 4 Major           | A Must requirement or a whole layer of the system is at risk     |
| 5 Severe          | There is no working end-to-end demo                              |

| Probability        | Meaning for this project                         |
| ------------------ | ------------------------------------------------ |
| 1 Rare             | Only if several things go wrong at once          |
| 2 Unlikely         | Could happen, but the mitigation already covers it |
| 3 Moderate         | About as likely as not                           |
| 4 Likely           | Expected unless someone acts                     |
| 5 Almost certain   | Already happening                                |

The colour bands follow the standard template: Very low, Low, Medium, High, Very high, Extreme. The
template labels by cell rather than strictly by score, which is why R19 (2 × 2) is Low and R20
(4 × 1) is Medium even though both score 4. A rare event with a major impact still deserves more
attention than a minor one.

### Where the ratings came from

`ANALYSIS.md` rates risks on three levels. They were moved to five points by these rules, and then
each risk was set within its band:

- Impact: High became 4 or 5, Medium became 2 or 3, Low became 1 or 2.
- Probability: High became 4, Medium became 3, Low became 2.

Only one risk went to 5: R6, integration. It's the one that ends with no working demo. Risks 19
and 20 had no rating in `DESIGN.md`, so theirs are a proposal. **The group should confirm all
twenty at the next check-in.**

## Risk register, highest score first

| #   | Risk                                                         | I | P | Score | Level         | Owner                         | Early-warning sign                                           | Mitigation                                                                                                   |
| --- | ------------------------------------------------------------ | - | - | ----- | ------------- | ----------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| R3  | Print errors, wrong dimensions or print queue contention     | 4 | 4 | 16    | **Very high** | Kaloyan                       | Test coupon fails, or no printer slot for 2 days             | Test coupon first, leave tolerances. Print order: instrumented rooms, floor tiles, common area, plain shells |
| R6  | Integration left to week 6                                   | 5 | 3 | 15    | **Very high** | Josip, Vivien                 | No real reading on the website by the end of week 4          | First real reading on the website in week 3; if not, raise it at the retrospective and re-plan               |
| R1  | ESP32 cannot reach the EDUCloud broker from the campus Wi-Fi | 4 | 3 | 12    | **High**      | Josip, Joensley               | No message from a node in the week-3 test                    | Test one node in week 3. Fallback: local Mosquitto on a laptop or Pi, bridged to EDUCloud                     |
| R2  | Network & Cloud depends on one person                        | 4 | 3 | 12    | **High**      | Joensley (backup to be named) | Another member waits more than 2 days for a server or broker | Fake publisher and mock API from week 1; a second person gets admin access                                   |
| R7  | Scope creep through sensors                                  | 3 | 4 | 12    | **High**      | Whole group                   | A sensor or feature added without a Won't-list check         | Check the Won't list before adding anything                                                                  |
| R8  | MQ-2 output damages an ESP32                                 | 4 | 3 | 12    | **High**      | Josip                         | Sensor connected before the divider is built                 | 10 kΩ / 20 kΩ divider built before the sensor is ever connected                                              |
| R11 | WAF rule set blocks the dashboard                            | 3 | 4 | 12    | **High**      | Adam                          | 403 errors in the dashboard logs                             | ModSecurity in detection-only mode first, tune against the log, then switch to blocking                      |
| R17 | Time shortage in group work                                  | 4 | 3 | 12    | **High**      | Whole group                   | A blocker raised late or a missed check-in                   | Clear task division, three check-ins a week                                                                  |
| R18 | Individual contribution invisible in a group result          | 4 | 3 | 12    | **High**      | Whole group                   | A section or commit history with no named author             | Named lead per deliverable; weekly validation in FeedPulse                                                   |
| R5  | PLA does not behave thermally like steel                     | 3 | 3 | 9     | Medium        | Josip                         | No temperature gradient in the week-3 DS18B20 test           | If no gradient, measure air dew point only and report why                                                    |
| R9  | EDUCloud quota or VPN access smaller than we assume          | 3 | 3 | 9     | Medium        | Joensley                      | Fewer than four servers granted                              | Request the project and servers in week 3, before anything depends on them                                   |
| R10 | Firewall misconfiguration blocks needed traffic              | 3 | 3 | 9     | Medium        | Adam                          | A service becomes unreachable after a rule change            | Test each rule step by step; keep a rule table                                                               |
| R13 | Database schema shared with no owner                         | 3 | 3 | 9     | Medium        | Joensley                      | Two people change a table without telling each other         | Schema belongs to Joensley, published and changed deliberately                                               |
| R16 | Sensor or hardware failure                                   | 3 | 3 | 9     | Medium        | Kaloyan, Josip                | A component fails its individual test                        | Spare parts; test each component on its own                                                                  |
| R4  | No space for wiring inside the model                         | 4 | 2 | 8     | Medium        | Kaloyan                       | A cable does not fit the channel in a test fit               | Wire channels in the CAD; 8 mm wire cavity in the back wall of the 86 mm interior                            |
| R12 | Node reboots mid-outage and loses the time                   | 2 | 3 | 6     | Medium        | Josip                         | Replayed readings carry wrong timestamps                     | DS3231 RTC (~€3) in week 3, or server-side reconciliation                                                    |
| R14 | Derived metrics presented without stated assumptions         | 2 | 3 | 6     | Medium        | Vivien                        | A chart with no written formula                              | Living costs and environmental friendliness get a written formula before a chart                             |
| R15 | Dashboard not finished in time                               | 3 | 2 | 6     | Medium        | Vivien                        | No working live view by the end of week 4                    | Minimal version first, then extend                                                                           |
| R20 | Battery goes flat and the whole model stops *(proposed)*     | 4 | 1 | 4     | Medium        | Josip                         | Battery draining faster than the power budget says           | Accepted single point of failure. Charge before the demo; USB charging available on the day                  |
| R19 | Card reader connected to 5 V and destroyed *(proposed)*      | 2 | 2 | 4     | Low           | Josip                         | Reader wired to a rail that has not been measured            | Reader goes on the 3.3 V rail only; check the rail with a multimeter before connecting                       |

## Summary

- **2 very high, 7 high, 10 medium, 1 low.** Nothing is extreme, and nothing is above Moderate on
  probability apart from R3, R7 and R11.
- **R3 (printing) and R6 (integration) need attention first.** Printing is the only High/High risk
  in the original log, and every other physical part gets mounted on the model. Integration is the
  one risk that ends with no demo at all. Both have a week-3 check, so both can be re-rated soon.
- Four of the seven high risks (R2, R7, R17, R18) are about how the group works, not about the
  technology. Showing up to check-ins and raising blockers the day they appear lowers all four.
- R1 and R8 fall to Medium once the week-3 broker test passes and the MQ-2 divider is built.
- R2 can't move until somebody is named as Joensley's backup.

## Keeping it current

When a warning sign shows up or a mitigation lands, the owner updates the rating in three places:
the register above, the HTML matrix, and `ANALYSIS.md` section 10. Then re-render the image:

```sh
cd docs/risk-matrix
google-chrome-stable --headless=new --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=1180,1060 --screenshot="$PWD/risk-matrix.png" "file://$PWD/risk-matrix.html"
```
