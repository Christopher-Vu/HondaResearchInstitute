## 2026-12-28 — D63: with random failure types the captions still lead on average

A method hands in a ranked list of groups of failing drives, and the score asks how well those groups match the real failure types. The caption method groups
failures by descriptions of the camera images. Its main rival, B3-behaviour, groups them by speed and logged infractions. A list can also score by keeping repeat drives of one
route together, without knowing anything about types. So D63 asks how large a lead the *same two lists* get when the failing routes are dealt at random into made-up types of the same sizes.
It covers 26 leads on the five SimLingo pools, 10,000 deals each: the captions, m23, m40 and the infraction log over B3-behaviour, and the captions and m23 over the infraction log ([report](../results/h21/d63-dealt-units-null/report.md),
[plan](research/experiments/d63-dealt-units-null/protocol.md) committed first, measured, after the fact and descriptive).

- **Captions.** On H28's three pools random types still give captions a lead of +0.015 to +0.030 on average. The printed lead is above that average on all three, but it
  stands out only on seeds 30 and 31, where 0.3% of deals reach it. On seeds 27 to 29 8% do, and on H28's primary pool, seeds 27 to 31, 30% do (+0.021). H28's word was already `not_shown`, and it stays.
- **All rows.** 11 of 18 leads over B3-behaviour and 2 of 8 over the infraction log pass the plan's 5% line. The plan said not to call these evidence if a planned check failed, and it did.
- **The check that failed.** The deal keeps how many routes each type has, but not how many failing drives. With made-up types that keep the real number of drives, the 5% line was
  passed in 3% to 20% of tries, not 5%. A stricter deal that keeps both gives almost the same words (11 of 18 and 1 of 8). I preferred it only after seeing this, so that is a choice made late.
- **Both lists follow something real.** Alone, captions and B3-behaviour each score above at least 99% of deals on H28's pools, in both deals. So this null cannot say which of them follows types better, and it
  cannot tell a failure type from the object that all drives of that type show.
- **A mistake found while writing up.** The command for pools that are not stored here chose the failure types after dropping routes, and the project's scoring chooses them before. It is fixed, with a test.
  No number in the report used it.
- **A second reader** recounted every lead and share with their own program, and they agree. They added the made-up-list check pool by pool, which the plan had asked for and the report had left out: on the
  side score (top-10) the stricter deal passes the 5% line in 7.3% of tries on seeds 27 to 31, so it is a little too generous there.
- **Left open.** H29's version of this check (0 of 200 deals reach its +0.093) used the looser deal, so the stricter one should be run there. The three test pools need Chris's group files.
  The report ends with the commands for both.
- **Where it went.** Nowhere yet: one line for `research/findings.md` and two sentences for the mock paper are proposed in the report, not applied. By the rehearsal check's count this is the
  29th analysis that looked at H28's drives after H28's result.
