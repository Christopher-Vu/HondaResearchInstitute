## 2026-12-28 — Review round 68: the mock paper now states the limits of the fresh TransFuser++ result

An agent read the mock NeurIPS paper as a hostile reviewer. It was the first review since H29 entered the paper. H29 is the locked test in which
the caption method (failures grouped by descriptions of the camera images) beat B3-behaviour (failures grouped by speed and logged
infractions) again on fresh TransFuser++ (TF++) drives. The [report](../results/h21/review-20261228-r68.md) lists 13 new concerns, 455 to 467,
and what was done about each. No analysis was run and no new number was computed.

- **The abstract was not fair, and it is now.** It gave H29's lead, +0.093 [0.035, 0.146] (measured), without its two limits. First, the lead
  includes 0, +0.048 [-0.033, 0.126] (measured, looked at after the result), when four groups that add almost nothing are taken out of B3-behaviour's
  list of ten. Second, on the paper's score, the caption method is not shown to rank above the simulator's infraction log on any single driving model. The abstract
  and Section 4.1 now give both limits, and the summary of Finding 1 gives the second.
- **The largest open weakness is in the older results.** The same rule made B3-behaviour's list on the three test pools behind Finding 1.
  Nobody has counted the wasted groups there, so nobody knows how much of that lead rests on them. The paper now says so. The count
  needs group files that only Chris's account holds.
- **One factual error is fixed.** The paper said that later tests repeat the lead on UniAD, the driving model that was kept unseen. They repeat the lead
  on TF++, and no later test covers UniAD.
- **D61 is printed.** It is the simulation of whether the interval for the margin difference can be trusted. The paper now counts 59 checks made after
  a result was seen, and at least ten more that it does not report.
- **One more analysis of H28's drives is counted.** H28 is the earlier locked test on SimLingo, whose word is `not_shown`. A rehearsal for H29 had used
  its drives, so the paper now says "at least 26" analyses instead of 25. H28's word does not change.
- **A second reader found one gap.** On H28's drives two other cuts of the score put captions above the infraction log and one puts them below
  (measured, looked at after the result). The paper named only one of the three. It now gives all three.
- **The review scores do not move:** 4 of 10 overall, borderline reject (the agent's judgment). H29 is a real gain, but its own check raised a doubt about the main
  rival's list.
- **Build (measured).** 33 pages, no undefined reference and no overfull line. The main text still ends at the foot of page 9, and that page has no free line left.

**Left open for round 69:** the count of wasted groups on the test pools, the three parts of H29 that need Chris's files, a code audit of D61, and
one puzzle. On made-up drives with no signal, H29's random-group rehearsal said `replicates` 20 times out of 20, and no committed file
says why. On real drives it never did.
