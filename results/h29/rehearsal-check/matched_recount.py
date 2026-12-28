"""A second count of the matched deal on H29: the program of D63's second reader (nothing imported from src/), new random streams, 50,000 tries.

    python results/h29/rehearsal-check/matched_recount.py FOLDER > results/h29/rehearsal-check/h29-matched-recount.txt

FOLDER holds H29's private drives (pool/, a1/, a2/). It prints totals only. Post hoc, run after the first count was seen.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "h21/d63-dealt-units-null"))
import second_read as own  # noqa: E402

TRIES = 50_000
LEADS = (("caption", "B3_behaviour"), ("second captions", "B3_behaviour"), ("caption", "B3_infraction"), ("B3_infraction", "B3_behaviour"))


def main(folder: Path) -> None:
    own.FILES = {"B3_infraction": "b3_infraction", "B3_behaviour": "b3_behaviour", "caption": str(folder / "a1/axes"), "second captions": str(folder / "a2/axes")}
    labels, sizes, lists = own.read_pool(folder / "pool", folder / "pool", None)
    real = own.scores(labels[None], sizes, lists)
    print(f"units {labels.max() + 1}, failing pairs behind them {np.sum(labels >= 0)}; each deal: mean, share")
    for stream in (1, 2):
        rng = np.random.Generator(np.random.Philox([2912, stream]))
        dealt = {kind: own.scores(own.deal(labels, sizes, kind, TRIES, rng), sizes, lists) for kind in own.KINDS}

        def line(name: str, printed: float, values) -> None:
            print(f"  {name:58s}{printed:+.4f}", *(f"{k} {np.mean(values(d)):+.4f} {float(own.share(values(d), printed)):.5f}" for k, d in dealt.items()), sep="  ")

        print(f"stream {stream}")
        for metric in ("rank_averaged", "top10"):
            for row, rival in LEADS:
                line(f"{metric}, {row} minus {rival}", real[metric, row][0] - real[metric, rival][0], lambda d: d[metric, row] - d[metric, rival])
        for row in lists:
            line(f"rank_averaged, {row} alone", real["rank_averaged", row][0], lambda d: d["rank_averaged", row])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
