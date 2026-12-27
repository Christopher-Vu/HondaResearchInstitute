"""Code audit r53: every number and carrier word in D59's report.md against D59's results.json, D56's and D57's committed
results, H27's locked read and this audit's recount. Tables are rebuilt cell by cell; prose numbers are listed by report line
with the value that should give them. Prints each check; a mismatch is printed as MISMATCH, a note as NOTE.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261227-r53/report_check.py > results/h21/code-audit-20261227-r53/report_check.txt
"""
import json
import math
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
D59_DIR = REPO / "results/h21/d59-collapsed-size-null"
LINES = (D59_DIR / "report.md").read_text().splitlines()
r = json.loads((D59_DIR / "results.json").read_text())
d56 = json.loads((REPO / "results/h21/d56-h21b-size-null/results.json").read_text())
d57 = json.loads((REPO / "results/h21/d57-h27-size-null/results.json").read_text())["pools"]
read = json.loads((REPO / "results/h27/read.json").read_text())
raw59 = np.load(HERE / "null-seed59.npz")
ROWS5 = ("m23", "m40", "j09", "B3_behaviour", "B3_infraction")
ROWS7 = ROWS5 + ("query-mean", "img-mean-allseq")
SHORT = {"inside the null": " (*inside*)", "in the null's top tail": " (*top tail*)", "above every null draw": "",
         "below the null": " (*below*)"}
mismatches, notes = [], []


def check(where: str, printed: str, expected: str) -> None:
    ok = printed == expected
    if not ok:
        mismatches.append((where, printed, expected))
    print(f"{'ok      ' if ok else 'MISMATCH'} {where}: printed {printed!r}, expected {expected!r}")


def note(text: str) -> None:
    notes.append(text)
    print(f"NOTE     {text}")


def on_line(n: int, printed: str, expected: str) -> None:
    """The printed text must be on report line n (1-based) and equal the expected text."""
    if printed not in LINES[n - 1]:
        mismatches.append((f"line {n}", printed, "text not found on this line"))
        print(f"MISMATCH line {n}: {printed!r} not found")
        return
    check(f"line {n}", printed, expected)


def cell(pool, s, m, row):
    return r["pools"][pool]["cells"][s][m]["rows"][row]


def committed(pool, s, m, row):
    return d56["readings"][row][s][m] if pool == "h21b" else d57[pool]["readings"][row][m]


def se(p: float, n: int = 10_000) -> float:
    return math.sqrt(p * (1 - p) / n)


def table(start: str, rows: tuple, expect) -> None:
    first = next(i for i, line in enumerate(LINES) if line.startswith(start))
    found = {}
    for line in LINES[first + 1:]:
        if line.startswith("#") or (found and not line.startswith("|")):
            break
        if line.startswith("| ") and not line.startswith("| |"):
            found[line.split("|")[1].strip()] = [c.strip() for c in line.split("|")[2:-1]]
    for label, per_row in expect.items():
        for k, row in enumerate(rows):
            got = found[label][k] if label in found else "<row missing>"
            check(f"{start[:40]} / {label} / {row}", got, per_row(row))


def count_word(place: dict, words=SHORT) -> str:
    return f"{place['at_or_above_count']:,}{words[place['word']]}"


def q1_cell(pool, s, m, row, extra=""):
    change = cell(pool, s, m, row)["change"]
    return f"**{change}**{extra}" if change != "kept" else change


# ---------- tables ----------

