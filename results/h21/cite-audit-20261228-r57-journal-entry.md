## 2026-12-28 — Cite audit r57: InfEmbed, PlaneSpot, B2T and Dr. VLA, all four claims hold

A cite audit round checks that each paper the NeurIPS mock paper cites says what our sentence claims it says. Each round
takes the four uses whose sources were read longest ago. Round 56 named this round's four, all in the related work. Three are
methods that find groups of inputs on which a model does badly: InfEmbed, PlaneSpot and B2T. The fourth is Dr. VLA, which
looks inside robot policies with sparse autoencoders, small networks that split a model's inner signals into separate
features ([report](../results/h21/cite-audit-20261228-r57.md)).

- **All four claims are supported, and the paper needs no change.** So this round has no patch, and no PDF was rebuilt.
- **"In some cases, steered" is the right strength for Dr. VLA.** Steering means turning one inner feature up or down and
  watching what the robot does. Turning up one feature closes the gripper when the written command does not. Turning up
  another changes almost nothing. The authors say themselves that many clear features steer weakly or unpredictably.
- **InfEmbed's paper fits last round's correction.** It describes Domino's 1,235 test settings as models whose training data
  was changed on purpose, with the weak group known in advance. It does not say whether the groups come from the data's own
  labels, so that part still rests on Domino's paper.
- **What was read.** The main text of all four. InfEmbed's was the published paper, for the first time. The publishers' sites
  refused B2T and PlaneSpot, once each, so arXiv versions were read; PlaneSpot's carries the journal's heading. Dr. VLA has
  no published proceedings yet.
- **All four bib entries match** Crossref, OpenAlex, arXiv, the NeurIPS page or the conference's own list of accepted papers.
- **One point for a review.** The paper says that scoring the recovery of known groups "is not new either" and names two
  earlier studies. PlaneSpot's authors did it too, with a test bench called SpotCheck that builds models with known weak
  spots. That is close to our design, and we cite the paper only for its method. The sentence is not wrong, and page 9 has no
  free line, so nothing was changed.
- **One slip.** A word search over `docs/` also ran over `docs/paper/`, which agents were told not to open in this round. It
  printed one file name and no text.
- **A second reader** fetched the four papers and the index records again. The quotes, pages, verdicts and bib entries hold.
  Three loose statements in the report were corrected, among them that InfEmbed "confirms" round 56's correction.
- **Round 58 takes** Event-SAE, Motzkus and Bernhard, Babu et al. and Panda et al., all in the paragraph on reading a
  policy's internals.

No citation was added or changed since round 56's base.
