"""Code audit r56, part 2: every share of D63 again from a million deals, and how far one run of 10,000 moves with the random stream.

    OMP_NUM_THREADS=2 /opt/miniconda3/bin/python results/h21/code-audit-20261228-r56/shares.py            # writes shares.json, minutes
    /opt/miniconda3/bin/python results/h21/code-audit-20261228-r56/shares.py --show > .../shares.txt

A million deals of each of D63's three kinds, as 100 streams of 10,000. Three kinds that D63 does not have get 200,000: `twins`, `matched wide`
and `admitted` (own.py says what they are). These are new readings on H28's pools, made after its result: post hoc, descriptive.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

import own

HERE = Path(__file__).resolve().parent
STREAMS, TRIES, LEVEL = 100, 10_000, 0.05
NEW = ("twins", "matched wide", "admitted")


def count_streams(pool: own.Pool, kind: str, cells: list[tuple], printed: dict, streams: int, number: int) -> dict:
    """cell -> how many deals reach the printed lead in each stream, and the mean lead."""
    reached, total, tries = {c: [] for c in cells}, dict.fromkeys(cells, 0.0), 0
    for stream in range(streams):
        rng = np.random.Generator(np.random.SFC64([56, number, (own.KINDS + NEW).index(kind), stream]))
        dealt = pool.deal("matched" if kind == "admitted" else kind, TRIES, rng)
        if kind == "admitted":
            dealt = dealt[pool.admitted(dealt)]
        tries += len(dealt)
        found = pool.scores(dealt)
        for metric, row, rival in cells:
            lead = found[metric, row] - (found[metric, rival] if rival else 0)
            reached[metric, row, rival].append(own.reached(lead, printed[metric, row, rival]))
            total[metric, row, rival] += lead.sum()
    return {"tries": tries, "reached": reached, "mean": {c: t / tries for c, t in total.items()}}


def run() -> None:
    stored, out = json.loads((own.RESULTS / "h21/d63-dealt-units-null/results.json").read_text())["pools"], {}
    for number, key in enumerate(own.POOLS):
        pool = own.stored_pool(key)
        real = pool.scores(pool.unit[None])
        theirs = {(c["metric"], c["row"], c["rival"]): c for c in stored[key]["cells"]}
        printed = {c: float(real[c[:2]][0] - real[c[0], c[2]][0]) for c in theirs} | {(m, row, None): float(v[0]) for (m, row), v in real.items()}
        out[key] = {"structure": {kind: pool.structure(kind) for kind in own.KINDS}, "cells": []}
        kinds = {kind: count_streams(pool, kind, list(printed), printed, STREAMS if kind in ("main", "matched", "wide") else STREAMS // 5, number)
                 for kind in ("main", "matched", "wide", *NEW)}
        out[key]["admitted_share_of_matched_deals"] = kinds["admitted"]["tries"] / (STREAMS // 5 * TRIES)
        for cell in printed:
            line = {"metric": cell[0], "row": cell[1], "rival": cell[2], "printed": printed[cell], "deals": {}}
            for kind, found in kinds.items():
                counts = found["reached"][cell]
                line["deals"][kind] = {"mean": found["mean"][cell], "share": (sum(counts) + 1) / (found["tries"] + 1)}
                if kind not in NEW:
                    shares = [(n + 1) / (TRIES + 1) for n in counts]
                    line["deals"][kind] |= {"streams": [min(shares), max(shares)], "streams_at_or_below_0.05": sum(s <= LEVEL for s in shares)}
                    if cell in theirs:
                        line["deals"][kind]["stored"] = theirs[cell]["lead"][kind]["share"]
                        assert abs(theirs[cell]["lead"][kind]["printed"] - printed[cell]) < 1e-12
            out[key]["cells"].append(line)
        print(key, "done", flush=True)
    (HERE / "shares.json").write_text(json.dumps(out, indent=1) + "\n")


def exact_interval(reached: int, tries: int) -> tuple[float, float]:
    found = binomtest(reached, tries).proportion_ci(0.95, method="exact")
    return float(found.low), float(found.high)


def show() -> None:
    out, chances, moved = json.loads((HERE / "shares.json").read_text()), [], []
    print("1. The deals: distinct ones, chance that a deal gives the real units back, pairs that cannot move, pairs that keep their unit on average")
    for key, pool in out.items():
        print(f"  {key}: " + "; ".join(f"{kind} {s['distinct']:.1e}, {s['real_units_back']:.0e}, {s['cannot_move']}, {s['stay_on_average']:.1f}"
                                      for kind, s in pool["structure"].items() if kind in ("main", "matched", "twins")))
    print("2. Leads. Per deal: stored share, share of a million deals, lowest and highest of 100 streams of 10,000, streams that say 0.05 or less")
    for metric in ("rank_averaged", "top10"):
        print(f" {metric}")
        for key, pool in out.items():
            for c in pool["cells"]:
                if c["rival"] and c["metric"] == metric:
                    text = []
                    for kind in ("main", "matched", "wide"):
                        d = c["deals"][kind]
                        chances.append(binomtest(round(d["stored"] * (TRIES + 1)) - 1, TRIES, d["share"]).pvalue)
                        if (d["stored"] <= LEVEL) != (d["share"] <= LEVEL):
                            moved.append(f"{key} {metric} {c['row']} - {c['rival']}, {kind}: {d['stored']:.4f} stored, {d['share']:.4f} here")
                        text.append(f"{kind} {d['stored']:.4f} {d['share']:.5f} {d['streams'][0]:.4f}-{d['streams'][1]:.4f} {d['streams_at_or_below_0.05']}")
                    print(f"  {key:7s}{c['row'] + ' - ' + c['rival']:31s}{c['printed']:+.4f} | " + " | ".join(text))
    print(f"  {len(chances)} stored shares. If the million is right, a run of 10,000 lies at least as far off as the stored one with a chance below 0.05 in "
          f"{sum(p < 0.05 for p in chances)} of them (lowest {min(chances):.4f}); words that change: {moved or 'none'}")
    print("3. Locked score, three stricter or wider kinds (200,000 deals; mean, share), beside the matched deal")
    for key, pool in out.items():
        print(f"  {key}: {pool['admitted_share_of_matched_deals']:.2f} of the matched deals give units that all pass the unit rule")
        for c in pool["cells"]:
            if c["metric"] == "rank_averaged" and (c["rival"] or c["row"] in ("caption", "B3_behaviour")):
                name = c["row"] + (f" - {c['rival']}" if c["rival"] else " alone")
                print(f"    {name:31s}{c['printed']:+.4f} | " + " | ".join(f"{kind} {c['deals'][kind]['mean']:+.4f} {c['deals'][kind]['share']:.5f}" for kind in ("matched", *NEW)))
    print("4. H29, from its two committed outputs: matched deals that reach the caption lead over B3-behaviour, with an exact 95% interval")
    for name, reached, tries in (("run.py, 10,000", 4, 10_000), ("second_read.py, stream 1", 19, 50_000), ("second_read.py, stream 2", 33, 50_000), ("all three", 56, 110_000),
                                 ("second descriptions, both streams", 25, 100_000)):
        low, high = exact_interval(reached, tries)
        print(f"  {name}: {reached} of {tries}, share {(reached + 1) / (tries + 1):.5f}, chance per deal {reached / tries:.5f} [{low:.5f}, {high:.5f}]")


if __name__ == "__main__":
    show() if "--show" in sys.argv else run()
