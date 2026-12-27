"""Code audit r51: the recount against D57's results.json, field by field.

Seed 57 (D57's own stream) should match every field. Seeds 51 and 5151 (fresh streams) should differ by Monte Carlo noise
only: quantile gaps in standard errors (each stream's resampled SE, combined), counts in binomial standard errors, and
every fixed word.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261226-r51/compare.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D57 = json.loads((REPO / "results/h21/d57-h27-size-null/results.json").read_text())
ROWS = ("m23", "m40", "j09", "B3_behaviour", "B3_infraction", "query-mean", "img-mean-allseq")
METRICS = ("rank_averaged", "top10")
POOLS = ("two_seed", "three_seed")


def fields(theirs: dict, mine: dict) -> list[tuple[str, object, object]]:
    """(name, D57 value, recount value) for every field both files hold."""
    out = []
    for pool in POOLS:
        t, m = theirs["pools"][pool], mine["pools"][pool]
        out += [(f"{pool} {k}", t[k], m[k]) for k in ("routes", "failing", "failing_by_seed", "units")]
        out += [(f"{pool} gate B1 {k}", t["gate"]["B1_random"][k], m["gate"]["B1_random"][k]) for k in METRICS]
        out += [(f"{pool} gate values checked", t["gate"]["values_checked"], m["gate"]["values_checked"])]
        for row in ROWS:
            ts, ms = t["structure"][row], m["structure"][row]
            out += [(f"{pool} structure {row} {k}", ts[k], ms[k]) for k in ("sizes", "memberships", "classes",
                                                                             "routes_in_two_or_more", "sizes_by_seed")]
            out += [(f"{pool} structure {row} groups", ts["groups"], len(ms["sizes"]))]
            out += [(f"{pool} gate {row} {k}", t["gate"]["rows"][row][k], m["real"][row][k]["row"]) for k in METRICS]
            out += [(f"{pool} gate {row} real units", t["gate"]["real_units"][row], m["real"][row]["rank_averaged"]["units"])]
            for metric in METRICS:
                tr, mr = t["readings"][row][metric], m["readings"][row][metric]
                where = f"{pool} {metric} {row}"
                out += [(f"{where} null {k}", tr["null"][k], mr[k]) for k in ("mean", "sd", "min", "max")]
                out += [(f"{where} null q{q}", v, mr["quantiles"][q]) for q, v in tr["null"]["quantiles"].items()]
                for part in ("real", "B1_random"):
                    out += [(f"{where} {part} value", tr[part]["value"], mr[part]["value"]),
                            (f"{where} {part} count", tr[part]["at_or_above_count"], mr[part]["at_or_above"]),
                            (f"{where} {part} share", tr[part]["share_at_or_above"], mr[part]["share_at_or_above"]),
                            (f"{where} {part} strictly", tr[part]["share_strictly_above"],
                             mr[part]["strictly_above"] / mine["draws"]),
                            (f"{where} {part} word", tr[part]["word"], mr[part]["word"])]
                out += [(f"{where} {k}", tr[k], mr[k]) for k in ("margin", "times_null", "null_median_over_B1",
                                                                  "real_over_B1", "answer")]
            for unit, tu in t["per_unit"][row].items():
                mu = m["per_unit"][row][unit]
                out += [(f"{pool} per unit {row} {unit} {k}", tu[k], mu[k]) for k in ("real", "null_mean",
                                                                                       "real_minus_null_mean")]
        for metric in METRICS:
            tc, mc = t["comparison"][metric], m["compared"][metric]
            out += [(f"{pool} {metric} compared {a}", tc[a], mc[b]) for a, b in (
                ("difference", "d"), ("m23_minus_B3_behaviour", "lead"), ("null_median_gap", "null_median_gap"),
                ("m23_margin", "m23_margin"), ("B3_behaviour_margin", "B3_behaviour_margin"), ("word", "word"))]
        out += [(f"{pool} answers", t["answers"], m["answers"])]
    return out


def gap(a, b) -> float:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b)
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return max((gap(x, y) for x, y in zip(a, b)), default=0.0)
    return 0.0 if a == b else math.inf


def same_stream(name: str) -> None:
    mine = json.loads((HERE / name).read_text())
    rows = fields(D57, mine)
    worst = max(rows, key=lambda x: gap(x[1], x[2]))
    unequal = [x for x in rows if gap(x[1], x[2]) > 1e-12]
    print(f"{name} ({mine['generator']}, {mine['draws']:,} draws): {len(rows)} fields compared; largest difference "
          f"{gap(worst[1], worst[2]):.2e} ({worst[0]}); {len(unequal)} fields differ by more than 1e-12")
    for x in unequal[:20]:
        print("   differs:", x)


def binomial_z(a: int, n_a: int, b: int, n_b: int) -> float:
    p = (a + b) / (n_a + n_b)
    se = math.sqrt(p * (1 - p) * (1 / n_a + 1 / n_b)) if 0 < p < 1 else 0.0
    return 0.0 if se == 0 else abs(a / n_a - b / n_b) / se


def new_stream(name: str) -> None:
    mine = json.loads((HERE / name).read_text())
    n = mine["draws"]
    print(f"\n{name} ({mine['generator']}, {n:,} draws) against D57 (seed 57, 10,000 draws):")
    worst_q, worst_count, words, largest_d, se_ratio = (0.0, ""), (0.0, ""), [], 0.0, []
    for pool in POOLS:
        t, m = D57["pools"][pool], mine["pools"][pool]
        for row in mine["rows"]:
            for metric in METRICS:
                tr, mr = t["readings"][row][metric], m["readings"][row][metric]
                for q, v in tr["null"]["quantiles"].items():
                    se = mr["quantile_se"][q] * math.sqrt(1 + n / 10_000)  # D57's own SE taken as 10,000-draw size
                    z = abs(mr["quantiles"][q] - v) / se if se else 0.0
                    if z > worst_q[0]:
                        worst_q = (z, f"{pool} {metric} {row} q{q}: D57 {v:.5f}, here {mr['quantiles'][q]:.5f}")
                for part in ("real", "B1_random"):
                    z = binomial_z(tr[part]["at_or_above_count"], 10_000, mr[part]["at_or_above"], n)
                    if z > worst_count[0]:
                        worst_count = (z, f"{pool} {metric} {row} {part}: D57 {tr[part]['at_or_above_count']} of 10,000, "
                                          f"here {mr[part]['at_or_above']} of {n:,}")
                    if tr[part]["word"] != mr[part]["word"]:
                        words.append(f"{pool} {metric} {row} {part} place: D57 '{tr[part]['word']}', here '{mr[part]['word']}'")
                if tr["answer"] != mr["answer"]:
                    words.append(f"{pool} {metric} {row} answer: D57 '{tr['answer']}', here '{mr['answer']}'")
        for metric in METRICS:
            if metric not in m["compared"]:
                continue
            tc, mc = t["comparison"][metric], m["compared"][metric]
            largest_d = max(largest_d, abs(tc["difference"] - mc["d"]))
            print(f"  {pool} {metric}: d D57 {tc['difference']:+.5f}, here {mc['d']:+.5f}; null-median gap D57 "
                  f"{tc['null_median_gap']:+.5f}, here {mc['null_median_gap']:+.5f}; word here '{mc['word']}'"
                  f"{'' if mc['word'] == tc['word'] else ' (CHANGED)'}")
            if metric == "rank_averaged":
                se = math.hypot(*(m["readings"][r][metric]["quantile_se"]["50"] for r in ("m23", "B3_behaviour")))
                se_ratio.append(f"{pool}: d {mc['d']:+.4f}, its stream SE about {se:.5f}, "
                                f"{(0.01 - abs(mc['d'])) / se:.0f} SE inside the band" if abs(mc["d"]) < 0.01 else
                                f"{pool}: d {mc['d']:+.4f}, its stream SE about {se:.5f}, "
                                f"{(abs(mc['d']) - 0.01) / se:.0f} SE past the band")
    print(f"  largest quantile gap: {worst_q[0]:.2f} combined SE ({worst_q[1]})")
    print(f"  largest count gap: {worst_count[0]:.2f} binomial SE ({worst_count[1]})")
    print(f"  largest d difference: {largest_d:.5f}")
    for line in se_ratio:
        print(f"  {line}")
    print(f"  words that change: {len(words)}")
    for w in words:
        print(f"    {w}")


if __name__ == "__main__":
    same_stream("recount-seed57.json")
    new_stream("recount-seed51.json")
    new_stream("recount-seed5151.json")
    long = json.loads((HERE / "recount-seed5151.json").read_text())
    print("\nTail shares near a word boundary (share at or above the real row):")
    for pool, metric, row in (("two_seed", "rank_averaged", "m23"), ("two_seed", "rank_averaged", "m40"),
                              ("two_seed", "rank_averaged", "B3_behaviour"), ("two_seed", "top10", "m23"),
                              ("two_seed", "top10", "m40"), ("three_seed", "rank_averaged", "img-mean-allseq"),
                              ("three_seed", "top10", "img-mean-allseq")):
        t = D57["pools"][pool]["readings"][row][metric]["real"]
        here = long["pools"][pool]["readings"][row][metric]["real"]
        p = here["share_at_or_above"]
        se10k = math.sqrt(p * (1 - p) / 10_000)
        print(f"  {pool} {metric} {row}: D57 {t['at_or_above_count']} of 10,000; seed 5151 {here['at_or_above']} of "
              f"{long['draws']:,} = {p:.5f}; on 10,000 draws its SE is {se10k:.5f}, so 0.025 is "
              f"{abs(0.025 - p) / se10k:.0f} SE away; chance a 10,000-draw stream gives 0 draws: "
              f"{math.exp(10_000 * math.log1p(-p)):.3f}")
    print("\nCells at 0 of 10,000 in D57 that the 100,000-draw stream reaches (real row, null maximum, count):")
    for pool in POOLS:
        for metric in METRICS:
            for row in ROWS:
                t = D57["pools"][pool]["readings"][row][metric]
                here = long["pools"][pool]["readings"][row][metric]
                if t["real"]["at_or_above_count"] == 0:
                    print(f"  {pool} {metric} {row}: real {t['real']['value']:.4f}; null maximum D57 {t['null']['max']:.4f}, "
                          f"seed 5151 {here['max']:.4f}; seed 5151 {here['real']['at_or_above']} of {long['draws']:,}"
                          f"{'  <- reached' if here['real']['at_or_above'] else ''}")
