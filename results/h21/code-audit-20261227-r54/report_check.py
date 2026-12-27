"""Code audit r54: check D60's report.md and protocol.md numbers against results.json and the committed D56, D57, D59 and
lead sources. Reads committed JSON only; computes nothing new on any pool.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261227-r54/report_check.py > results/h21/code-audit-20261227-r54/report_check.txt
"""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D60_DIR = REPO / "results/h21/d60-margin-d-interval"
R = json.loads((D60_DIR / "results.json").read_text())
REPORT = (D60_DIR / "report.md").read_text().splitlines()
PROTOCOL_PATH = REPO / "docs/research/experiments/d60-margin-d-interval/protocol.md"
PROTOCOL = PROTOCOL_PATH.read_text().splitlines()
H21 = REPO / "results/h21"
D56 = json.loads((H21 / "d56-h21b-size-null/results.json").read_text())
D57 = json.loads((H21 / "d57-h27-size-null/results.json").read_text())
D59 = json.loads((H21 / "d59-collapsed-size-null/results.json").read_text())
POOLS = ("h21b", "two_seed", "three_seed")
LEVELS, METRICS, ROWS, RIVALS = ("route", "any"), ("rank_averaged", "top10"), ("m23", "B3_behaviour", "B3_infraction"), \
    ("B3_behaviour", "B3_infraction")
NUM = re.compile(r"[+-−]?\d+\.\d+")
problems: list[str] = []


def nums(text: str) -> list[float]:
    return [float(x.replace("−", "-")) for x in NUM.findall(text)]


def check(label: str, ok: bool, detail: str = "") -> None:
    print(f"{'ok  ' if ok else 'FAIL'} {label}{': ' + detail if detail else ''}")
    if not ok:
        problems.append(label)


def contrasts():
    for pool in POOLS:
        for lv in LEVELS:
            for m in METRICS:
                for rival in RIVALS:
                    yield pool, lv, m, rival, R["pools"][pool]["cells"][lv][m]["contrasts"][rival]


def committed_margin(pool: str, lv: str, m: str, row: str) -> float:
    if lv == "any":
        return D59["pools"][pool]["cells"]["primary"][m]["rows"][row]["any"]["margin"]
    if pool == "h21b":
        return D56["readings"][row]["primary"][m]["margin"]
    return D57["pools"][pool]["readings"][row][m]["margin"]


def part1_provenance() -> None:
    sha = hashlib.sha256(PROTOCOL_PATH.read_bytes()).hexdigest()
    check("protocol sha256 in results.json equals the committed protocol", R["protocol_sha256"] == sha, sha[:8])
    check("report's run time 1,331.4 s", R["seconds"] == 1331.4, str(R["seconds"]))
    check("inner draws 10,000, generator 60", R["inner_draws"] == 10_000 and R["generator"].endswith("(60)"))
    files = {f: h for pool in POOLS for f, h in R["pools"][pool]["inputs_sha256"].items()}
    bad = [f for f, h in files.items() if hashlib.sha256((REPO / f).read_bytes()).hexdigest() != h]
    check(f"all {len(files)} input files hashed in results.json match the files here", not bad, str(bad))


def part3_protocol_table() -> None:
    """The protocol's 'Already known' table: every margin and d against D56, D57 and D59 (4 decimals)."""
    names = {"H21b primary": "h21b", "H27 two-seed": "two_seed", "H27 three-seed": "three_seed"}
    level = {"route": "route", "collapsed": "any"}
    metric = {"rank-averaged": "rank_averaged", "top-10": "top10"}
    seen = 0
    for line in PROTOCOL:
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) != 6 or not cells[0].count(",") == 2:
            continue
        pool_name, lv, m = [c.strip() for c in cells[0].split(",")]
        if pool_name not in names or "margin" in cells[1]:
            continue
        pool, lv, m = names[pool_name], level[lv], metric[m]
        mm = {row: committed_margin(pool, lv, m, row) for row in ROWS}
        want = [mm["m23"], mm["B3_behaviour"], mm["m23"] - mm["B3_behaviour"], mm["B3_infraction"], mm["m23"] - mm["B3_infraction"]]
        got = [nums(c)[0] for c in cells[1:]]
        bad = [(g, round(w, 4)) for g, w in zip(got, want) if abs(g - w) > 0.00005 + 1e-12]
        seen += 1
        check(f"protocol table {pool} {lv} {m}", not bad, f"{bad}" if bad else "")
    check("protocol 'Already known' rows checked", seen == 12, str(seen))


