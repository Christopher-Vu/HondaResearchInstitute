"""Code audit r58: every number of D81's report tables, rebuilt from results.json, second.json and after.json, and looked for in report.md and main.tex.

    python results/h21/code-audit-20270101-r58/d81_numbers.py [TRIES_FOLDER SECOND_TRIES_NPZ]

With the two optional paths (a rerun of run.py's parts and second.py's second-tries.npz) it also compares the two programs try by try.
It imports nothing from D81's programs. Prints one line per check and every miss."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, spearmanr

REPO = Path(__file__).resolve().parents[3]
D81 = REPO / "results/h21/d81-false-winners-on-digits"
R, S, A = (json.loads((D81 / name).read_text()) for name in ("results.json", "second.json", "after.json"))
REPORT = (D81 / "report.md").read_text()
PAPER = (REPO / "docs/mock-paper/neurips/main.tex").read_text()
PAPER_SCORE, SIMPLER = "paper's score", "simpler score"
EIGHT = ["1-2", "1-4", "2-3", "3-4", "1-5", "3-5", "2-5", "4-5"]
TEN = EIGHT + ["1-3", "2-4"]
EQUAL = ["6-7", "1-twin", "2-twin", "3-twin", "4-twin", "5-twin"]
ALL = TEN + EQUAL
misses = []


def check(label, wanted, text=REPORT):
    found = wanted in text
    if not found:
        misses.append((label, wanted))
    return found


def comma(n):
    return f"{n:,}"


def exact(k, n=2000):
    ci = binomtest(k, n).proportion_ci(0.95, method="exact")
    return ci.low, ci.high


def rate(k, bold):
    low, high = exact(k)
    cell = f"{comma(k)} = {100 * k / 2000:.2f}% ({100 * low:.2f} to {100 * high:.2f})"
    return f"**{cell}**" if bold else cell


def pools(score):
    return [p[score]["rates"] for p in R["pools"]]


# 1. the three rate tables of section 2
for score, pairs in ((PAPER_SCORE, TEN), (SIMPLER, TEN)):
    for pair in pairs:
        cells = []
        for rates in pools(score):
            one = rates[pair]
            cell = rate(one["winners"], one["starts_above_5"])
            if not one["starts_above_5"] and not one["ends_at_or_below_5"]:
                cell += " (neither)"
            cells.append(cell)
        line = "| " + " | ".join(cells) + " |"
        check(f"section 2, {score}, {pair}", line)

for score in (PAPER_SCORE, SIMPLER):
    beside = R["beside_the_word"][score]
    check(f"bar row {score}", "| " + " | ".join(map(str, beside["eight_pairs_that_start_above_5_by_pool"])) + " |")
    check(f"end row {score}", "| " + " | ".join(map(str, beside["eight_pairs_that_end_at_or_below_5_by_pool"])) + " |")

# 2. the opening and the real comparison
paper = R["beside_the_word"][PAPER_SCORE]
all24 = [r[p]["winners"] for r in pools(PAPER_SCORE) for p in EIGHT]
check("opening range", f"from {100 * min(all24) / 2000:.2f}% to {100 * max(all24) / 2000:.2f}% over the 24 counts")
one_form = sorted(sum(paper["one_form_counts_by_pool"], []))
check("one form sorted", ", ".join(map(str, one_form[:-1])) + " and " + str(one_form[-1]))
equal = sum(paper["equal_form_and_sizes_counts_by_pool"], [])
check("equal lists range", f"{min(equal)} to {max(equal)} of 2,000 tries in all 18 counts")
for score in (PAPER_SCORE, SIMPLER):
    readings = R["beside_the_word"][score]["real_readings"]
    print(score, "readings", readings)

# 3. part A and part B
for n, p in enumerate(R["pools"]):
    a = p[PAPER_SCORE]["part_a"]
    print(f"pool {n} part A: rank {a['rank_correlation']:.2f}, share {a['toward_higher']} of {a['winners']}")
    check(f"part A winners pool {n}", f"({comma(a['toward_higher'])} of {comma(a['winners'])})")
    # the unplanned count over all ten pairs
    gaps = a["differences_in_chance_level"]
    rates = p[PAPER_SCORE]["rates"]
    toward = sum(rates[q]["names_first"] if gaps[q] > 0 else rates[q]["names_second"] for q in TEN)
    total = sum(rates[q]["winners"] for q in TEN)
    check(f"all ten pairs pool {n}", f"{comma(toward)} of {comma(total)}")
    wrong = {q: rates[q]["winners"] for q in TEN if (rates[q]["names_second"] if gaps[q] > 0 else rates[q]["names_first"]) and rates[q]["winners"]}
    print(f"pool {n}: pairs whose winners name the lower chance level: {wrong}")
ratios = [p[PAPER_SCORE]["rates"][q]["half_width_over_1.96_spreads"] for p in R["pools"] for q in EQUAL]
check("part B width", f"{min(ratios):.2f} to {max(ratios):.2f} times as wide")

# 4. after.json
shift = [max(abs(v) for k, v in p["pairs"]["shift"].items() if k in TEN) for p in A["pools"]]
shift16 = [max(abs(v) for v in p["pairs"]["shift"].values()) for p in A["pools"]]
held = max(abs(v) for p in A["pools"] for v in p["pairs"]["shift held"].values())
held_ten = max(abs(v) for p in A["pools"] for k, v in p["pairs"]["shift held"].items() if k in TEN)
eq_shift = max(abs(v) for p in A["pools"] for k, v in p["pairs"]["shift"].items() if k in EQUAL)
print("largest mean shift of the ten pairs", [round(v, 4) for v in shift], "of all 16", [round(v, 4) for v in shift16], "held at most", round(held, 4), "(ten pairs", round(held_ten, 4), ") equal lists", round(eq_shift, 4))
check("largest shift", f"{shift[0]:.4f}, {shift[1]:.4f} and {shift[2]:.4f}")
check("held shift", f"at most {held:.4f}")
check("equal shift", f"at most {eq_shift:.4f} as it is")
one_separate = {"1-2": 1, "1-4": 1, "1-5": 1, "3-4": 1, "3-5": 1, "2-3": -1}  # +1 if the first list is the separate one
toward_separate = [np.sign(p["pairs"]["shift"][q]) == side for p in A["pools"] for q, side in one_separate.items()]
print("shift toward the separate list:", sum(toward_separate), "of", len(toward_separate))
centred = [p["eight pairs, centred"]["start above 5%"] for p in A["pools"]]
check("centred", f"Then {centred[0]}, {centred[1]} and {centred[2]} of the eight pairs start above 5%")
corr = [p["rank correlation of part A"]["centred"] for p in A["pools"]]
check("centred rank", f"{corr[0]:.2f}, {corr[1]:.2f} and {corr[2]:.2f}")
eq_centred = [p["pairs"]["centred"][q] for p in A["pools"] for q in EQUAL]
check("equal centred", f"{min(eq_centred)} to {max(eq_centred)} winners of 2,000")
for q in EIGHT:
    cells = []
    for p in A["pools"]:
        cells += [f"{p['pairs']['shift'][q]:+.4f}", f"{comma(p['pairs']['as it is'][q])} and {comma(p['pairs']['centred'][q])}"]
    check(f"shift table {q}", "| " + " | ".join(cells) + " |")
for n, p in enumerate(A["pools"]):
    stored = {q: R["pools"][n][PAPER_SCORE]["rates"][q]["winners"] for q in ALL}
    assert p["pairs"]["as it is"] == stored
    seeds = p["k-means seeds"]
    print(f"pool {n} k-means seeds: above 5% {[s['eight pairs']['start above 5%'] for s in seeds.values()]}")
for q in ("1-2", "1-4", "1-5", "1-3"):
    cells = []
    for n, p in enumerate(A["pools"]):
        cells.append(f"{comma(p['pairs']['as it is'][q])}; " + ", ".join(comma(s["winners"][q]) for s in p["k-means seeds"].values()))
    check(f"seeds table {q}", " | ".join(cells) + " |")

# 5. section 9: the lists, the real comparison, every pair, the habit
for n, p in enumerate(R["pools"]):
    for m, maker in p["makers"].items():
        row = (f"| {n} | {m}, {maker['maker'].replace('Decision tree, cut once', 'Tree leaves').replace('Decision tree, all nodes', 'Tree nodes')} | "
               + ", ".join(map(str, maker["group_sizes"])) + f" | {maker['real_score'][PAPER_SCORE]:.4f} | {maker['chance_level'][PAPER_SCORE]:.4f} | "
               f"{maker['real_score'][SIMPLER]:.4f} | {maker['chance_level'][SIMPLER]:.4f} |")
        check(f"lists {n} {m}", row)
    for q in TEN:
        c = p[PAPER_SCORE]["real_comparison"][q]
        names = {1: p["makers"]["1"]["maker"], 2: "Cluster tree", 3: "Tree leaves", 4: "Tree nodes", 5: "Conditions"}
        who = "nobody" if c["rule_names"] is None else names[c["rule_names"]]
        reading = c["reading"].replace("named, but inside", "**named, but inside**")
        row = (f"| {n} | {q} | {c['lead']:.4f} ({c['interval'][0]:.4f} to {c['interval'][1]:.4f}) | {who} | {c['shuffled_mean']:.4f} "
               f"({c['shuffled_middle_95'][0]:.4f} to {c['shuffled_middle_95'][1]:.4f}) | {c['share_at_or_above']:.4f} | {reading} |")
        check(f"real {n} {q}", row)
    own = S["own_streams"]
    for j, q in enumerate(ALL):
        a, b = p[PAPER_SCORE]["rates"][q], p[SIMPLER]["rates"][q]
        key = q.replace("-twin", f"-{q[0]}t")
        other, other_simple = own["paper"]["pairs"][n][key]["count"], own["simpler"]["pairs"][n][key]["count"]
        row = (f"| {n} | {q} | {comma(a['names_first'])} | {comma(a['names_second'])} | {a['mean_lead']:.4f} | {a['mean_half_width']:.4f} | "
               f"{a['half_width_over_1.96_spreads']:.2f} | {comma(a['winners'])} | {comma(other)} | {comma(b['winners'])} | {comma(other_simple)} |")
        check(f"every pair {n} {q}", row.replace("| -0.0000 |", "| 0.0000 |"))
habit = [[p[PAPER_SCORE]["higher_score_habit"][q] for p in R["pools"]] for q in TEN + ["6-7"]]
for q, cells in zip(TEN + ["6-7"], habit):
    row = f"| {q} | " + " | ".join(f"{h['higher_chance_level_has_higher_score'] / 100:.2f}% | {h['lead_size_median']:.4f}, {h['lead_size_95th_percentile']:.4f}" for h in cells) + " |"
    check(f"habit {q}", row)
print("ties in the habit:", sum(h["ties"] for cells in habit for h in cells))

# 6. the two programs
mine = [{sc: {q: p[sc]["rates"][q]["winner_by_try_sha256"] for q in ALL} for sc in (PAPER_SCORE, SIMPLER)} for p in R["pools"]]
second = [{sc: {q: hashlib.sha256(S["winners_try_by_try"][n][key]["-".join(q.split("-")) if "twin" not in q else q.replace("-twin", f"-{q[0]}t")]
                                  .replace("+", "1").replace("-", "2").encode()).hexdigest() for q in ALL}
           for sc, key in ((PAPER_SCORE, "paper"), (SIMPLER, "simpler"))} for n in range(3)]
same = sum(mine[n][sc][q] == second[n][sc][q] for n in range(3) for sc in (PAPER_SCORE, SIMPLER) for q in ALL)
print(f"winner strings with equal hashes: {same} of 96 (each 2,000 tries, so {same * 2000:,} decisions)")
lists = sum(R["pools"][n]["makers"][m]["list_sha256"] == S["pools"][n]["sha256_lists"][m] for n in range(3) for m in "1234567")
fails = sum(R["pools"][n]["failures_sha256"] == S["pools"][n]["sha256_failures"] for n in range(3))
print(f"list hashes equal {lists} of 21, failure hashes equal {fails} of 3")
cmp = S["plan_against_own_streams"]
print("lowest Fisher p, paper and simpler:", round(cmp["paper"]["lowest_p"], 3), round(cmp["simpler"]["lowest_p"], 3), "of", len(cmp["paper"]["all"]) + len(cmp["simpler"]["all"]))
print("own streams, paper above 5%:", own["paper"]["beside_the_word"]["number_above_5"], "simpler:", own["simpler"]["beside_the_word"]["number_above_5"], "part B:", own["part_b"]["word"], own["part_b"]["lowest_and_highest"])
print("images shared:", R["images_shared_by_pools"], "in all three:", S["images_in_all_pools"])

# 7. the mock paper: Table tab:digits and the sentences of Section 4.1 and Appendix E.1
table = PAPER.split(r"\label{tab:digits}")[0].rsplit(r"\begin{table}", 1)[1]
for q in EIGHT + ["1-3", "2-4"]:
    cells = []
    for rates in pools(PAPER_SCORE):
        k = comma(rates[q]["winners"]).replace(",", "{,}")
        cells.append(rf"\textbf{{{k}}}" if rates[q]["starts_above_5"] else k)
    check(f"paper tab:digits {q}", " & " + " & ".join(cells) + r" \\", table)
check("paper bar row", "& " + " & ".join(map(str, paper["eight_pairs_that_start_above_5_by_pool"])) + r" \\", table)
check("paper end row", "& " + " & ".join(map(str, paper["eight_pairs_that_end_at_or_below_5_by_pool"])) + r" \\", table)
simple = R["beside_the_word"][SIMPLER]
check("paper simpler row", "& " + " & ".join(f"{a}, {b}" for a, b in zip(simple["eight_pairs_that_start_above_5_by_pool"], simple["eight_pairs_that_end_at_or_below_5_by_pool"])) + r" \\", table)
check("paper equal row", "& " + " & ".join(f"{min(c)} to {max(c)}" for c in paper["equal_form_and_sizes_counts_by_pool"]) + r" \\", table)
check("paper failures row", "& " + " & ".join(f"{p['failures']}, {len(p['digits_that_count'])}" for p in R["pools"]) + r" \\", table)
named = sum(v for k, v in paper["real_readings"].items() if k.startswith("named"))
check("paper 20 of 30", f"names a winner in {named} of 30 comparisons", PAPER)
c = R["pools"][0][PAPER_SCORE]["real_comparison"]["4-5"]
check("paper named but inside", f"$+{c['lead']:.3f}$ $[{c['interval'][0]:.3f}, {c['interval'][1]:.3f}]$", PAPER)
check("paper its shuffled band", f"between {c['shuffled_middle_95'][0]:.3f} and {c['shuffled_middle_95'][1]:.3f}", PAPER)
check("paper shift up to", f"by up to {max(shift):.3f} on average", PAPER)
check("paper held", f"at most {held:.4f} is left", PAPER)
TEX = lambda number: comma(number).replace(",", "{,}")
sums = {way: [sum(p["pairs"][way][q] for q in EIGHT) for p in A["pools"]] for way in ("as it is", "centred", "held")}
holding = [p["eight pairs, held"]["start above 5%"] for p in A["pools"]]
holding_rank = [p["rank correlation of part A"]["held"] for p in A["pools"]]
a, c2, h = sums["as it is"], sums["centred"], sums["held"]
check("sums", f"from {comma(a[0])} to {comma(c2[0])}, from {comma(a[1])} to {comma(c2[1])} and from {a[2]} to {c2[2]}")
check("held pairs", f"{holding[0]}, {holding[1]} and {holding[2]} pairs start above 5%, the eight pairs have {comma(h[0])}, {comma(h[1])} and {h[2]} winners, and part A has a rank correlation of {holding_rank[0]:.2f}, {holding_rank[1]:.2f} and {holding_rank[2]:.2f}")
check("paper sums", f"from {TEX(a[0])} to {TEX(c2[0])} and from {TEX(a[1])} to {TEX(c2[1])}", PAPER)
check("paper third pool", f"with moved intervals the winners stay about as many ({a[2]} and {c2[2]}), and with held groups they fall to {h[2]}", PAPER)
check("paper held sums", f"and the winners rise to {TEX(h[0])} and {TEX(h[1])} only", PAPER)
check("paper held pairs", f"{holding[0]}, {holding[1]} and {holding[2]} pairs start above 5\\%, the rank correlation is {holding_rank[0]:.2f}, {holding_rank[1]:.2f} and {holding_rank[2]:.2f}", PAPER)
check("paper centred", f"{centred[0]}, {centred[1]} and {centred[2]} of the eight pairs start above 5\\%, and the rank correlation is {corr[0]:.2f}, {corr[1]:.2f} and {corr[2]:.2f}", PAPER)
rank = [p[PAPER_SCORE]["part_a"]["rank_correlation"] for p in R["pools"]]
check("paper rank", f"(rank correlation {rank[0]:.2f}, {rank[1]:.2f} and ${rank[2]:.2f}$)", PAPER)
check("paper range of 24", f"in {100 * min(all24) / 2000:.0f}\\% to {100 * max(all24) / 2000:.0f}\\% of 2{{,}}000 tries", PAPER)
check("paper seeds", "are " + ", ".join(str(s["eight pairs"]["start above 5%"]) for s in [A["pools"][n]["k-means seeds"]["1"] for n in range(3)]).replace(", 3", " and 3") + " each time", PAPER)
check("paper all three", f"{S['images_in_all_pools']} images are in all three", PAPER)

if len(sys.argv) == 3:
    folder, npz = Path(sys.argv[1]), np.load(sys.argv[2])
    worst, near = 0.0, 0
    for n in range(3):
        blocks = [np.load(folder / f"tries-{n}-{b}.npz") for b in range(4)]
        for side in ("lead", "low", "high"):
            first = np.concatenate([b[side] for b in blocks])  # (tries, score, pair) in run.py's order, which is ALL
            other = npz[f"{side}_{n}"]  # (tries, score, pair) in second.py's order
            order = [list(npz["pairs"]).index(q.replace("-twin", f"-{q[0]}t")) for q in ALL]
            worst = max(worst, float(np.abs(first - other[:, :, order]).max()))
        low = np.concatenate([b["low"] for b in blocks]); high = np.concatenate([b["high"] for b in blocks])
        near += int((np.minimum(np.abs(low), np.abs(high)) <= 1e-9).sum())
    print(f"rerun, the two programs: largest difference of leads and ends {worst:.1e}; ends within 1e-9 of 0: {near}")

print(f"\nmisses: {len(misses)}")
for label, wanted in misses:
    print(" ", label, "|", wanted)
