# Repairable failure mass, version 2 (specs re-written with six kinds)

Same metric and rater as `rfm-v1.md`; only the specs changed. Every arm's specs were re-written with the two new
kinds (road_block, slow_lead; plan v2 3.3): A2 `specs-caption-v2` (off git), A3-pub `safebench-v2/`, A3-llm
`hazard-v2/`. A4-rand's stock pool is unchanged, so its v1 ratings are reused. Numbers: `rfm-v2.json`. These are the
values the trained arms are built from.

| Arm | Scenarios | RFM v2 (measured) | Coverage | RFM v1 |
|---|---|---|---|---|
| A1 | none | 0.000 | 0.000 | 0.000 |
| A2 | 8 buildable groups (1, 2, 4, 5, 6, 7, 9, 10), budget by failure count | **0.417** | 0.550 | 0.396 |
| A3-llm (side) | 10 items, even | 0.326 | 0.569 | 0.362 |
| A3-pub | 8 SafeBench types, even | 0.185 | 0.334 | 0.214 |
| A4-rand | 8 of 34 stock types, even | 0.103 | 0.106 | 0.103 |

- A2 gains groups 5 (stock InvadingTurn, fidelity 3) and 10 (road_block, fidelity 3); group 2 moves to slow_lead.
  The rater matches only 1 of group 5's 34 failures and 6 of group 10's 18 to their built scenarios (walls and hay
  bales are not vehicles), so about 17% of A2's frames go to scenarios the rater thinks rebuild few failures. A2 keeps
  them, as plan v2 §1 says (all buildable groups); dropping them because of this metric would tune the arm to it.
- A3-llm and A3-pub move by re-rolled specs only (same lists): -0.04 and -0.03. Spread between rolls of the same
  list is therefore about 0.03-0.04 (two rolls, a guess at the noise).
- Group 3 (picture panel) and 8 (animals) stay not buildable; the writer refuses the advertisement prop as a stand-in
  for a road-picture panel, since the camouflage is the point.