def part3_identity() -> None:
    worst = max((abs(c["identity"]["difference"]) / c["identity"]["se"], pool, lv, m, rival, c["identity"]["difference"])
                for pool, lv, m, rival, c in contrasts())
    check("identity d within 4 SE of committed d in all 24 cells", worst[0] <= 4, f"largest {worst[0]:.2f} SE at {worst[1:]}")
    for pool, lv, m, rival, c in contrasts():
        committed = committed_margin(pool, lv, m, "m23") - committed_margin(pool, lv, m, rival)
        assert abs(committed - c["identity"]["committed_d"]) < 1e-12, (pool, lv, m, rival)
    print("     every committed_d in results.json equals the committed margins' difference to 1e-12")


def part_report_claims() -> None:
    cs = list(contrasts())
    gaps = []
    for pool in POOLS:
        for lv in LEVELS:
            for m in METRICS:
                med = {row: (D59["pools"][pool]["cells"]["primary"][m]["rows"][row]["any"]["null"]["quantiles"]["50"]
                             if lv == "any" else D56["readings"][row]["primary"][m]["null"]["quantiles"]["50"] if pool == "h21b"
                             else D57["pools"][pool]["readings"][row][m]["null"]["quantiles"]["50"]) for row in ROWS}
                gaps += [abs(med["m23"] - med[r]) for r in RIVALS]
    check("protocol: committed null medians of m23 and each rival within 0.009 in every cell", max(gaps) < 0.009,
          f"largest {max(gaps):.4f}")
    gap_w = [c["gap"]["width"] for *_, c in cs]
    d_w = [c["d"]["width"] for *_, c in cs]
    check("gap 95% range 0.003 to 0.020 wide; d 0.10 to 0.32", round(min(gap_w), 3) == 0.003 and round(max(gap_w), 3) == 0.020
          and round(min(d_w), 2) == 0.10 and round(max(d_w), 2) == 0.32,
          f"gap {min(gap_w):.4f}-{max(gap_w):.4f}, d {min(d_w):.4f}-{max(d_w):.4f}")
    outside = [(c["gap"]["interval"][0] > c["gap"]["point"]) for *_, c in cs
               if not c["gap"]["interval"][0] <= c["gap"]["point"] <= c["gap"]["interval"][1]]
    check("gap interval misses its point in 14 of 24, above in 13", len(outside) == 14 and sum(outside) == 13,
          f"{len(outside)} miss, {sum(outside)} above")
    centred = [(pool, lv, m, row) for pool in POOLS for lv in LEVELS for m in METRICS for row in ROWS
               if sum(R["pools"][pool]["cells"][lv][m]["rows"][row]["null_median"]["interval"]) / 2
               <= R["pools"][pool]["cells"][lv][m]["rows"][row]["null_median"]["point"]]
    check("every null median's 95% range centred above its point (36)", not centred, f"not: {centred}")
    rise = {}
    for pool in POOLS:
        for lv in LEVELS:
            for m in METRICS:
                for row in ROWS:
                    x = R["pools"][pool]["cells"][lv][m]["rows"][row]["null_median"]
                    rise[(pool, lv, m, row)] = sum(x["interval"]) / 2 - x["point"]
    more = {rival: sum(rise[(p, lv, m, "m23")] > rise[(p, lv, m, rival)] for p in POOLS for lv in LEVELS for m in METRICS)
            for rival in RIVALS}
    check("m23's null median rises more than B3-behaviour's in 12 of 12, B3-infraction's in 8 of 12",
          more == {"B3_behaviour": 12, "B3_infraction": 8}, str(more))
    below = [x for pool, lv, m, rival, c in cs if rival == "B3_behaviour"
             for x in (c["lead"]["interval"][0] - c["d"]["interval"][0], c["lead"]["interval"][1] - c["d"]["interval"][1])]
    check("against B3-behaviour, d's ends sit 0.001 to 0.027 below the lead's", round(min(below), 3) == 0.001
          and round(max(below), 3) == 0.027 and min(below) > 0, f"{min(below):.4f} to {max(below):.4f}")
    ratios = [c["width_ratio"] for *_, c in cs]
    check("width ratio 0.981 to 1.016, all 'about as wide'", round(min(ratios), 3) == 0.981 and round(max(ratios), 3) == 1.016
          and all(c["width_word"].startswith("about") for *_, c in cs), f"{min(ratios):.4f} to {max(ratios):.4f}")
    check("d's word equals the lead's in all 24 cells", all(c["same_word_as_lead"] for *_, c in cs))
    words = {(pool, lv, m, rival): c["d"]["word"] for pool, lv, m, rival, c in cs if c["d"]["word"] != "interval includes 0"}
    check("only two-seed rank-averaged B3-infraction cells (route, collapsed) are below 0",
          words == {("two_seed", "route", "rank_averaged", "B3_infraction"): "below 0",
                    ("two_seed", "any", "rank_averaged", "B3_infraction"): "below 0"}, str(words))
    near = min((abs(c["d"]["interval"][int(abs(c["d"]["interval"][1]) < abs(c["d"]["interval"][0]))])
                / c["d"]["end_se"][int(abs(c["d"]["interval"][1]) < abs(c["d"]["interval"][0]))], pool, lv, m, rival)
               for pool, lv, m, rival, c in cs)
    check("no word on the edge; nearer end at least 4.8 SEs from 0", not any(c["d"]["on_edge"] for *_, c in cs)
          and round(near[0], 1) >= 4.8, f"smallest {near[0]:.2f} at {near[1:]}")
    mc = max((max(c["monte_carlo"]["largest_median_se"].values()), pool, lv, m, rival) for pool, lv, m, rival, c in cs)
    share = max(max(c["monte_carlo"]["largest_median_se"].values()) / c["monte_carlo"]["limit"] for *_, c in cs)
    check("largest median SE 0.00093 (H21b, collapsed, top-10, B3-infraction); at most 0.039 of the limit; limit >= 25x",
          round(mc[0], 5) == 0.00093 and mc[1:] == ("h21b", "any", "top10", "B3_infraction") and round(share, 3) <= 0.039
          and 1 / share >= 25, f"{mc}; largest share {share:.4f} (limit {1 / share:.1f}x)")
    split = max((max(abs(a - b) for a, b in zip(c["split_half"]["first_half"], c["split_half"]["second_half"])), pool, lv, m, rival)
                for pool, lv, m, rival, c in cs)
    check("split halves differ by at most 0.0016 (three-seed, collapsed, top-10)", round(split[0], 4) == 0.0016
          and split[1:3] == ("three_seed", "any") and split[3] == "top10", f"{split}")
    ends = [(se, pool, lv, m, rival, i) for pool, lv, m, rival, c in cs for i, se in enumerate(c["d"]["end_se"])]
    lows = [e for e in ends if e[5] == 0]
    print(f"     lower ends only: {min(lows)[0]:.4f} to {max(lows)[0]:.4f}; upper ends "
          f"{min(e for e in ends if e[5] == 1)[0]:.4f} to {max(e for e in ends if e[5] == 1)[0]:.4f}")
    check("d's end SEs 0.0016 to 0.0126; largest three-seed route top-10 lower end",
          round(min(ends)[0], 4) == 0.0016 and round(max(ends)[0], 4) == 0.0126 and max(ends)[1:4] == ("three_seed", "route", "top10")
          and max(ends)[5] == 0, f"min {min(ends)}, max {max(ends)}")
    for label, pool, row, want in (("H21b m23", "h21b", "m23", [0.0959, 0.0085, 0.1744]),
                                   ("H21b B3-behaviour", "h21b", "B3_behaviour", [0.0427, -0.0092, 0.0799]),
                                   ("two-seed m23", "two_seed", "m23", [0.0317, -0.0066, 0.0672]),
                                   ("two-seed B3-behaviour", "two_seed", "B3_behaviour", [0.0256, -0.0017, 0.1078])):
        x = R["pools"][pool]["cells"]["route"]["rank_averaged"]["rows"][row]["margin"]
        got = [round(x["point"], 4), *(round(v, 4) for v in x["interval"])]
        check(f"headline margin {label}", got == want, f"{got}")
    m23 = R["pools"]["h21b"]["cells"]["route"]["rank_averaged"]["rows"]["m23"]["null_median"]
    check("m23's H21b null median 0.0941 [0.0869, 0.1257]",
          [round(m23["point"], 4), *(round(v, 4) for v in m23["interval"])] == [0.0941, 0.0869, 0.1257])
    print(f"     mean share of distinct pairs in one draw: 1 - 0.99^100 = {1 - 0.99 ** 100:.4f}")