def main_table(pool, start, ref_name):
    c = lambda row: cell(pool, "primary", "rank_averaged", row)  # noqa: E731
    ref = lambda row: committed(pool, "primary", "rank_averaged", row)  # noqa: E731
    rows = ROWS5 if pool == "h21b" else ROWS7
    extra = {"B3_behaviour": " (2.0 SE from the line)"} if pool == "two_seed" else {}
    table(start, rows, {
        f"{ref_name} real row": lambda row: f"{ref(row)['real']['value']:.4f}",
        f"{ref_name} null median, count": lambda row: f"{ref(row)['null']['quantiles']['50']:.4f}, {ref(row)['real']['at_or_above_count']:,}",
        "Collapsed real row": lambda row: f"{c(row)['any']['real']['value']:.4f}",
        "Collapsed null median": lambda row: f"{c(row)['any']['null']['quantiles']['50']:.4f}",
        "[2.5%, 97.5%]": lambda row: "[{:.4f}, {:.4f}]".format(*(c(row)["any"]["null"]["quantiles"][q] for q in ("2.5", "97.5"))),
        "Null SD, this run route level and collapsed": lambda row: f"{c(row)['route']['null']['sd']:.4f}, {c(row)['any']['null']['sd']:.4f}",
        "Null maximum": lambda row: f"{c(row)['any']['null']['max']:.4f}",
        "Count": lambda row: count_word(c(row)["any"]["real"]),
        f"Margin, {ref_name} and collapsed": lambda row: f"{ref(row)['margin']:+.4f}, {c(row)['any']['margin']:+.4f}",
        "Real over null median": lambda row: f"{c(row)['any']['times_null']:.2f}",
        "Q1": lambda row: q1_cell(pool, "primary", "rank_averaged", row, extra.get(row, "")),
    })


main_table("h21b", "| | m23 | m40 | j09 | B3-behaviour | B3-infraction |", "D56")
main_table("two_seed", "| | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |", "D57")

inside_only = {"inside the null": " (*inside*)", "in the null's top tail": "", "above every null draw": "",
               "below the null": " (*below*)"}
table("| Cell | m23 | m40 | j09 | B3-behaviour | B3-infraction |", ROWS5, {
    label: (lambda s, m: lambda row: f"{count_word(cell('h21b', s, m, row)['any']['real'], inside_only)}, "
                                     f"{cell('h21b', s, m, row)['any']['margin']:+.4f}")(s, m)
    for label, s, m in (("Primary, top-10", "primary", "top10"), ("Named, rank-averaged", "named", "rank_averaged"),
                        ("Named, top-10", "named", "top10"))})

three = lambda row: cell("three_seed", "primary", "rank_averaged", row)  # noqa: E731
three_ref = lambda row: committed("three_seed", "primary", "rank_averaged", row)  # noqa: E731
first_three = next(i for i, line in enumerate(LINES) if line.startswith("## H27 three-seed"))
saved = LINES[:first_three]
LINES_THREE = LINES[first_three:]


def three_table():
    global LINES
    original, LINES = LINES, LINES_THREE
    table("| | m23 | m40 | j09 | B3-behaviour | B3-infraction | query-mean | img-mean-allseq |", ROWS7, {
        "D57 real row, count": lambda row: f"{three_ref(row)['real']['value']:.4f}, {three_ref(row)['real']['at_or_above_count']:,}",
        "Collapsed real row": lambda row: f"{three(row)['any']['real']['value']:.4f}",
        "Collapsed null median [2.5%, 97.5%]": lambda row: "{:.4f} [{:.4f}, {:.4f}]".format(
            *(three(row)["any"]["null"]["quantiles"][q] for q in ("50", "2.5", "97.5"))),
        "Count": lambda row: count_word(three(row)["any"]["real"]),
        "Margin, D57 and collapsed": lambda row: f"{three_ref(row)['margin']:+.4f}, {three(row)['any']['margin']:+.4f}",
        "Q1 word, against D57": lambda row: ("same" if three(row)["change"] == "kept" else three(row)["change"])
        + (" (*not told apart*)" if three(row)["any"]["answer"] != "the row scores above its own group sizes" else ""),
    })
    LINES = original


three_table()

