## 2026-12-28 — Code audit r55: D61 and D62 hold, and one printed sentence says too much

An agent that did not write D61 or D62 counted them again with its own program, which uses no code from the repository
([report](../results/h21/code-audit-20261228-r55.md)). D61 is the simulation of the interval for d, the gap between two methods' margins over
random groups. D62 counts the wasted places in each method's list. The call is **keep both, with corrections in wording**. No number and no locked word changes.

- **The numbers hold.** 265 of D61's 1,600 simulated pools and all 3,696 values of D62 come out equal, to 2e-16 (measured). With other random draws, all
  eight D61 cells tried keep their word.
- **"Too wide" is too strong.** D61's interval holds 0 too often in all 16 cells. In 14 it is wider than needed. In the other two (the dev pool against
  the infraction log) its width fits, and it holds 0 often because it leans toward 0. The mock paper prints "too wide, not too narrow". New text is proposed, not applied.
- **D61 cannot see an error on one row only.** Its swaps treat both methods alike. On H27, the stored interval against B3-behaviour is wider and further
  off its point than all 400 simulated ones, so D61 says little about that cell.
- **Two small points on D62.** Its report quotes an older study on intervals too broadly. It also leaves out that the infraction log has the same one-route weak spot as B3-behaviour.
- **Tests.** Eleven test files failed on a machine without the H21b drives. They now skip there, and all 94 tests in them still run where the data is.
  Eight more files need the same change for H27's drives and are left open.
