"""Code audit r45: compare the recount (score.json) with D52's results.json (part A) and check report.md against it (part B).

    /opt/miniconda3/bin/python results/h21/code-audit-20261225-r45/compare_r45.py > results/h21/code-audit-20261225-r45/compare.txt
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D52 = REPO / "results/h21/d52-h28-seed-count"
NOT_RECOUNTED = {("protocol",), ("protocol_commit",), ("label",), ("seconds",)}
TOL = 1e-6
NUM = r"[+-]?\d+\.\d+"


def leaves(node, path=()):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from leaves(v, (*path, k))
    elif isinstance(node, list) and node and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in node):
        for i, v in enumerate(node):
            yield (*path, i), v
    else:
        yield path, node


def lookup(node, path):
    for k in path:
        node = node[k]
    return node


def part_a(stored: dict, mine: dict) -> list[str]:
    numbers, others, worst, worst_path, unequal, missing = 0, 0, 0.0, None, [], []
    gate_paths = []
    for path, value in leaves(stored):
        if path in NOT_RECOUNTED:
            continue
        try:
            got = lookup(mine, path)
        except (KeyError, IndexError, TypeError):
            missing.append(path)
            continue
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            numbers += 1
            if path[0] == "gate" and path[1] in ("largest_difference", "by_check"):
                gate_paths.append((path, value, got))
                continue
            diff = abs(value - got)
            if diff > worst:
                worst, worst_path = diff, path
            if diff > TOL:
                unequal.append((path, value, got))
        else:
            others += 1
            if value != got:
                unequal.append((path, value, got))
    out = ["PART A: every leaf of D52's results.json against the recount",
           f"numbers compared: {numbers} (of which {len(gate_paths)} are the gate's own differences, listed below)",
           f"largest difference over the other numbers: {worst:.3g} at {'/'.join(map(str, worst_path))}",
           f"words, lists and flags compared: {others}",
           f"leaves with no recount: {len(missing)} {missing}",
           f"leaves not recounted by design: {sorted('/'.join(p) for p in NOT_RECOUNTED)}",
           f"mismatches above {TOL:g} or unequal: {len(unequal)}"]
    out += [f"  MISMATCH {'/'.join(map(str, p))}: stored {v!r}, recount {g!r}" for p, v, g in unequal]
    out.append("gate differences (each side's own difference from the committed H28 and D46 values; both under 1e-4):")
    out += [f"  {'/'.join(map(str, p))}: run.py {v:.3g}, recount {g:.3g}" for p, v, g in gate_paths]
    return out


# ---------- part B ----------

class Checks:
    def __init__(self):
        self.rows: list[tuple[str, str, str, bool]] = []

    def number(self, where: str, printed: str, value: float):
        decimals = len(printed.split(".")[1]) if "." in printed else 0
        ok = abs(float(printed) - value) <= 0.5 * 10 ** -decimals + 1e-12
        self.rows.append((where, printed, f"{value:+.6f}", ok))

    def claim(self, where: str, text: str, ok: bool, detail=""):
        self.rows.append((where, text, str(detail), bool(ok)))


def cell_interval(text: str) -> tuple[str, str, str]:
    a, b, c = re.findall(NUM, text)
    return a, b, c


def table_lines(report: list[str], header_start: str) -> list[list[str]]:
    start = next(i for i, line in enumerate(report) if line.startswith(header_start))
    rows = []
    for line in report[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def seeds_key(text: str) -> str:
    return "+".join(re.findall(r"\d\d", text))


def subset_table(c: Checks, report: list[str], mine: dict):
    sub = mine["subsets"]
    rows = table_lines(report, "| Seeds | n | Routes")
    c.claim("subset table", "31 rows", len(rows) == 31, len(rows))
    for row in rows:
        k = seeds_key(row[0])
        s = sub[k]
        where = f"subset table {k}"
        c.claim(where, f"n {row[1]}", int(row[1]) == s["size"], s["size"])
        counts = [int(x) for x in re.findall(r"\d+", row[2])]
        c.claim(where, f"routes/failing/pairs {row[2]}", counts == [s["routes"], s["failing"], s["pairs"]],
                [s["routes"], s["failing"], s["pairs"]])
        c.number(where + " caption point", row[3], s["scorer"]["rank_averaged"]["points"]["caption"])
        for col, rival in zip(row[4:7], ("B3_behaviour", "B3_infraction", "m23")):
            cell = s["scorer"]["rank_averaged"]["minus"][rival]
            for printed, value in zip(cell_interval(col), [cell["delta"], *cell["interval"]]):
                c.number(f"{where} minus {rival}", printed, value)
            c.claim(f"{where} minus {rival}", "bold only when not 'includes 0'",
                    ("**" in col) == (cell["word"] != "includes 0"), cell["word"])
        emptied = [int(x) for x in re.findall(r"\d+", row[7])]
        e = s["emptied_runs"]
        c.claim(where, f"emptied {row[7]} (B3b, B3i, m23, caption)",
                emptied == [e["B3_behaviour"], e["B3_infraction"], e["m23"], e["caption"]], e)


def summary_table(c: Checks, report: list[str], mine: dict, header: str, metric: str, with_subsets: bool):
    rows = table_lines(report, header)
    names = {"minus B3-behaviour": "B3_behaviour", "minus B3-infraction": "B3_infraction", "minus m23": "m23"}
    rival = None
    for row in rows:
        rival = names.get(row[0], rival)
        n = row[1]
        s = mine["readings"][f"scorer:{metric}:{rival}"]["per_size"][n]
        where = f"per-size {metric} {rival} size {n}"
        cols = row[2:]
        if with_subsets:
            c.claim(where, f"subsets {cols[0]}", int(cols[0]) == s["subsets"], s["subsets"])
            cols = cols[1:]
        mean, low, high, sd, width = cols[:5]
        c.number(where + " mean", mean, s["mean_point"])
        if low:
            c.number(where + " min", low, s["min"])
            c.number(where + " max", high, s["max"])
            c.number(where + " sd (ddof 0)", sd, s["sd"])
        c.number(where + " mean width", width, s["mean_width"])
        rest = cols[5:]
        if with_subsets:
            if rest[0]:
                lo_w, hi_w = re.findall(NUM, rest[0])
                c.number(where + " min width", lo_w, s["min_width"])
                c.number(where + " max width", hi_w, s["max_width"])
            rest = rest[1:]
        above_text, below_text = rest[0].split("/")
        above, below = int(above_text.split(" of ")[0]), int(below_text)
        words = s["words"]
        c.claim(where, f"above/below {rest[0]}", (above, below) == (words.get("above 0", 0), words.get("below 0", 0)), words)


def width_table(c: Checks, report: list[str], mine: dict):
    rows = table_lines(report, "| Contrast | Metric | Slope")
    names = {"minus B3-behaviour": "B3_behaviour", "minus B3-infraction": "B3_infraction", "minus m23": "m23"}
    metrics = {"rank-averaged": "rank_averaged", "top-10": "top10"}
    for row in rows:
        r = mine["readings"][f"scorer:{metrics[row[1]]}:{names[row[0]]}"]["width_fit"]
        where = f"width table {row[0]} {row[1]}"
        c.number(where + " slope", row[2], r["primary_per_size_means"]["slope"])
        c.number(where + " check slope", row[3], r["check_all_subsets"]["slope"])
        c.number(where + " five/one", row[4], r["five_over_one"])
        c.claim(where, f"word '{row[5]}'", r["primary_per_size_means"]["word"].startswith(row[5]) and r["words_agree"],
                r["primary_per_size_means"]["word"])


def dropped_table(c: Checks, report: list[str], mine: dict):
    rows = table_lines(report, "| Seeds | Dropped")
    c.claim("dropped table", "31 rows", len(rows) == 31, len(rows))
    spec = [("empty_dropped", "rank_averaged", "B3_behaviour"), ("empty_dropped", "rank_averaged", "B3_infraction"),
            ("scorer", "top10", "B3_behaviour"), ("scorer", "top10", "B3_infraction"), ("scorer", "top10", "m23")]
    for row in rows:
        k = seeds_key(row[0])
        for col, (rule, metric, rival) in zip(row[1:], spec):
            for r in ({rule, "empty_dropped"} if metric == "top10" else {rule}):
                cell = mine["subsets"][k][r][metric]["minus"][rival]
                for printed, value in zip(cell_interval(col), [cell["delta"], *cell["interval"]]):
                    c.number(f"dropped table {k} {r} {metric} {rival}", printed, value)


def prose(c: Checks, mine: dict, stored46: dict, r38: dict):
    sub, rd = mine["subsets"], mine["readings"]
    prim = rd["scorer:rank_averaged:B3_behaviour"]
    drop = rd["empty_dropped:rank_averaged:B3_behaviour"]
    facts = mine["audit_facts"]
    words = lambda rule, metric, rival: [s[rule][metric]["minus"][rival]["word"] for s in sub.values()]
    by_size = lambda rule, metric, rival, n: {k: s[rule][metric]["minus"][rival]["delta"] for k, s in sub.items() if s["size"] == n}

    c.claim("Answer 1 :10", "all 31 primary intervals include 0", set(words("scorer", "rank_averaged", "B3_behaviour")) == {"includes 0"})
    for n, p in zip("12345", ["+0.016", "+0.014", "+0.016", "+0.019", "+0.021"]):
        c.number(f"Answer 1 :11 mean size {n}", p, prim["per_size"][n]["mean_point"])
    c.claim("Answer 1 :11-12", "five-seed point inside every smaller size; every mean centred",
            all(v["place"] == "inside the spread" and v["centre"].startswith("centred") for v in prim["against_five"]["by_size"].values()))
    for n, p in zip("12345", ["0.124", "0.101", "0.099", "0.097", "0.089"]):
        c.number(f"Answer 2 :13 mean width size {n}", p, prim["per_size"][n]["mean_width"])
    c.number("Answer 2 :14 slope", "-0.19", prim["width_fit"]["primary_per_size_means"]["slope"])
    c.number("Answer 2 :14 check slope", "-0.18", prim["width_fit"]["check_all_subsets"]["slope"])
    c.number("Answer 2 :15 five/one", "0.71", prim["width_fit"]["five_over_one"])
    c.number("Answer 2 :16 1/sqrt(5)", "0.45", prim["width_fit"]["five_over_one_if_root"])
    slopes = [w[f]["slope"] for w in (r["width_fit"] for r in rd.values()) for f in ("primary_per_size_means", "check_all_subsets")]
    all_words = {w[f]["word"] for w in (r["width_fit"] for r in rd.values()) for f in ("primary_per_size_means", "check_all_subsets")}
    c.claim("Answer 2 :16-17", "every rival, metric and rule gives 'shrinks slower'", all_words == {"shrinks slower than 1/sqrt(seeds)"}, all_words)
    c.number("Answer 2 :17 slopes from", "-0.23", min(slopes))
    c.number("Answer 2 :17 slopes to", "-0.17", max(slopes))
    inf = rd["scorer:rank_averaged:B3_infraction"]["per_size"]
    c.number("Answer 3 :18 B3-inf mean size 1", "+0.005", inf["1"]["mean_point"])
    c.claim("Answer 3 :19", "B3-inf mean within 0.001 of 0 at sizes 2-5", all(abs(inf[n]["mean_point"]) <= 0.001 for n in "2345"),
            [round(inf[n]["mean_point"], 5) for n in "2345"])
    c.claim("Answer 3 :19", "all 31 B3-inf intervals include 0", set(words("scorer", "rank_averaged", "B3_infraction")) == {"includes 0"})
    m23 = rd["scorer:rank_averaged:m23"]["per_size"]
    c.number("Answer 3 :20 m23 means from", "-0.048", min(m23[n]["mean_point"] for n in "12345"))
    c.number("Answer 3 :20 m23 means to", "-0.046", max(m23[n]["mean_point"] for n in "12345"))
    below = [k for k, s in sub.items() if s["scorer"]["rank_averaged"]["minus"]["m23"]["word"] == "below 0"]
    c.claim("Answer 3 :20", "one m23 interval below 0, seeds 28 + 30", below == ["28+30"], below)
    cell = sub["28+30"]["scorer"]["rank_averaged"]["minus"]["m23"]
    for p, v in zip(["-0.080", "-0.132", "-0.010"], [cell["delta"], *cell["interval"]]):
        c.number("Answer 3 :20 28+30 m23", p, v)
    t_b = words("scorer", "top10", "B3_behaviour")
    c.claim("Answer 4 :21", "top-10 B3-b above 0 on 27 of 31", t_b.count("above 0") == 27, t_b.count("above 0"))
    tb = rd["scorer:top10:B3_behaviour"]["per_size"]
    c.number("Answer 4 :22 top-10 means from", "+0.102", min(tb[n]["mean_point"] for n in "12345"))
    c.number("Answer 4 :22 top-10 means to", "+0.106", max(tb[n]["mean_point"] for n in "12345"))
    exceptions = [k for k, s in sub.items() if s["scorer"]["top10"]["minus"]["B3_behaviour"]["word"] != "above 0"]
    c.claim("Answer 4 :22", "exceptions 27, 28+31, 27+28+31, 27+28+29+31", exceptions == ["27", "28+31", "27+28+31", "27+28+29+31"], exceptions)
    t_i = words("scorer", "top10", "B3_infraction")
    c.claim("Answer 4 :23", "top-10 B3-inf above 0 on 21 of 31", t_i.count("above 0") == 21, t_i.count("above 0"))
    c.claim("Answer 4 :23", "top-10 m23 includes 0 on all 31", set(words("scorer", "top10", "m23")) == {"includes 0"})
    dep = mine["rule_dependence"]
    c.claim("Answer 5 :24", "no interval word changes under the dropped rule", all(not v["word_changes"] for v in dep.values()))
    change = facts["lead_change_dropped_minus_scorer"]
    c.claim("Answer 5 :25", "the lead never rises under the dropped rule", all(v <= 0 for v in change.values()))
    c.number("Answer 5 :25 falls by up to", "0.010", -min(change.values()))
    without = [-v for k, v in change.items() if "28" not in k]
    with28 = [-v for k, v in change.items() if "28" in k]
    c.claim("Answer 5 :26", "15 subsets without 28, 16 with", (len(without), len(with28)) == (15, 16))
    c.number("Answer 5 :26 without 28 from", "0.006", min(without))
    c.number("Answer 5 :26 without 28 to", "0.010", max(without))
    c.number("Answer 5 :26 with 28 at most", "0.001", max(with28))
    first = facts["b3_behaviour_first_emptied"]
    c.claim("Answer 5 :27", "without 28 the first emptied B3-b group is always its fourth, one route, seed 28, f2d-30",
            all(first[k].get("stored_place") == 4 for k in sub if "28" not in k)
            and facts["b3_behaviour_group4"] == [{"id": "2801030", "seed": 28, "pair": "f2d-30"}], facts["b3_behaviour_group4"])
    moved = sorted({first[k]["moved_up_if_dropped"] for k in sub if "28" not in k})
    c.claim("Answer 5 :27-28", "dropping it moves six later groups up a place", moved == [6], f"kept groups moved up: {moved}")
    c.claim("Answer 5 :28", "with 28 the first emptied group is the seventh or later, or none",
            all(not first[k] or first[k]["stored_place"] >= 7 for k in sub if "28" in k))
    five = prim["against_five"]["five_seed_point"]
    c.number("Answer 5 :28 dropped size-1 mean below five by", "0.012", five - drop["per_size"]["1"]["mean_point"])
    c.number("Answer 5 :28 dropped size-2 mean below five by", "0.011", five - drop["per_size"]["2"]["mean_point"])
    c.claim("Answer 5 :29", "centred fails only at sizes 1 and 2 under the dropped rule",
            [n for n, v in drop["against_five"]["by_size"].items() if not v["centre"].startswith("centred")] == ["1", "2"])
    c.claim("Answer 5 :29", "top-10 and m23 do not move",
            all(dep[k]["largest_delta_difference"] == 0 for k in dep if k.startswith("top10") or k.endswith("m23")))
    c.claim(":31", "guesses held: 'shrinks slower' and 'inside the spread' at every size (primary)",
            prim["width_fit"]["primary_per_size_means"]["word"].startswith("shrinks slower")
            and all(v["place"] == "inside the spread" for v in prim["against_five"]["by_size"].values()))

    g = mine["gate"]
    c.claim("Gate :35", "14 checks, 42 values, all within 1e-4", len(g["by_check"]) == 14 and g["values_checked"] == 42
            and g["largest_difference"] <= 1e-4, g["largest_difference"])
    c.number("Gate :38 lead", "+0.020800", g["lead"])
    pool = facts["pool"]
    c.claim("Pool :48", "963 routes, 315 failing, 7 units", (pool["routes"], pool["failing"], len(mine["units"])) == (963, 315, 7))
    c.claim("Empty groups :54", "seed 27 B3-b keeps 56, 5, 0, 51, 5, 30; dropped 56, 5, 51, 5, 30",
            facts["b3_behaviour_kept_sizes_seed27"] == {"scorer": [56, 5, 0, 51, 5, 30], "empty_dropped": [56, 5, 51, 5, 30]},
            facts["b3_behaviour_kept_sizes_seed27"])
    c.claim("Rows :58", "caption row has 6 runs", len(facts["groups_per_run"]["caption"]) == 6)
    short = sorted(facts["missing_pairs"])
    only_28_30 = sorted(k for k, s in sub.items() if set(s["seeds"]) <= {28, 29, 30})
    c.claim("Interval :62-63", "99 of 100 pairs in the 7 subsets of seeds 28-30 only, 100 elsewhere",
            short == only_28_30 and len(short) == 7 and all(sub[k]["pairs"] == 99 for k in short), f"missing pair {facts['missing_pairs']['28']}")

    c.claim("Per-size :107", "every other interval includes 0, except the one m23 below 0 at size 2 (rank-averaged)",
            all(w == "includes 0" for r in ("B3_behaviour", "B3_infraction") for w in words("scorer", "rank_averaged", r))
            and below == ["28+30"])
    c.claim("Against five :149-150", "inside the spread at sizes 1-4, all contrasts, both metrics (scorer)",
            all(v["place"] == "inside the spread" for k, r in rd.items() if k.startswith("scorer") for v in r["against_five"]["by_size"].values()))
    off = [(k, n, v["centre"]) for k, r in rd.items() if k.startswith("scorer") for n, v in r["against_five"]["by_size"].items()
           if not v["centre"].startswith("centred")]
    c.claim("Against five :150-151", "only top-10 minus m23 at size 1 is not centred", [(k, n) for k, n, _ in off] == [("scorer:top10:m23", "1")], off)
    c.number("Against five :151 below by", "0.013", rd["scorer:top10:m23"]["against_five"]["five_seed_point"]
             - rd["scorer:top10:m23"]["per_size"]["1"]["mean_point"])
    c.claim("Against five :151-152", "3 of 5, 6 of 10, 6 of 10, 3 of 5 below",
            [prim["against_five"]["by_size"][n]["points_below_five"] for n in "1234"] == [3, 6, 6, 3])
    for key_, printed in (("empty_dropped:rank_averaged:B3_behaviour", ("-0.194", "-0.189")),
                          ("empty_dropped:rank_averaged:B3_infraction", ("-0.227", "-0.231"))):
        w = rd[key_]["width_fit"]
        c.number(f"Width :165 {key_} slope", printed[0], w["primary_per_size_means"]["slope"])
        c.number(f"Width :165 {key_} check", printed[1], w["check_all_subsets"]["slope"])
    c.claim("Width :166", "primary and check fit agree in every cell", all(r["width_fit"]["words_agree"] for r in rd.values()))
    c.number("Width :171 narrowing at ten seeds", "0.12", 1 - 2 ** prim["width_fit"]["primary_per_size_means"]["slope"])

    c.number("Empty rule :176 largest diff B3-b", "0.0099", dep["rank_averaged:B3_behaviour"]["largest_delta_difference"])
    c.number("Empty rule :177 largest diff B3-i", "0.0022", dep["rank_averaged:B3_infraction"]["largest_delta_difference"])
    c.claim("Empty rule :177", "m23 never has an emptied group", all(s["emptied_runs"]["m23"] == 0 for s in sub.values()))
    c.claim("Empty rule :178", "no run has more than 10 groups", max(max(v) for v in facts["groups_per_run"].values()) <= 10)
    for n, p in zip("12345", ["+0.009", "+0.010", "+0.013", "+0.017", "+0.021"]):
        c.number(f"Empty rule :180 dropped mean size {n}", p, drop["per_size"][n]["mean_point"])
    c.claim("Empty rule :181", "dropped: inside the spread at every size, 3, 7, 6, 3 below",
            all(v["place"] == "inside the spread" for v in drop["against_five"]["by_size"].values())
            and [drop["against_five"]["by_size"][n]["points_below_five"] for n in "1234"] == [3, 7, 6, 3])

    without46 = {s: v["round1"]["delta"] for s, v in stored46["q1_leave_one_seed_out"]["P5"]["without_seed"].items()}
    c.claim("D46 :223", "D46's largest drop came from leaving out seed 28", min(without46, key=without46.get) == "28", without46)
    three = by_size("scorer", "rank_averaged", "B3_behaviour", 3)
    ranked = sorted(three, key=three.get, reverse=True)
    c.claim("D46 :224", "at three seeds the six subsets with 28 are the six highest", all("28" in k for k in ranked[:6]), ranked[:6])
    c.number("D46 :224 with-28 low", "+0.017", min(three[k] for k in ranked[:6]))
    c.number("D46 :224 with-28 high", "+0.030", max(three[k] for k in ranked[:6]))
    c.number("D46 :225 without-28 at most", "+0.013", max(v for k, v in three.items() if "28" not in k))
    two = by_size("scorer", "rank_averaged", "B3_behaviour", 2)
    top3 = sorted(two, key=two.get, reverse=True)[:3]
    c.claim("D46 :225", "at two seeds the three highest contain 28", all("28" in k for k in top3), top3)
    for seed in ("27", "28", "29", "30", "31"):
        scorer = sub[seed]["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["delta"]
        dropped = sub[seed]["empty_dropped"]["rank_averaged"]["minus"]["B3_behaviour"]["delta"]
        c.claim(f"D46 :231-232 seed {seed}", "r38 keep > scorer > dropped", r38[seed] > scorer > dropped,
                f"{r38[seed]:+.4f} > {scorer:+.4f} > {dropped:+.4f}")
    c.number("D46 :233 seed 27 scorer", "-0.009", sub["27"]["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["delta"])
    c.number("D46 :233 seed 27 dropped", "-0.018", sub["27"]["empty_dropped"]["rank_averaged"]["minus"]["B3_behaviour"]["delta"])
    c.claim("Limits :242", "seed 30 lost 8, seed 31 lost 18", (pool["lost_per_seed"]["30"], pool["lost_per_seed"]["31"]) == (8, 18),
            pool["lost_per_seed"])
    for where in ("Findings line :262", "Appendix E line :267"):
        c.number(f"{where} mean from", "+0.014", min(prim["per_size"][n]["mean_point"] for n in "12345"))
        c.number(f"{where} mean to", "+0.021", max(prim["per_size"][n]["mean_point"] for n in "12345"))
        c.number(f"{where} width one seed", "0.124", prim["per_size"]["1"]["mean_width"])
        c.number(f"{where} width five seeds", "0.089", prim["per_size"]["5"]["mean_width"])
        c.number(f"{where} slope", "-0.19", prim["width_fit"]["primary_per_size_means"]["slope"])
        c.claim(where, "the same 100 pairs are resampled at every size", not facts["missing_pairs"],
                f"{len(facts['missing_pairs'])} subsets resample 99 pairs")
    c.claim("Findings line :264", "minus B3-infraction near 0 and minus m23 near -0.048 at every size",
            all(abs(inf[n]["mean_point"]) < 0.006 for n in "12345") and all(abs(m23[n]["mean_point"] + 0.048) < 0.0025 for n in "12345"))


def main() -> None:
    stored = json.loads((D52 / "results.json").read_text())
    mine = json.loads((HERE / "score.json").read_text())
    lines = part_a(stored, mine)
    report = (D52 / "report.md").read_text().splitlines()
    stored46 = json.loads((REPO / "results/h21/d46-h28-seeds-units/results.json").read_text())
    r38 = {"27": 0.001, "28": 0.043, "29": 0.045, "30": 0.017, "31": 0.017}  # code-audit-20261224-r38.md:116, three decimals
    c = Checks()
    subset_table(c, report, mine)
    summary_table(c, report, mine, "| Contrast | Size | Subsets", "rank_averaged", True)
    summary_table(c, report, mine, "| Contrast | Size | Mean point", "top10", False)
    width_table(c, report, mine)
    dropped_table(c, report, mine)
    prose(c, mine, stored46, r38)
    failed = [r for r in c.rows if not r[3]]
    lines += ["", "PART B: report.md against the recount (a printed number holds within half a unit of its last place)",
              f"checks: {len(c.rows)}, hold: {len(c.rows) - len(failed)}, fail: {len(failed)}"]
    lines += [f"  FAIL {w}: printed {p!r}; recount {v}" for w, p, v, _ in failed]
    lines.append("prose claims (all, holding or not):")
    lines += [f"  {'ok  ' if ok else 'FAIL'} {w}: {p} [{v}]" for w, p, v, ok in c.rows
              if not w.startswith(("subset table", "per-size", "width table", "dropped table"))]
    print("\n".join(lines))


if __name__ == "__main__":
    main()