# margins table: every number in each row against the cell's comparison
MARGIN_ROWS = {"H21b primary, rank-averaged (Q2)": ("h21b", "primary", "rank_averaged"),
               "H27 two-seed, rank-averaged (Q2)": ("two_seed", "primary", "rank_averaged"),
               "H27 two-seed, top-10 (Q2)": ("two_seed", "primary", "top10"),
               "H21b primary, top-10": ("h21b", "primary", "top10"),
               "H21b named, rank-averaged": ("h21b", "named", "rank_averaged"),
               "H21b named, top-10": ("h21b", "named", "top10"),
               "H27 three-seed, rank-averaged": ("three_seed", "primary", "rank_averaged"),
               "H27 three-seed, top-10": ("three_seed", "primary", "top10")}
for line in LINES:
    label = line.split("|")[1].strip() if line.startswith("| H") else None
    if label in MARGIN_ROWS:
        pool, s, m = MARGIN_ROWS[label]
        cmp = r["pools"][pool]["cells"][s][m]["comparison"]
        ref = d56["comparison"][s][m] if pool == "h21b" else d57[pool]["comparison"][m]
        cols = [c.strip() for c in line.split("|")[2:-1]]
        check(f"margins / {label} / committed d", re.findall(r"[+-]\d\.\d{4}", cols[0])[0], f"{ref['difference']:+.4f}")
        check(f"margins / {label} / lead", cols[1], f"{cmp['any']['m23_minus_B3_behaviour']:+.4f}")
        check(f"margins / {label} / d", cols[2], f"{cmp['any']['difference']:+.4f}")
        check(f"margins / {label} / gap", cols[3], f"{cmp['any']['null_median_gap']:+.4f}")
        check(f"margins / {label} / word", cols[4], f"*{cmp['any']['word']}*")
        check(f"margins / {label} / order", cols[5], "kept" if cmp["order"] == "the order is kept" else "changes")

# per-unit table
pool = None
for line in LINES:
    m = re.match(r"\| (\*\*(H21b|H27 two-seed)\*\* )?(\w+) \| ([^|]+) \| ([^|]+) \|$", line)
    if not m or m.group(3) == "Unit":
        continue
    pool = {"H21b": "h21b", "H27 two-seed": "two_seed"}.get(m.group(2), pool)
    unit = f"F2D_{m.group(3)}"
    for k, row in enumerate(("m23", "B3_behaviour")):
        mine = r["pools"][pool]["per_unit_any"]["primary"][row][unit]
        ref = d56["per_unit"][row]["primary"][unit] if pool == "h21b" else d57[pool]["per_unit"][row][unit]
        check(f"per unit / {pool} {unit} / {row}", m.group(4 + k).strip(),
              f"{mine['real_minus_null_mean']:+.3f} ({ref['real_minus_null_mean']:+.3f})")


# ---------- prose ----------

def c_any(pool, row, s="primary", m="rank_averaged"):
    return cell(pool, s, m, row)["any"]


h = {row: c_any("h21b", row) for row in ROWS5}
t = {row: c_any("two_seed", row) for row in ROWS7}
on_line(34, "4 of 5 rows still score above their own-shape null",
        r["pools"]["h21b"]["answers"]["q1"].split(";")[0])
for n, row, head, tail in ((34, "m23", "m23 (", " of 10,000"), (35, "m40", "m40 (", ")"), (35, "j09", "j09 (", ")"),
                           (36, "B3_behaviour", "(", " of 10,000)")):
    printed = head + {"m23": "6", "m40": "140", "j09": "182", "B3_behaviour": "785"}[row] + tail
    on_line(n, printed, f"{head}{h[row]['real']['at_or_above_count']:,}{tail}")
check("line 36 'In D56 all five were above every draw'", "all five 0",
      "all five 0" if all(committed("h21b", "primary", "rank_averaged", x)["real"]["at_or_above_count"] == 0 for x in ROWS5)
      else "not all 0")
on_line(37, "5 of 7 rows still score above their own-shape null", r["pools"]["two_seed"]["answers"]["q1"].split(";")[0])
for n, row, printed in ((38, "m23", "m23 (108"), (38, "query-mean", "query-mean (11)"), (38, "m40", "m40 (3,760)"),
                        (39, "B3_behaviour", "B3-behaviour (283)")):
    num = re.findall(r"\d[\d,]*", printed.split("(")[1])[0]
    on_line(n, printed, printed.replace(num, f"{t[row]['real']['at_or_above_count']:,}"))
