"""Code audit r53: this audit's recount against D59's results.json, D56's and D57's committed nulls, and D26's points.

Seed 59 (D59's stream) must equal D59 field for field. Seeds 53 and 1059 are fresh streams: each quantile is placed by the
mid-rank share of D59's value in the fresh null (expected q, standard error sqrt(2 q (1 - q) / N) for two streams); means,
SDs and counts by their binomial or normal standard errors; d by bootstrap standard errors of the two null medians. Words are
compared one by one. Prints a summary; every mismatch or |z| > 4 is listed.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261227-r53/compare.py > results/h21/code-audit-20261227-r53/compare.txt
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
spec = importlib.util.spec_from_file_location("recount_r53", HERE / "recount.py")
r53 = importlib.util.module_from_spec(spec)
sys.modules["recount_r53"] = r53
spec.loader.exec_module(r53)

D59 = json.loads((REPO / "results/h21/d59-collapsed-size-null/results.json").read_text())
FRESH = (53, 1059)
Z_FLAG, BOOT = 4.0, 400
out_lines: list[str] = []


def say(text: str) -> None:
    out_lines.append(text)
    print(text)


def mine(seed: int) -> tuple[dict, dict]:
    return (json.loads((HERE / f"recount-seed{seed}.json").read_text()),
            dict(np.load(HERE / f"null-seed{seed}.npz")))


def cells(pool: str):
    p = D59["pools"][pool]
    for s, metrics in p["cells"].items():
        for m, c in metrics.items():
            for row in c["rows"]:
                yield s, m, row


# ---------- seed 59: equal to D59, field by field ----------

def exact(seed59: dict, raw59: dict) -> None:
    gaps, words, n = [], [], 0

    def num(where: str, a: float, b: float) -> None:
        nonlocal n
        n += 1
        gaps.append((abs(a - b), where))

    def word(where: str, a, b) -> None:
        nonlocal n
        n += 1
        if a != b:
            words.append((where, a, b))

    for pool, p in D59["pools"].items():
        me = seed59["pools"][pool]
        ref = r53.committed(pool)
        for key in ("routes", "failing", "failing_by_seed", "units"):
            word(f"{pool} {key}", me[key], p[key])
        q1 = {}
        for s, m, row in cells(pool):
            theirs, ours = p["cells"][s][m]["rows"][row], me["cells"][s][m][row]
            for lv in r53.LEVELS:
                t, o = theirs[lv], ours[lv]
                where = f"{pool} {s} {m} {row} {lv}"
                for k in ("mean", "sd", "min", "max"):
                    num(f"{where} null {k}", o["null"][k], t["null"][k])
                for q in r53.QUANTILES:
                    num(f"{where} q{q}", o["null"]["quantiles"][q], t["null"]["quantiles"][q])
                num(f"{where} real", o["real"], t["real"]["value"])
                num(f"{where} p", o["p"], t["real"]["share_at_or_above"])
                num(f"{where} strictly", o["strictly_above"] / 1e4, t["real"]["share_strictly_above"])
                word(f"{where} count", o["count"], t["real"]["at_or_above_count"])
                word(f"{where} place", o["place"], t["real"]["word"])
                word(f"{where} answer", o["answer"], t["answer"])
                for k in ("margin", "times_null", "margin_over_sd"):
                    num(f"{where} {k}", o[k], t[k])
            before = ref["readings"][row][s][m]
            change = ("kept" if before["answer"] == ours["any"]["answer"]
                      else "lost" if before["answer"] == r53.ABOVE else "gained")
            word(f"{pool} {s} {m} {row} change", change, theirs["change"])
            word(f"{pool} {s} {m} {row} route answer = committed", ours["route"]["answer"] == before["answer"],
                 theirs["route_answer_matches_committed"])
            word(f"{pool} {s} {m} {row} route place = committed", ours["route"]["place"] == before["real"]["word"],
                 theirs["route_place_matches_committed"])
            word(f"{pool} {s} {m} {row} committed answer", before["answer"], theirs["committed"]["answer"])
            num(f"{pool} {s} {m} {row} committed median", before["null"]["quantiles"]["50"], theirs["committed"]["null_median"])
            if (s, m) == ("primary", "rank_averaged"):
                q1[row] = {"answer": ours["any"]["answer"], "place": ours["any"]["place"], "change": change}
        for s, metrics in p["cells"].items():
            for m, c in metrics.items():
                t, o = c["comparison"], me["cells"][s][m]["comparison"]
                for lv in r53.LEVELS:
                    num(f"{pool} {s} {m} d {lv}", o[lv]["d"], t[lv]["difference"])
                    num(f"{pool} {s} {m} lead {lv}", o[lv]["lead"], t[lv]["m23_minus_B3_behaviour"])
                    num(f"{pool} {s} {m} gap {lv}", o[lv]["gap"], t[lv]["null_median_gap"])
                    word(f"{pool} {s} {m} margin word {lv}", o[lv]["word"], t[lv]["word"])
                committed_word = r53.committed(pool)["comparison"][s][m]["word"]
                word(f"{pool} {s} {m} committed margin word", committed_word, t["committed_word"])
                order = "the order is kept" if committed_word == o["any"]["word"] else "the order changes"
                word(f"{pool} {s} {m} order", order, t["order"])
                word(f"{pool} {s} {m} route margin word = committed", o["route"]["word"] == committed_word,
                     t["route_word_matches_committed"])
        not_above = [row for row, c in q1.items() if c["answer"] != r53.ABOVE]
        headline = ("every row still scores above its own-shape null" if not not_above else
                    f"{len(q1) - len(not_above)} of {len(q1)} rows still score above their own-shape null; "
                    f"not: {', '.join(not_above)}")
        word(f"{pool} q1 per row", q1, {k: dict(v) for k, v in p["answers"]["q1_per_row"].items()})
        word(f"{pool} q1 headline", headline, p["answers"]["q1"])
        for s, units in p["per_unit_any"].items():
            for row, per in units.items():
                for u, x in per.items():
                    num(f"{pool} per unit {s} {row} {u} real", me["per_unit_any"][s][row][u]["real"], x["real"])
                    num(f"{pool} per unit {s} {row} {u} null mean", me["per_unit_any"][s][row][u]["null_mean"], x["null_mean"])
        st_t, st_o = p["structure"], me["structure"]
        word(f"{pool} failing items", st_o["failing_items"], st_t["failing_items"])
        word(f"{pool} unit items", st_o["unit_items"], st_t["unit_items"])
        for row, x in st_t["rows"].items():
            for k in x:
                word(f"{pool} structure {row} {k}", st_o["rows"][row][k], x[k])
        for key, share in p["gate"]["median_gate"]["shares"].items():
            row, s, m = key.split(" ")
            series = raw59[f"{pool}/{s}/{m}/{row}/route"]
            median = ref["readings"][row][s][m]["null"]["quantiles"]["50"]
            mid = (np.sum(series < median - r53.EPS) + np.sum(np.abs(series - median) <= r53.EPS) / 2) / len(series)
            num(f"{pool} median gate {key}", float(mid), share)
    gaps.sort(reverse=True)
    say(f"seed 59 against D59: {n} fields compared; largest numeric difference {gaps[0][0]:.1e} ({gaps[0][1]}); "
        f"{len(words)} word or count mismatches")
    for w in words:
        say(f"  MISMATCH {w}")


# ---------- fresh streams: within Monte Carlo error ----------

def mid_share(series: np.ndarray, value: float) -> float:
    return float((np.sum(series < value - r53.EPS) + np.sum(np.abs(series - value) <= r53.EPS) / 2) / len(series))


def median_se(series: np.ndarray, rng: np.random.Generator) -> float:
    picks = rng.integers(0, len(series), size=(BOOT, len(series)))
    return float(np.median(series[picks], axis=1).std())


def fresh(seed: int, data: dict, raw: dict, raw59: dict) -> dict:
    """z of every quantile, mean, SD and count against D59; words that change; d with its Monte Carlo standard error."""
    zs, changes, d_rows, shares = [], [], [], {}
    rng = np.random.default_rng(seed)
    for pool, p in D59["pools"].items():
        me = data["pools"][pool]
        for s, m, row in cells(pool):
            for lv in r53.LEVELS:
                t, o = p["cells"][s][m]["rows"][row][lv], me["cells"][s][m][row][lv]
                series = raw[f"{pool}/{s}/{m}/{row}/{lv}"]
                n = len(series)
                where = f"{pool} {s} {m} {row} {lv}"
                for q in r53.QUANTILES:
                    f = float(q) / 100
                    zs.append(((mid_share(series, t["null"]["quantiles"][q]) - f) / np.sqrt(2 * f * (1 - f) / n),
                               f"{where} q{q}"))
                sd = t["null"]["sd"]
                zs.append(((o["null"]["mean"] - t["null"]["mean"]) / (sd * np.sqrt(2 / n)), f"{where} mean"))
                zs.append(((o["null"]["sd"] - sd) / (sd / np.sqrt(n)), f"{where} sd"))
                c1, c2 = o["count"], t["real"]["at_or_above_count"]
                pooled = (c1 + c2) / (2 * n)
                zs.append(((c1 - c2) / np.sqrt(2 * n * pooled * (1 - pooled)) if 0 < pooled < 1 else 0.0, f"{where} count"))
                for k, theirs in (("place", t["real"]["word"]), ("answer", t["answer"])):
                    if o[k] != theirs:
                        changes.append((where, k, theirs, o[k], c2, c1))
                if (pool, s, m, row, lv) == ("two_seed", "primary", "rank_averaged", "B3_behaviour", "any"):
                    shares[seed] = (c1, o["p"])
        for s, metrics in p["cells"].items():
            for m, c in metrics.items():
                for lv in r53.LEVELS:
                    se = np.hypot(*(median_se(raw59[f"{pool}/{s}/{m}/{row}/{lv}"], rng) for row in ("m23", "B3_behaviour")))
                    t, o = c["comparison"][lv], me["cells"][s][m]["comparison"][lv]
                    d_rows.append((pool, s, m, lv, t["difference"], o["d"], (o["d"] - t["difference"]) / (se * np.sqrt(2)),
                                   t["word"], o["word"], se))
    zs.sort(key=lambda x: -abs(x[0]))
    say(f"seed {seed}: {len(zs)} quantiles, means, SDs and counts against D59; largest |z| {abs(zs[0][0]):.2f} ({zs[0][1]}); "
        f"{sum(abs(z) > 2 for z, _ in zs)} above 2, {sum(abs(z) > 3 for z, _ in zs)} above 3, "
        f"{sum(abs(z) > Z_FLAG for z, _ in zs)} above {Z_FLAG}")
    for z, where in zs[:5]:
        say(f"  z {z:+.2f} {where}")
    say(f"seed {seed}: {len(changes)} place or answer words differ from D59")
    for where, k, theirs, ours, c2, c1 in changes:
        say(f"  {where} {k}: D59 {theirs!r} ({c2}), seed {seed} {ours!r} ({c1})")
    flips = [r for r in d_rows if r[7] != r[8]]
    worst = max(d_rows, key=lambda r: abs(r[6]))
    say(f"seed {seed}: {len(d_rows)} d values; {len(flips)} margin words differ; largest |z| {abs(worst[6]):.2f} "
        f"({' '.join(worst[:4])}: D59 {worst[4]:+.4f}, here {worst[5]:+.4f}, one-stream SE {worst[9]:.5f})")
    for r in d_rows:
        say(f"  d {' '.join(r[:4])}: D59 {r[4]:+.4f} ({r[7]}), seed {seed} {r[5]:+.4f} ({r[8]})")
    return shares


def route_vs_committed(data: dict, raw: dict, seed: int) -> None:
    """Part 3: route-level nulls of this stream against D56's and D57's committed nulls (their own generators 56 and 57)."""
    zs, words = [], []
    for pool in D59["pools"]:
        ref = r53.committed(pool)
        me = data["pools"][pool]
        for s, m, row in cells(pool):
            o, t = me["cells"][s][m][row]["route"], ref["readings"][row][s][m]
            series = raw[f"{pool}/{s}/{m}/{row}/route"]
            for q in r53.QUANTILES:
                f = float(q) / 100
                zs.append(((mid_share(series, t["null"]["quantiles"][q]) - f) / np.sqrt(2 * f * (1 - f) / len(series)),
                           f"{pool} {s} {m} {row} q{q}"))
            for k, theirs in (("answer", t["answer"]), ("place", t["real"]["word"])):
                if o[k] != theirs:
                    words.append(f"{pool} {s} {m} {row} {k}: committed {theirs!r} ({t['real']['at_or_above_count']}), "
                                 f"seed {seed} {o[k]!r} ({o['count']})")
        for s, metrics in me["cells"].items():
            for m, c in metrics.items():
                if c["comparison"]["route"]["word"] != ref["comparison"][s][m]["word"]:
                    words.append(f"{pool} {s} {m} margin word differs")
    zs.sort(key=lambda x: -abs(x[0]))
    say(f"seed {seed} route level against D56/D57's committed nulls: {len(zs)} quantiles, largest |z| {abs(zs[0][0]):.2f} "
        f"({zs[0][1]}), {sum(abs(z) > Z_FLAG for z, _ in zs)} above {Z_FLAG}; {len(words)} words differ")
    for w in words:
        say(f"  {w}")


def main() -> None:
    seed59, raw59 = mine(59)
    exact(seed59, raw59)
    shares = {}
    for seed in FRESH:
        data, raw = mine(seed)
        shares |= fresh(seed, data, raw, raw59)
    for seed in (59, *FRESH):
        data, raw = mine(seed)
        route_vs_committed(data, raw, seed)
    c59 = D59["pools"]["two_seed"]["cells"]["primary"]["rank_averaged"]["rows"]["B3_behaviour"]["any"]["real"]
    total = c59["at_or_above_count"] + sum(c for c, _ in shares.values())
    n = 10_000 * (1 + len(shares))
    p = total / n
    se10k = math.sqrt(p * (1 - p) / 10_000)
    flip = 0.5 * (1 + math.erf(-((p - 0.025) / se10k) / math.sqrt(2)))
    say("B3-behaviour, two-seed H27, primary rank-averaged, collapsed (real 0.1238): draws at or above")
    say(f"  seed 59 (D59's stream) {c59['at_or_above_count']}, "
        + ", ".join(f"seed {s} {c} ({q:.4f})" for s, (c, q) in shares.items()))
    say(f"  pooled over {n:,} draws: {total} ({p:.4f}); one 10,000-draw stream has SE {se10k:.4f}, so the line is "
        f"{(p - 0.025) / se10k:.2f} SE below the pooled share; chance a fresh 10,000-draw stream reads below 0.025: "
        f"{flip:.3f}")
    (HERE / "compare.txt").write_text("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
