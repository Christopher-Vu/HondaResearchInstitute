## 2026-12-28 — Audit of D63: the "4 in 10,000" holds, but it does not say that the lead is about failure types alone

D63 asks how large a lead two fixed lists of failing drives get when the failing route pairs are dealt at random into the failure types. A **list** is a method's ranked groups of failing drives. In the stricter, **matched** deal two pairs
trade places only if they have equally many failing drives. On H29, the fresh TransFuser++ drives, 4 of 10,000 such deals reach the caption method's lead of +0.093. An independent reader checked D63 and that run with their own code
([report](../results/h21/code-audit-20261228-r56.md), [plan of the test](../results/h21/code-audit-20261228-r56/calibration-plan.md), committed before its code). H29's private drives were not opened. Everything here is measured and done after the
locked results were known.

- **The deals do what the text says, and the shares hold.** Three programs give the same scores. With a million deals for each lead, no share on the SimLingo pools changes in a way that matters. H29's share is 0.0005, and all 110,000
  matched deals run so far put it between 0.0004 and 0.0007.
- **It does not matter that both lists come from the same drives,** because the drives and the lists stay fixed and only the types move.
- **The matched deal had hardly been tested.** D63's check used made-up lists with which it could hardly fail. The audit built lists from the real drives' features that follow routes, or how often a route fails, but no type. A share of 0.05
  or less should then come in 5% of tries. It came in 4.8% to 5.7%. In one case it came in 7.2%: small pools like H29's, and a list that strongly follows how often a route fails. The cause is that the deal ignores failures of the base
  twins, which are the same routes without the unseen situation. Shares as small as H29's stayed rare.
- **A second reader recounted the test** with other code and more tries. The rates repeat. Two statements of the audit were wrong and are corrected: in that one case, shares of 0.001 or less come about twice as often as they should (50 of 24,000 tries), and not as often as
  they should. And lists that follow only the road read 5.8% on small pools, not 6.5%. The one bad case is stronger than anything that the real caption groups on SimLingo show.
- **The audit's test has its own failure.** It was meant to show again that D63's first deal is too generous on seeds 27 to 31, and it did not. So it is weaker evidence than planned.
- **Lists that follow only the road** get a small share a little too often (6.2% to 6.5%, and 5.8% to 6.4% in the recount), which is weak evidence. But the deal breaks everything that the drives of one type share. So H29's small share ties the lead to something that the drives of one failure type have in common, which can be the road or the inserted object, and not to the type itself.
- **What was decided:** nothing. No locked word changes. The report proposes ten changes of wording, none applied, and a row for the ledger, because this is one more look at H28's drives (the 30th).
- **Left to do:** the main session can run one command on H29's private drives. It gives the share without random error, and the same share when base twins are matched or B3-behaviour's four wasted places are left out. The rule for reading it is
  in part 8 of the report.