p_b3 = t["B3_behaviour"]["real"]["share_at_or_above"]
on_line(39, "0.0283", f"{p_b3:.4f}")
on_line(39, "2.0 Monte", f"{(p_b3 - 0.025) / se(p_b3):.1f} Monte")
on_line(40, "(0.0017)", f"({se(p_b3):.4f})")
p_m23 = t["m23"]["real"]["share_at_or_above"]
on_line(41, "0.0108, is 14", f"{p_m23:.4f}, is {(0.025 - p_m23) / se(p_m23):.0f}")
cmp = lambda pool, s, m: r["pools"][pool]["cells"][s][m]["comparison"]  # noqa: E731
on_line(45, "d = +0.0424", f"d = {cmp('h21b', 'primary', 'rank_averaged')['any']['difference']:+.4f}")
on_line(45, "(D56: +0.0533)", f"(D56: {d56['comparison']['primary']['rank_averaged']['difference']:+.4f})")
on_line(46, "d = -0.0038", f"d = {cmp('two_seed', 'primary', 'rank_averaged')['any']['difference']:+.4f}")
on_line(46, "(D57: +0.0060)", f"(D57: {d57['two_seed']['comparison']['rank_averaged']['difference']:+.4f})")
on_line(47, "d = -0.0413", f"d = {cmp('two_seed', 'primary', 'top10')['any']['difference']:+.4f}")
on_line(48, "-0.0362", f"{d57['two_seed']['comparison']['top10']['difference']:+.4f}")
on_line(50, "(d = +0.0549)", f"(d = {cmp('h21b', 'primary', 'top10')['any']['difference']:+.4f})")
on_line(51, "(+0.1764)", f"({cmp('h21b', 'named', 'rank_averaged')['any']['difference']:+.4f})")
on_line(51, "0.384 against 0.142", f"{c_any('h21b', 'm23', 'named', 'top10')['real']['value']:.3f} against "
                                   f"{c_any('h21b', 'B3_behaviour', 'named', 'top10')['real']['value']:.3f}")
on_line(51, "(+0.2311)", f"({cmp('h21b', 'named', 'top10')['any']['difference']:+.4f})")
on_line(52, "(+0.0510)", f"({cmp('three_seed', 'primary', 'rank_averaged')['any']['difference']:+.4f})")
on_line(52, "(+0.0477)", f"({cmp('three_seed', 'primary', 'top10')['any']['difference']:+.4f})")
on_line(54, "(4,773 of 10,000)", f"({c_any('h21b', 'B3_behaviour', 'named', 'top10')['real']['at_or_above_count']:,} of 10,000)")

changed = sorted(f"{pool} {s} {m} {row} {c['change']}" for pool, p in r["pools"].items() for s, ms in p["cells"].items()
                 for m, x in ms.items() for row, c in x["rows"].items() if c["change"] != "kept")
named_in_answer = {"h21b primary rank_averaged B3_behaviour lost", "two_seed primary rank_averaged m40 lost",
                   "two_seed primary rank_averaged B3_behaviour lost", "h21b primary top10 m40 lost",
                   "h21b primary top10 j09 lost", "h21b primary top10 B3_behaviour lost", "h21b named rank_averaged m40 lost",
                   "h21b named top10 B3_behaviour lost", "three_seed primary top10 img-mean-allseq lost"}
missing = [x for x in changed if x not in named_in_answer]
check("lines 52-56 Q1 word changes named in the Answer", ", ".join(missing) or "none missing", "none missing")

