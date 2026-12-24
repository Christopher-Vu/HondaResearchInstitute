# H28: adversarial check (2026-12-24)

The locked result stands: `not_shown`, +0.021 [-0.027, 0.062]. The explanation given for it did not hold and is corrected. Every new
number here is post hoc (`check.py`, `check.json`).

## What was checked and holds

- **Reruns:** `read.py` gives all seven read files byte for byte; `order_free.py` was rerun for the primary pool, round 1, and is identical.
- **Recount:** new code with plain sets and its own 600 draws gives the same units, the same three differences, and
  [-0.022, 0.061], [-0.053, 0.122] and [0.017, 0.109].
- **Resampling:** 100 pairs on every pool; the pair key has no seed, so a pair's five seeds are drawn together.
- **Pipeline:** the 1,260 frame hashes match both rounds' records. The stored groups rebuild exactly from the raw answers. The prompts are
  imported from the caption row. Mean output per describing attempt is 389 and 394 tokens (test pool: about 437 per route). The added
  system line and account details are the known differences.
- **Order of events:** the plan was committed at 01:34:46 and frames were written from 01:38; round 2 was locked 11 seconds before its first answer.
- **Descriptions:** 15 frame sets (ids sorted, every 21st from the 11th). In both rounds all 30 descriptions are of the right scene.
  Round 1 has detail errors: garden gnomes called cones, the wrong lane called closed, and a swerve to the wrong side.
  For `6ab4514e1cb0` both rounds blame an oncoming car, while the log records a pedestrian collision.
- **Markers:** the last frame of all 315 routes, seen as thumbnails, shows no route line or trigger box.

## What was wrong

1. **"Captions find the groups and rank them badly" is not supported.** In a random order the same groups score 0.182 against 0.167 by
   size (difference -0.014 [-0.041, 0.011]), and 0.172 against 0.170 in round 2. On seeds 27 to 29 size order is better than random
   (+0.040 [0.013, 0.071]). Even the best order reaches 0.257, not the order-free 0.297.
2. **The order-free lead needs one unit.** Without Animals it is +0.069 [-0.009, 0.131], and +0.053 [-0.005, 0.110] in round 2.
3. **One fragile unit was named, but there are two.** Without FullyBlocked the primary lead is +0.002 [-0.034, 0.053]. The `replicates`
   on seeds 30 and 31 also fails without CustomObstacles or without FullyBlocked.
4. **Small errors.** Two caption scores were rounded up (0.168 and 0.229; they are 0.167 and 0.228). Two of round 2's three resent answers
   had JSON without the asked-for keys, not missing JSON. "Small, clean groups" fits Animals (14 of 14) but not pedestrians (13 of 25).

## What changed

Wording in `report.md`, `research/findings.md` item 1, `docs/STATUS.md` and the H28 journal entry. No plan, locked reading or result file changed.

## What stays open

- Whether the command line lowers or raises the caption score against the Batch API. That needs the test pool described again.
- The original recount (600 draws, seed 7) and the frame copy's checksum have no script or log in the repository.
- The test-pool lead (+0.038) was compared with `docs/research/comparison-table.md` only; its groups are not on this machine.
- Why the lead is smaller than on the test pool. The interval allows no real change.
