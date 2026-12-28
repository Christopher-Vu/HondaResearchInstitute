"""Code audit r56: the one command for whoever may open H29's private drives. Written without opening them.

    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python results/h21/code-audit-20261228-r56/h29.py ~/autoresearch-local/data/results/h29

FOLDER holds pool/, a1/ and a2/. Write the output outside the repository. It prints totals only: no failure type, group name, route id or split of the pairs. If there
are at most three million distinct matched deals, each is scored once, so the share has no random error. An exact share is a fraction of the number of deals,
so round it to two digits before it is published. --private adds how many distinct deals there are and how often one gives the real units back. Those two numbers
say something about how the 16 pairs split over the units, so they are for the reader's eyes and not for git.
"""
import sys
from pathlib import Path

import numpy as np

import own

MOST, TRIES = 3_000_000, 1_000_000
CUT = "B3-behaviour cut"  # without its four wasted places, see tidy()
LEADS = [(row, rival) for rival in ("B3-behaviour", CUT, "B3-infraction") for row in ("captions", "second captions")] + [("B3-infraction", "B3-behaviour")]


def quiet_crash(kind, error, trace) -> None:
    print(f"crashed: {kind.__name__} (message withheld, it could hold a name)", file=sys.stderr)


def tidy(groups: list[list[str]]) -> list[list[str]]:
    """The list without groups of one drive and without near copies (overlap above 0.95) of an earlier kept group, as in results/h29/rival_places.py."""
    kept: list[set] = []
    for group in map(set, groups):
        if len(group) > 1 and all(len(group & k) / len(group | k) <= 0.95 for k in kept):
            kept.append(group)
    return [sorted(group) for group in kept]


def read(folder: Path) -> own.Pool:
    (behaviour,), (infraction,) = (own.read_runs(folder / f"pool/b3_{name}.json") for name in ("behaviour", "infraction"))
    return own.Pool(own.read_drives(folder / "pool"), {"captions": own.read_runs(folder / "a1/axes.json"), "second captions": own.read_runs(folder / "a2/axes.json"),
                                                       "B3-behaviour": [behaviour], CUT: [tidy(behaviour)], "B3-infraction": [infraction]})


def wanted(scores: dict) -> dict:
    """The leads, and each row alone, on both scores."""
    out = {f"{m}, {row} minus {rival}": scores[m, row] - scores[m, rival] for m in ("rank_averaged", "top10") for row, rival in LEADS}
    return out | {f"rank_averaged, {row} alone": v for (m, row), v in scores.items() if m == "rank_averaged"}


def deals_of(pool: own.Pool, kind: str):
    """Every distinct deal if there are at most three million, else a million random ones."""
    if kind == "matched" and pool.structure(kind)["distinct"] <= MOST:
        yield from pool.every_deal(kind)
    else:
        rng = np.random.Generator(np.random.SFC64([56, 29, own.KINDS.index(kind)]))
        for _ in range(TRIES // 20_000):
            yield pool.deal(kind, 20_000, rng)


def count(pool: own.Pool, kind: str, real: dict) -> dict:
    """What each kind of deal gives: how many deals, how many reach each printed value, and the sums; the same among the deals that pass the unit rule."""
    out = {name: {"deals": 0, "reached": dict.fromkeys(real, 0), "sum": dict.fromkeys(real, 0.0), "back": 0} for name in ("all", "admitted")}
    for dealt in deals_of(pool, kind):
        found, good, back = wanted(pool.scores(dealt)), pool.admitted(dealt), pool.gives_back(dealt)
        for name, keep in (("all", np.ones(len(dealt), bool)), ("admitted", good)):
            out[name]["deals"] += int(keep.sum())
            out[name]["back"] += int((back & keep).sum())
            for cell, values in found.items():
                out[name]["reached"][cell] += own.reached(values[keep], real[cell])
                out[name]["sum"][cell] += float(values[keep].sum())
    return out


def main(folder: Path, private: bool) -> None:
    pool = read(folder)
    real = {cell: float(v[0]) for cell, v in wanted(pool.scores(pool.unit[None])).items()}
    print(f"drives {len(pool.drives)}, failing {sum(d['failed'] for d in pool.drives)}, units {len(pool.units)}, failing pairs behind them {np.sum(pool.unit >= 0)}, "
          f"places left in the cut B3-behaviour list {len(pool.lists[CUT][0][1])}")
    exact = pool.structure("matched")["distinct"] <= MOST
    found = {"matched": count(pool, "matched", real)}
    kinds = {f"matched, {'every distinct deal once' if exact else f'{TRIES} deals'}": (found["matched"]["all"], exact),
             "the same, only deals whose units all pass the unit rule": (found["matched"]["admitted"], exact)}
    for kind, name in (("twins", "matched on failing base twins too"), ("matched wide", "matched, pairs of no unit shuffled in"), ("main", "main")):
        kinds[f"{name}, {TRIES} deals"] = (count(pool, kind, real)["all"], False)
    for name, (tried, once) in kinds.items():
        print(f"{name}: mean, share" if tried["deals"] else f"{name}: there is no such deal")
        if not tried["deals"]:
            continue
        for cell, value in real.items():
            reached, deals = tried["reached"][cell] + (not once), tried["deals"] + (not once)
            print(f"  {cell:66s}{value:+.4f}  {tried['sum'][cell] / tried['deals']:+.4f} {reached / deals:.5f}")
    if private:
        print("private, not for git:")
        for kind in ("matched", "twins", "matched wide"):
            s = pool.structure(kind)
            print(f"  {kind}: {s['distinct']} distinct deals, smallest possible share {s['real_units_back']:.6f}, {s['cannot_move']} pairs cannot move, {s['stay_on_average']:.1f} keep their unit on average")


if __name__ == "__main__":
    sys.excepthook = quiet_crash
    main(Path(sys.argv[1]), "--private" in sys.argv)
