"""Code audit r58: D81's word recounted with a scorer, interval, deal and bar written here, from the plan's text (sections 4 to 6).

    python results/h21/code-audit-20270101-r58/d81_recount.py TEMP/lists.json

TEMP/lists.json is what `run.py ... lists` writes; its list hashes are checked against results.json first. Only the lists are taken from D81.
The winners of every try, paper's score, eight pairs, are compared with second.json's record of the second program."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta

REPO = Path(__file__).resolve().parents[3]
D81 = REPO / "results/h21/d81-false-winners-on-digits"
STORED, SECOND = (json.loads((D81 / name).read_text()) for name in ("results.json", "second.json"))
EIGHT = [(1, 2), (1, 4), (2, 3), (3, 4), (1, 5), (3, 5), (2, 5), (4, 5)]


def lower_upper(values):
    """2.5% and 97.5% points, on the straight line between neighbours (numpy's default rule), by sorting."""
    ordered = np.sort(values, axis=0)
    out = []
    for q in (0.025, 0.975):
        at = q * (len(values) - 1)
        low = int(np.floor(at))
        out.append(ordered[low] + (at - low) * (ordered[low + 1] - ordered[low]))
    return out


def clopper_pearson(k, n=2000):
    return (beta.ppf(0.025, k, n - k + 1) if k else 0.0, beta.ppf(0.975, k + 1, n - k) if k < n else 1.0)


def main(lists_file):
    pools = json.loads(Path(lists_file).read_text())["pools"]
    words = []
    for number, pool in enumerate(pools):
        failures, digits = pool["failures"], np.array(pool["digits"])
        for maker in range(7):
            in_images = [sorted(failures[row] for row in group) for group in pool["lists"][maker]]
            assert hashlib.sha256(json.dumps(in_images).encode()).hexdigest() == STORED["pools"][number]["makers"][str(maker + 1)]["list_sha256"]
        n = len(failures)
        counting = [d for d in range(10) if (digits == d).sum() >= 5]
        kind = np.array([counting.index(d) if d in counting else -1 for d in digits])
        groups = np.zeros((5, 10, n))
        for maker in range(5):
            for place, group in enumerate(pool["lists"][maker]):
                groups[maker, place, group] = 1
        picks = np.random.default_rng([81, number, 0]).integers(0, 1797, size=(2000, 1797))
        weight = np.zeros((n, 2001))
        weight[:, 0] = 1
        for draw, row in enumerate(picks, 1):
            hits = np.bincount(row, minlength=1797)
            weight[:, draw] = hits[failures]
        group_weight = np.einsum("mpn,nd->mpd", groups, weight)
        winners = {pair: [] for pair in EIGHT}
        for t in range(2000):
            dealt = kind[np.random.default_rng([81, number, 1, t]).permutation(n)]
            score = np.zeros((5, 2001))
            for k in range(len(counting)):
                inside = dealt == k
                shared = np.einsum("mpn,nd->mpd", groups[:, :, inside], weight[inside])
                union = group_weight + weight[inside].sum(axis=0) - shared
                jaccard = np.where(union > 0, shared / np.where(union > 0, union, 1), 0.0)
                score += np.maximum.accumulate(jaccard, axis=1).mean(axis=1)
            score /= len(counting)
            for a, b in EIGHT:
                low, high = lower_upper(score[a - 1, 1:] - score[b - 1, 1:])
                winners[(a, b)].append("1" if low > 1e-12 else "2" if high < -1e-12 else "0")
        counts = {f"{a}-{b}": 2000 - "".join(w).count("0") for (a, b), w in winners.items()}
        same = sum("".join(w).replace("1", "+").replace("2", "-") == SECOND["winners_try_by_try"][number]["paper"][f"{a}-{b}"] for (a, b), w in winners.items())
        above = [name for name, k in counts.items() if clopper_pearson(k)[0] > 0.05]
        stored = {name: STORED["pools"][number]["paper's score"]["rates"][name]["winners"] for name in counts}
        print(f"pool {number}: {counts}; equal to results.json: {counts == stored}; winner strings equal to second.json: {same} of 8; start above 5%: {len(above)}")
        words.append(len(above) >= 4)
    print("word:", "shown on one public data set outside driving" if all(words) else "not shown")


if __name__ == "__main__":
    main(sys.argv[1])