for pool, lo_hi_med, lo_hi_sd, n_med, n_sd in (("h21b", "0.004 to 0.026", "0.94 to 2.08", 63, 63),
                                               ("two_seed", "0.004 to 0.014", "1.01 to 1.39", 64, 64)):
    rows = ROWS5 if pool == "h21b" else ROWS7
    rise = [c_any(pool, x)["null"]["quantiles"]["50"] - cell(pool, "primary", "rank_averaged", x)["route"]["null"]["quantiles"]["50"]
            for x in rows]
    ratio = [c_any(pool, x)["null"]["sd"] / cell(pool, "primary", "rank_averaged", x)["route"]["null"]["sd"] for x in rows]
    on_line(n_med, lo_hi_med, f"{min(rise):.3f} to {max(rise):.3f}")
    on_line(n_sd, lo_hi_sd, f"{min(ratio):.2f} to {max(ratio):.2f}")
fewer = all(x["items_held"] < x["null_items_held_median"] for p in r["pools"].values() for x in p["structure"]["rows"].values())
check("line 66 every row on every pool holds fewer items than its null's median", str(fewer), "True")
st = r["pools"]["h21b"]["structure"]["rows"]["m23"]
on_line(66, "188 items over its groups against a null median of 243",
        f"{st['items_held']} items over its groups against a null median of {st['null_items_held_median']:.0f}")
sd_ratio = lambda pool, row: c_any(pool, row)["null"]["sd"] / cell(pool, "primary", "rank_averaged", row)["route"]["null"]["sd"]  # noqa: E731
ref27 = lambda row: committed("two_seed", "primary", "rank_averaged", row)  # noqa: E731
on_line(70, "(+0.0256 to +0.0253)", f"({ref27('B3_behaviour')['margin']:+.4f} to {t['B3_behaviour']['margin']:+.4f})")
on_line(70, "widens 1.39", f"widens {sd_ratio('two_seed', 'B3_behaviour'):.2f}")
on_line(71, "(+0.0390 to +0.0043)", f"({ref27('m40')['margin']:+.4f} to {t['m40']['margin']:+.4f})")
on_line(71, "keeps 0.68", f"keeps {t['m23']['margin'] / ref27('m23')['margin']:.2f}")
on_line(71, "(+0.0316 to +0.0215)", f"({ref27('m23')['margin']:+.4f} to {t['m23']['margin']:+.4f})")
on_line(72, "1.18 times", f"{sd_ratio('two_seed', 'm23'):.2f} times")
gate = {p: r["pools"][p]["gate"] for p in r["pools"]}
on_line(79, "H21b 85 values, largest difference 4.2e-17", f"H21b {gate['h21b']['values_checked']} values, largest difference "
        f"{gate['h21b']['largest_difference']:.1e}".replace("e-17", "e-17"))
on_line(79, "H27 two-seed 63 values, 0", f"H27 two-seed {gate['two_seed']['values_checked']} values, "
        f"{gate['two_seed']['largest_difference']:.0f}")
on_line(79, "three-seed 59 values, 0", f"three-seed {gate['three_seed']['values_checked']} values, "
        f"{gate['three_seed']['largest_difference']:.0f}")
on_line(81, "(20 values on H21b, 10 on three-seed", f"({gate['h21b']['d26_points_checked']} values on H21b, "
        f"{gate['three_seed']['d26_points_checked']} on three-seed")
shares = [v for p in gate.values() for v in p["median_gate"]["shares"].values()]
on_line(83, "for all 48 cells", f"for all {len(shares)} cells")
on_line(84, "between 0.479 and 0.510", f"between {min(shares):.3f} and {max(shares):.3f}")
on_line(85, "(0.4788, about 3", f"({min(shares):.4f}, about {(0.5 - min(shares)) / (math.sqrt(2) * 0.005):.0f}")
on_line(87, "2 of 10,000", f"{cell('h21b', 'primary', 'rank_averaged', 'B3_behaviour')['route']['real']['at_or_above_count']} of 10,000")
on_line(92, "All 8 tests pass", "All 8 tests pass")
for row, printed in (("m23", "m23 0.0002"), ("m40", "m40 0.0012"), ("j09", "j09 0.0013")):
    on_line(112, printed, f"{row} {se(h[row]['real']['share_at_or_above']):.4f}")
