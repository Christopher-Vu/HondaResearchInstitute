#!/usr/bin/env python3
"""Round 2 practice/test split of Fail2Drive's 100 generalisation routes, by pair (chris-plans round-2 brief §3, as
rebalanced 2026-12-10): practice = the 27 routes whose fine-tuned-arm outcomes round 1 read
(results/closed-loop/eval/targeted-T.txt; H5 never ran) plus 8 unseen pairs drawn at random; test = the other 65.

    python docs/research/experiments/closed-loop-r2/split.py

The draw shuffles the sorted unseen pair numbers with numpy seed 20261211 and takes the first 8. Type names are
never read: pairs are identified by number only. Writes practice.txt and test.txt (generalisation stems) here.
"""
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SPLIT = ROOT / ".runtime/fail2drive-src/fail2drive_split"
SEED, PRACTICE_UNSEEN = 20261211, 8


def number(stem: str) -> int:
    return int(re.search(r"_(\d+)$", stem).group(1))


stems = {number(p.stem): p.stem for p in SPLIT.glob("Generalization_*.xml")}
assert len(stems) == 100, len(stems)
seen = {number(Path(line.strip()).stem) for line in (ROOT / "results/closed-loop/eval/targeted-T.txt").read_text().split()}
assert len(seen) == 27 and seen <= set(stems)
unseen = sorted(set(stems) - seen)
drawn = set(np.random.default_rng(SEED).permutation(unseen)[:PRACTICE_UNSEEN].tolist())
practice = sorted(seen | drawn)
test = sorted(set(stems) - set(practice))
(HERE / "practice.txt").write_text("".join(stems[n] + "\n" for n in practice))
(HERE / "test.txt").write_text("".join(stems[n] + "\n" for n in test))
print(f"practice {len(practice)} (27 seen + {len(drawn)} drawn), test {len(test)}")