def part_gate() -> None:
    want = {"h21b": (51, 13, 1.4e-16, 0.0163), "two_seed": (27, 5, 0.0, 0.0073), "three_seed": (39, 9, 1.5e-16, 0.0095)}
    for pool, (values, leads, diff, share) in want.items():
        g = R["pools"][pool]["gate"]
        check(f"gate {pool}: {values} values, {leads} lead intervals, largest {diff:.1e}, shares within {share}",
              g["values_checked"] == values and g["lead_intervals_checked"] == leads and f"{g['largest_difference']:.1e}" == f"{diff:.1e}"
              and round(g["median_gate"]["furthest_from_half"], 4) == share,
              f"{g['values_checked']}, {g['lead_intervals_checked']}, {g['largest_difference']:.2e}, "
              f"{g['median_gate']['furthest_from_half']:.4f}")


def part_tables() -> None:
    """Every number in report.md's three pool tables and the answer lines, against results.json at 4 (ratio 3) decimals."""
    section, checked = None, 0
    pools = {"## H21b": "h21b", "## H27 two-seed": "two_seed", "## H27 three-seed": "three_seed"}
    level, metric = {"route": "route", "collapsed": "any"}, {"rank-averaged": "rank_averaged", "top-10": "top10"}
    rival = {"B3-behaviour": "B3_behaviour", "B3-infraction": "B3_infraction"}
    for n, line in enumerate(REPORT, 1):
        section = next((p for k, p in pools.items() if line.startswith(k)), section if not line.startswith("## ") else None)
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if section is None or len(cells) < 5 or cells[0].startswith(("Level", "---")):
            continue
        lv, m, rv = [x.strip() for x in cells[0].split(",")[:3]]
        rv = rv.split(" (")[0]
        c = R["pools"][section]["cells"][level[lv]][metric[m]]["contrasts"][rival[rv]]
        parts = [p for p in cells[1:] if NUM.search(p)]
        want = [c[k][f] for k in ("d", "lead", "gap") for f in ("point",)]
        got = [nums(p) for p in parts]
        expect = [[c["d"]["point"], *c["d"]["interval"]], [c["lead"]["point"], *c["lead"]["interval"]],
                  [c["gap"]["point"], *c["gap"]["interval"]], [c["width_ratio"]]]
        ok = all(len(g) == len(e) and all(round(a, 4 if len(e) > 1 else 3) == round(b, 4 if len(e) > 1 else 3) or
                                          abs(a - round(b, 4 if len(e) > 1 else 3)) < 1e-9 for a, b in zip(g, e))
                 for g, e in zip(got, expect))
        word = next((p for p in cells if p.startswith("*")), None)
        if word:
            ok &= word.strip("*") in c["d"]["word"]
        del want
        checked += 1
        check(f"report.md:{n} {section} {lv} {m} {rv}", ok, "" if ok else f"{got} against {expect}")
    check("table rows checked", checked == 24, str(checked))


if __name__ == "__main__":
    part1_provenance()
    part3_protocol_table()
    part3_identity()
    part_report_claims()
    part_gate()
    part_tables()
    print(f"\nproblems: {len(problems)}")
    for p in problems:
        print("  " + p)