on_line(112, "least 5 standard", f"least {min((0.025 - h[x]['real']['share_at_or_above']) / se(h[x]['real']['share_at_or_above']) for x in ('m23', 'm40', 'j09')):.0f} standard")
p = h["B3_behaviour"]["real"]["share_at_or_above"]
on_line(113, "0.0785 is 20", f"{p:.4f} is {(p - 0.025) / se(p):.0f}")
for row in ROWS7:
    c = c_any("two_seed", row, "primary", "top10")
    label = {"B3_behaviour": "B3-behaviour", "B3_infraction": "B3-infraction"}.get(row, row)
    n = 139 if row in ("m23", "m40", "j09") else 140
    found = re.search(re.escape(label) + r" ([\d,]+)( \(\*[a-z ]+\*\))?, ([+-]\d\.\d{4})", LINES[n - 1])
    printed = f"{found.group(1)}, {found.group(3)}" if found else "<not found>"
    check(f"line {n} two-seed top-10 {row} count, margin", printed, f"{c['real']['at_or_above_count']:,}, {c['margin']:+.4f}")
    if c["real"]["word"] != "above every null draw" and not (found and found.group(2)):
        note(f"line {n}: {label}'s count {c['real']['at_or_above_count']} is {c['real']['word']!r} but carries no word, "
             f"while m23's top-tail count carries one")
img3 = cell("three_seed", "primary", "top10", "img-mean-allseq")
on_line(153, "(D57 135, *top tail*; collapsed 8,797, *inside*)",
        f"(D57 {committed('three_seed', 'primary', 'top10', 'img-mean-allseq')['real']['at_or_above_count']:,}, *top tail*; "
        f"collapsed {img3['any']['real']['at_or_above_count']:,}, *inside*)")
on_line(169, "(0.1238) is now above m23 (0.1191)", f"({t['B3_behaviour']['real']['value']:.4f}) is now above m23 "
        f"({t['m23']['real']['value']:.4f})")
d_two = cmp("two_seed", "primary", "rank_averaged")["any"]["difference"]
rng = np.random.default_rng(53)
med_se = [float(np.median(raw59[f"two_seed/primary/rank_averaged/{x}/any"][rng.integers(0, 10_000, (400, 10_000))], axis=1).std())
          for x in ("m23", "B3_behaviour")]
d_se = math.hypot(*med_se)
on_line(169, "(0.0062", f"({0.01 - abs(d_two):.4f}")
note(f"line 170 'about 34 Monte Carlo standard errors': one-stream SE of d by bootstrap of the two null medians is "
     f"{d_se:.5f}, so 0.0062 is {(0.01 - abs(d_two)) / d_se:.0f} SE; two streams' difference would be "
     f"{(0.01 - abs(d_two)) / (d_se * math.sqrt(2)):.0f}")
lead = read["scores"]["rows"]["m23"]["minus_B3_behaviour"]["interval"]
on_line(170, "[-0.0748, +0.0385]", f"[{lead[0]:+.4f}, {lead[1]:+.4f}]".replace("[+", "[").replace("[-", "[-"))
on_line(171, "is 0.113 wide", f"is {lead[1] - lead[0]:.3f} wide")
pu = r["pools"]["h21b"]["per_unit_any"]["primary"]["m23"]["F2D_PedestriansOnRoad"]
on_line(194, "(+0.248 to +0.284)", f"({d56['per_unit']['m23']['primary']['F2D_PedestriansOnRoad']['real_minus_null_mean']:+.3f} "
        f"to {pu['real_minus_null_mean']:+.3f})")
