"""Code audit r56: the two follow-ups of calibration-plan.md (cd00b4be), written after calibration.txt was known.

    export OMP_NUM_THREADS=2; A=results/h21/code-audit-20261228-r56; P=/opt/miniconda3/bin/python
    $P $A/followup.py twins       # F1, writes calibration/followup-twins.json
    $P $A/followup.py kept        # F2, writes calibration/followup-kept.json
    $P $A/followup.py show > $A/followup.txt
"""
import json
import sys

import numpy as np

import calibrate
import own

LIST_PAIRS, TRIES = 4000, 200_000


def twins() -> None:
    """The 4,000 list pairs of L3 on H29's shape once more: as they were, without the base twins in the groups, and with the deal that matches twins."""
    d = calibrate.Drives("s27_31", sites=False)
    type_of = {x["pair"]: x["types"][0] for x in d.pool.drives if x["unseen"]}
    types = np.array([type_of[p] for p in d.pool.pairs])
    draw, shares = calibrate.from_parts(d, "L3"), {"as they were": [], "no base twins in the groups": [], "deal matches base twins": []}
    for i in range(LIST_PAIRS):
        rng = np.random.default_rng([56, 3, calibrate.WAYS.index("L3"), calibrate.SHAPES.index("h29_shape"), i])
        here = calibrate.h29_shape(d.pool, types, rng)
        pictures, moves = draw(rng)
        runs, rival = calibrate.caption_like(pictures, rng), calibrate.rival_like(moves)
        matched = np.vstack([here.unit] + [here.deal(kind, calibrate.DEALS, rng) for kind in calibrate.KINDS[:2]])[1 + calibrate.DEALS:]
        stricter = here.deal("twins", calibrate.DEALS, rng)
        full = {"a": calibrate.as_counts(runs, d), "b": calibrate.as_counts(rival, d)}
        bare = {row: [(counts, counts.sum(1)) for counts, _ in groups] for row, groups in full.items()}
        for name, lists, dealt in (("as they were", full, matched), ("no base twins in the groups", bare, matched), ("deal matches base twins", full, stricter)):
            found = here.scores(np.vstack([here.unit, dealt]), lists)
            lead = found["rank_averaged", "a"] - found["rank_averaged", "b"]
            shares[name].append(own.share(lead[1:], lead[0]))
    out = {name: {str(level): int(np.sum(np.array(s) <= level + own.TIE)) for level in calibrate.LEVELS} for name, s in shares.items()}
    (calibrate.OUT / "followup-twins.json").write_text(json.dumps({"list_pairs": LIST_PAIRS, "rates": out}, indent=1) + "\n")


def kept() -> None:
    """How often a matched deal's lead has a main share of 0.05 or less, plain and with as many drives left in their real unit as main deals leave."""
    out = {}
    for number, key in enumerate(own.POOLS):
        pool = own.stored_pool(key)
        rng = np.random.Generator(np.random.SFC64([56, 5, number]))
        real, inside = pool.unit, pool.unit >= 0
        deals, stay = {}, {}
        for kind in ("main", "matched"):
            dealt = pool.deal(kind, TRIES, rng)
            stay[kind] = ((dealt == real) & inside) @ pool.failing.astype(int)
            deals[kind] = pool.scores(dealt)
        top = int(max(s.max() for s in stay.values())) + 1
        spread = {kind: np.bincount(s, minlength=top) / TRIES for kind, s in stay.items()}
        weight = np.divide(spread["main"], spread["matched"], out=np.zeros(top), where=spread["matched"] > 0)[stay["matched"]]
        pool_out = {"drives_in_units": int(pool.failing[inside].sum()), "drives_kept": {kind: float(s.mean()) for kind, s in stay.items()},
                    "main_deals_out_of_reach": float(spread["main"][spread["matched"] == 0].sum()), "effective_deals": float(weight.sum() ** 2 / (weight ** 2).sum()), "leads": {}}
        rows = sorted({row for _, row in deals["main"]})
        for row in rows:
            for rival in ("B3_behaviour", "B3_infraction"):
                if row != rival and not (row == "B3_behaviour"):
                    a, b = (deals[k]["rank_averaged", row] - deals[k]["rank_averaged", rival] for k in ("main", "matched"))
                    order = np.sort(a)
                    low = (TRIES - np.searchsorted(order, b - own.TIE) + 1) / (TRIES + 1) <= 0.05
                    pool_out["leads"][f"{row} - {rival}"] = {"plain": float(low.mean()), "weighted": float((low * weight).sum() / weight.sum()),
                                                             "mean": [float(a.mean()), float(b.mean()), float((b * weight).sum() / weight.sum())]}
        out[key] = pool_out
    (calibrate.OUT / "followup-kept.json").write_text(json.dumps(out, indent=1) + "\n")


def show() -> None:
    found = json.loads((calibrate.OUT / "followup-twins.json").read_text())
    print("F1. L3 on pools of H29's shape, matched shares of the locked lead: 0.05 or less; 0.01; 0.001")
    for name, r in found["rates"].items():
        print(f"  {name}: {calibrate.rate(r['0.05'], found['list_pairs'])}; {r['0.01'] / found['list_pairs']:.4f}; {r['0.001'] / found['list_pairs']:.4f}")
    print("F2. Rate of main shares of 0.05 or less when matched deals stand in for the truth: plain (as D63's C2), and weighted to keep as many drives in place as main deals do")
    for key, p in json.loads((calibrate.OUT / "followup-kept.json").read_text()).items():
        print(f"  {key}: failing drives left in their real unit, main {p['drives_kept']['main']:.1f}, matched {p['drives_kept']['matched']:.1f} of {p['drives_in_units']}; "
              f"matched deals after weighting count as {p['effective_deals']:.0f}; main deals that keep a number no matched deal keeps {p['main_deals_out_of_reach']:.4f}")
        for name, r in p["leads"].items():
            print(f"    {name:31s}plain {r['plain']:.3f}, weighted {r['weighted']:.3f} | mean lead: main {r['mean'][0]:+.4f}, matched {r['mean'][1]:+.4f}, weighted {r['mean'][2]:+.4f}")


if __name__ == "__main__":
    {"twins": twins, "kept": kept, "show": show}[sys.argv[1]]()