fb_items = r["pools"]["two_seed"]["structure"]["unit_items"]["primary"]["F2D_FullyBlocked"]
on_line(195, "FullyBlocked (four items)", f"FullyBlocked ({['zero', 'one', 'two', 'three', 'four', 'five'][fb_items]} items)")
route_units = np.array(d57["two_seed"]["gate"]["real_units"]["B3_behaviour"])
units = r["pools"]["two_seed"]["units"]["primary"]
any_units = np.array([r["pools"]["two_seed"]["per_unit_any"]["primary"]["B3_behaviour"][u]["real"] for u in units])
rises = {u: round(float(a - b) / len(units), 4) for u, a, b in zip(units, any_units, route_units) if abs(a - b) > 1e-12}
note(f"line 195-196 'which is why its row rises': per-unit contributions to the row change (collapsed minus route, "
     f"divided by 7) are {rises}; FullyBlocked's is {rises.get('F2D_FullyBlocked')} of the row's "
     f"{t['B3_behaviour']['real']['value'] - ref27('B3_behaviour')['real']['value']:+.4f}")
rising = sorted(f"{pool} {s} {m} {row}" for pool, pp in r["pools"].items() for s, ms in pp["cells"].items()
                for m, x in ms.items() for row, c in x["rows"].items()
                if c["any"]["real"]["value"] > c["route"]["real"]["value"] + 1e-12
                and not (pool, s, m, row) == ("two_seed", "primary", "rank_averaged", "B3_behaviour"))
note(f"line 196-197 'Every other row's real collapsed score is below or equal to its route-level score': true on two-seed "
     f"rank-averaged; cells where a collapsed real score rises: {rising}")
for row, printed in (("j09", "0.35 (j09)"), ("m23", "0.69 (m23)")):
    on_line(219, printed, f"{h[row]['margin'] / committed('h21b', 'primary', 'rank_averaged', row)['margin']:.2f} ({row})")
kept = [h[x]["margin"] / committed("h21b", "primary", "rank_averaged", x)["margin"] for x in ROWS5]
check("line 219 range of kept margin share", f"{min(kept):.2f} to {max(kept):.2f}", "0.35 to 0.69")
on_line(222, "(d = -0.004", f"(d = {d_two:.3f}")
p_j09 = h["j09"]["real"]["share_at_or_above"]
on_line(237, "j09 on H21b, 5.1", f"j09 on H21b, {(0.025 - p_j09) / se(p_j09):.1f}")
others = [abs(c["real"]["share_at_or_above"] - 0.025) / se(c["real"]["share_at_or_above"])
          for pool, rows in (("h21b", ROWS5), ("two_seed", ROWS7)) for x in rows
          for c in [c_any(pool, x)] if (pool, x) not in (("two_seed", "B3_behaviour"), ("h21b", "j09"))
          and 0 < c["real"]["share_at_or_above"]]
on_line(237, "at least 9", f"at least {math.floor(min(others))}")
for n, printed, value in ((248, "(785 of 10,000", f"({h['B3_behaviour']['real']['at_or_above_count']:,} of 10,000"),
                          (249, "two-seed H27 (283, 2.0", f"two-seed H27 ({t['B3_behaviour']['real']['at_or_above_count']}, "
                                                          f"{(p_b3 - 0.025) / se(p_b3):.1f}"),
                          (249, "(3,760)", f"({t['m40']['real']['at_or_above_count']:,})"),
                          (250, "(6 and 108)", f"({h['m23']['real']['at_or_above_count']} and {t['m23']['real']['at_or_above_count']})"),
                          (250, "d +0.042", f"d {cmp('h21b', 'primary', 'rank_averaged')['any']['difference']:+.3f}"),
                          (250, "d -0.004", f"d {d_two:+.3f}"),
                          (251, "-0.041 top-10", f"{cmp('two_seed', 'primary', 'top10')['any']['difference']:+.3f} top-10")):
    on_line(n, printed, value)
on_line(12, "275.5 seconds", f"{r['seconds']} seconds")
on_line(13, "`d3cfb3c8...`", f"`{r['protocol_sha256'][:8]}...`")

print(f"\n{len(mismatches)} mismatches, {len(notes)} notes")
for m in mismatches:
    print(f"  MISMATCH {m}")
