"""Consistency round 17: do the documents outside the mock papers agree with reviews r61 and r62, cite audits r46 and r47, code
audits r48 (of D54) and r49 (of D55), health check T3 and the post hoc D55 and D56?

Run from the repository root: python results/h21/consistency-20261226-r17/check.py
Round 16's check, carried forward, with round 17's additions (36 to 43):
36. Review r61 changed two sentences that round 16's FACT rows typed in full, on purpose: "(code audit)" became "(code audit,
    post hoc)" (concern 402) and "at least 18" looks became "at least 20" (398). Those rows now ask for r61's words, and the
    count is read from code audit r47's ledger and r61's D54 ledger row; the printed floor may rise, not fall.
37. Review r61's other fixes are in the mock (FACT): D54's sentence with D54's numbers (read from results.json, not typed),
    the recount among H28's looks, "post hoc" on the second description round, what was in view, D48's added note.
38. Code audit r48 of D54: its compare.txt (seed 54 against D54, seed 48 within Monte Carlo error) backs STATUS.md's line, and
    its replacement text in D54's report (owned this round) is there with the old text gone. D54's findings line takes r48's
    line: the relabelled row, not "the caption row", scores 0.073, "just above" B1 random, and the lead is scoped.
39. The post hoc D55: its printed numbers in findings.md and STATUS.md equal its results.json, and its claims are rechecked there
    (FACT). It is tracked from its folder, so the pending rows ask for "not yet in the mock" and "from 54 to 55".
40. Cite audit r46's counts and health check T3's numbers back STATUS.md's lines; T3's open item matches pytest.ini.
41. The landed rows name review r61, cite audit r46, code audit r48, D55 and health check T3 by name, so they keep asking once
    newer reports become the latest. STATUS.md says that the mock's count of looks does not yet include r48's stream or D55.
42. WHAT_BROKE.md has an entry for each surprise: r16's exact-text rows, r48's wrong row, r61's D48 note, the three counts of looks.
43. A paragraph or list item that names D54 in findings.md or STATUS.md, and D54's report, do not put its null "near" or "at" B1 random (r48).
44. After the merge of main at 81a00891: review r62, cite audit r47, code audit r49 of D55 and the post hoc D56 landed. Review r62
    changed two sentences that rows 37 typed, on purpose: D54's "near the random floor" became "just above" (concern 410, from
    r48) and the in-view sentence names D55's question (416). Those rows take r62's words, and D55 is now printed (55).
45. The count of looks is read from r47's ledger, r61's D54 row and r62's rows for looks 21 and 22; STATUS.md says that the mock's
    count leaves out code audit r49's stream, which r49 counts as look 23.
46. Code audit r49 of D55: its compare.txt (seed 55 exact, seed 49 within Monte Carlo error) and its overlap check back STATUS.md's
    line, and its replacement text in D55's report (owned from now on) is there with the old text gone.
47. D55's tie with B3-infraction is 0.000424: no owned file says "within 0.0004" (r62, concern 417), and D55's report says the three
    null medians "span 0.0040", since they are 0.00402 apart, where r49 wrote "within 0.004".
48. Cite audit r47's counts and the post hoc D56's numbers back STATUS.md's and findings.md's lines. D56 is on the H21b dev pool,
    so it is not tracked as an H28 check and is not a look at H28's pool.
49. WHAT_BROKE.md has an entry for "within" on a rounded number and one for r49's CustomObstacles finding.
Round 16's additions (16 to 35). 22 to 26 came with the merge of main at 7daa19a7:
22. D52's printed numbers in findings.md and STATUS.md equal its results.json, and its claims are rechecked there (FACT).
    D52 is tracked from its folder, so the pending-count rows ask for "from 51 to 52".
23. Code audit r44 of D51: its compare.txt and score.json back STATUS.md's line, its replacement text in D51's report (owned
    this round) is there with the old text gone, and D51's findings line takes its wording ("trails m23", "mostly because").
24. Review r57: the mock prints D51 with both fixed words and +0.021 (FACT), and the Next paragraph's "reviews r50 to rN"
    reaches the latest review.
25. Cite audit r42's counts back STATUS.md's line.
26. WHAT_BROKE.md has an entry for D52's empty-group rule and one for r44's middle runs.
28. Code audit r45 of D52 (landed at b7f68bbd, merged second): its compare.txt and score.json back STATUS.md's line, its
    replacement text in D52's report (owned this round) is there with the old text gone, and D52's findings line names the
    empty-group rule its means depend on and marks the protocol's reason for the slow narrowing as untested.
27. "Names X as landed" now needs X before "landed" in its sentence (or right after "so has"). Before, any sentence that named X
    and said "landed" passed, so "Review r57 has landed: it put D51 in Appendix E" counted as D51 landing (a mutation found it).
16. D51's printed numbers in findings.md and STATUS.md equal its results.json (pair level, any-copy rule), and its claims are
    rechecked there and in the stored B3-behaviour groups. D51 is tracked from its folder like D46 to D50.
17. Code audit r43 of D50: its recount and exhaustive search (compare.txt, score.json) back STATUS.md's line, and its
    replacement text in D50's report (owned this round) is there with the old text gone.
18. Fact check F5: its claims.tsv gives its report's counts, its four fixes are in the mock, and STATUS.md's line is its count.
    Its first fix ("at most 0.27" for a fall of 0.2711) was also in findings.md and D45's report (owned this round): a printed
    "at most" bound on the infraction log's fall is compared with the unrounded fall in unit-reliance's results.json.
19. Review r56: D50's sentence, the "six of twelve" seed clause (counted from code audit r42's streams) and the "primary pool"
    scope are in the mock (FACT). Cite audit r41's counts back STATUS.md's line.
20. The latest review, cite audit and code audit rows read results/h21/ as before, so r56, r41 and r43 are asked for by name.
21. STATUS.md and findings.md name each of these as landed or cite its report; WHAT_BROKE.md has an entry for each surprise.
29. Third merge (main at 7dd4cda4): the post hoc D53, code audit r46 of it, reviews r58 and r59, cite audits r43 and r44,
    fact checks F6 and F7 and audit M1. D53's printed numbers equal its results.json and its claims are rechecked there and in
    the stored caption groups (FACT); r46's replacement text in D53's report (owned this round) is there with the old text
    gone; STATUS.md's lines on each come from its compare.txt, claims.tsv, ledger or Counts; each is named as landed.
30. Review r57's header row ("D46 to D51 name six checks") now asks for the header of every printed tracked check, which
    r58 and r59 raised to seven and eight. Reviews r58 and r59 and F7 and M1 are checked against the mock (FACT).
31. A "same pairs are resampled" clause outside the mock must give the 99 (fact check F7).
32. Fourth merge (main at 7cd3d34d): review r60, cite audit r45, code audit r47 (a second count of H28's looks), the post
    hoc D54, which the mock does not print yet, and W1, which applied code audits r44 to r46's text to D51 to D53's reports.
    D54's numbers equal its results.json, r47's counts its ledger.tsv, r60's fixes are in the mock (FACT); code audit r37's
    reverse tie order is labelled post hoc in findings.md and STATUS.md (r47). The landed rows name r59, r60, cite audits
    r44 and r45, code audits r46 and r47, D54 and W1, so they keep asking once newer reports become the latest.
33. Run numbers: D51's middle runs are named by the caption file's `run` field (0 to 5), as in D47 and D53, not by code audit
    r44's list places (1 to 6), which r16 had copied (W1 found it). A FACT row checks that r44's per-run scores are D53's runs
    in that order and that r44's route-level middle runs are D53's two middle caption points.
34. A report's "## Corrections" list is a log that quotes the old text on purpose (W1's, at the end of D51 to D53's reports),
    so every row on those reports reads the text above it, and a row checks that the list is the last section.
35. The comparison table is a proposed file now: this round does not edit it, and r47's label for it is in proposals.patch.
Round 15's additions (11 to 15):
11. D50's printed numbers in findings.md and STATUS.md equal its results.json, and its claims are rechecked there and in the
    stored B3-behaviour groups.
12. A count that a pending check "would raise the post hoc count from N to M" is read too (D50's wording, which round 14's
    patterns did not read), and "the post hoc count stays N" counts as a present-tense count.
13. Code audit r42's corrections in D49's report (owned this round): each replacement is there and the old text is gone, with
    its numbers from D49's results.json and r42's score.json streams.
14. The latest code audit, like the latest review and cite audit, is read from results/h21/ and must be named as landed in
    STATUS.md's Next paragraph.
15. Review r55's two D48 clauses are in the mock (FACT), and STATUS.md gives r55's measured reason for leaving SEDE out.
Round 14's notes:
1. The post hoc count is still read from the NeurIPS mock's visible text at run time, and now every count a pending check
   would add to is checked too ("would add one to the N post hoc checks", which round 13's patterns did not read).
2. The tracked post hoc checks are read from the result folders, not typed in: every folder whose report is titled
   "# D<n>:" and whose results.json label says post hoc and names H28 (today D46 to D49). Each gets round 13's rules, and
   STATUS.md and findings.md must say that each pending one they name is not yet in the mock.
3. In docs/WHAT_BROKE.md, a log, the post hoc label is checked per entry (one label per entry), from D48 on.
4. D49's printed numbers equal its results.json, and its claims are rechecked there.
5. Code audit r41's narrowed D47 line: its numbers equal D47's results.json, and the rebuilt-pool k* in r41's compare.txt.
6. Code audit r40's W1 to W7 in D48's report and check.py, each against D48's results.json or r40's compare.log.
7. Health check T2's line in STATUS.md against T2's report, and its open item against pytest.ini.
8. Review r54's count scope: the mock's count is read from every place that prints it (five since r54), with the floor of
   unreported checks ("at least eight"), and every present-tense count outside the mock must say "reported" and give that floor.
9. Cite audit r40's line in STATUS.md against its report, and its one reference fix against the mock's refs.bib. The latest
   cite audit, like the latest review, is read from results/h21/ and must be named as landed in STATUS.md's Next paragraph.
10. The Current understanding items in findings.md run 1 to N (an edit in this round's first attempt lost item 2's start).
OWNED rows are in the files this round fixes; they set the exit code. PROPOSED rows are in files that other workers or Jerry
own; they print OPEN until the proposed edit lands.
"""
import ast
import csv
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
OWNED = ["research/findings.md", "docs/STATUS.md"]  # r16: the comparison table is public, so its edits are proposed
D48_DIR = Path("results/h21/d48-h28-metric-interval")
D48_FILES = [str(D48_DIR / name) for name in ("report.md", "check.py", "check.log")]  # code audit r40's W1 to W7, applied here
D49_REPORT = "results/h21/d49-h28-other-rivals/report.md"  # code audit r42's sentence changes, applied here
D50_REPORT = "results/h21/d50-h28-pair-influence/report.md"  # r16: code audit r43's sentence changes, applied here
D45_REPORT = "results/h21/unit-reliance/report.md"  # r16: fact check F5's first fix, applied here
PROPOSED = [
    "dashboard/src/app/research/page.tsx",
    *sorted(str(path) for path in Path("dashboard/src/components/research").glob("*.tsx")),
    "docs/steps/progress.yaml",
    "poster/poster-v3.html",
    "docs/mock-paper/main.tex",
    "research/research-state.yaml",
    "docs/research/experiments/plant-fourth-model/plan.md",
    "docs/research/comparison-table.md",
]
CORRECTIONS = "\n## Corrections (W1, 2026-12-26)\n"  # r16: a log at the end of D51 to D53's reports that quotes the old text
WHAT_BROKE = "docs/WHAT_BROKE.md"  # a log of past slips: exact rows and per-entry labels only


def load(path):
    return json.loads(Path(path).read_text())


def span(low, high, digits=3):
    return f"[{low:.{digits}f}, {high:.{digits}f}]"


def lead(cell):
    return f"{cell['delta']:+.3f} {span(*cell['interval'])}"


def share(cell):
    return f"{cell['point']:+.3f} {span(*cell['interval'])}"


def lead_list(values):
    return f"{values[0]:+.3f} {span(*values[1:])}"


def word(interval):
    """H28's locked rule (protocol.md:40-43), for pools of 300 routes or more."""
    return "replicates" if interval[0] > 0 else "reversed" if interval[1] < 0 else "not_shown"


def prose(path):
    """Text a reader sees, as one line: no LaTeX comments, no markup, no embedded images."""
    raw = Path(path).read_text()
    if path in (D51_REPORT, D52_REPORT, D53_REPORT):
        raw = raw.split(CORRECTIONS)[0]  # r16: W1's list of what it changed is not the report's claim
    if path.endswith(".md"):
        raw = re.sub(r"^(\s*)> ?", r"\1", raw, flags=re.M)  # r16: a quoted proposed line reads as one text across its line breaks
    if path.endswith(".tex"):
        raw = re.sub(r"(?<!\\)%.*", "", raw)
    if path.endswith(".html"):
        raw = re.sub(r"data:[^\"]+", "", raw)
        raw = re.sub(r"<svg.*?</svg>", " ", raw, flags=re.S)
        raw = re.sub(r"</?(li|div|p|h\d|ul)\b[^>]*>", " | ", raw)
        raw = re.sub(r"<[^>]+>", "", raw)
    raw = re.sub(r"\n\s*\n|\n\s*(?=[-#]|\d+\.\s)", " | ", raw)  # a heading, list item or paragraph ends a sentence
    return " ".join(raw.replace("**", "").replace("&apos;", "'").split())


def prose_text(raw):
    return " ".join(raw.replace("**", "").split())


def sentences(text):
    return [part for part in re.split(r"(?<=[.!?])\s+|\s\|\s", text) if part.strip()]


r10 = subprocess.run([sys.executable, str(HERE.parent / "consistency-20261224-r10" / "check.py")], capture_output=True, text=True)
print(r10.stdout.strip().splitlines()[-1], "(round 10, rerun)")
if r10.returncode:
    print(r10.stdout)

h28 = load("results/h28/read-s27-31.json")
round2 = load("results/h28/round2/read-s27-31.json")
order_free = load("results/h28/order-free-s27-31.json")["top10"]["rows"]["caption"]["minus_B3_behaviour"]
check = load("results/h28/check.json")["pools"]["s27-31"]
orders = check["orders"]["caption"]
page = load("dashboard/src/data/transfer.json")["captionFreshSeeds"]
audit = load("results/h21/code-audit-20261224-r37/score.json")["h27"]
d46 = load("results/h21/d46-h28-seeds-units/results.json")
d47 = load("results/h21/d47-customobstacles-share/results.json")
d48 = load(D48_DIR / "results.json")
d49 = load("results/h21/d49-h28-other-rivals/results.json")
d50 = load("results/h21/d50-h28-pair-influence/results.json")
r42 = load("results/h21/code-audit-20261224-r42/score.json")

LEAD = lead(h28["rows"]["caption"]["minus_B3_behaviour"])
R2 = lead(round2["rows"]["caption"]["minus_B3_behaviour"])
NO_PED = lead(h28["without_unit"]["F2D_PedestriansOnRoad"])
OF = lead(order_free)
OF_ANIMALS = lead_list(check["order_free_minus_behaviour_without_unit"]["caption"]["F2D_Animals"])
TEST_POOL = "+0.038 [0.006, 0.077]"  # SimLingo test pool, comparison table; its groups are not on this machine

# check.json stores the order points rounded to three decimals, so the gain is taken from r37's unrounded points.
GAIN = audit["s27-31"]["orders_point"]["r1"]["best_order"] - h28["rows"]["caption"]["rank_averaged"]
TIES = lead(audit["s27-31"]["r1_ties_reversed"])
B3_27_29 = audit["s27-29"]["scores"]["B3_behaviour"]

seeds_out = d46["q1_leave_one_seed_out"]["P5"]["without_seed"]
changes = [cell["change"]["round1"] for cell in seeds_out.values()]
units = d46["q3_units"]
shares = units["P5"]["shares"]["by_unit"]
SEED_RANGE = f"{min(changes):+.3f} to {max(changes):+.3f}"
SHARE = f"{shares['F2D_CustomObstacles']['point']:+.3f} of {units['P5']['lead']['delta']:+.3f}"
NO_CUSTOM = f"{units['P5']['without_unit']['F2D_CustomObstacles']['delta']:+.3f}"
NO_CUSTOM_CI = lead(units["P5"]["without_unit"]["F2D_CustomObstacles"])
RATIO_PED = f"{units['P5']['ratio_all']['caption']:.2f}, {units['P5']['ratio_without']['F2D_PedestriansOnRoad']['caption']:.2f} without it"
LOWEST_RATIO = min(cell["caption"] for pool in units.values() for cell in pool["ratio_without"].values())
LADDER = lead(d46["q4_which_seeds"]["ladder"]["30 + 31"]["c_five_seed_groups_five_seed_units"])

# D47 through code audit r41's narrowed line: lead groups, B3-behaviour's best match, k*, the reverse tie order
d47_rounds = [(pool, name, rnd) for pool, block in d47["pools"].items() for name, rnd in block.items() if name.startswith("round")]
lead_groups = [run["lead_group"] for _, _, rnd in d47_rounds for run in rnd["q1"]["caption_runs"]]
b3_best = {pool: block["round1"]["q1"]["B3_behaviour"] for pool, block in d47["pools"].items()}
k_star = {(pool, name): rnd["q2"]["minimum_count"] for pool, name, rnd in d47_rounds}
pairs_in_unit = {len(rnd["q2"]["pairs"]) for _, _, rnd in d47_rounds}
TIE_MOVE = max(abs(rnd["q3"]["share_change"]) for _, _, rnd in d47_rounds)
D47_GROUPS = (f"(Jaccard {min(g['jaccard'] for g in lead_groups):.2f} to {max(g['jaccard'] for g in lead_groups):.2f} at rank "
              f"{min(g['rank'] for g in lead_groups)} to {max(g['rank'] for g in lead_groups)}, against B3-behaviour's best "
              f"{min(b['best_jaccard'] for b in b3_best.values()):.2f} to {max(b['best_jaccard'] for b in b3_best.values()):.2f} at rank "
              + " or ".join(str(r) for r in sorted({b['best_match']['rank'] for b in b3_best.values()})) + ")")
D47_SPREAD = f"({min(k_star.values())} to {max(k_star.values())} of {next(iter(pairs_in_unit))} must go to bring it to 0"
r41_text = Path("results/h21/code-audit-20261224-r41/compare.txt").read_text()


def r41_k_star(reading):
    """k* per (pool, round) that code audit r41 recounted under one removal reading (compare.txt, part 3)."""
    block = r41_text.split(f"- A2/A4 ({reading}): k* is")[1]
    return {key: value for key, value in ast.literal_eval(block.split("recount: ")[1].splitlines()[0]).items()}


# D48: caption minus B3-behaviour on the primary pool, locked percentile interval, by metric
d48_lead = {pool: d48["pools"][pool]["contrasts"] for pool in ("P5", "P3", "P2")}
TOP1 = lead(d48_lead["P5"]["locked"]["B3_behaviour"]["top1"]["percentile"])
TOP5 = lead(d48_lead["P5"]["locked"]["B3_behaviour"]["top5"]["percentile"])
TOP10 = lead(d48_lead["P5"]["locked"]["B3_behaviour"]["top10"]["percentile"])
P2_TOP1 = f"{d48_lead['P2']['locked']['B3_behaviour']['top1']['percentile']['delta']:+.3f}"
P2_TOP5 = f"{d48_lead['P2']['locked']['B3_behaviour']['top5']['percentile']['delta']:+.3f}"
cells = d48["decision_table"]
DIFFERING = sum(c["differs"] for c in cells)

# Code audit r40's W1 to W7, from D48's results.json and r40's compare.log
POINT_ROWS = {row for pool in d48["pools"].values() for metric in pool["points"].values() for row in metric}
POINTS = sum(len(metric) for pool in d48["pools"].values() for metric in pool["points"].values())
METHODS = ("percentile", "bca", "pair_and_seed", "two_stage")
p3_top5 = d48_lead["P3"]
P3_TOP5_MOVE = {m: [abs(a - b) for a, b in zip(p3_top5["locked"]["B3_behaviour"]["top5"][m]["interval"],
                                               p3_top5["reversed"]["B3_behaviour"]["top5"][m]["interval"])] for m in METHODS}
P5_RANGES = {metric: cell["monte_carlo"]["range"] for metric, cell in d48_lead["P5"]["locked"]["B3_behaviour"].items()}
PERCENTILE_WORDS = [len(cell["monte_carlo"]["words"]) for pool in d48_lead.values() for tie in pool.values()
                    for row in tie.values() for cell in row.values()]
FLAGS = {m: sum(end for pool in d48_lead.values() for tie in pool.values() for cell in tie["B3_behaviour"].values()
                for end in cell["beyond_monte_carlo"][m]) for m in METHODS[1:]}
r40_log = Path("results/h21/code-audit-20261224-r40/compare.log").read_text()
R40_FLAGS = {m: [int(n) for n in re.search(rf"^  {m} \[(\d+), (\d+)\]$", r40_log, re.M).groups()] for m in METHODS[1:]}
R40_COMPARED = int(re.search(r"numbers compared (\d+)", r40_log).group(1))
R40_STREAMS = re.search(r"P3/reversed/B3_behaviour/rank_averaged: \['not_shown', 'replicates'\], ends by stream (\[.*\])", r40_log)
P3_3A_LOWER = [ends[0] for ends in ast.literal_eval(R40_STREAMS.group(1))]
COUNT_WORDS = dict(enumerate(("no", "one", "two", "three", "four", "five", "six")))
W7 = f"{R40_FLAGS['bca'][1]} of {FLAGS['bca']} BCa, {R40_FLAGS['pair_and_seed'][1]} of {FLAGS['pair_and_seed']} 3a and " \
     f"{R40_FLAGS['two_stage'][1]} of {FLAGS['two_stage']} 3b flags remain"

# D49: caption against B3-infraction and m23 on H28's pools
q1 = d49["q1_shares"]
q3 = d49["q3_leave_one_unit_out"]
custom_inf = q1["P5"]["B3_infraction"]["F2D_CustomObstacles"]
CATCH = share(q1["P5"]["catch_up"]["F2D_CustomObstacles"])
PED_M23 = share(q1["P5"]["m23"]["F2D_PedestriansOnRoad"])
WHOLE = q3["P5"]["B3_behaviour"]["full"]["delta"] - q3["P5"]["B3_infraction"]["full"]["delta"]
NO_PED_M23 = {pool: q3[pool]["m23"]["without_unit"]["F2D_PedestriansOnRoad"] for pool in q3}
d49_tie_left_out = [cell["word"] for reading in ("scorer", "keep")
                    for cell in d49["q2_leave_one_seed_out"]["P5"][reading]["contrasts"]["B3_infraction"]["without_seed"].values()]
d49_tie_left_out += [cell["word"] for cell in q3["P5"]["B3_infraction"]["without_unit"].values()]

# Health check T2, from its report's tables
t2 = Path("results/h21/test-health-20261224-t2/report.md").read_text()
T2_SUITE = re.search(r"\| This check, in the sandbox \| (\w+) \| (\d+) \| (\d+) \|", t2).groups()
T2_UNRUN = re.search(r"All (\d+) pass\.", t2).group(1)
T2_ORDER = re.search(r"\| Protocol commits named in reports \| (\d+), in \d+ reports \| (\d+) \| (\d+) \|", t2).groups()

# Cite audit r40, from its report's Counts, and the reference it completed in the mock's refs.bib
CITE_R40 = "results/h21/cite-audit-neurips-20261224-r40.md"
cite_r40 = prose_text(Path(CITE_R40).read_text())
CITE_ROWS = re.search(r"They split into (\d+) claim rows: (\d+) supported, (\d+) unverified, (\d+) wrong, (\d+) unsupported", cite_r40).groups()
reflect_entry = Path("docs/mock-paper/neurips/refs.bib").read_text().split("{liu2023reflect,")[1].split("\n}")[0]
REVIEW_R54 = "results/h21/review-20261224-r54.md"
REVIEW_R55 = "results/h21/review-20261225-r55.md"
CODE_AUDIT_R42 = "results/h21/code-audit-20261224-r42.md"
REVIEW_R56 = "results/h21/review-20261225-r56.md"
CITE_R41 = "results/h21/cite-audit-neurips-20261225-r41.md"
CODE_AUDIT_R43 = "results/h21/code-audit-20261225-r43.md"
D51_REPORT = "results/h21/d51-h28-pair-collapsed/report.md"  # r16: code audit r44's sentence changes, applied here
F5_DIR = Path("results/h21/factcheck-mock-20261225")
REVIEW_R57 = "results/h21/review-20261225-r57.md"
CITE_R42 = "results/h21/cite-audit-neurips-20261225-r42.md"
CODE_AUDIT_R44 = "results/h21/code-audit-20261225-r44.md"
D52_REPORT = "results/h21/d52-h28-seed-count/report.md"  # r16: code audit r45's sentence changes, applied here
CODE_AUDIT_R45 = "results/h21/code-audit-20261225-r45.md"
REVIEW_R58 = "results/h21/review-20261225-r58.md"
REVIEW_R59 = "results/h21/review-20261226-r59.md"
CITE_R43 = "results/h21/cite-audit-20261225-r43.md"
CITE_R44 = "results/h21/cite-audit-20261226-r44.md"
CODE_AUDIT_R46 = "results/h21/code-audit-20261226-r46.md"
D53_REPORT = "results/h21/d53-h28-run-count/report.md"  # r16: code audit r46's sentence changes, applied here
F6_DIR = Path("results/h21/factcheck-f6")
F7_DIR = Path("results/h21/factcheck-mock-20261226-f7")
M1_DIR = Path("results/h21/m1-h28-posthoc-chain")
REVIEW_R60 = "results/h21/review-20261226-r60.md"
CITE_R45 = "results/h21/cite-audit-20261226-r45.md"
CODE_AUDIT_R47 = "results/h21/code-audit-20261226-r47.md"
D54_REPORT = "results/h21/d54-h28-size-null/report.md"
W1_REPORT = "results/h21/w1-report-fixes-20261226.md"
REVIEW_R61 = "results/h21/review-20261226-r61.md"  # r17
CITE_R46 = "results/h21/cite-audit-20261226-r46.md"
CODE_AUDIT_R48 = "results/h21/code-audit-20261226-r48.md"
D55_REPORT = "results/h21/d55-h28-rival-size-null/report.md"
T3_DIR = Path("results/h21/test-health-20261226-t3")
REVIEW_R62 = "results/h21/review-20261226-r62.md"  # r17, after the merge of main at 81a00891
CITE_R47 = "results/h21/cite-audit-20261226-r47.md"
CODE_AUDIT_R49 = "results/h21/code-audit-20261226-r49.md"
D56_REPORT = "results/h21/d56-h21b-size-null/report.md"

# The post hoc count, read from the NeurIPS mock's visible text (comments dropped) each run, never typed in here.
paper = prose("docs/mock-paper/neurips/main.tex")
NUMBER_WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
                "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty")  # r17: r61's "Sixteen"
COUNT_PLACES = [int(next(n for n in match if n)) for match in re.findall(
    r"\b(\d+) (?:reported )?post hoc checks\b|\b(\d+) reported here\b|\b(\d+) dev-pool and fresh-seed checks\b", paper)]
POST_HOC = set(COUNT_PLACES)
COUNT = next(iter(POST_HOC)) if len(POST_HOC) == 1 else 0
FLOORS = {NUMBER_WORDS.index(w) if w in NUMBER_WORDS else int(w)
          for w in re.findall(r"\bat least (\w+) (?:more of the dev pool|not\b|unreported)", paper)}
UNREPORTED = next(iter(FLOORS)) if len(FLOORS) == 1 else None

# D50: caption minus B3-behaviour (Q_b) on P5 with Fail2Drive pairs removed, groups held fixed
d50_b = {reading: d50["readings"][reading]["quantities"]["Q_b"] for reading in ("keep", "restrict")}
D50_FULL = d50_b["keep"]["full"]
D50_SPREAD = d50_b["keep"]["without_spread"]
D50_TOP2 = d50_b["keep"]["top_k"]["sets"]["2"]
D50_GREEDY = d50_b["keep"]["greedy"]
D50_LAST = D50_GREEDY["steps"][-1]["value"]
FULLY_BLOCKED = sorted(pair for pair, cell in d50["failing_pairs"].items() if "F2D_FullyBlocked" in cell["failing_slice_units"])
D50_CUSTOM = {pair: cell["Q_b"]["delta"] for pair, cell in d50["readings"]["keep"]["customobstacles"]["pairs"].items()}
before, after = D50_GREEDY["steps"][-2]["rows"], D50_GREEDY["steps"][-1]["rows"]
D50_LAST_STEP = {"caption_fall": before["score:caption"] - after["score:caption"],
                 "b3_rise": after["score:B3_behaviour"] - before["score:B3_behaviour"], "drop": D50_GREEDY["steps"][-2]["value"] - D50_LAST}
unit_b3 = D50_GREEDY["unit_scores"]
D50_FB_B3 = (unit_b3["full"]["B3_behaviour"]["F2D_FullyBlocked"], unit_b3["without_set"]["B3_behaviour"]["F2D_FullyBlocked"])
D50_RANGE = f"{D50_SPREAD['min']:+.3f} to {D50_SPREAD['max']:+.3f}"


def first_distinct_groups(path, manifest, count=10):
    """A row's first `count` distinct stored groups, each as the set of Fail2Drive pairs and its route count."""
    pair_of = {route["id"]: re.sub(r"-s\d+$", "", route["pair"]) for route in load(manifest)}
    seen, groups = [], []
    for axis in load(path)["axes"]:
        routes = frozenset(axis["rollouts"])
        if routes not in seen and len(seen) < count:
            seen.append(routes)
            groups.append(({pair_of[r] for r in routes}, len(routes)))
    return groups


B3_GROUPS = first_distinct_groups(d50["pool"]["res"].replace("/res-", "/axes-") + "/b3_behaviour.json", d50["pool"]["res"] + "/manifest.json")
LEFT_IN_FB = [pair for pair in FULLY_BLOCKED if pair not in D50_GREEDY["set"]]


def word_of(interval):
    return "above 0" if interval[0] > 0 else "below 0" if interval[1] < 0 else "includes 0"


# Code audit r42 of D49: its recount (compare.txt) and its other bootstrap streams (score.json)
r42_compare = Path("results/h21/code-audit-20261224-r42/compare.txt").read_text()
R42_NUMBERS, R42_DIFF = re.search(r"numeric leaves compared: (\d+), largest difference (\S+)", r42_compare).groups()
R42_OFF = int(re.search(r"over 1e-12 or unequal: (\d+)", r42_compare).group(1))
seed0 = r42["seed0_intervals"]
SEED42_CHANGED = [key for pool, cells in r42["streams"]["42"].items() for key, ends in cells.items()
                  if word_of(ends) != word_of(seed0[pool][key])]
QUESTIONS = {"q1": "q1_shares", "q2": "q2_leave_one_seed_out", "q3": "q3_leave_one_unit_out"}
BAND = {item["where"] for item in d49["near_zero_ends"]}


def in_band(key):
    """A score.json stream key ('P3/q1/m23/unit') names an end in D49's list of ends within 0.008 of 0."""
    pool, question, rest = key.split("/", 2)
    return f"{QUESTIONS[question]}/{pool}/{rest}" in BAND


P3_PED = "P3/q1/m23/F2D_PedestriansOnRoad"
P3_PED_UPPER = d49["q1_shares"]["P3"]["m23"]["F2D_PedestriansOnRoad"]["interval"][1]
P3_PED_AT_OR_ABOVE = sum(cells["P3"][P3_PED][1] >= 0 for seed, cells in r42["streams"].items())
WHOLE_BY_POOL = {pool: d49["q3_leave_one_unit_out"][pool]["B3_behaviour"]["full"]["delta"]
                 - d49["q3_leave_one_unit_out"][pool]["B3_infraction"]["full"]["delta"] for pool in ("P5", "P3", "P2")}
b3_out = {pool: block["B3_behaviour"]["without_unit"] for pool, block in d49["q3_leave_one_unit_out"].items()}
B3_WORD_CHANGES = {(pool, unit) for pool, cells in b3_out.items() for unit, cell in cells.items() if cell["word_changes"]}

# Round 16. D51: H28's stored groups rescored with a pair's seed copies counted once; the primary cell is any-copy, rank-averaged
d51 = load("results/h21/d51-h28-pair-collapsed/results.json")
D51_READ = d51["readings"]
D51_PRIMARY = D51_READ["any/rank_averaged"]["contrasts"]


def pair_lead(contrast, level="pair"):
    point, low, high, _ = contrast[level]
    return f"{point:+.3f} {span(low, high)}"


D51_LEAD = pair_lead(D51_PRIMARY["B3_behaviour"])
D51_ROUTE_LEAD = pair_lead(D51_PRIMARY["B3_behaviour"], "route")
D51_M23 = pair_lead(D51_PRIMARY["m23"])
D51_INF = D51_PRIMARY["B3_infraction"]
D51_TERMS = {level: d51["cells"][level]["rank_averaged"]["contrasts"]["B3_behaviour"]["unit_terms"] for level in ("route", "any")}
D51_FB = (D51_TERMS["route"]["F2D_FullyBlocked"], D51_TERMS["any"]["F2D_FullyBlocked"])
D51_CO = D51_TERMS["any"]["F2D_CustomObstacles"]
D51_MAJORITY = D51_READ["majority/rank_averaged"]["contrasts"]["B3_behaviour"]["pair"][0]
D51_MERGED_TOP10 = pair_lead(D51_READ["merged/top10"]["contrasts"]["B3_behaviour"])
D51_TOP10_SIDES = {rule: D51_READ[f"{rule}/top10"]["contrasts"]["B3_behaviour"]["pair"][3] for rule in ("any", "majority", "merged")}
d51_fb_groups = d51["focus_groups"]["F2D_FullyBlocked"]
D51_F2D30 = {level: d51_fb_groups[level]["rows"]["B3_behaviour"][0][3] for level in ("route", "any")}  # group 4: [size, Jaccard]
D51_FB_ITEMS = d51["pool"]["failing_items_per_unit"]["any"]["F2D_FullyBlocked"]

# Code audit r43 of D50: its recount (compare.txt) and exhaustive search and literal restrict reading (score.json)
r43 = load("results/h21/code-audit-20261225-r43/score.json")
r43_compare = Path("results/h21/code-audit-20261225-r43/compare.txt").read_text()
R43_NUMBERS, R43_DIFF = re.search(r"numbers compared (\d+), largest difference (\S+), over", r43_compare).groups()
R43_UNEQUAL = int(re.search(r"names, words, lists and flags compared \d+, unequal: (\d+)", r43_compare).group(1))
R43_LOPO_DIFF = float(re.search(r"cells \d+, largest difference (\S+), over", r43_compare).group(1))
R43_CLAIMS, R43_FAILING = (int(n) for n in re.search(r"claims checked (\d+), failing (\d+)\s*$", r43_compare).groups())
R43_HOLD_COUNTS = [(int(a), int(b)) for a, b in re.findall(r"(\d+) of (\d+) checked claims", prose(CODE_AUDIT_R43))]
R43_SEARCH = r43["exhaustive"]
R43_FOUR = R43_SEARCH["keep"]["4"]
R43_FOUR_TWO_FB = R43_FOUR["at_or_below_zero"] - R43_FOUR["with_three_fullyblocked"]
R43_LITERAL = r43["restrict_literal"]["Q_b"]
R43_F2D30 = R43_LITERAL["differ_from_restrict"]["f2d-30"]  # [restrict shift, literal shift]
R43_RUNS = r43["caption_runs"]
R43_CO_KEPT = sum(R43_RUNS["without_greedy_set"]["CustomObstacles"][i] for i in R43_RUNS["full"]["middle"]) / 2
R43_CO_RISES = [after - before for before, after in zip(R43_RUNS["full"]["CustomObstacles"], R43_RUNS["without_greedy_set"]["CustomObstacles"])]

# Fact check F5: its claim rows, its report's Total row, and the unrounded fall behind its first fix
F5_ROWS = list(csv.DictReader((F5_DIR / "claims.tsv").open(), delimiter="\t"))
F5_VERDICTS = {v: sum(row["verdict"] == v for row in F5_ROWS) for v in ("S", "W", "U")}
F5_TOTAL = tuple(int(n) for n in re.search(r"\| \*\*Total\*\* \| \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \|",
                                           (F5_DIR / "report.md").read_text()).groups())
F5_PASSED = (F5_DIR / "recount.txt").read_text().splitlines()[-1] == "check passed"
reliance = load("results/h21/unit-reliance/results.json")["pools"]
FALLS = {name: pool["rows"]["B3_infraction"]["ratio"] - pool["rows"]["B3_infraction"]["without"]["F2D_PedestriansOnRoad"]
         for name, pool in reliance.items() if "F2D_PedestriansOnRoad" in pool["rows"]["B3_infraction"]["without"]}
FALL_POOL, INFRACTION_FALL = max(FALLS.items(), key=lambda item: item[1])
FALL_BOUND = r"infraction log (?:falls by|loses) at most (about )?(\d+\.\d+)"


def bound_holds(text):
    """Every printed 'at most' bound on the infraction log's fall says 'about' or is not below the unrounded fall."""
    return all(about or float(bound) >= INFRACTION_FALL for about, bound in re.findall(FALL_BOUND, text))


# Review r56's seed clause: P2's interval without FullyBlocked, its lower end above 0 on how many of code audit r42's streams
R56_KEY = "P2/q3/B3_behaviour/without_unit/F2D_FullyBlocked"
R56_ENDS = [r42["seed0_intervals"]["P2"][R56_KEY]] + [cells["P2"][R56_KEY] for cells in r42["streams"].values()]
R56_ABOVE = sum(ends[0] > 0 for ends in R56_ENDS)

# Cite audit r41, from its report's Counts
cite_r41 = prose_text(Path(CITE_R41).read_text())
CITE_R41_ROWS = re.search(r"They give (\d+) claim rows: (\d+) supported, (\d+) unsupported, (\d+) wrong", cite_r41).groups()

# Cite audit r42, from its report's Counts
CITE_R42_ROWS = re.search(r"they give (\d+) rows: (\d+) supported, (\d+) unsupported, (\d+) wrong", prose_text(Path(CITE_R42).read_text())).groups()

# Code audit r44 of D51: its compare.txt counts and its score.json extras; the unit changes are D51's own terms
r44 = load("results/h21/code-audit-20261225-r44/score.json")["extras"]
r44_compare = Path("results/h21/code-audit-20261225-r44/compare.txt").read_text()
R44_NUMBERS, R44_DIFF = re.search(r"numbers compared: (\d+); largest difference (\S+) at", r44_compare).groups()
R44_UNRECOUNTED = int(re.search(r"leaves with no recount: (\d+)", r44_compare).group(1))
R44_MISMATCHES = int(re.search(r"mismatches \(numbers beyond 1e-06, or unequal words\): (\d+)", r44_compare).group(1))
R44_CHECKED, R44_HOLD = (int(n) for n in re.search(r"checked (\d+); hold (\d+); fail \d+", r44_compare).groups())
R44_CHANGE = {unit[4:]: D51_TERMS["any"][unit] - D51_TERMS["route"][unit] for unit in D51_TERMS["any"]}
R44_OFFSET = -R44_CHANGE["CustomObstacles"] / R44_CHANGE["FullyBlocked"]
R44_KEPT = {unit[4:]: cell["term"] for unit, cell in r44["route_middle_runs_kept"]["units"].items()}
R44_CO_RUNS = r44["route_middle_runs_kept"]["units"]["F2D_CustomObstacles"]["per_run"]
# r16: r44 names a run by its place in its lists, from 1; the reports name it by the caption file's `run` field, from 0 (W1)
AXES_RUNS = [entry["run"] for entry in load("results/h28/axes-s27-31.json")["H25_caption_cluster"]]
R44_PLACES = {level: r44["caption_middle_runs"][level] for level in ("route", "any")}
R44_PLACE_ROUTE, R44_PLACE_PAIR = (" and ".join(map(str, R44_PLACES[level])) for level in ("route", "any"))
R44_MIDDLE_ROUTE, R44_MIDDLE_PAIR = (" and ".join(str(AXES_RUNS[place - 1]) for place in R44_PLACES[level]) for level in ("route", "any"))
R44_CO_MOVES = [pair - route for route, pair in zip(R44_CO_RUNS["route"], R44_CO_RUNS["any"])]


def run_names(runs):
    """'run 4', 'runs 4 and 5', 'runs 0 to 3' (a run of three or more in a row) or 'runs 0, 2 and 3'."""
    runs = list(runs)
    if len(runs) == 1:
        return f"run {runs[0]}"
    if len(runs) > 2 and runs == list(range(runs[0], runs[-1] + 1)):
        return f"runs {runs[0]} to {runs[-1]}"
    return "runs " + ", ".join(map(str, runs[:-1])) + f" and {runs[-1]}"


R44_RISE = [run for run, move in zip(AXES_RUNS, R44_CO_MOVES) if move > 0]
R44_FALL = [run for run, move in zip(AXES_RUNS, R44_CO_MOVES) if move < 0]
D51_B3_ANIMALS = [d51["cells"][level]["rank_averaged"]["rows"]["B3_behaviour"]["per_unit"]["F2D_Animals"] for level in ("route", "any")]
D51_TAUS = [reading["tau_b"] for reading in D51_READ.values()]
D51_TAUS_FOUR = [reading["tau_b_question_rows"] for reading in D51_READ.values()]

# D52: H28's lead on every subset of the five seeds, the scorer's empty-group rule, rank-averaged (primary)
d52 = load("results/h21/d52-h28-seed-count/results.json")
D52_READ = {rival: d52["readings"][f"scorer:rank_averaged:{rival}"] for rival in ("B3_behaviour", "B3_infraction", "m23")}
D52_SIZES = D52_READ["B3_behaviour"]["per_size"]
D52_MEANS = [D52_SIZES[size]["mean_point"] for size in sorted(D52_SIZES)]
D52_WIDTHS = (D52_SIZES["1"]["mean_width"], D52_SIZES["5"]["mean_width"])
D52_FIT = D52_READ["B3_behaviour"]["width_fit"]
D52_SUBSET_WORDS = [d52["subsets"][key]["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["word"] for key in d52["subsets"]]
D52_DROPPED = d52["readings"]["empty_dropped:rank_averaged:B3_behaviour"]["per_size"]
D52_DROPPED_MEANS = [D52_DROPPED[size]["mean_point"] for size in sorted(D52_DROPPED)]

# Code audit r45 of D52: its compare.txt counts and its audit facts
r45 = load("results/h21/code-audit-20261225-r45/score.json")["audit_facts"]
r45_compare = Path("results/h21/code-audit-20261225-r45/compare.txt").read_text()
R45_ALL, R45_GATE = (int(n) for n in re.search(r"numbers compared: (\d+) \(of which (\d+) are the gate's own differences", r45_compare).groups())
R45_DIFF = float(re.search(r"largest difference over the other numbers: (\S+) at", r45_compare).group(1))
R45_UNRECOUNTED = int(re.search(r"leaves with no recount: (\d+)", r45_compare).group(1))
R45_MISMATCHES = int(re.search(r"mismatches above 1e-06 or unequal: (\d+)", r45_compare).group(1))
R45_CHECKED, R45_HOLD = (int(n) for n in re.search(r"checks: (\d+), hold: (\d+), fail: \d+", r45_compare).groups())
R45_MOVED = sorted({cell["moved_up_if_dropped"] for key, cell in r45["b3_behaviour_first_emptied"].items() if "28" not in key})
R45_PAIRS_99 = [key for key, missing in r45["missing_pairs"].items() if len(missing) == 1]
D52_RIVAL_MEANS = {rival: [cell["mean_point"] for cell in D52_READ[rival]["per_size"].values()] for rival in ("B3_infraction", "m23")}


# D53: H28's lead by grouping run; one run, every subset of the six runs, rank-averaged (primary) and top-10 (secondary)
d53 = load("results/h21/d53-h28-run-count/results.json")
D53_RUNS = d53["per_run"]
D53_LEADS = [D53_RUNS[run]["rank_averaged"]["minus"]["B3_behaviour"]["delta"] for run in sorted(D53_RUNS)]
D53_SPREAD = d53["readings"]["rank_averaged:B3_behaviour"]["spread"]
D53_LOO = d53["readings"]["rank_averaged:B3_behaviour"]["leave_one_run_out"]
D53_MOVE = max(abs(cell["change"]) for cell in D53_LOO["without_run"].values())
D53_TOP10 = {run: D53_RUNS[run]["top10"]["minus"]["B3_behaviour"] for run in sorted(D53_RUNS)}
D53_MERGED = sorted(run for run, entry in ((str(e["run"]), e) for e in load("results/h28/axes-s27-31.json")["H25_caption_cluster"])
                    if any("pedestrian" in n.lower() and "animal" in n.lower() for n in entry["names"]))
D53_APART = [run for run in sorted(D53_RUNS) if run not in D53_MERGED]
D53_APART_LEADS = [D53_TOP10[run]["delta"] for run in D53_APART]
D53_MERGED_LEADS = sorted(D53_TOP10[run]["delta"] for run in D53_MERGED)
D53_SUBSET_WORDS = [cell["minus"]["B3_behaviour"]["word"] for cell in d53["subsets"]["rank_averaged"].values()]
D53_PED = {run: D53_RUNS[run]["per_unit_point"]["rank_averaged"][d53["units"].index("F2D_PedestriansOnRoad")] for run in D53_RUNS}


def d53_top10_gap(units=None):
    """Runs that keep people and animals apart minus the runs that merge them, on top-10: caption score or the named units' terms."""
    def mean(runs, value):
        return sum(value(run) for run in runs) / len(runs)
    if units is None:
        value = lambda run: D53_RUNS[run]["top10"]["caption"]
    else:
        value = lambda run: sum(D53_RUNS[run]["per_unit_point"]["top10"][d53["units"].index(u)] for u in units) / len(d53["units"])
    return mean(D53_APART, value) - mean(D53_MERGED, value)


# Code audit r46 of D53: its compare.txt counts
r46_compare = Path("results/h21/code-audit-20261226-r46/compare.txt").read_text()
R46_ALL, R46_GATE = (int(n) for n in re.search(r"numbers compared: (\d+) \(of which (\d+) are the gate's own differences", r46_compare).groups())
R46_DIFF = float(re.search(r"largest difference over the other numbers: (\S+) at", r46_compare).group(1))
R46_UNRECOUNTED = int(re.search(r"leaves with no recount: (\d+)", r46_compare).group(1))
R46_MISMATCHES = int(re.search(r"mismatches above 1e-06 or unequal: (\d+)", r46_compare).group(1))
R46_CHECKED, R46_HOLD = (int(n) for n in re.search(r"checks: (\d+); hold: (\d+); fail: \d+", r46_compare).groups())

# Fact checks F6 and F7: their claims.tsv verdicts against their reports' Total rows; audit M1's ledger counts
def verdicts(folder):
    rows = list(csv.DictReader((folder / "claims.tsv").open(), delimiter="\t"))
    return len(rows), {v: sum(row["verdict"] == v for row in rows) for v in ("S", "W", "U")}


F6_COUNT, F6_VERDICTS = verdicts(F6_DIR)
F6_TOTAL = tuple(int(n) for n in re.search(r"\| \*\*Total\*\* \| \*\*\d+\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \|",
                                           (F6_DIR / "report.md").read_text()).groups())
F7_COUNT, F7_VERDICTS = verdicts(F7_DIR)
F7_TOTAL = tuple(int(n) for n in re.search(r"\| \*\*Total\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \|",
                                           (F7_DIR / "report.md").read_text()).groups())
m1_ledger = (M1_DIR / "ledger.md").read_text()
M1_ROWS = [int(n) for n in re.findall(r"^\| (\d+) \|", m1_ledger, re.M)]
M1_LOOKS = int(re.search(r"\*\*Looks: (\d+)\.\*\*", m1_ledger).group(1))
M1_LOCKED_EXCLUDE, M1_LOCKED = (int(n) for n in re.search(r"\*\*On the locked cell, (\d+) of (\d+) exclude 0\.\*\*", m1_ledger).groups())
M1_ABOVE = int(re.search(r"\*\*Above 0 for captions somewhere: (\d+) of \d+\*\*", m1_ledger).group(1))

# Cite audits r43 and r44, from their reports' Counts
CITE_USES = {path: re.search(r"(\d+) citation uses are in scope:.*?(\d+) supported, (\d+) partly, (\d+) unsupported\.",
                             prose_text(Path(path).read_text()), re.S).groups() for path in (CITE_R43, CITE_R44)}


# D54: random members in the caption row's own group sizes (null), rank-averaged; code audit r47's ledger; cite audit r45
d54 = load("results/h21/d54-h28-size-null/results.json")
D54_RA = d54["readings"]["rank_averaged"]
D54_NULL = D54_RA["null"]
D54_PLACES = D54_RA["places"]
R47_ROWS = [row for row in csv.DictReader(Path("results/h21/code-audit-20261226-r47/ledger.tsv").open(), delimiter="\t") if row["id"].isdigit()]
R47_LOCKED = sum(not row["locked_cell"].startswith("none") for row in R47_ROWS)
R47_ABOVE = sum(row["above0_for_captions"].startswith("yes") for row in R47_ROWS)
CITE_USES[CITE_R45] = re.search(r"(\d+) citation uses are in scope:.*?(\d+) uses supported, (\d+) partly, (\d+) unsupported",
                                prose_text(Path(CITE_R45).read_text()), re.S).groups()


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


# Round 17. D54 as code audit r48 reads it: B1 random near the null's low end, the top-10 null medians by run
D54_B1 = D54_PLACES["B1_random"]
D54_B1_PERCENTILE = ordinal(round((1 - D54_B1["share_at_or_above"]) * 100))
D54_Q = D54_NULL["quantiles"]
D54_TOP10 = d54["readings"]["top10"]
D54_RUN_MEDIANS = {metric: {cell["run"]: cell["null_quantiles"]["50"] for cell in cells} for metric, cells in d54["per_run"].items()}

# Code audit r48 of D54: its compare.txt (seed 54 against D54's numbers, seed 48 against them within Monte Carlo error) and its call
r48_compare = Path("results/h21/code-audit-20261226-r48/compare.txt").read_text()
R48_SEEDS = {int(seed): (int(fields), float(diff), answer) for seed, fields, diff, answer in
             re.findall(r"^seed (\d+): (\d+) fields; largest difference (\S+) .*?; answer '(.*?)' equal$", r48_compare, re.M)}
R48_Z = [abs(float(z)) for z in re.findall(r" z ([+-]\d+\.\d+)$", r48_compare, re.M)]
R48_ZEROS = re.findall(r"^  (?:rank_averaged|top10)\s+(?:caption|B3_behaviour) at or above\s+D54 (\S+)\s+r48 (\S+)", r48_compare, re.M)
R48_CALL = re.search(r"^\*\*Call: (.*?)\.\*\*", Path(CODE_AUDIT_R48).read_text(), re.M).group(1)

# The post hoc D55: each rival row against random members in its own groups (sizes and overlaps kept), rank-averaged primary
d55 = load("results/h21/d55-h28-rival-size-null/results.json")
D55_RA = {rival: d55["readings"][rival]["rank_averaged"] for rival in ("B3_behaviour", "B3_infraction")}
D55_CMP = {rival: d55["comparison"][rival]["rank_averaged"] for rival in D55_RA}


def null_span(cell):
    quantiles = cell["null"]["quantiles"]
    return f"{quantiles['50']:.3f} {span(quantiles['2.5'], quantiles['97.5'])}"


# Health check T3, from its report's tables and protocol_pairs.json
t3 = (T3_DIR / "report.md").read_text()
T3_SUITE = re.search(r"\| T3, in the sandbox \| (\w+) \| (\d+) \| (\d+) \|", t3).groups()
T3_FILES, T3_TESTS = re.search(r"The (\d+) test files in `results/h21/\*/` \((\d+) tests\)", t3).groups()
T3_ALL_PASS = re.search(r"All (\d+) pass, in about", t3).group(1)
T3_RERUN = [(int(n.replace(",", "")), int(moved)) for n, moved in
            re.findall(r"^\| D\d+ `d\d+-[^`]+` \| [^|]+ \| [^|]+ \| ([\d,]+) \| (\d+) \|", t3, re.M)]
T3_PAIRS = load(T3_DIR / "protocol_pairs.json")["pairs"]
T3_PAIRS_OK = sum(pair["verdict"] == "ok" and pair["protocol_before_first_result"] for pair in T3_PAIRS)

# Cite audit r46, from its report's Counts
CITE_R46_COUNTS = tuple(int(n) for n in re.search(
    r"(\d+) citation uses are in scope:.*?(\d+) claims were judged\. (\d+) supported, (\d+) partly, (\d+) unsupported, (\d+) unverified",
    prose_text(Path(CITE_R46).read_text()), re.S).groups())

# Review r61: D54's ledger row in r47's columns, and the count of looks it printed
r61_raw = Path(REVIEW_R61).read_text()
R61_D54_ID = int(re.search(r"^\| id, look \| (\d+), D54", r61_raw, re.M).group(1))
R61_D54_ROW = dict(re.findall(r"^\| (locked cell|above 0 for captions) \| (.*?) \|$", r61_raw, re.M))
R61_LOCKED = R47_LOCKED + (not R61_D54_ROW["locked cell"].startswith("none"))
R61_ABOVE = R47_ABOVE + R61_D54_ROW["above 0 for captions"].startswith("yes")
# Review r62: ledger rows for looks 21 (code audit r48's stream) and 22 (D55), in r47's columns
r62_raw = Path(REVIEW_R62).read_text()
R62_IDS = {name: int(n) for n, name in re.findall(r"Look (\d+): (code audit r48|D55)\b", re.search(r"^\| Field \| Look .*$", r62_raw, re.M).group(0))}
R62_CELLS = {field: [cell.strip() for cell in cells.split(" | ")] for field, cells in
             re.findall(r"^\| (locked cell|above 0 for captions) \| (.*?) \|$", r62_raw, re.M)}
R62_LOCKED = R61_LOCKED + sum(not cell.startswith("none") for cell in R62_CELLS["locked cell"])
R62_ABOVE = R61_ABOVE + sum(cell.startswith("yes") for cell in R62_CELLS["above 0 for captions"])
LOOKS_FLOOR = max(R62_IDS.values())  # r47's ledger, r61's D54 row and r62's two rows; r49's stream counts itself but is in no ledger yet
LOOKS_PRINTED = [int(n) for n in re.findall(r"\bat least (\d+) analyses looked at this pool after the result", paper)]
LOCKED_PRINTED = [int(n) for n in re.findall(r"\bThe (\d+) that put an interval on the locked lead or on a direct variant of it all include 0", paper)]
ABOVE_PRINTED = [NUMBER_WORDS.index(w.lower()) for w in re.findall(r"\b(\w+) put some other interval above 0 for captions", paper) if w.lower() in NUMBER_WORDS]
B1_NEAR = r"\b(?:near|at) B1 random\b"  # r48: B1 random is near the null's low end, so the null is "just above" it

# Code audit r49 of D55: its compare.txt (seed 55 against D55, seed 49 within Monte Carlo error), its overlap check and per-unit places
r49_compare = Path("results/h21/code-audit-20261226-r49/compare.txt").read_text()
R49_SEED55, R49_SEED49 = r49_compare.split("== seed 49")
R49_SEED55_ZERO = all(float(x) == 0 for x in re.findall(r"(?:real|largest|mean|sd|min|max|d|\|difference\|) ([+-]?\d\.\d+e[+-]\d+)", R49_SEED55))
R49_Z = max(abs(float(z)) for z in re.findall(r"largest z ([+-]\d+\.\d+)", R49_SEED49))
R49_WORDS = re.findall(r"words equal (\w+)", r49_compare)
R49_GATES = re.findall(r"gate (\w+)", r49_compare)
r49_text = prose_text(Path(CODE_AUDIT_R49).read_text())
R49_CALL = re.search(r"Call: (.*?)\.", r49_text).group(1)
R49_OVERLAP = tuple(int(n) for n in re.search(r"keeps every overlap between groups on every seed in (\d+) of (\d+) checked draws for each rival, "
                                             r"and a control that does not keep overlaps fails the same check in (\d+) of (\d+)", r49_text).groups())
R49_CO_REACH = int(re.search(r"Only (\d+) of 10,000 draws reach it on seed 55", r49_text).group(1))
R49_FB_REACH = re.search(r"([\d,]+) of 10,000 draws reach behaviour's 0\.0623", r49_text).group(1)
R49_OWN_LOOK = int(re.search(r"this audit's seed-49 stream is look (\d+)", r49_text).group(1))
D55_UNITS = {rival: {unit[4:]: cell["real_minus_null_mean"] for unit, cell in d55["per_unit"][rival].items()} for rival in D55_RA}
D54_UNITS = {unit[4:]: cell["real_minus_null_mean"] for unit, cell in d54["per_unit"].items()}
D55_MEDIANS = [D55_CMP["B3_behaviour"]["rival_null_median"], D55_CMP["B3_behaviour"]["caption_null_median"], D55_CMP["B3_infraction"]["rival_null_median"]]
D55_TIE = abs(D55_CMP["B3_infraction"]["difference"])
TIE_WITHIN = r"\b(?:to within|within|equals? [^.]*?to) \+?" + re.escape(f"{D55_TIE:.4f}") + r"\b"  # r62 417: d is 0.000424, not within 0.0004

# Cite audit r47, from its report's Counts
CITE_R47_COUNTS = tuple(int(n) for n in re.search(
    r"(\d+) citation uses are in scope.*?They carry (\d+) claims.*?(\d+) supported, (\d+) partly, (\d+) unsupported, (\d+) unverified",
    prose_text(Path(CITE_R47).read_text()), re.S).groups())

# The post hoc D56: five rows on the H21b dev pool, each against random members in its own groups (primary units, rank-averaged)
d56 = load("results/h21/d56-h21b-size-null/results.json")
D56_RA = {row: block["primary"]["rank_averaged"] for row, block in d56["readings"].items()}
D56_MEDIANS = [cell["null"]["quantiles"]["50"] for cell in D56_RA.values()]
D56_SPAN = max(D56_MEDIANS) - min(D56_MEDIANS)
D56_BOUND = -(-round(D56_SPAN * 1e6) // 1000) / 1000  # the span rounded up to three decimals, the bound a sentence may print
D56_NAMED_B3 = d56["readings"]["B3_behaviour"]["named"]["rank_averaged"]
D56_CMP = d56["comparison"]
D56_NAMED_TOP10 = {row: d56["readings"][row]["named"]["top10"]["real"]["value"] for row in ("m23", "B3_behaviour")}


def h28_post_hoc_checks():
    """The post hoc checks on H28, read from the result folders: report titled '# D<n>:', label says post hoc and names H28."""
    found = []
    for path in Path("results/h21").glob("*/results.json"):
        report = path.parent / "report.md"
        title = re.match(r"# (D\d+):", report.read_text()) if report.exists() else None
        label = load(path).get("label", "")
        if title and "post hoc" in label and "H28" in label:
            found.append(title.group(1))
    return tuple(sorted(found, key=lambda name: int(name[1:])))


TRACKED = h28_post_hoc_checks()
PENDING = {name: not re.search(rf"\b{name}\b", paper) for name in TRACKED}
PRINTED = [name for name in TRACKED if not PENDING[name]]
LOGGED_FROM = 48  # WHAT_BROKE entries before round 13 named D46 and D47 without the label; the log is not rewritten
PRESENT_COUNT = r"post hoc count (?:is|stays|remains) (\d+)|\bcounts (\d+) (?:reported )?post hoc checks|count of post hoc checks is (\d+)"
RAISED = r"post hoc (?:checks|count) from (\d+) to (\d+)|would make it (\d+)"  # r15: "raise the post hoc count from 49 to 50"
ADD_TO = r"\badds? (?:one|\d+) to (?:the|its) (\d+) post hoc checks"
NOT_YET = r"not yet in the (NeurIPS )?mock"


def present_counts(text):
    return [int(next(n for n in match if n)) for match in re.findall(PRESENT_COUNT, text, re.I)]


def names(name, sentence):
    return bool(re.search(rf"\b{name}\b", sentence))


def labelled(text):
    """Says post hoc as a label, not only inside a count ("the post hoc count", "49 post hoc checks"), as D50's line does."""
    return bool(re.search(r"post hoc(?! (?:count|checks)\b)", text, re.I))


def waits(sentence):
    """The sentence still treats a check as pending in the mock."""
    pending_count = re.search(RAISED, sentence) or re.search(ADD_TO, sentence)
    return bool((pending_count and "would" in sentence) or re.search(NOT_YET, sentence))


def post_hoc_rows(said, tracked):
    """For each tracked check: named post hoc, and pending or counted as the mock has it."""
    rows = []
    for name in tracked:
        naming = [s for s in said if names(name, s)]
        rows.append((f"every sentence naming {name} says post hoc", all(map(labelled, naming))))
        if PENDING[name]:
            def fits(s):
                step = sum(PENDING[other] and names(other, s) for other in TRACKED)
                raised = all(tuple(int(n) for n in match if n) in {(COUNT, COUNT + step), (COUNT + step,)} for match in re.findall(RAISED, s))
                return raised and all(int(n) == COUNT for n in re.findall(ADD_TO, s))
            rows.append((f"a count that {name} adds to is the mock's {COUNT} (the mock does not name it)", all(map(fits, naming))))
        else:
            rows.append((f"no sentence still waits for {name} (the mock names it)", not [s for s in naming if waits(s)]))
    return rows


def entry_rows(path):
    """A log is labelled per entry: every entry that names a tracked check (from D48 on) says post hoc once."""
    entries = Path(path).read_text().split("\n## ")[1:]
    return [(f"every entry naming {name} says post hoc", all(labelled(e) for e in entries if names(name, e)))
            for name in TRACKED if int(name[1:]) >= LOGGED_FROM]


NUMBERS = [
    ("research/findings.md", f"the lead is {LEAD}, `not_shown`"),
    ("research/findings.md", f"descriptions (post hoc, plan locked first) gives {R2}"),
    ("research/findings.md", f"test pool's {TEST_POOL}"),
    ("research/findings.md", f"the lead barely moves ({NO_PED})"),
    ("research/findings.md", f"captions lead by {OF}, but not without the Animals unit ({OF_ANIMALS})"),
    ("research/findings.md", f"({orders['random_order'][0]:.3f} against {orders['as_ranked'][0]:.3f}; post hoc"),
    ("research/findings.md", f"with the reverse order on ties (post hoc) the lead is {TIES}"),  # r16: r47's label
    ("research/findings.md", f"leaving one out moves it by {SEED_RANGE}"),
    ("research/findings.md", f"(share {SHARE}; without it the lead is {NO_CUSTOM}, a locked secondary of H28)"),
    ("research/findings.md", f"(caption ratio {RATIO_PED})"),
    ("research/findings.md", f"stays above {int(LOWEST_RATIO * 10) / 10:.1f} on every fresh pool"),
    ("research/findings.md", f"({LADDER} with the five-seed ones)"),
    # D47, code audit r41's narrowed line
    ("research/findings.md", D47_GROUPS),
    ("research/findings.md", D47_SPREAD),
    ("research/findings.md", f"It moves by at most {TIE_MOVE:.3f} under the reverse tie order"),
    # D48, code audit r40's findings line
    ("research/findings.md", f"at top-1 ({TOP1}) and top-5 ({TOP5})"),
    ("research/findings.md", f"Only top-10 puts it above 0 ({TOP10}, known from H28's post hoc order-free score)"),
    ("research/findings.md", f"the `replicates` lead on seeds 30 + 31 is {P2_TOP1} at top-1 and {P2_TOP5} at top-5"),
    # D49
    ("research/findings.md", f"matches it on CustomObstacles ({custom_inf['rival_on_unit']:.3f} against {custom_inf['caption_on_unit']:.3f})"),
    ("research/findings.md", f"(catch-up {CATCH}, more than B3-infraction's whole {WHOLE:+.3f} over B3-behaviour)"),
    ("research/findings.md", f"(share {PED_M23} of {q3['P5']['m23']['full']['delta']:+.3f}; m23 scores "
                             f"{q1['P5']['m23']['F2D_PedestriansOnRoad']['rival_on_unit']:.3f} there)"),
    ("research/findings.md", f"leads m23 at the point on all three fresh pools ({lead(NO_PED_M23['P5'])}; on seeds 30 + 31, {lead(NO_PED_M23['P2'])})"),
    ("docs/STATUS.md", f"leads B3-behaviour by {LEAD}, and by {R2} with a second set of descriptions (post hoc,"),
    ("docs/STATUS.md", f"Without PedestriansOnRoad the lead is {NO_PED}"),
    ("docs/STATUS.md", f"the lead is {OF}, but {OF_ANIMALS} without the Animals unit"),
    ("docs/STATUS.md", f"could add more than {GAIN:.3f}"),  # replaces round 11's two-decimal row
    ("docs/STATUS.md", f"B3-behaviour on seeds 27 to 29 is {B3_27_29:.3f}, not 0.150"),
    ("docs/STATUS.md", f"the best order could add {GAIN:.3f}, not 0.090"),
    ("docs/STATUS.md", f"the reverse order (post hoc) gives {TIES} on the primary pool"),  # r16: r47's label
    ("docs/STATUS.md", f"one unit, CustomObstacles, does on all three fresh pools ({NO_CUSTOM} without it)"),
    ("docs/STATUS.md", f"top-1 ({TOP1}) and top-5 ({TOP5}) also include 0"),
    ("docs/STATUS.md", f"only top-10 is above 0 ({TOP10}, H28's post hoc order-free number)"),
    ("docs/STATUS.md", f"({R40_COMPARED:,} numbers, within 4e-16) and its decision table ({DIFFERING} of {len(cells)} variant cells"),
    ("docs/STATUS.md", f"B3-infraction matches the caption row on CustomObstacles (catch-up {CATCH})"),
    ("docs/STATUS.md", f"PedestriansOnRoad (share {PED_M23})"),
    ("docs/STATUS.md", f"at {T2_SUITE[0]} the suite has no real failure ({T2_SUITE[1]} passed, {T2_SUITE[2]} sandbox-only failures"),
    ("docs/STATUS.md", f"{T2_ORDER[1]} of {T2_ORDER[0]} named protocol commits pass the order check"),
    ("docs/STATUS.md", f"the {T2_UNRUN} tests in `results/h21/*/` are outside `testpaths`"),
    ("docs/STATUS.md", f"of the {CITE_ROWS[0]} claims it checked, {CITE_ROWS[1]} are supported and {CITE_ROWS[2]} is unverified"),
    ("docs/research/comparison-table.md", f"B3-behaviour is {LEAD} on five fresh seeds, against {TEST_POOL} on SimLingo's test pool"),
    ("docs/research/comparison-table.md", f"0.169<br>{TEST_POOL}"),
    ("docs/research/comparison-table.md", f"without it the lead is {NO_CUSTOM_CI}"),
    ("docs/research/comparison-table.md", f"the other order on H28 only: {TIES} instead of {h28['rows']['caption']['minus_B3_behaviour']['delta']:+.3f}"),
    # code audit r40's W1 to W7 in D48's report and check.py
    (D48_FILES[0], f"It matches all {POINTS} point scores (3 pools, {len(POINT_ROWS)} rows, 4 metrics"),
    (D48_FILES[0], f"its percentile, 3a and 3b ends move by at most {max(max(P3_TOP5_MOVE[m]) for m in ('percentile', 'pair_and_seed', 'two_stage')):.3f} "
                   f"and its BCa lower end by {P3_TOP5_MOVE['bca'][0]:.3f}"),
    (D48_FILES[0], f"the locked P5 rank-averaged ends move by at most {P5_RANGES['rank_averaged'][0]:.3f} (lower) and "
                   f"{P5_RANGES['rank_averaged'][1]:.3f} (upper)"),
    (D48_FILES[0], f"P3's rank-averaged 3a lower end is {P3_3A_LOWER[0]:+.4f} here and {min(P3_3A_LOWER[1:]):+.4f} to "
                   f"{max(P3_3A_LOWER[1:]):+.4f} on the other five, so that cell is `not_shown` on "
                   f"{COUNT_WORDS[sum(end <= 0 for end in P3_3A_LOWER)]} of six streams"),
    (D48_FILES[0], W7),
    (D48_FILES[1], f"3 pools x {len(POINT_ROWS)} rows x 4 metrics"),
    (D48_FILES[2], f"3 pools x {len(POINT_ROWS)} rows x 4 metrics"),
    # round 15: D50 in findings.md and STATUS.md, from its results.json
    ("research/findings.md", f"carries H28's five-seed lead (leaving one of {d50['pool']['pairs']} out leaves {D50_RANGE})"),
    ("research/findings.md", f"hold up three quarters of it ({D50_TOP2['drop']:+.3f} of {D50_FULL:+.3f})"),
    ("research/findings.md", f"with three of that type's four pairs removed it is {D50_LAST:+.3f}"),
    ("research/findings.md", f"CustomObstacles' share is spread over its {NUMBER_WORDS[len(D50_CUSTOM)]} pairs"),
    ("docs/STATUS.md", f"removes each of the {d50['pool']['pairs']} Fail2Drive pairs from H28's five-seed pool"),
    ("docs/STATUS.md", f"No single pair carries the lead ({D50_RANGE} with one left out)"),
    ("docs/STATUS.md", f"with three of that type's four pairs gone it is {D50_LAST:+.3f}"),
    # code audit r42 in STATUS.md, from its compare.txt
    ("docs/STATUS.md", f"recounts all {int(R42_NUMBERS):,} numbers of the post hoc D49 with separate code (within {float(R42_DIFF):.1e})"),
    ("docs/STATUS.md", f"A second bootstrap seed changes {NUMBER_WORDS[len(SEED42_CHANGED)]} interval words"),
    # code audit r42's replacement text in D49's report, from D49's results.json and r42's score.json
    (D49_REPORT, "It is more than B3-infraction's whole lead over B3-behaviour on all three pools ("
                 + ", ".join(f"{WHOLE_BY_POOL[pool]:+.3f}" for pool in ("P5", "P3")) + f" and {WHOLE_BY_POOL['P2']:+.3f})"),
    (D49_REPORT, f"except caption minus m23 on P5, where it is the carrier only (share {share(q1['P5']['m23']['F2D_CustomObstacles'])}, "
                 f"{q1['P5']['m23']['F2D_CustomObstacles']['word']})"),
    (D49_REPORT, f"Caption minus B3-behaviour, D46's lead, changes word on P2 only: above 0 in full, it includes 0 without CustomObstacles "
                 f"({lead(b3_out['P2']['F2D_CustomObstacles'])}) or without FullyBlocked ({lead(b3_out['P2']['F2D_FullyBlocked'])}, "
                 "a lower end within the Monte Carlo band)"),
    (D49_REPORT, f"though on P3 by an upper end within the Monte Carlo band ({P3_PED_UPPER:+.4f}), which is 0 or above in "
                 f"{P3_PED_AT_OR_ABOVE} of {len(r42['streams'])} other streams (code audit r42)"),
    (D49_REPORT, f"It took {d49['seconds']} seconds of wall-clock time"),
    # round 16: D51 in findings.md and STATUS.md, from its results.json (pair level, any-copy rule, rank-averaged)
    ("research/findings.md", f"the five-seed lead over B3-behaviour is {D51_LEAD}, as at route level ({D51_ROUTE_LEAD})"),
    ("research/findings.md", f"the caption row still trails m23 at the point ({D51_M23})"),
    ("research/findings.md", f"caption minus B3-infraction, which moves from {D51_INF['route'][0]:+.4f} to {pair_lead(D51_INF)}"),
    ("research/findings.md", f"caption row (term {D51_FB[0]:+.3f} to {D51_FB[1]:+.3f})"),
    ("research/findings.md", f"CustomObstacles' term ({D51_CO:+.3f}) is more than the whole lead"),
    ("research/findings.md", f"Under the majority rule the lead is {D51_MAJORITY:+.3f}, and the top-10 lead includes 0 only when twin routes merge "
                             f"with their pair ({D51_MERGED_TOP10})"),
    ("docs/STATUS.md", f"Under the any-copy rule the lead over B3-behaviour is {D51_LEAD} ({D51_ROUTE_LEAD} by route)"),
    ("docs/STATUS.md", f"caption minus B3-infraction, which moves from {D51_INF['route'][0]:+.4f} to {D51_INF['pair'][0]:+.3f}"),
    ("docs/STATUS.md", f"against the caption row (term {D51_FB[0]:+.3f} to {D51_FB[1]:+.3f})"),
    # round 16: code audit r43 in STATUS.md, from its compare.txt and score.json
    ("docs/STATUS.md", f"recounts all {int(R43_NUMBERS):,} numbers of the post hoc D50 with separate code (within {float(R43_DIFF):.1e})"),
    ("docs/STATUS.md", f"with four pairs removed, {R43_FOUR_TWO_FB} of {R43_FOUR['sets_tried']:,} sets do it with two of FullyBlocked's pairs left in"),
    # round 16: code audit r43's replacement text in D50's report, from r43's score.json
    (D50_REPORT, f"only `f2d-31` and `f2d-32` of FullyBlocked gone ({R43_FOUR_TWO_FB} of {R43_FOUR['sets_tried']:,} sets)"),
    (D50_REPORT, f"`f2d-30`'s restrict shift would be {R43_F2D30[1]:+.4f}, not {R43_F2D30[0]:+.4f}, it would be restrict's top pair"),
    (D50_REPORT, "restrict's greedy set would be " + ", ".join(f"`{p}`" for p in R43_LITERAL["greedy_set"][:-1])
                 + f" and `{R43_LITERAL['greedy_set'][-1]}` ({R43_LITERAL['greedy_values'][-1]:+.4f})"),
    (D50_REPORT, f"with the full pool's two runs kept, the score rises to {R43_CO_KEPT:.3f}. Every run's score rises, by "
                 f"{min(R43_CO_RISES):.3f} to {max(R43_CO_RISES):.3f}"),
    (D50_REPORT, f"(the lowest two leave {R43_SEARCH['keep']['2']['lowest']['Q_b']:+.4f}), greedy's three pairs are the only set of three "
                 f"that does, and all {R43_FOUR['at_or_below_zero']} sets of four that do include `f2d-31` and `f2d-32`"),
    # round 16: fact check F5 and cite audit r41 in STATUS.md, and F5's first fix where the same words were
    ("docs/STATUS.md", f"of the {len(F5_ROWS)} claims in the mock paper's text changed since 2026-12-20, {F5_VERDICTS['S']} are supported and "
                       f"{F5_VERDICTS['W']} were wrong, and it fixed all {F5_VERDICTS['W']} in the mock"),
    ("docs/STATUS.md", f"of the {CITE_R41_ROWS[0]} claims it checked, {CITE_R41_ROWS[1]} are supported, and it changed no file; Jaccard 1912"),  # r42's line has the same start
    ("research/findings.md", f"The infraction log falls by at most about {INFRACTION_FALL:.2f}."),
    (D45_REPORT, f"infraction log falls by at most about {INFRACTION_FALL:.2f} ({INFRACTION_FALL:.3f} on {FALL_POOL.replace('+', ' + ')}; fact check F5)"),
    # round 16, after the merge: code audit r44 in STATUS.md and its replacement text in D51's report
    ("docs/STATUS.md", f"recounts all {int(R44_NUMBERS):,} numbers of the post hoc D51 with separate code (within {float(R44_DIFF):.1e})"),
    ("docs/STATUS.md", f"Of {R44_CHECKED} checks on its report, {R44_HOLD} hold. The pair-level lead is {D51_PRIMARY['B3_behaviour']['pair'][0]:+.4f}, "
                       f"which is {D51_PRIMARY['B3_behaviour']['pair'][0]:+.3f} at three decimals"),
    ("docs/STATUS.md", f"offsets {R44_OFFSET:.0%} of FullyBlocked's"),
    ("docs/STATUS.md", f"(with the route level's runs {R44_MIDDLE_ROUTE} kept, the terms are {R44_KEPT['CustomObstacles']:+.3f} and {R44_KEPT['FullyBlocked']:+.3f}; "
                       f"r44 numbers the runs from 1 and calls them {R44_PLACE_ROUTE})"),  # r16: W1's numbering
    (D51_REPORT, f"offsets about 70% of that change ({R44_CHANGE['CustomObstacles']:+.4f} against {R44_CHANGE['FullyBlocked']:+.4f})"),
    (D51_REPORT, f"Animals moves the lead by {R44_CHANGE['Animals']:+.4f}, because B3-behaviour rises from {D51_B3_ANIMALS[0]:.3f} to {D51_B3_ANIMALS[1]:.3f} "
                 f"there, and PedestriansOnRoad ({R44_CHANGE['PedestriansOnRoad']:+.4f}), RightConstruction ({R44_CHANGE['RightConstruction']:+.4f}) and "
                 f"BadParking ({R44_CHANGE['BadParking']:+.4f}) move it the other way (code audit r44)"),
    (D51_REPORT, f"The two middle runs are runs {R44_MIDDLE_ROUTE} at route level and runs {R44_MIDDLE_PAIR} at pair level. Runs are numbered "
                 f"{AXES_RUNS[0]} to {AXES_RUNS[-1]} by the `run` field of `results/h28/axes-s27-31.json`, as in D47 and D53; code audit r44 counts "
                 f"from 1 and calls them {R44_PLACE_ROUTE}, and {R44_PLACE_PAIR}. With runs {R44_MIDDLE_ROUTE} "
                 f"kept at pair level, CustomObstacles' term is {R44_KEPT['CustomObstacles']:+.4f} and FullyBlocked's {R44_KEPT['FullyBlocked']:+.4f}"),
    (D51_REPORT, f"On CustomObstacles {run_names(R44_RISE)} rise, by {min(m for m in R44_CO_MOVES if m > 0):.3f} to {max(R44_CO_MOVES):.3f}, and "
                 f"{run_names(R44_FALL)} fall, by " + " and ".join(f"{-m:.3f}" for m in R44_CO_MOVES if m < 0) + " (code audit r44)"),
    (D51_REPORT, f"The caption row leads B3-behaviour by {D51_PRIMARY['B3_behaviour']['route'][0]:+.4f} at route level and by "
                 f"{D51_PRIMARY['B3_behaviour']['pair'][0]:+.4f} at pair level"),
    (D51_REPORT, f"then carries more than the whole lead ({D51_CO:+.3f} of {D51_PRIMARY['B3_behaviour']['pair'][0]:+.3f})"),
    (D51_REPORT, f"five-seed lead over B3-behaviour is {D51_LEAD}, as at route level ({D51_ROUTE_LEAD})"),
    (D51_REPORT, f"leaves the primary lead at ${D51_PRIMARY['B3_behaviour']['pair'][0]:+.3f}$ ${span(*D51_PRIMARY['B3_behaviour']['pair'][1:3])}$"),
    # round 16, after the merge: D52 in findings.md and STATUS.md, from its results.json
    ("research/findings.md", f"Its mean per size is {min(D52_MEANS):+.3f} to {max(D52_MEANS):+.3f} when a group that a seed cut empties keeps its place, "
                             f"as the scorer does, and {min(D52_DROPPED_MEANS):+.3f} to {max(D52_DROPPED_MEANS):+.3f} when such groups are dropped"),
    ("research/findings.md", f"(mean width {D52_WIDTHS[0]:.3f} on one seed, {D52_WIDTHS[1]:.3f} on five; log-log slope {D52_FIT['primary_per_size_means']['slope']:.2f})"),
    ("research/findings.md", f"scored on all {len(d52['subsets'])} subsets of the five fresh SimLingo seeds"),
    ("research/findings.md", f"minus m23 near {sum(D52_RIVAL_MEANS['m23']) / len(D52_RIVAL_MEANS['m23']):.3f} at every size"),
    ("docs/STATUS.md", f"Its mean per size runs from {min(D52_MEANS):+.3f} to {max(D52_MEANS):+.3f} when a group that a seed cut empties keeps its "
                       f"place, as the scorer does ({min(D52_DROPPED_MEANS):+.3f} to {max(D52_DROPPED_MEANS):+.3f} when such groups are dropped), and its "
                       f"mean interval width falls from {D52_WIDTHS[0]:.3f} on one seed to {D52_WIDTHS[1]:.3f} on five"),
    # round 16, second merge: code audit r45 in STATUS.md and its replacement text in D52's report
    ("docs/STATUS.md", f"recounts all {R45_ALL - R45_GATE:,} numbers of the post hoc D52 with separate code (within {R45_DIFF:.1e})"),
    ("docs/STATUS.md", f"Of {R45_CHECKED:,} checks on its report, {R45_HOLD:,} hold"),
    ("docs/STATUS.md", f"said \"the same 100 pairs\" where {NUMBER_WORDS[len(R45_PAIRS_99)]} subsets hold 99"),  # r16: F7's line also says "seven subsets hold 99"
    (D52_REPORT, f"+0.009, {D52_DROPPED_MEANS[1]:+.3f}, +0.013, +0.017 and +0.021"),
    (D52_REPORT, f"so dropping it moves every later kept group up a place ({R45_MOVED[0]} to {R45_MOVED[-1]} groups, by subset; code audit r45)"),
    (D52_REPORT, f"(100, or 99 on the {NUMBER_WORDS[len(R45_PAIRS_99)]} subsets drawn only from seeds 28 to 30)"),
    (D52_REPORT, f"Its mean per size is {min(D52_MEANS):+.3f} to {max(D52_MEANS):+.3f} when a group that a seed cut empties keeps its place, "
                 f"as the scorer does, and {min(D52_DROPPED_MEANS):+.3f} to {max(D52_DROPPED_MEANS):+.3f} when such groups are dropped"),
    ("docs/STATUS.md", f"(log-log slope {D52_FIT['primary_per_size_means']['slope']:.2f})"),
    # round 16, after the merge: cite audit r42 in STATUS.md
    ("docs/STATUS.md", f"of the {CITE_R42_ROWS[0]} claims it checked, {CITE_R42_ROWS[1]} are supported, and it changed no file; the name \"basic\""),
    # round 16, third merge: D53 in findings.md and STATUS.md, from its results.json
    ("research/findings.md", f"Each of the six runs leads B3-behaviour on its own by {min(D53_LEADS):+.3f} to {max(D53_LEADS):+.3f}, every interval "
                             f"including 0, and leaving one run out moves the locked {D53_LOO['six_run_point']:+.3f} by at most {D53_MOVE:.4f}"),
    ("research/findings.md", f"The run-to-run range ({D53_SPREAD['range']:.3f}) is a fifth of the interval width ({D53_SPREAD['six_run_width']:.3f}), "
                             f"and all {len(D53_SUBSET_WORDS)} run subsets include 0"),
    ("research/findings.md", f"the four that keep people and animals apart lead by {min(D53_APART_LEADS):+.3f} to {max(D53_APART_LEADS):+.3f}, above 0, "
                             f"and the two that merge them lead by {D53_MERGED_LEADS[0]:+.3f} and {D53_MERGED_LEADS[1]:+.3f}, including 0"),
    ("docs/STATUS.md", f"Each run leads B3-behaviour on its own by {min(D53_LEADS):+.3f} to {max(D53_LEADS):+.3f}, every interval including 0, and "
                       f"leaving one run out moves the lead by at most {D53_MOVE:.4f}"),
    ("docs/STATUS.md", f"The runs' leads span {D53_SPREAD['range']:.3f}, a fifth of the interval width ({D53_SPREAD['six_run_width']:.3f}), and all "
                       f"{len(D53_SUBSET_WORDS)} subsets of runs include 0"),
    ("docs/STATUS.md", f"lead by {min(D53_APART_LEADS):+.3f} to {max(D53_APART_LEADS):+.3f}, above 0, and the two that put them in one group by "
                       f"{D53_MERGED_LEADS[0]:+.3f} and {D53_MERGED_LEADS[1]:+.3f}, including 0"),
    # code audit r46 in STATUS.md and its replacement text in D53's report
    ("docs/STATUS.md", f"recounts all {R46_ALL - R46_GATE:,} numbers of the post hoc D53 with separate code (within {R46_DIFF:.1e})"),
    ("docs/STATUS.md", f"Of {R46_CHECKED:,} checks on its report, {R46_HOLD:,} hold: run 1 also scores high on PedestriansOnRoad ({D53_PED['1']:.3f}, "
                       f"above runs 4 and 5), and the run took {d53['seconds']} seconds, not 0.3"),
    (D53_REPORT, f"Run 1 scores higher still on PedestriansOnRoad ({D53_PED['1']:.3f}), because its people group sits at place 6"),
    (D53_REPORT, f"trail the other four by {d53_top10_gap():.3f} on top-10, {d53_top10_gap(['F2D_Animals', 'F2D_PedestriansOnRoad']):.3f} of it on "
                 "Animals and PedestriansOnRoad (code audit r46)"),
    (D53_REPORT, f"The run took {d53['seconds']} seconds (`run.log`)."),
    # cite audits r43 and r44, fact checks F6 and F7 and audit M1 in STATUS.md
    ("docs/STATUS.md", f"it read the {CITE_USES[CITE_R43][0]} citation uses read longest ago in their full texts, found {CITE_USES[CITE_R43][1]} "
                       "supported, and changed no file; so has cite audit r44"),
    ("docs/STATUS.md", f"of the {F6_COUNT} claims on lines of `research/findings.md`, this file, the comparison table and "
                       f"`research/research-state.yaml` changed since fact check F4, {F6_VERDICTS['S']} are supported, {F6_VERDICTS['U']} cannot be "
                       f"checked here, and the {F6_VERDICTS['W']} wrong ones are one stale post hoc count"),
    ("docs/STATUS.md", f"of the {F7_COUNT} claims in the mock paper's text changed since fact check F5, {F7_VERDICTS['S']} are supported and "
                       f"{F7_VERDICTS['W']} was wrong"),
    ("docs/STATUS.md", f"its ledger counts {M1_LOOKS} looks at H28's pool after the locked read; all {M1_LOCKED} intervals they put on the locked "
                       f"contrast include 0, and {M1_ABOVE} looks put some other interval above 0"),
    # round 16, fourth merge: D54, code audit r47 and cite audit r45
    # r17: D54's lines take code audit r48's wording (the relabelled row, "just above" B1 random, the lead scoped)
    *[(path, f"the relabelled row scores {D54_Q['50']:.3f} {span(D54_Q['2.5'], D54_Q['97.5'])}, just above B1 random "
             f"({D54_B1['value']:.3f}, near the null's {D54_B1_PERCENTILE} percentile). No draw reaches B3-behaviour "
             f"({D54_PLACES['B3_behaviour']['value']:.3f}) or the real caption row ({D54_PLACES['caption']['value']:.3f})") for path in ("research/findings.md", D54_REPORT)],
    *[(path, f"At the null median the members add {D54_RA['members_part']:+.3f}, and the sizes alone fall {-D54_RA['sizes_part']:.3f} short of "
             f"behaviour (point numbers). This says nothing on whether the lead is real: H28 stays `not_shown` ({LEAD})") for path in ("research/findings.md", D54_REPORT)],
    ("research/findings.md", f"random members from the same seed ({d54['null_draws']:,} draws, routes fixed)"),
    ("docs/STATUS.md", f"Over {d54['null_draws']:,} draws that null row scores {D54_Q['50']:.3f} {span(D54_Q['2.5'], D54_Q['97.5'])}, "
                       f"just above B1 random ({D54_B1['value']:.3f}), against {D54_PLACES['caption']['value']:.3f} for the real caption row and "
                       f"{D54_PLACES['B3_behaviour']['value']:.3f} for B3-behaviour"),
    ("docs/STATUS.md", f"designed after the caption scores were read and it holds the {d54['routes']} routes fixed"),  # r17: D55's paragraph says it too
    # r17: code audit r48 in STATUS.md, from its compare.txt, and its replacement text in D54's report, from D54's results.json
    ("docs/STATUS.md", f"on D54's generator seed it matches all {R48_SEEDS[54][0]} compared fields (within {R48_SEEDS[54][1]:.1e}), and on another "
                       f"seed every quantile is within {max(R48_Z):.2f} Monte Carlo standard errors, with the same answer and words"),
    ("docs/STATUS.md", f"B1 random sits near the null's low end ({D54_B1['share_at_or_above']:.1%} of draws at or above it); the run took {d54['seconds']} seconds"),
    (D54_REPORT, f"Run 2026-12-26 PT: {d54['seconds']} seconds on the laptop"),
    (D54_REPORT, f"took {d54['seconds']} seconds (`results.json`, `seconds`)"),
    (D54_REPORT, f"near the null's low end: {D54_B1['share_at_or_above']:.1%} of draws are at or above it, and the null's 2.5% quantile is {D54_Q['2.5']:.4f}"),
    (D54_REPORT, f"On top-10, B1 random ({D54_TOP10['places']['B1_random']['value']:.4f}) is near the null's median "
                 f"({D54_TOP10['places']['B1_random']['share_at_or_above']:.1%} of draws at or above it)"),
    (D54_REPORT, f"its central 95% range (2.5% to 97.5%) is {D54_Q['97.5'] - D54_Q['2.5']:.4f} wide"),
    (D54_REPORT, "Runs " + " and ".join(map(str, sorted(sorted(D54_RUN_MEDIANS['rank_averaged'], key=D54_RUN_MEDIANS['rank_averaged'].get)[-2:])))
                 + ", which hold the two largest first groups (73 and 80 routes), have the highest rank-averaged null medians, by about 0.001; on top-10 run "
                 + f"{min(D54_RUN_MEDIANS['top10'], key=D54_RUN_MEDIANS['top10'].get)}'s is the lowest"),
    # r17: the post hoc D55 in findings.md and STATUS.md, from its results.json (rank-averaged, primary)
    ("research/findings.md", f"also score above every one of {d55['null_draws']:,} random relabellings that keep their own groups' places, sizes and overlaps"),
    ("research/findings.md", "Their nulls have medians " + " and ".join(f"{D55_RA[r]['null']['quantiles']['50']:.3f}" for r in D55_RA) + " (the middle 95% of draws lie "
                             + ", and ".join(f"between {D55_RA[r]['null']['quantiles']['2.5']:.3f} and {D55_RA[r]['null']['quantiles']['97.5']:.3f}" for r in D55_RA)
                             + "), against real rows of " + " and ".join(f"{D55_RA[r]['real']['value']:.3f}" for r in D55_RA)
                             + f", and the caption row's null median is {D55_CMP['B3_behaviour']['caption_null_median']:.3f}"),
    ("research/findings.md", f"So the caption row's margin over its null exceeds B3-behaviour's by {D55_CMP['B3_behaviour']['difference']:+.3f} of the "
                             f"{D55_CMP['B3_behaviour']['caption_minus_rival']:+.3f} lead and differs from B3-infraction's by {D55_TIE:.4f} (points, no interval)"),
    ("docs/STATUS.md", f"Over {d55['null_draws']:,} draws each, B3-behaviour's null scores {null_span(D55_RA['B3_behaviour'])} and B3-infraction's "
                       f"{null_span(D55_RA['B3_infraction'])}, and no draw reaches the real rows ({D55_RA['B3_behaviour']['real']['value']:.3f} and "
                       f"{D55_RA['B3_infraction']['real']['value']:.3f}): in the protocol's fixed words, for both rivals \"{D55_RA['B3_behaviour']['answer']}\""),
    ("docs/STATUS.md", f"exceeds B3-behaviour's by {D55_CMP['B3_behaviour']['difference']:+.3f} of the {D55_CMP['B3_behaviour']['caption_minus_rival']:+.3f} "
                       f"lead and differs from B3-infraction's by {D55_TIE:.4f}; these are points with no interval"),
    ("docs/STATUS.md", f"designed after the rows' scores were read and it holds the {d55['routes']} routes fixed"),
    # r17: review r61, cite audit r46 and health check T3 in STATUS.md
    ("docs/STATUS.md", f"It raised the count of looks at H28's pool to at least {R61_D54_ID} (code audit r47's {len(R47_ROWS)} and the post hoc D54), of "
                       f"which the {R61_LOCKED} on the locked lead all include 0 and {R61_ABOVE} put some other interval above 0"),
    ("docs/STATUS.md", f"it read the next {CITE_R46_COUNTS[0]} citation uses (KING, AdvSim, ChatScene and Corso et al.) in their full texts, found all "
                       f"{CITE_R46_COUNTS[1]} of their claims supported"),
    ("docs/STATUS.md", f"at {T3_SUITE[0]} the suite has no real failure ({T3_SUITE[1]} passed, the same {T3_SUITE[2]} sandbox-only failures, which pass outside it)"),
    ("docs/STATUS.md", f"the {T3_FILES} test files under `results/h21/` ({T3_TESTS} tests) pass one file per process"),
    ("docs/STATUS.md", f"rerun with none of their {sum(n for n, _ in T3_RERUN):,} stored numbers moved"),
    ("docs/STATUS.md", f"each come before their first result ({T3_PAIRS_OK} of {len(T3_PAIRS)})"),
    # r17, after the merge of main at 81a00891: review r62, cite audit r47, code audit r49 of D55, D55's report and the post hoc D56
    ("docs/STATUS.md", f"After ledger rows for code audit r48's second random stream (look {R62_IDS['code audit r48']}) and the post hoc D55 (look "
                       f"{R62_IDS['D55']}), it raised the count of looks at H28's pool to at least {LOOKS_FLOOR}, of which the {R62_LOCKED} on the locked "
                       f"lead all include 0 and {R62_ABOVE} put some other interval above 0"),
    ("docs/STATUS.md", f"where an earlier draft had given that difference of {D55_TIE:.6f} as a bound"),
    ("docs/STATUS.md", f"of the {CITE_R47_COUNTS[1]} claims of the next {CITE_R47_COUNTS[0]} citation uses, {CITE_R47_COUNTS[2]} are supported (CAT and SPHINX, "
                       f"read in full) and {CITE_R47_COUNTS[5]} are unverified (Ward, Efron, and Field and Welsh)"),
    ("docs/STATUS.md", f"on D55's generator seed every compared field matches (largest difference 0), and on another seed no quantile is more than "
                       f"{R49_Z:.2f} Monte Carlo standard errors away, with every answer and fixed word the same"),
    ("docs/STATUS.md", f"keeps every overlap between groups in {R49_OVERLAP[0]} of {R49_OVERLAP[1]} checked draws for each rival, and a control that does not "
                       f"keep them fails in {R49_OVERLAP[2]} of {R49_OVERLAP[3]}"),
    ("docs/STATUS.md", f"(only {R49_CO_REACH} of {d55['null_draws']:,} null draws reach its score there)"),
    (D55_REPORT, f"on CustomObstacles ({D55_UNITS['B3_behaviour']['CustomObstacles']:+.3f}, though only {R49_CO_REACH} of {d55['null_draws']:,} null draws reach "
                 f"its score there; code audit r49) and nothing on FullyBlocked ({D55_UNITS['B3_behaviour']['FullyBlocked']:+.3f}; {R49_FB_REACH} of "
                 f"{d55['null_draws']:,} reach it)"),
    (D55_REPORT, f"So the three null medians span {max(D55_MEDIANS) - min(D55_MEDIANS):.4f} ({min(D55_MEDIANS):.4f} to {max(D55_MEDIANS):.4f})"),
    (D55_REPORT, f"The gaps between the null medians, {D55_CMP['B3_behaviour']['null_median_gap']:+.4f} and {D55_CMP['B3_infraction']['null_median_gap']:+.4f}, "
                 "are the part of each that the group shapes account for (points)"),
    (D55_REPORT, f"where behaviour's members add {D55_UNITS['B3_behaviour']['CustomObstacles']:+.3f} and {D55_UNITS['B3_behaviour']['FullyBlocked']:+.3f} over "
                 f"random members and the caption row's add {D54_UNITS['CustomObstacles']:+.3f} and {D54_UNITS['FullyBlocked']:+.3f}"),
    *[(path, f"(m23 {D56_RA['m23']['real']['value']:.3f} against {null_span(D56_RA['m23'])})") for path in ("research/findings.md", "docs/STATUS.md")],
    *[(path, f"the five null medians lie within {D56_BOUND:.3f} of each other") for path in ("research/findings.md", "docs/STATUS.md")],
    ("research/findings.md", f"B3-behaviour sits inside its null on the reports' three units ({D56_NAMED_B3['real']['value']:.3f} against "
                             f"{D56_CMP['named']['rank_averaged']['B3_behaviour_null_median']:.3f}, {D56_NAMED_B3['real']['share_at_or_above']:.0%} of draws at or above)"),
    ("research/findings.md", f"almost all margin ({D56_CMP['primary']['rank_averaged']['difference']:+.3f} of {D56_CMP['primary']['rank_averaged']['m23_minus_B3_behaviour']:+.3f} "
                             f"primary; {D56_CMP['named']['top10']['difference']:+.3f} of {D56_CMP['named']['top10']['m23_minus_B3_behaviour']:+.3f} in the "
                             f"{D56_NAMED_TOP10['m23']:.3f} against {D56_NAMED_TOP10['B3_behaviour']:.3f} named top-10 cell; points, no interval)"),
    ("docs/STATUS.md", f"almost all margin ({D56_CMP['primary']['rank_averaged']['difference']:+.3f} of {D56_CMP['primary']['rank_averaged']['m23_minus_B3_behaviour']:+.3f}; "
                       "points, no interval)"),
    ("docs/STATUS.md", f"B3-behaviour sits inside its own null ({D56_NAMED_B3['real']['at_or_above_count']:,} of {d56['null_draws']:,} draws at or above it)"),
    ("docs/STATUS.md", f"dev pool (SimLingo seeds 24 to 26, {d56['routes']} routes)"),
    ("docs/STATUS.md", f"under M1's own rule it counts at least {len(R47_ROWS)} looks, not {M1_LOOKS}"),
    ("docs/STATUS.md", f"all {R47_LOCKED} intervals they put on the locked contrast include 0, and {R47_ABOVE} looks put some interval above 0"),
    ("docs/STATUS.md", f"which found {CITE_USES[CITE_R45][1]} more uses supported"),
    ("research/research-state.yaml", f"caption minus B3-behaviour {LEAD}"),
    ("research/research-state.yaml", f"second description round {R2}"),
    ("research/research-state.yaml", f"order-free {OF}"),
    ("research/research-state.yaml", f"CustomObstacles does ({NO_CUSTOM} without it"),
    ("research/research-state.yaml", f"reversed {TIES} with no word change (code audit r37, post hoc)"),  # r16: r47
    ("docs/steps/progress.yaml", f"lead over behaviour not shown again, {LEAD}"),
    ("poster/poster-v3.html", f"do not show the lead again: {LEAD.replace('-', '−')}."),
]

reads = {pool: load(f"results/h28/read-s{pool}.json") for pool in ("27-31", "27-29", "30-31")}
d49_statements = d49["statements"]
FACTS = {
    "H28 primary is not_shown and its interval includes 0": h28["result"] == "not_shown" and h28["rows"]["caption"]["minus_B3_behaviour"]["interval"][0] < 0,
    "round 2 is also not_shown": round2["result"] == "not_shown",
    "order-free lead clears 0, but not without Animals": order_free["interval"][0] > 0 and check["order_free_minus_behaviour_without_unit"]["caption"]["F2D_Animals"][1] < 0,
    "size minus random order includes 0 on the primary pool": orders["ranked_minus_random"][1] < 0 < orders["ranked_minus_random"][2],
    "the research page's H28 numbers equal the read files": (page["result"], page["routes"], lead_list(page["minusBehaviour"]), lead_list(page["secondRound"]))
    == (h28["result"], h28["routes"], LEAD, R2),
    "the NeurIPS mock gives one post hoc count": len(POST_HOC) == 1,
    "r54: the count is read from every place that prints it, five or more": len(COUNT_PLACES) >= 5,
    "r54: the NeurIPS mock gives one floor of unreported post hoc checks": UNREPORTED is not None,
    "cite audit r40: no claim row is wrong or unsupported": CITE_ROWS[3:] == ("0", "0"),
    "cite audit r40: the mock's REFLECT entry has PMLR 229's pages 3468 to 3484":
    re.search(r"volume\s*=\s*\{229\}", reflect_entry) is not None and "3468--3484" in reflect_entry,
    "the tracked post hoc checks on H28 are read from their folders, D46 to D49 at least": {"D46", "D47", "D48", "D49"} <= set(TRACKED),
    "r37: B3-behaviour on 27 to 29 rounds to 0.149, and the gain to 0.089": (f"{B3_27_29:.3f}", f"{GAIN:.3f}") == ("0.149", "0.089"),
    "r37: reversing the tie order changes no pool's word": all(word(audit[f"s{pool}"]["r1_ties_reversed"]["interval"]) == reads[pool]["result"] for pool in reads),
    "D46 is labelled post hoc and its gate passed": "post hoc" in d46["label"] and all(gate["largest_difference"] == 0 for gate in d46["gate"].values()),
    "D46: every five-seed interval with one seed left out includes 0": all(cell["round1"]["word"] == "includes 0" for cell in seeds_out.values()),
    "D46: CustomObstacles carries the lead on all three fresh pools": all(pool["carrier"] == "F2D_CustomObstacles" for pool in units.values()),
    "D46: the leave-one-unit-out lead is read.py's locked secondary": units["P5"]["without_unit"]["F2D_CustomObstacles"]["delta"] == h28["without_unit"]["F2D_CustomObstacles"]["delta"],
    # D47 and code audit r41
    "D47 is labelled post hoc and descriptive, and its gate G3 did not hold as written": "post hoc" in d47["label"] and "descriptive" in d47["label"]
    and d47["gate"]["G3_weight_0_against_rebuilt_pools"]["holds_as_written"] is False,
    "D47: every lead group names a static obstacle, and the share comes from a better match in every pool and round":
    all("static" in g["name"].lower() for g in lead_groups) and all(rnd["q1"]["share_word"] == "from a better match" for _, _, rnd in d47_rounds),
    "D47: the second description round puts the share in the same groups on every pool (R2)":
    all(block["statements"]["R2_same_groups_do_the_work"]["holds"] for block in d47["pools"].values()),
    "r41: k* is the same with removed routes at weight 0 and with the pool rebuilt, and equals D47's":
    r41_k_star("weight_0") == r41_k_star("rebuilt") == k_star,
    "D47: every caption run's lead group comes before B3-behaviour's best match":
    max(g["rank"] for g in lead_groups) < min(b["best_match"]["rank"] for b in b3_best.values()),
    # D48 and code audit r40
    "D48 is labelled post hoc and descriptive, and its gate passed on every pool": "post hoc" in d48["label"] and "descriptive" in d48["label"]
    and all(pool["gate"]["largest_difference"] < 1e-12 and pool["gate"]["word"] == pool["stored_word"] for pool in d48["pools"].values()),
    "D48: the locked metric gives not_shown on P5 under every method and both tie orders":
    all(c["word"] == "not_shown" for c in cells if c["pool"] == "P5" and c["metric"] == "rank_averaged"),
    "D48: the locked metric's word on P5 is the same at every bootstrap seed":
    all(d48["statements"]["P5"]["seed"][f"{tie}/rank_averaged"]["stable"] for tie in ("locked", "reversed")),
    "D48: on P5 top-1 and top-5 also give not_shown, and top-10 alone puts the lead above 0":
    all((c["side"] == "above 0") == (c["metric"] == "top10") for c in cells if c["pool"] == "P5"),
    "D48: P5's top-10 lead is H28's order-free cell": TOP10 == OF,
    "D48: on P2 with reversed ties only BCa and two-stage clusters include 0 on the locked metric":
    {c["method"] for c in cells if c["pool"] == "P2" and c["tie"] == "reversed" and c["metric"] == "rank_averaged" and c["side"] == "includes 0"} == {"bca", "two_stage"},
    "D48: P3's word differs only under pair-and-seed clusters": {c["method"] for c in cells if c["pool"] == "P3" and c["differs"]} == {"pair_and_seed"},
    "r40 W1: D48 stores 60 point scores in 5 rows (3 pools, 4 metrics)": (POINTS, len(POINT_ROWS)) == (60, 5),
    "r40 W3: the P5 bounds 0.006 and 0.004 hold for rank-averaged (and top-1), not for top-5 or top-10":
    [metric for metric, r in P5_RANGES.items() if r[0] <= 0.006 and r[1] <= 0.004] == ["rank_averaged", "top1"],
    "r40 W5: no percentile cell changes its word over bootstrap seeds 0 to 5": max(PERCENTILE_WORDS) == 1,
    "r40 W5: stream 0 in r40's log is D48's stored P3 reversed-tie 3a lower end":
    P3_3A_LOWER[0] == round(d48_lead["P3"]["reversed"]["B3_behaviour"]["rank_averaged"]["pair_and_seed"]["interval"][0], 4),
    "r40 W6: the 3b exception's lower end is D48's stored -0.0002": round(d48_lead["P5"]["locked"]["B3_infraction"]["top1"]["two_stage"]["interval"][0], 4) == -0.0002,
    "r40 W7: D48's own flag counts are r40's (28, 40, 30)": [R40_FLAGS[m][0] for m in METHODS[1:]] == [FLAGS[m] for m in METHODS[1:]],
    # D49
    "D49 is labelled post hoc and descriptive, and every gate check passed": "post hoc" in d49["label"] and "descriptive" in d49["label"]
    and all(gate["passed"] for gate in d49["gate"].values()),
    "D49: no unit's share of caption minus B3-infraction is above or below 0 on any pool":
    all(cell["word"] == "includes 0" for pool in q1.values() for cell in pool["B3_infraction"].values()),
    "D49: CustomObstacles has the largest catch-up on every pool (T1)":
    all(s["T1_infraction_catches_up_where_behaviour_trails"]["holds"] for s in d49_statements.values()),
    "D49: PedestriansOnRoad carries m23 and has the lowest share on every pool (T2)":
    all(s["T2_pedestrians_on_road_puts_m23_ahead"]["a_holds"] and s["T2_pedestrians_on_road_puts_m23_ahead"]["b_holds"] for s in d49_statements.values()),
    "D49: on 27 to 31 CustomObstacles' catch-up is more than B3-infraction's whole lead over B3-behaviour":
    q1["P5"]["catch_up"]["F2D_CustomObstacles"]["point"] > WHOLE,
    "D49: caption minus B3-infraction includes 0 on 27 to 31 with any one seed (both readings) or unit left out":
    set(d49_tie_left_out) == {"includes 0"} and q3["P5"]["B3_infraction"]["full"]["word"] == "includes 0",
    "D49: without PedestriansOnRoad the caption row leads m23 at the point on every pool, above 0 on 30 + 31 only":
    all(cell["delta"] > 0 for cell in NO_PED_M23.values()) and [p for p, c in NO_PED_M23.items() if c["interval"][0] > 0] == ["P2"],
    # round 15: D50
    "D50 is labelled post hoc and descriptive, and its gate passed (stored lead, both readings, D48's jackknife rows)":
    "post hoc" in d50["label"] and "descriptive" in d50["label"] and d50["gate"]["largest_difference"] < d50["gate"]["tolerance"]
    and d50["gate"]["readings_largest_difference"] == 0 and d50["gate"]["keep_rows_equal_d48_jackknife"],
    "D50: its full-pool lead is H28's primary lead": f"{D50_FULL:+.3f}" == f"{h28['rows']['caption']['minus_B3_behaviour']['delta']:+.3f}",
    "D50: no single pair takes the lead to 0 or below, under either reading": all(not q["single_at_or_below_zero"] for q in d50_b.values()),
    "D50: both readings give the same description, top pair and greedy set":
    all(d50["agreement"]["Q_b"].values()) and d50_b["keep"]["greedy"]["set"] == d50_b["restrict"]["greedy"]["set"]
    and {q["outcome"] for q in d50_b.values()} == {"rests on a few pairs"},
    "D50: the top two pairs are FullyBlocked and hold three quarters of the lead (within 0.025)":
    set(D50_TOP2["pairs"]) <= set(FULLY_BLOCKED) and abs(D50_TOP2["drop"] / D50_FULL - 0.75) < 0.025,
    "D50: the greedy set is three of FullyBlocked's four pairs": len(FULLY_BLOCKED) == 4 and len(D50_GREEDY["set"]) == 3
    and set(D50_GREEDY["set"]) <= set(FULLY_BLOCKED) and D50_LAST <= 0,
    "D50: the last greedy step is mostly B3-behaviour's rise, not the caption row's fall":
    D50_LAST_STEP["b3_rise"] > D50_LAST_STEP["caption_fall"] and D50_LAST_STEP["b3_rise"] > D50_LAST_STEP["drop"] / 2,
    "D50: one of B3-behaviour's first ten groups is a single route of the FullyBlocked pair left in, whose unit score jumps":
    ({LEFT_IN_FB[0]}, 1) in B3_GROUPS and len(LEFT_IN_FB) == 1 and D50_FB_B3[1] > 5 * D50_FB_B3[0],
    "D50: CustomObstacles' ten pairs pull both ways": len(D50_CUSTOM) == 10 and min(D50_CUSTOM.values()) < 0 < max(D50_CUSTOM.values()),
    # round 15: code audit r42 of D49
    "r42: every numeric leaf of D49's results.json recounts, none off by more than 1e-12": int(R42_NUMBERS) > 0 and R42_OFF == 0
    and float(R42_DIFF) < 1e-12,
    "r42: every interval word that seed 42 changes rests on an end in D49's band list": SEED42_CHANGED and all(map(in_band, SEED42_CHANGED)),
    "r42: CustomObstacles' catch-up is more than B3-infraction's whole lead on all three pools":
    all(d49["q1_shares"][pool]["catch_up"]["F2D_CustomObstacles"]["point"] > whole for pool, whole in WHOLE_BY_POOL.items()),
    "r42: on P5 CustomObstacles is the carrier of caption minus m23, and its share includes 0":
    d49["q3_leave_one_unit_out"]["P5"]["m23"]["carrier_for_captions"] == "F2D_CustomObstacles"
    and q1["P5"]["m23"]["F2D_CustomObstacles"]["word"] == "includes 0",
    "r42: caption minus B3-behaviour changes word on removal only on P2, without CustomObstacles or FullyBlocked":
    B3_WORD_CHANGES == {("P2", "F2D_CustomObstacles"), ("P2", "F2D_FullyBlocked")} and in_band("P2/q3/B3_behaviour/without_unit/F2D_FullyBlocked"),
    "r42: P3 PedestriansOnRoad's share of caption minus m23 is below 0 at seed 0 by a band end": word_of(seed0["P3"][P3_PED]) == "below 0"
    and in_band(P3_PED),
    # round 15: review r55's fixes in the mock
    "r55 358: the mock scopes D48's reversed-tie clause on seeds 30 + 31 to the locked score":
    "on the locked score with reversed ties it includes 0" in paper,
    "r55 357: the mock prints code audit r40's three-of-six seed check": "on the locked score with reversed ties it does so on three of six bootstrap seeds" in paper,
    # round 16: D51
    "D51 is labelled post hoc and descriptive, and its gate passed (H28's lead, every row and contrast, the identity key, the layout)":
    "post hoc" in d51["label"] and "descriptive" in d51["label"] and d51["gate"]["lead_difference"] < d51["gate"]["lead_tolerance"]
    and d51["gate"]["rows_and_contrasts_largest_difference"] < d51["gate"]["rows_tolerance"] and d51["gate"]["identity_key_equals_h28_scorer"]
    and d51["gate"]["layout"] == {"pairs": 100, "routes": 963, "failing": 315},
    "D51: its route-level lead is H28's primary lead": D51_ROUTE_LEAD == LEAD,
    "D51: the headline 'sign flips' comes from caption minus B3-infraction alone; the other two contrasts keep their position":
    d51["answer"]["headline"] == "sign flips" and d51["answer"]["contrasts"] == {"B3_behaviour": "position kept", "B3_infraction": "sign flips", "m23": "position kept"},
    "D51: B3-infraction's sign flip is a move of under 0.2 of its half-width, from below 0 to above it":
    D51_INF["size_over_h"] < 0.2 and D51_INF["route"][0] < 0 < D51_INF["pair"][0],
    "D51: all six intervals of the primary cell include 0": all(c[level][3] == "includes 0" for c in D51_PRIMARY.values() for level in ("route", "pair")),
    "D51: FullyBlocked's term turns against the caption row, and CustomObstacles' term is more than the whole pair-level lead":
    D51_FB[0] > 0 > D51_FB[1] and D51_CO > D51_PRIMARY["B3_behaviour"]["pair"][0],
    "D51: B3-behaviour's fourth group is the one route of f2d-30 and holds a quarter of FullyBlocked's items under the any-copy rule":
    B3_GROUPS[3] == ({"f2d-30"}, 1) and D51_F2D30["any"] == [1, 1 / D51_FB_ITEMS] and D51_FB_ITEMS == 4 and D51_F2D30["route"][1] < D51_F2D30["any"][1] / 4,
    "D51: the top-10 lead stays above 0 under the any-copy and majority rules and includes 0 only role-merged":
    D51_TOP10_SIDES == {"any": "above 0", "majority": "above 0", "merged": "includes 0"},
    "D51: the pair-level lead rounds to +0.021 (its proposed line printed +0.022, a second rounding of +0.0215)":
    f"{D51_PRIMARY['B3_behaviour']['pair'][0]:+.3f}" == "+0.021" and f"{D51_PRIMARY['B3_behaviour']['pair'][0]:+.4f}" == "+0.0215",
    # round 16: code audit r43 of D50
    "r43: every number of D50's results.json and lopo.csv recounts within 1e-15, and no name, word or flag differs":
    int(R43_NUMBERS) > 0 and float(R43_DIFF) < 1e-15 and R43_LOPO_DIFF < 1e-15 and R43_UNEQUAL == 0,
    "r43: greedy's three pairs are the only set of up to three pairs that takes the lead to 0 or below, under both readings":
    all(R43_SEARCH[reading][size]["at_or_below_zero"] == 0 for reading in ("keep", "restrict") for size in ("1", "2"))
    and all(R43_SEARCH[reading]["3"]["at_or_below_zero"] == 1 and set(R43_SEARCH[reading]["3"]["lowest"]["set"]) == set(D50_GREEDY["set"])
            and R43_SEARCH[reading]["3"]["lowest"]["Q_b"] <= 0 for reading in ("keep", "restrict")),
    "r43: every set of four that takes the lead to 0 or below holds f2d-31 and f2d-32, and some leave two FullyBlocked pairs in":
    R43_FOUR["with_f2d31_and_f2d32"] == R43_FOUR["at_or_below_zero"] and not R43_FOUR["without_f2d31_or_f2d32"] and R43_FOUR_TWO_FB > 0,
    "r43: under the protocol's literal restrict wording f2d-30 is the top pair, so the agreement test would read 'differ', and the size stays 3":
    R43_LITERAL["top_pair"] == "f2d-30" != d50_b["restrict"]["top_k"]["sets"]["1"]["pairs"][0]
    and len(R43_LITERAL["greedy_set"]) == 3 and R43_LITERAL["greedy_values"][-1] <= 0 < R43_LITERAL["greedy_values"][-2],
    "r43: every count in its report of D50 claims that hold is its compare.txt's":
    bool(R43_HOLD_COUNTS) and set(R43_HOLD_COUNTS) == {(R43_CLAIMS - R43_FAILING, R43_CLAIMS)},
    # round 16: fact check F5
    "F5: claims.tsv's verdicts give its report's Total row, and its recount ends 'check passed'":
    (len(F5_ROWS), F5_VERDICTS["S"], F5_VERDICTS["W"], F5_VERDICTS["U"]) == F5_TOTAL and F5_PASSED,
    "F5: the infraction log's largest fall without PedestriansOnRoad is above 0.27, so 'at most 0.27' was false": INFRACTION_FALL > 0.27,
    "F5: its four fixes are in the mock and the four wrong phrases are gone":
    "loses at most about 0.27" in paper and "of the intervals only the first row's m23" in paper
    and r"come from files under \code{results/h21}, \code{results/h27/fixed-units} and \code{results/h28}" in paper and "states no asset's licence" in paper
    and not re.search(r"loses at most 0\.27\b", paper) and "named every other reading" not in paper and "no licence outside" not in paper
    and r"their own reports under \code{results/h21/}" not in paper,
    "F5: the mock's infraction-log bound is not below the unrounded fall": bound_holds(paper),
    # round 16: review r56 and cite audit r41
    "r56 360: the mock prints D50's sentence with D50's numbers": "the lead ``rests on a few pairs''" in paper
    and f"between ${D50_SPREAD['min']:+.3f}$ and ${D50_SPREAD['max']:+.3f}$" in paper and f"it is ${D50_LAST:+.3f}$" in paper
    and f"{NUMBER_WORDS[sum(v > 0 for v in D50_CUSTOM.values())]} hold the lead up and {NUMBER_WORDS[sum(v < 0 for v in D50_CUSTOM.values())]} hold it down" in paper,
    "r56 361: the mock's P2 FullyBlocked clause gives code audit r42's count of streams whose lower end is above 0":
    f"whose lower end is above 0 in {NUMBER_WORDS[R56_ABOVE]} of {NUMBER_WORDS[len(R56_ENDS)]} bootstrap seeds" in paper and R56_ENDS[0][0] < 0,
    "r56 362: the mock scopes the leave-one-seed sentence to the primary pool": "On the primary pool, leaving out one seed moves either contrast" in paper,
    "cite audit r41: no claim row is wrong or unsupported": CITE_R41_ROWS[2:] == ("0", "0") and CITE_R41_ROWS[0] == CITE_R41_ROWS[1],
    # round 16, after the merge: review r57, cite audit r42, code audit r44 of D51, D52
    "r57 363: the mock prints D51 with both fixed words and the pair-level lead at three decimals":
    f"the primary lead stays at ${D51_PRIMARY['B3_behaviour']['pair'][0]:+.3f}$ with a wider interval (${span(*D51_PRIMARY['B3_behaviour']['pair'][1:3])}$), "
    "``position kept''" in paper and "the plan's headline, ``sign flips'', comes only from caption minus the infraction log" in paper
    and d51["readings"]["any/rank_averaged"]["contrasts"]["B3_behaviour"]["description"] == "position kept",
    "r57 to r59: Appendix E's header names every printed tracked check (r57 'D46 to D51 name six', r58 seven, r59 eight)":
    f"D46 to {PRINTED[-1]} name {NUMBER_WORDS[len(PRINTED)]} checks" in paper,
    "cite audit r42: no claim row is wrong or unsupported": CITE_R42_ROWS[2:] == ("0", "0") and CITE_R42_ROWS[0] == CITE_R42_ROWS[1],
    "r44: every number of D51's results.json recounts within 1e-15, no leaf is left without a recount, and no word differs":
    int(R44_NUMBERS) > 0 and float(R44_DIFF) < 1e-15 and R44_UNRECOUNTED == 0 and R44_MISMATCHES == 0,
    "r44: its report's '598 of 603' is its compare.txt's count": f"**{R44_HOLD} of {R44_CHECKED} checks on `report.md` hold" in Path(CODE_AUDIT_R44).read_text(),
    "r44: D51's unit terms change by +0.0007 in sum, and CustomObstacles offsets about 70% of FullyBlocked's change":
    abs(sum(R44_CHANGE.values()) - (D51_PRIMARY["B3_behaviour"]["pair"][0] - D51_PRIMARY["B3_behaviour"]["route"][0])) < 1e-12 and 0.68 < R44_OFFSET < 0.75,
    "r44: B3-behaviour's rise is most of FullyBlocked's term change ('mostly because')":
    r44["fullyblocked_term_change_parts"]["B3_behaviour"] / R44_CHANGE["FullyBlocked"] > 0.75,
    "r44: the caption's middle runs differ between levels, and with the route level's kept both directions hold":
    r44["caption_middle_runs"]["route"] != r44["caption_middle_runs"]["any"] and R44_KEPT["FullyBlocked"] < 0
    and R44_KEPT["CustomObstacles"] > D51_PRIMARY["B3_behaviour"]["pair"][0],
    "r44: Kendall's tau over eight rows moves in steps of 2/28 and over four rows in steps of 2/6 (no ties)":
    all(abs(tau * 28 - round(tau * 28)) < 1e-9 and round(tau * 28) % 2 == 0 for tau in D51_TAUS)
    and all(abs(tau * 6 - round(tau * 6)) < 1e-9 and round(tau * 6) % 2 == 0 for tau in D51_TAUS_FOUR),
    "D52 is labelled post hoc and descriptive, and its gate passed with H28's lead":
    "post hoc" in d52["label"] and "descriptive" in d52["label"] and d52["gate"]["largest_difference"] < 1e-4
    and f"{d52['gate']['lead']:+.3f} {span(*h28['rows']['caption']['minus_B3_behaviour']['interval'])}" == LEAD,
    "D52: caption minus B3-behaviour includes 0 on all 31 subsets, and every size's range holds the five-seed point":
    len(D52_SUBSET_WORDS) == 31 and set(D52_SUBSET_WORDS) == {"includes 0"}
    and all(cell["place"] == "inside the spread" for cell in D52_READ["B3_behaviour"]["against_five"]["by_size"].values()),
    "D52: the width shrinks slower than 1/sqrt(seeds) on both fits":
    D52_FIT["words_agree"] and D52_FIT["primary_per_size_means"]["word"] == "shrinks slower than 1/sqrt(seeds)" and D52_FIT["primary_per_size_means"]["slope"] > -0.5,
    "D52: B3-infraction's mean is within 0.006 of 0 and m23's within 0.003 of -0.048 at every size":
    all(abs(m) < 0.006 for m in D52_RIVAL_MEANS["B3_infraction"]) and all(abs(m + 0.048) < 0.003 for m in D52_RIVAL_MEANS["m23"]),
    "r45: every number of D52's results.json recounts within 1e-14, no leaf is left without a recount, and no word differs":
    R45_ALL > R45_GATE > 0 and R45_DIFF < 1e-14 and R45_UNRECOUNTED == 0 and R45_MISMATCHES == 0,
    "r45: its report's '1,566 of 1,570' is its compare.txt's count":
    f"**{R45_HOLD:,} of {R45_CHECKED:,} checks on `report.md` hold" in Path(CODE_AUDIT_R45).read_text(),
    "r45: the dropped rule's two-seed mean rounds to +0.009, and the seven 99-pair subsets are those drawn only from seeds 28 to 30":
    f"{D52_DROPPED_MEANS[1]:+.3f}" == "+0.009" and len(R45_PAIRS_99) == 7 and all(set(key.split("+")) <= {"28", "29", "30"} for key in R45_PAIRS_99)
    and all(d52["subsets"][key]["pairs"] == 99 for key in R45_PAIRS_99) and sum(cell["pairs"] == 99 for cell in d52["subsets"].values()) == 7,
    "r45: dropping B3-behaviour's emptied fourth group moves 3 to 6 kept groups, not always six":
    R45_MOVED[0] == 3 and R45_MOVED[-1] == 6 and len(R45_MOVED) > 1,
    "D52: the empty-group rule changes no interval word and moves the lead by at most 0.010":
    all(not cell["word_changes"] for cell in d52["rule_dependence"].values()) and d52["rule_dependence"]["rank_averaged:B3_behaviour"]["largest_delta_difference"] <= 0.010,
    # round 16, third merge: D53, code audit r46, reviews r58 and r59, fact checks F6 and F7, audit M1, cite audits r43 and r44
    "D53 is labelled post hoc and descriptive, and its gate passed with H28's lead":
    "post hoc" in d53["label"] and "descriptive" in d53["label"] and d53["gate"]["largest_difference"] < 1e-4
    and abs(d53["gate"]["lead"] - h28["rows"]["caption"]["minus_B3_behaviour"]["delta"]) < 1e-4,
    "D53: every single-run and every run-subset interval of the lead includes 0, and no run carries it (at most 0.0005 moved)":
    all(D53_RUNS[run]["rank_averaged"]["minus"]["B3_behaviour"]["word"] == "includes 0" for run in D53_RUNS) and set(D53_SUBSET_WORDS) == {"includes 0"}
    and len(D53_SUBSET_WORDS) == 63 and D53_LOO["word"] == "not carried by one run" and D53_MOVE <= 0.0005,
    "D53: the runs' spread is 'small against the interval' (q about a fifth)":
    D53_SPREAD["word"] == "small against the interval" and 0.15 < D53_SPREAD["q"] < 0.25,
    "D53: on top-10 the two runs with one people-and-animals group (axes file) include 0, and the other four are above 0":
    D53_MERGED == ["4", "5"] and all(D53_TOP10[run]["word"] == "includes 0" for run in D53_MERGED)
    and all(D53_TOP10[run]["word"] == "above 0" for run in D53_APART),
    "r46: every number of D53's results.json recounts within 1e-15, no leaf is left without a recount, and no word differs":
    R46_ALL > R46_GATE > 0 and R46_DIFF < 1e-15 and R46_UNRECOUNTED == 0 and R46_MISMATCHES == 0,
    "r46: its report's '1,812 of 1,814' is its compare.txt's count":
    f"**{R46_HOLD:,} of {R46_CHECKED:,} checks on `report.md` hold" in Path(CODE_AUDIT_R46).read_text(),
    "r46: run 1 scores above runs 4 and 5 on PedestriansOnRoad, and D53 took 0.6 seconds":
    D53_PED["1"] > max(D53_PED["4"], D53_PED["5"]) and d53["seconds"] == 0.6,
    "r58 369: the mock says the scorer keeps the first emptied group in place after a seed cut":
    "so the first group the cut leaves empty keeps its place and matches nothing" in paper and "empty or equal to an earlier group" not in paper,
    "r58 370: the mock prints D52 with its fixed words":
    "the five-seed point lies ``inside the spread'' of each smaller size" in paper and "``shrinks slower than $1/\\sqrt{\\text{seeds}}$''" in paper,
    "r58 371 (r61 402): the mock prints code audit r44's terms with the route level's middle runs kept, labelled post hoc":
    f"the terms are ${R44_KEPT['FullyBlocked']:+.3f}$ and ${R44_KEPT['CustomObstacles']:+.3f}$ (code audit, post hoc)" in paper,
    "r59 380: the mock prints D53 with its fixed words and numbers":
    "``not carried by one run''" in paper and "``small against the interval''" in paper and "``a sizeable part of the" in paper
    and f"by ${min(D53_LEADS):+.3f}$ to ${max(D53_LEADS):+.3f}$" in paper and f"lead by ${D53_MERGED_LEADS[0]:+.3f}$ and ${D53_MERGED_LEADS[1]:+.3f}$" in paper,
    "r59 381 and F7: D52's width clause gives the set-up, not a reason, and the 99":
    "where the bootstrap resamples the subset's pairs at every size (100, or 99 on the seven subsets drawn only from seeds 28 to 30)" in paper,
    "F6: its claims.tsv gives its report's Total row": (F6_COUNT, F6_VERDICTS["S"], F6_VERDICTS["W"], F6_VERDICTS["U"]) == F6_TOTAL,
    "F7: its claims.tsv gives its report's Total row, and its recount passed its fix check":
    (F7_COUNT, F7_VERDICTS["S"], F7_VERDICTS["W"], F7_VERDICTS["U"]) == F7_TOTAL
    and "fix present True, tag present True" in (F7_DIR / "recount.txt").read_text(),
    "M1: the ledger's rows run 1 to its count of looks, and the mock counts three looks in H28's own files":
    M1_ROWS == list(range(1, M1_LOOKS + 1)) and M1_LOCKED_EXCLUDE == 0 and "H28's own files hold three looks" in paper,
    "cite audits r43 to r45: every use in scope is supported": all(uses[0] == uses[1] and uses[2:] == ("0", "0") for uses in CITE_USES.values()),
    # round 16, fourth merge: D54, code audit r47, review r60
    "D54 is labelled post hoc, descriptive and not a significance test, and its gate passed with H28's lead":
    all(w in d54["label"] for w in ("post hoc", "descriptive", "not a significance test")) and d54["gate"]["largest_difference"] < 1e-4
    and all(abs(a - b) < 1e-4 for a, b in zip([d54["gate"]["lead"]["delta"], *d54["gate"]["lead"]["interval"]],
                                              [h28["rows"]["caption"]["minus_B3_behaviour"]["delta"], *h28["rows"]["caption"]["minus_B3_behaviour"]["interval"]])),
    "D54: no null draw reaches the caption row or B3-behaviour, and B1 random is inside the null":
    D54_PLACES["caption"]["at_or_above_count"] == 0 == D54_PLACES["B3_behaviour"]["at_or_above_count"] and D54_PLACES["B1_random"]["word"] == "inside the null"
    and d54["answer"] == "the lead does not come from the sizes",
    "D54: the members' part and the sizes' part sum to the lead": abs(D54_RA["members_part"] + D54_RA["sizes_part"] - D54_RA["lead"]) < 1e-12,
    "r47: the ledger's looks are numbered 1 to N and more than M1's; every locked-cell interval includes 0":
    [int(row["id"]) for row in R47_ROWS] == list(range(1, len(R47_ROWS) + 1)) and len(R47_ROWS) > M1_LOOKS
    and all("include" in row["locked_cell"] or "not_shown" in row["locked_cell"] or "keep" in row["locked_cell"] for row in R47_ROWS if not row["locked_cell"].startswith("none")),
    "r60 389 to 393 (r61 398, 400; r62 412): the mock's count of looks is at least the ledgers' (r47, r61's D54 row, r62's two rows), frames top-10 as one look, softens D53's merge clause":
    len(LOOKS_PRINTED) == 1 and LOOKS_PRINTED[0] >= LOOKS_FLOOR and sorted(R62_IDS.values()) == [R61_D54_ID + 1, R61_D54_ID + 2]
    and LOCKED_PRINTED and LOCKED_PRINTED[0] >= R62_LOCKED and ABOVE_PRINTED and ABOVE_PRINTED[0] >= R62_ABOVE and "so none of them is a separate result" in paper
    and "with four runs against two this does not show that the merge causes the gap (code audit)" in paper,
    # round 16, fourth merge: the run numbers W1 found (r44 counts list places from 1, the caption file's `run` field from 0)
    "run numbers: the caption file's runs are 0 to 5 and are D53's; r44's per-run scores are those runs in order; r44's route-level middle runs are D53's middle two":
    AXES_RUNS == list(range(len(AXES_RUNS))) == sorted(map(int, D53_RUNS))
    and all(abs(cell["per_run"]["route"][place] - D53_RUNS[str(run)]["per_unit_point"]["rank_averaged"][d53["units"].index(unit)]) < 1e-12
            for unit, cell in r44["route_middle_runs_kept"]["units"].items() for place, run in enumerate(AXES_RUNS))
    and sorted(str(AXES_RUNS[place - 1]) for place in R44_PLACES["route"])
    == sorted(sorted(D53_RUNS, key=lambda run: D53_RUNS[run]["rank_averaged"]["caption"])[len(D53_RUNS) // 2 - 1:len(D53_RUNS) // 2 + 1]),
    # round 17: review r61's other fixes, code audit r48, the post hoc D55, cite audit r46 and health check T3
    "r61 404 (r62 410, 411): the mock prints D54 with D54's numbers, 'just above' the floor, and its fixed answer scoped to the row's level":
    (f"score ${D54_Q['50']:.3f}$ over {d54['null_draws']:,} draws".replace(",", "{,}") + f" (the middle 95\\% of draws lie between {D54_Q['2.5']:.3f} and "
     f"{D54_Q['97.5']:.3f}), just above the random floor of {D54_B1['value']:.3f}, and no draw reaches behaviour's {D54_PLACES['B3_behaviour']['value']:.3f} or "
     f"the caption row's {D54_PLACES['caption']['value']:.3f}. So the group sizes alone give neither the row's score nor any lead over behaviour "
     f"(``{d54['answer']}'', in its plan's words)") in paper and "near the random floor" not in paper,
    "r61 399, 401, 403, 406: the recount among H28's looks, 'post hoc' on the second round, what was in view, D48's added note":
    "H28's own files hold three looks made after the result, besides a recount with other random draws that changes no word" in paper
    and "One rerun, post hoc, has measured it" in paper and "each with the locked read known" in paper
    and "D47 its unit from D46, D49 the unit it leaves out from the one-unit-out check above, and D53 and D55 their questions from D52 and D54" in paper  # r62 416
    and "a note D48 added beyond its plan" in paper,
    "r61: D54's ledger row is look 20, one after r47's 19, with no new locked cell and no above-0 interval":
    R61_D54_ID == len(R47_ROWS) + 1 and R61_D54_ROW["locked cell"].startswith("none") and R61_D54_ROW["above 0 for captions"].startswith("no"),
    "r48: seed 54 matches D54 within 1e-6 and seed 48 within 2 Monte Carlo SEs; both give D54's answer; no zero count moves":
    sorted(R48_SEEDS) == [48, 54] and R48_SEEDS[54][1] < 1e-6 and all(answer == d54["answer"] for _, _, answer in R48_SEEDS.values())
    and "default_rng(54)" in d54["generator"] and 0 < max(R48_Z) < 2 and len(R48_ZEROS) == 4 and all(float(a) == 0 == float(b) for a, b in R48_ZEROS),
    "r48: its call is 'keep, with corrections in wording'": R48_CALL == "keep, with corrections in wording",
    "r48: B1 random is inside D54's null but below its median, near the 4th percentile; the run took 19.3 s":
    D54_B1["word"] == "inside the null" and D54_Q["2.5"] < D54_B1["value"] < D54_Q["50"] and D54_B1_PERCENTILE == "4th" and d54["seconds"] == 19.3,
    "r48: runs 4 and 5 have the highest rank-averaged null medians, by about 0.001, and run 5 the lowest on top-10":
    sorted(D54_RUN_MEDIANS["rank_averaged"], key=D54_RUN_MEDIANS["rank_averaged"].get)[-2:] in ([4, 5], [5, 4])
    and 0.0005 < min(D54_RUN_MEDIANS["rank_averaged"][r] for r in (4, 5)) - max(v for r, v in D54_RUN_MEDIANS["rank_averaged"].items() if r not in (4, 5)) < 0.0015
    and min(D54_RUN_MEDIANS["top10"], key=D54_RUN_MEDIANS["top10"].get) == 5,
    "D55 is labelled post hoc, descriptive and not a significance test, and its gate passed with H28's rival rows and D54's caption row":
    all(w in d55["label"] for w in ("post hoc", "descriptive", "not a significance test")) and d55["gate"]["largest_difference"] < 1e-4
    and all(abs(d55["gate"]["rows"][rival][metric] - h28["rows"][rival][metric]) < 1e-12 for rival in D55_RA for metric in ("rank_averaged", "top10"))
    and abs(d55["caption_from_d54"]["rank_averaged"]["real"] - D54_PLACES["caption"]["value"]) < 1e-12
    and abs(d55["caption_from_d54"]["rank_averaged"]["null_median"] - D54_Q["50"]) < 1e-12
    and abs(d55["caption_from_d54"]["rank_averaged"]["margin"] - D54_RA["members_part"]) < 1e-12,
    "D55: no null draw reaches either rival's real row on either metric, both answers are the fixed words, and B1 random is inside both nulls":
    all(cell["real"]["at_or_above_count"] == 0 and cell["answer"] == "the row scores above its own group sizes" and cell["B1_random"]["word"] == "inside the null"
        for block in d55["readings"].values() for cell in block.values()),
    "D55: caption minus rival is the margins' difference plus the null medians' gap, and the B3-behaviour lead is H28's":
    all(abs(c["caption_minus_rival"] - c["difference"] - c["null_median_gap"]) < 1e-12 for block in d55["comparison"].values() for c in block.values())
    and abs(D55_CMP["B3_behaviour"]["caption_minus_rival"] - h28["rows"]["caption"]["minus_B3_behaviour"]["delta"]) < 1e-12,
    "D55: the caption row's margin is the larger against B3-behaviour and about the same against B3-infraction (rank-averaged)":
    D55_CMP["B3_behaviour"]["word"] == "the caption row's margin is the larger" and D55_CMP["B3_infraction"]["word"] == "about the same margin",
    "cite audit r46: every claim judged is supported, and no citation is in a sentence changed since r45":
    CITE_R46_COUNTS[2] == CITE_R46_COUNTS[1] and CITE_R46_COUNTS[3:] == (0, 0, 0)
    and "No `\\cite` command is in a sentence changed since r45" in prose_text(Path(CITE_R46).read_text()),
    "T3: all of the uncollected tests pass, the five reruns move no number, every protocol pair passes, and the 3 failures are T2's":
    T3_ALL_PASS == T3_TESTS and len(T3_RERUN) == 5 and all(moved == 0 for _, moved in T3_RERUN) and T3_PAIRS_OK == len(T3_PAIRS) == 6
    and T3_SUITE[2] == T2_SUITE[2],
    # round 17, after the merge of main at 81a00891: review r62, code audit r49, cite audit r47 and the post hoc D56
    "r62 413, 417: the mock prints D55 with D55's numbers, and its tie as 'differs ... by 0.0004', not 'within'":
    (f"no draw of {d55['null_draws']:,} reaches their ".replace(",", "{,}") + " and ".join(f"{D55_RA[r]['real']['value']:.3f}" for r in D55_RA)
     + ", and their nulls' medians, " + " and ".join(f"{D55_RA[r]['null']['quantiles']['50']:.3f}" for r in D55_RA)
     + f", lie near the caption null's {D55_CMP['B3_behaviour']['caption_null_median']:.3f}") in paper
    and (f"exceeds behaviour's by ${D55_CMP['B3_behaviour']['difference']:+.3f}$ of the ${D55_CMP['B3_behaviour']['caption_minus_rival']:+.3f}$ lead and differs "
         f"from the infraction log's by {D55_TIE:.4f}") in paper and not re.search(TIE_WITHIN, paper) and round(D55_TIE, 4) < D55_TIE,
    "r62 415, 418: the nulls put no interval on any contrast, and the count's rule names searches":
    "The random-member nulls of D54 and D55 below put no new interval on any contrast" in paper and "a new reading, random stream or search as well" in paper,
    "r62: its two ledger rows are looks 21 and 22, with no new locked cell and no above-0 interval":
    all(cell.startswith("none") for cell in R62_CELLS["locked cell"]) and all(cell.startswith("no") for cell in R62_CELLS["above 0 for captions"])
    and len(R62_CELLS["locked cell"]) == len(R62_CELLS["above 0 for captions"]) == 2,
    "r49: seed 55 matches D55 exactly and seed 49 within 2.5 Monte Carlo SEs; every gate passed and every word is equal":
    R49_SEED55_ZERO and 0 < R49_Z < 2.5 and set(R49_WORDS) == {"True"} and len(R49_WORDS) == 8 and R49_GATES == ["True", "True"],
    "r49: its call is 'keep, with corrections in wording'; the overlap check passes 100 of 100 and its control fails 100 of 100":
    R49_CALL == "keep, with corrections in wording" and R49_OVERLAP == (100, 100, 100, 100),
    "r49: B3-behaviour's members add a little on CustomObstacles and nothing on FullyBlocked (D55's per-unit means)":
    0.02 < D55_UNITS["B3_behaviour"]["CustomObstacles"] < 0.03 and -0.002 < D55_UNITS["B3_behaviour"]["FullyBlocked"] < 0 and R49_CO_REACH < 25,
    "r49: its own stream is look 23, one after the mock's floor of 22": R49_OWN_LOOK == LOOKS_FLOOR + 1,
    "D55: the three null medians are more than 0.004 apart, so 'within 0.004' would be false at the fourth decimal":
    max(D55_MEDIANS) - min(D55_MEDIANS) > 0.004 and f"{max(D55_MEDIANS) - min(D55_MEDIANS):.4f}" == "0.0040",
    "cite audit r47: of the claims judged, the ones not supported are all unverified, and no citation is in a sentence changed since r46":
    CITE_R47_COUNTS[2] + CITE_R47_COUNTS[5] == CITE_R47_COUNTS[1] and CITE_R47_COUNTS[3:5] == (0, 0)
    and "No `\\cite` command is in a sentence changed since r46's base" in prose_text(Path(CITE_R47).read_text()),
    "D56 is labelled post hoc, dev data, not evidence and not a significance test, is not an H28 check, and its gate passed":
    all(w in d56["label"] for w in ("post hoc", "dev data", "not evidence", "not a significance test")) and "D56" not in TRACKED
    and d56["gate"]["largest_difference"] < 1e-4,
    "D56: every row sits above every draw of its own null on the primary units, with the fixed answer, and B3-behaviour is inside its null on the named units":
    all(cell["real"]["at_or_above_count"] == 0 and cell["answer"] == "the row scores above its own group sizes" for cell in D56_RA.values())
    and D56_NAMED_B3["real"]["word"] == "inside the null",
    "D56: the five null medians lie within 0.006, and m23 minus B3-behaviour is the margins' difference plus the null medians' gap":
    D56_SPAN <= D56_BOUND == 0.006 and all(abs(c["m23_minus_B3_behaviour"] - c["difference"] - c["null_median_gap"]) < 1e-12
                                           for block in D56_CMP.values() for c in block.values()),
}


def rule_rows(path):
    """(name, passed) for each stale-statement rule on one file."""
    text = prose(path)
    said = sentences(text)
    about_captions = [s for s in said if "caption" in s.lower() or "finding 1" in s.lower()]
    rows = [
        ("no caption lead claimed on every model or everywhere",
         not [s for s in about_captions if re.search(r"(beats?|ranks above|stays ahead|ahead)\b[^.]*\b(on every model(?!'s test pool)|on all three models|everywhere)\b(?! on UniAD)", s)]),
        ("captions not called a strong baseline", not [s for s in said if re.search(r"\bstrong\b[^.]*\bbaseline", s)]),
        ("a caption sentence about fresh seeds names SimLingo",
         not [s for s in about_captions if re.search(r"\bfresh (seeds|drives)\b", s) and "SimLingo" not in s]),
        ("the withdrawn ranking explanation is absent", not re.search(r"rank(s)? (them|their groups|the groups) badly|find the (types|groups) and rank", text)),
        ("the order-free lead is labelled post hoc", all("post hoc" in s.lower() for s in said if OF in s)),
        ("the second description round is labelled", all(re.search(r"post hoc|afterwards", s, re.I) for s in said if R2 in s)),
        (f"every present-tense post hoc count is the mock's, {COUNT}", all(n == COUNT for n in present_counts(text))),
        ("B3-behaviour on seeds 27 to 29 is not printed as 0.150",
         not [s for s in said if re.search(r"27 (to|-|–) ?29|27-29", s) and re.search(r"(?<!not )\b0\.150\b", s)]),
        ("the best-order gain is not printed as 0.090 or 0.09",
         not [s for s in said if re.search(r"\b(order|ranking rule)\b[^.]*\b(gain|add)", s) and re.search(r"(?<!not )\b0\.090?\b", s)]),
        ("a `replicates` on seeds 30 + 31 says it is a secondary pool or its own groups",
         not [s for s in said if "replicates" in s and re.search(r"\b30\b", s) and not re.search(r"secondary|own groups|no bearing", s)]),
    ]
    floor = rf"\bat least ({NUMBER_WORDS[UNREPORTED] if UNREPORTED is not None else '-'}|{UNREPORTED}) more\b"
    counting = [s for s in said if present_counts(s)]
    rows.append((f"every present-tense post hoc count says reported, and at least {UNREPORTED} more not (r54)",
                 all("reported" in s and re.search(floor, s) for s in counting)))
    return rows + post_hoc_rows(said, TRACKED)


def latest_review():
    return max(int(m.group(1)) for path in Path("results/h21").glob("review-*-r*.md") if (m := re.search(r"-r(\d+)\.md$", path.name)))


def latest_cite_audit():
    return max(int(m.group(1)) for path in Path("results/h21").glob("cite-audit-*-r*.md") if (m := re.search(r"-r(\d+)\.md$", path.name)))


def latest_code_audit():
    return max(int(m.group(1)) for path in Path("results/h21").glob("code-audit-*-r*.md") if (m := re.search(r"-r(\d+)\.md$", path.name)))


def landed(said, pattern):
    """A sentence names it before "landed" (or right after "so has"), so naming it after another report's landing is not enough."""
    for s in said:
        marks = [m.start() for m in re.finditer(r"\blanded\b", s)]
        if any(any(mark > m.start() for mark in marks) or re.search(r"\bso (?:has|have)\s+$", s[:m.start()]) for m in re.finditer(pattern, s)):
            return True
    return False


understanding = Path("research/findings.md").read_text().split("## Current understanding")[1].split("\n## ")[0]
ITEMS = [int(n) for n in re.findall(r"^(\d+)\. \*\*", understanding, re.M)]


def exact_rows():
    """Stale statements that only an exact text can catch: (file, name, passed)."""
    status = prose("docs/STATUS.md")
    current = Path("docs/STATUS.md").read_text().split("## Current position")[1]
    next_line = prose_text(re.search(r"\*\*Next:\*\*(.*?)\n\s*\n", current, re.S).group(1))
    next_said = sentences(next_line)
    table = prose("docs/research/comparison-table.md")
    findings = prose("research/findings.md")
    research = prose("dashboard/src/app/research/page.tsx")
    state = Path("research/research-state.yaml").read_text()
    h28_note = next(line for line in state.splitlines() if "H28_" in line)
    main = prose("docs/mock-paper/main.tex")
    broke = prose(WHAT_BROKE)
    d48_report = prose(D48_FILES[0])
    d49_report = prose(D49_REPORT)
    d50_report = prose(D50_REPORT)
    d45_report = prose(D45_REPORT)
    d51_report = prose(D51_REPORT)
    d52_report = prose(D52_REPORT)
    d53_report = prose(D53_REPORT)
    d54_report = prose(D54_REPORT)
    d55_report = prose(D55_REPORT)
    rows = [
        ("docs/STATUS.md", "no 'mock paper (r50), poster and research page carry this'", "the mock paper (r50), poster and research page carry this" not in status),
        ("docs/STATUS.md", "no 'then review r50 of the mock paper'", "then review r50 of the mock paper" not in status),
        ("docs/STATUS.md", "no 'review r49, 27 pages'", "review r49, 27 pages" not in status),
        ("docs/STATUS.md", f"states the mock's post hoc count, {COUNT}, in the present tense", COUNT in present_counts(status)),
        ("research/findings.md", f"states the mock's post hoc count, {COUNT}, in the present tense", COUNT in present_counts(findings)),
        ("docs/STATUS.md", "the final-comparison task names H28", "decide what to present. H28 did not show" in status),
        ("research/findings.md", "no 'clears B3-behaviour on SimLingo, TF++, UniAD and pooled'", "clears B3-behaviour on SimLingo, TF++, UniAD and pooled" not in findings),
        ("docs/research/comparison-table.md", "names H28 beside the fresh-seed reports", "results/h28/report.md" in table),
        ("dashboard/src/app/research/page.tsx", "the timeline has H28's read", 'date: "2026-12-24"' in research),
        ("research/research-state.yaml", "F1's line gives its scope", "test pools" in next(line for line in state.splitlines() if "F1_caption" in line)),
        ("docs/mock-paper/main.tex", "names H28's fresh-seed result", "fresh SimLingo seeds" in main),
        ("docs/mock-paper/main.tex", "the timeline no longer lists Lane T as open", "Open & Lane T" not in main),
        ("dashboard/src/components/research/ThreeModelsClip.tsx", "the clip says the fresh seeds are not plotted",
         "fresh SimLingo seeds" in prose("dashboard/src/components/research/ThreeModelsClip.tsx")),
        ("research/research-state.yaml", "H28's order-free note gives the Animals caveat", OF_ANIMALS in h28_note),
        # round 12
        ("research/findings.md", "item 1 cites code audit r37", "results/h21/code-audit-20261224-r37.md" in findings),
        ("research/findings.md", "item 1 cites D46's report", "results/h21/d46-h28-seeds-units/report.md" in findings),
        ("research/findings.md", "an open question asks about the tie order on the test pools", bool(re.search(r"tie[^|]*test pools", findings))),
        ("research/findings.md", "the fresh TF++ caption question names H29's protocol", "h29-fresh-tfpp-captions/protocol.md" in findings),
        ("docs/STATUS.md", "the Next line says fact check f4 put H28 in the side mock", "fact check f4 put it in the side mock" in status),
        ("docs/STATUS.md", "names code audit r37 and D46", "code-audit-20261224-r37.md" in status and "d46-h28-seeds-units" in status),
        ("docs/research/comparison-table.md", "the caveats name the tie order", "ranked by name" in table),
        ("docs/research/comparison-table.md", "the spread-across-types line is scoped to the test pools", "spread across types on the TF++ and SimLingo test pools" in table),
        (WHAT_BROKE, "the rounding entry names check.json's rounded points", "check.json` stores the order points rounded" in broke),
        (WHAT_BROKE, "the tie-order entry is there", "ranked by name" in broke),
        ("research/research-state.yaml", f"the latest review named is r{latest_review()}", f"latest review: r{latest_review()}" in state),
        ("research/research-state.yaml", "H28's note names D46", "D46" in h28_note),
        # round 13
        ("docs/STATUS.md", f"the Next paragraph names the latest review, r{latest_review()}, as landed", landed(next_said, rf"[Rr]eview r{latest_review()}\b")),
        ("docs/STATUS.md", "the Next paragraph names D48 as landed", landed(next_said, r"\bD48\b")),
        ("docs/STATUS.md", f"the Next paragraph gives the mock's post hoc count, {COUNT}", COUNT in present_counts(next_line)),
        ("docs/STATUS.md", "names D48's report", "d48-h28-metric-interval/report.md" in status),
        ("research/findings.md", "item 1 cites D48's report", "results/h21/d48-h28-metric-interval/report.md" in findings),
        ("docs/research/comparison-table.md", "the caveats give D48's metric reading, scoped to H28's pool",
         "d48-h28-metric-interval/report.md" in table and "above 0 only at top-10" in table),
        (WHAT_BROKE, "the entry on round 12's count going stale on landing is there", "passed on its own branch and failed on main" in broke),
        ("research/research-state.yaml", "H28's note names D48", "D48" in h28_note),
        # round 14: review r53, code audits r40 and r41, D49, T2
        ("docs/STATUS.md", "the Next paragraph names code audit r40 as landed", landed(next_said, r"code\s+audit r40\b")),
        ("docs/STATUS.md", "the Next paragraph names code audit r41 as landed", landed(next_said, r"[Cc]ode audit r41\b")),
        ("docs/STATUS.md", "the Next paragraph names D49 as landed", landed(next_said, r"\bD49\b")),
        ("docs/STATUS.md", "the Next paragraph names health check T2 as landed", landed(next_said, r"health check T2\b")),
        ("docs/STATUS.md", "names the reports of r40, r41, D49 and T2",
         all(path in status for path in ("code-audit-20261224-r40.md", "code-audit-20261224-r41.md", "d49-h28-other-rivals/report.md",
                                         "test-health-20261224-t2/report.md"))),
        ("docs/STATUS.md", "T2's open item matches pytest.ini (still collects only tests/)",
         ("outside `testpaths`" in status) == bool(re.search(r"^testpaths = tests$", Path("pytest.ini").read_text(), re.M))),
        ("research/findings.md", "item 1 cites the reports of D47, r41, r40 and D49",
         all(path in findings for path in ("d47-customobstacles-share/report.md", "code-audit-20261224-r41.md", "code-audit-20261224-r40.md",
                                           "d49-h28-other-rivals/report.md"))),
        ("research/findings.md", "D47's line says gate G3 failed, which the protocol says stops the run (r41)",
         any("gate G3 failed" in s and "stops the run" in s for s in sentences(findings) if names("D47", s))),
        ("research/findings.md", "D48's line says code audit r40 recounted it", any("recounted by code audit r40" in s for s in sentences(findings) if names("D48", s))),
        (WHAT_BROKE, "code audit r40's entry on the variant words and the miscounted rows is there", "D48 checked variant words on one draw stream" in broke),
        (WHAT_BROKE, "code audit r41's entry on G3 reaching the subset search is there", "the subset search depends on the removal reading too" in broke),
        (WHAT_BROKE, "health check T2's entry on the uncollected tests is there", "does not run the 156 tests kept in `results/h21/*/`" in broke),
        # code audit r40's W1 to W7, in D48's report and check.py (the numbers are in NUMBERS)
        (D48_FILES[0], "W1: the 72 point scores and 6 rows are gone", "all 72 point scores" not in d48_report and "(3 pools, 6 rows" not in d48_report),
        (D48_FILES[0], "W3: the P5 Monte Carlo sentence is scoped to rank-averaged", "the locked P5 rank-averaged ends move" in d48_report),
        (D48_FILES[0], "W4: the first-group sentence says four of the six runs",
         "On P5 the first group of four of the six runs, both middle ones among them, matches nothing" in d48_report),
        (D48_FILES[0], "W5: the seed sentence is scoped to the percentile method",
         "no percentile cell on any pool changes its word with the seed" in d48_report),
        (D48_FILES[0], "W6: the 3b exception is within Monte Carlo error", "-0.0002; within Monte Carlo error, code audit r40" in d48_report),
        (D48_FILES[0], "W7: the flags' ruler is named", "The ruler is the percentile method's MC range, as the protocol fixed." in d48_report),
        (D48_FILES[2], "W1: check.log is the rerun of the corrected check.py", Path(D48_FILES[2]).read_text().splitlines()[-1] == "check passed"),
        ("research/research-state.yaml", "H28's note names D47 and D49", "D47" in h28_note and "D49" in h28_note),
        ("research/findings.md", "the Current understanding items are numbered 1 to N, none lost in an edit",
         ITEMS == list(range(1, len(ITEMS) + 1))),
        (WHAT_BROKE, "the entry on round 14's splice is there", "cut 28 characters out of `research/findings.md`" in broke),
        # review r54 and cite audit r40
        ("docs/STATUS.md", f"the Next paragraph names the latest cite audit, r{latest_cite_audit()}, as landed",
         landed(next_said, rf"[Cc]ite audit r{latest_cite_audit()}\b")),
        ("docs/STATUS.md", "names the reports of review r54 and cite audit r40", REVIEW_R54 in status and CITE_R40 in status),
        ("docs/STATUS.md", "the Next paragraph says cite audit r40's SEDE sentence is proposed, not applied",
         any("SEDE" in s and "not applied" in s for s in next_said)),
        (WHAT_BROKE, "review r54's entry on the count that read as complete is there", "counted only the checks it reports" in broke),
        # round 15: review r55, the post hoc D50 and code audit r42 of the post hoc D49
        ("docs/STATUS.md", f"the Next paragraph names the latest code audit, r{latest_code_audit()}, as landed",
         landed(next_said, rf"[Cc]ode audit r{latest_code_audit()}\b")),
        ("docs/STATUS.md", "the Next paragraph names D50 as landed", landed(next_said, r"\bD50\b")),
        ("docs/STATUS.md", "names the reports of review r55, code audit r42 and D50", all(path in status for path in (REVIEW_R55, CODE_AUDIT_R42, D50_REPORT))),
        ("docs/STATUS.md", "the Next paragraph gives review r55's measured reason for leaving SEDE out",
         any("SEDE" in s and "Section 6's last bullet onto page 10" in s and "r55" in s for s in next_said)),
        ("research/findings.md", "item 1 cites the reports of D50 and code audit r42", D50_REPORT in findings and CODE_AUDIT_R42 in findings),
        ("research/findings.md", "D49's line says code audit r42 recounted it", any("recounted by code audit r42" in s for s in sentences(findings) if names("D49", s))),
        ("research/findings.md", "D50's line says the last step goes mostly through a one-route B3-behaviour group",
         any("mostly through a one-route B3-behaviour group" in s for s in sentences(findings) if names("D50", s))),
        (WHAT_BROKE, "D50's entry on the one-route group that decides the sign is there", "mostly through a one-route B3-behaviour group" in broke),
        (WHAT_BROKE, "code audit r42's entry on D49's words on one draw stream is there", "stated two of its words on one draw stream" in broke),
        (D49_REPORT, "r42 item 1: 'nearly all of it on P2' is gone", "nearly all of it on P2" not in d49_report),
        (D49_REPORT, "r42 item 2: the CustomObstacles bullet says carrier only for m23 on P5", "where it is the carrier only" in d49_report),
        (D49_REPORT, "r42 item 4: 'It is below 0 and the lowest of all units' is gone", "It is below 0 and the lowest of all units" not in d49_report),
        (D49_REPORT, "r42 item 4: the PedestriansOnRoad bullet says its P3 word rests on the band end",
         "as share and as carrier (on P3 the share's word rests on that band end)" in d49_report),
        (D49_REPORT, "r42 item 5: 'seconds of CPU' is gone", "seconds of CPU" not in d49_report),
        ("research/research-state.yaml", "H28's note names D50 and code audit r42", "D50" in h28_note and "code audit r42" in h28_note),
        (D49_REPORT, "Answer 3's carrier sentence names its contrast after r42's insertion",
         "Caption minus B3-infraction's carrier for captions is FullyBlocked" in d49_report),
        # round 16: review r56, cite audit r41, code audit r43 of the post hoc D50, fact check F5 and the post hoc D51
        ("docs/STATUS.md", "the Next paragraph names D51 as landed", landed(next_said, r"\bD51\b")),
        ("docs/STATUS.md", "the Next paragraph names fact check F5 as landed", landed(next_said, r"[Ff]act check F5\b")),
        ("docs/STATUS.md", "names the reports of review r56, cite audit r41, code audit r43, D51 and fact check F5",
         all(path in status for path in (REVIEW_R56, CITE_R41, CODE_AUDIT_R43, D51_REPORT, str(F5_DIR / "report.md")))),
        ("docs/STATUS.md", "the D50 paragraph says review r56 printed it and code audit r43 keeps it",
         "Review r56 printed it in the mock paper's Appendix E" in status and "and keeps it. An exhaustive search" in status),
        ("research/findings.md", "item 1 cites the reports of D51 and code audit r43", D51_REPORT in findings and CODE_AUDIT_R43 in findings),
        ("research/findings.md", "D50's line says code audit r43 recounted it and review r56 put it in the mock",
         any("recounted by code audit r43" in s and "review r56 put it in the NeurIPS mock paper" in s for s in sentences(findings) if names("D50", s))),
        ("research/findings.md", "D50's line names code audit r43's exhaustive search",
         any("the only such set of up to three pairs, by code audit r43's exhaustive search" in s for s in sentences(findings) if names("D50", s))),
        ("research/findings.md", "D51's headline is said to come only from caption minus B3-infraction",
         any('"sign flips", comes only from caption minus B3-infraction' in s for s in sentences(findings))),
        ("research/findings.md", "no printed bound on the infraction log's fall is below the unrounded fall (F5)", bound_holds(findings)),
        (D45_REPORT, "no printed bound on the infraction log's fall is below the unrounded fall (F5)", bound_holds(d45_report)),
        (D50_REPORT, "r43 item 1: the unscoped 'turns negative only when three' sentence is gone",
         "The lead turns negative only when three of FullyBlocked's four scenarios are gone" not in d50_report),
        (D50_REPORT, "r43 item 1: 'matches the two routes that remain' is gone", "matches the two routes that remain" not in d50_report),
        (D50_REPORT, "r43 item 1: the sentence is scoped to sets of up to three, by the exhaustive search",
         "Among all sets of up to three scenarios, the lead turns negative only when three of FullyBlocked's four are gone (an exhaustive search, code audit r43)" in d50_report),
        (D50_REPORT, "r43 item 2: 'a skipped copy, not a skipped empty group' is gone", "is a skipped copy, not a skipped empty group" not in d50_report),
        (D50_REPORT, "r43 item 3: 'was not searched for' is gone", "A set of 2 pairs that turns the lead negative was not searched for" not in d50_report),
        (D50_REPORT, "r43 item 4: the per-unit scores are named as D46's median-run split", "These per-unit scores are D46's median-run split" in d50_report),
        (WHAT_BROKE, "the post hoc D51's entry on the headline from a near-zero contrast is there", "fixed headline read \"sign flips\" from a contrast" in broke),
        (WHAT_BROKE, "code audit r43's entry on D50's report is there", "said the restrict wording did not matter" in broke),
        (WHAT_BROKE, "fact check F5's entry on the rounded bound is there", "Judge an inequality on the unrounded value" in broke),
        ("research/research-state.yaml", "H28's note names D51 and code audit r43", "D51" in h28_note and "code audit r43" in h28_note),
        # round 16, after the merge: review r57, cite audit r42, code audit r44 of the post hoc D51 and the post hoc D52
        ("docs/STATUS.md", "the Next paragraph names review r56, cite audit r41 and code audits r43 and r44 as landed",
         all(landed(next_said, pattern) for pattern in (r"[Rr]eview r56\b", r"[Cc]ite audit r41\b", r"[Cc]ode audit r43\b", r"[Cc]ode audit r44\b"))),
        ("docs/STATUS.md", f"the Next paragraph opens with reviews r50 to r{latest_review()}", f"reviews r50 to r{latest_review()} put this" in next_line),
        ("docs/STATUS.md", "the Next paragraph names D52 as landed", landed(next_said, r"\bD52\b")),
        ("docs/STATUS.md", "names the reports of review r57, cite audit r42, code audit r44 and D52",
         all(path in status for path in (REVIEW_R57, CITE_R42, CODE_AUDIT_R44, D52_REPORT))),
        ("docs/STATUS.md", "the D51 paragraph says review r57 printed it and code audit r44 keeps it",
         "Review r57 printed it in the mock paper's Appendix E" in status and "and keeps it, narrowed in wording" in status),
        ("research/findings.md", "item 1 cites the reports of D52 and code audit r44", D52_REPORT in findings and CODE_AUDIT_R44 in findings),
        ("research/findings.md", "D51's line says code audit r44 recounted it and review r57 put it in the mock",
         any("recounted by code audit r44" in s and "review r57 put it in the NeurIPS mock paper" in s for s in sentences(findings) if names("D51", s))),
        ("research/findings.md", "D51's line says the m23 contrast trails at the point, not a tie (r44)",
         "still trails m23 at the point" in findings and "and m23 (-0.042) stay ties" not in findings),
        ("research/findings.md", "D51's line says B3-behaviour's group is mostly, not wholly, why FullyBlocked turns (r44)",
         "mostly because B3-behaviour's one-route `f2d-30` group" in findings),
        (D51_REPORT, "r44 item 1: 'makes up the difference' is gone", "and makes up the difference" not in d51_report),
        (D51_REPORT, "r44 item 3: '+0.022 at pair level' is gone", "+0.022 at pair level" not in d51_report),
        (D51_REPORT, "r44 items 4, 6, 7: no '+0.022' is left", not re.search(r"\+0\.022(?!\d)", d51_report)),
        (D51_REPORT, "r44 item 5: the tau steps 1/28 and 1/6 are gone", "steps of 1/28" not in d51_report and "steps of 1/6" not in d51_report),
        (D51_REPORT, "r44 item 6: the findings line says recounted by code audit r44 and trails m23",
         "recounted by code audit r44): when the seed copies of each Fail2Drive route count once" in d51_report and "and trails m23 at the point (-0.042)" in d51_report),
        (WHAT_BROKE, "the post hoc D52's entry on the empty-group rule is there", "but D46's code keeps the first one in place" in broke),
        (WHAT_BROKE, "code audit r44's entry on the middle runs is there", "depend on which caption runs are the middle two" in broke),
        ("research/research-state.yaml", "H28's note names D52 and code audit r44", "D52" in h28_note and "code audit r44" in h28_note),
        # round 16, second merge: code audit r45 of the post hoc D52
        ("docs/STATUS.md", "names the report of code audit r45", CODE_AUDIT_R45 in status),
        ("docs/STATUS.md", "the D52 paragraph says code audit r45 keeps it", "Code audit r45 (landed" in status and "post hoc D52 with separate code" in status),
        ("research/findings.md", "item 1 cites code audit r45's report", CODE_AUDIT_R45 in findings),
        ("research/findings.md", "D52's line says code audit r45 recounted it", any("recounted by code audit r45" in s for s in sentences(findings) if names("D52", s))),
        ("research/findings.md", "D52's line marks the protocol's reason for the slow narrowing as untested (r45)",
         "but that reason is not tested" in findings and "as expected when the same 100" not in findings),
        (D52_REPORT, "r45 item 1: '+0.009, +0.010' is gone", "+0.009, +0.010, +0.013" not in d52_report),
        (D52_REPORT, "r45 item 2: 'moves six later groups' is gone", "moves six later groups" not in d52_report),
        (D52_REPORT, "r45 items 3, 6, 7: 'the same 100 pairs' is gone", "same 100 pairs" not in d52_report),
        (D52_REPORT, "r45 item 4: 'carries it either' is gone, and the plain reading says above 0",
         "carries it either" not in d52_report and "no subset of any size puts the lead above 0 (all 31 intervals include 0)" in d52_report),
        (D52_REPORT, "r45 item 5: the test is said to check points", "every row's rank-averaged point score and the three contrasts' points" in d52_report),
        (D52_REPORT, "r45 item 6: the findings line says recounted by code audit r45 and the reason is not tested",
         "recounted by code audit r45" in d52_report and "but that reason is not tested" in d52_report),
        (WHAT_BROKE, "code audit r45's entry on D52's untested reason is there", "the post hoc D52's proposed line gave an untested reason" in broke),
        ("research/research-state.yaml", "H28's note names code audit r45", "code audit r45" in h28_note),
        # round 16, third merge: reviews r58 and r59, cite audits r43 and r44, code audit r46 of the post hoc D53, F6, F7 and M1
        ("docs/STATUS.md", "the Next paragraph names reviews r57 and r58, cite audits r42 and r43, code audit r45, D53, fact checks F6 and F7 and audit M1 as landed",
         all(landed(next_said, pattern) for pattern in (r"[Rr]eview r57\b", r"[Rr]eview r58\b", r"[Cc]ite\s+audit r42\b", r"[Cc]ite\s+audit r43\b",
                                                         r"[Cc]ode\s+audit r45\b", r"\bD53\b", r"[Ff]act check F6\b", r"[Ff]act check F7\b", r"[Aa]udit M1\b"))),
        ("docs/STATUS.md", "names the reports of reviews r58 and r59, cite audits r43 and r44, code audit r46, D53, F6, F7 and M1",
         all(path in status for path in (REVIEW_R58, REVIEW_R59, CITE_R43, CITE_R44, CODE_AUDIT_R46, D53_REPORT, str(F6_DIR / "report.md"),
                                         str(F7_DIR / "report.md"), str(M1_DIR / "report.md")))),
        ("docs/STATUS.md", "the D52 paragraph says review r58 printed it", "Review r58 printed it in the mock paper's Appendix E" in status),
        ("docs/STATUS.md", "the D53 paragraph says review r59 printed it and code audit r46 keeps it",
         "Review r59 printed it in the mock paper's Appendix E" in status and "post hoc D53 with separate code (within" in status),
        ("research/findings.md", "item 1 cites the reports of D53 and code audit r46", D53_REPORT in findings and CODE_AUDIT_R46 in findings),
        ("research/findings.md", "D52's line says review r58 put it in the mock",
         any("review r58 put it in the NeurIPS mock paper" in s for s in sentences(findings) if names("D52", s))),
        ("research/findings.md", "D53's line says code audit r46 recounted it and review r59 put it in the mock",
         any("recounted by code audit r46" in s and "review r59 put it in the NeurIPS mock paper" in s for s in sentences(findings) if names("D53", s))),
        ("research/findings.md", "every 'same pairs are resampled' clause gives the 99 (F7)",
         all("99" in s for s in sentences(findings) if "same pairs are resampled" in s)),
        (D53_REPORT, "r46 item 1: 'score higher on Animals and PedestriansOnRoad' is gone",
         "Runs 4 and 5 score higher on Animals and PedestriansOnRoad" not in d53_report),
        (D53_REPORT, "r46 item 1: the per-unit sentence says which runs, on each unit",
         "Runs 4 and 5 score higher than runs 0 to 3 on Animals, and higher than runs 0, 2 and 3 on PedestriansOnRoad" in d53_report),
        (D53_REPORT, "r46 item 2: '0.3 seconds' is gone", "0.3 seconds" not in d53_report),
        (D53_REPORT, "r46 item 3: 'by about 0.08' is gone", "moves its top-10 lead by about 0.08" not in d53_report),
        (D53_REPORT, "r46 item 4: 'cannot turn' is gone, and the sentence says not expected",
         "alone cannot turn" not in d53_report and "More grouping runs like these are not expected to turn H28's `not_shown` into `replicates` on their own." in d53_report),
        (D53_REPORT, "r46 item 5: the test is said to check points", "its caption point and the three contrasts' points, on both metrics" in d53_report),
        (D53_REPORT, "r46 item 6: the median sentence is at the point", "At the point, the median of each of these is run 4, run 5 or, for runs 4 + 5, their mean." in d53_report),
        (D53_REPORT, "r46 item 7: the top-10 comparison is said not to be like for like",
         "on which seeds are kept. As on the primary, this is not like for like: a single seed holds a fifth of the routes." in d53_report),
        (WHAT_BROKE, "audit M1's entry on the two looks that were three is there", "hold two looks made after the result; they hold three" in broke),
        (WHAT_BROKE, "code audit r46's entry on D53's per-unit sentence is there", "but run 1 does too" in broke),
        (WHAT_BROKE, "the post hoc D53's entry on the top-10 split by grouping run is there", "the order-free lead depends on the run" in broke),
        (WHAT_BROKE, "fact check F7's entry on the half fix is there", "but kept \"the same pairs\"" in broke),
        (WHAT_BROKE, "fact check F6's entry on the line stale at landing is there", "was wrong from the second it landed" in broke),
        ("research/research-state.yaml", "H28's note names D53 and code audit r46", "D53" in h28_note and "code audit r46" in h28_note),
        # round 16, fourth merge: review r60, cite audit r45, code audit r47 and the post hoc D54
        ("docs/STATUS.md", "the Next paragraph names reviews r59 and r60, cite audits r44 and r45, code audits r46 and r47, D54 and W1 as landed",
         all(landed(next_said, pattern) for pattern in (r"[Rr]eview\s+r59\b", r"[Rr]eview\s+r60\b", r"[Cc]ite\s+audit\s+r44\b", r"[Cc]ite\s+audit\s+r45\b",
                                                        r"[Cc]ode\s+audit\s+r46\b", r"[Cc]ode\s+audit\s+r47\b", r"\bD54\b", r"\bW1\b"))),
        ("docs/STATUS.md", "names the reports of review r60, cite audit r45, code audit r47 and D54",
         all(path in status for path in (REVIEW_R60, CITE_R45, CODE_AUDIT_R47, D54_REPORT))),
        ("docs/STATUS.md", "the D54 paragraph says it is not a significance test",
         "It is not a significance test, because it was designed after the caption scores were read" in status),  # r17: D55's paragraph says it too
        ("research/findings.md", "item 1 cites D54's report", D54_REPORT in findings),
        (WHAT_BROKE, "code audit r47's entry on the missed look is there", "audit M1's ledger missed one look" in broke),
        ("research/research-state.yaml", "H28's note names D54", "D54" in h28_note),
        # round 16, fourth merge: W1 applied r44 to r46's text to the reports; its run numbers
        ("docs/STATUS.md", "names W1's report", W1_REPORT in status),
        ("docs/STATUS.md", "the D51, D52 and D53 paragraphs say W1 applied r44's, r45's and r46's text to the reports",
         all(f"W1 applied r{n}'s replacement text to that report" in status for n in (44, 45, 46))
         and not re.search(r"[Cc]onsistency r16 applied r4[4-6]'s replacement text", status)),
        (WHAT_BROKE, "code audits r44 to r46's entries say W1 applied their text to the reports",
         all(f"W1 applied r{n}'s replacement text to D5{n - 43}'s report" in broke for n in (44, 45, 46))),
        (WHAT_BROKE, "the entry on r44's run numbers is there", "copied code audit r44's run numbers, which count from 1" in broke),
        (WHAT_BROKE, "code audit r44's entry names the middle runs from 0",
         f"runs {R44_MIDDLE_ROUTE} at route level and runs {R44_MIDDLE_PAIR} at pair level (numbered" in broke),
        # round 17: review r61, cite audit r46, code audit r48 of the post hoc D54, health check T3 and the post hoc D55
        ("docs/STATUS.md", "the Next paragraph names review r61, cite audit r46, code audit r48, D55 and health check T3 as landed",
         all(landed(next_said, pattern) for pattern in (r"[Rr]eview\s+r61\b", r"[Cc]ite\s+audit\s+r46\b", r"[Cc]ode\s+audit\s+r48\b", r"\bD55\b",
                                                        r"[Hh]ealth\s+check\s+T3\b"))),
        ("docs/STATUS.md", "names the reports of review r61, cite audit r46, code audit r48, D55 and health check T3",
         all(path in status for path in (REVIEW_R61, CITE_R46, CODE_AUDIT_R48, D55_REPORT, str(T3_DIR / "report.md")))),
        ("docs/STATUS.md", "the D54 paragraph says review r61 printed it, code audit r48 keeps it and r17 applied r48's text",
         "Review r61 printed it in the mock paper's Appendix E" in status and "Code audit r48 (landed" in status
         and "recounts the post hoc D54 with separate code" in status and "Consistency r17 applied r48's replacement text to that report" in status),
        ("docs/STATUS.md", "the Next paragraph says the mock's count of looks leaves out code audit r49's stream, which counts itself as the next look",
         bool(LOOKS_PRINTED) and f"That {LOOKS_PRINTED[0]} does not count code audit r49's second random stream, which counts itself as look "
         f"{R49_OWN_LOOK}" in next_line),
        ("docs/STATUS.md", "the D55 paragraph says it is not a significance test, review r62 printed it, code audit r49 keeps it and r17 applied r49's text",
         "because it was designed after the rows' scores were read" in status and "Review r62 printed it in the mock paper's Appendix E" in status
         and "Code audit r49 (landed" in status and "recounts the post hoc D55 with separate code" in status
         and "Consistency r17 applied r49's replacement text to that report" in status),
        ("docs/STATUS.md", "T3's open item matches pytest.ini (still collects only tests/)",
         ("Open: the `results/h21` tests are still outside `testpaths`" in status) == bool(re.search(r"^testpaths = tests$", Path("pytest.ini").read_text(), re.M))),
        ("research/findings.md", "item 1 cites the reports of D55 and code audit r48", D55_REPORT in findings and CODE_AUDIT_R48 in findings),
        ("research/findings.md", "D54's line says code audit r48 recounted it and review r61 put it in the mock",
         any("recounted by code audit r48" in s and "review r61 put it in the NeurIPS mock paper" in s for s in sentences(findings) if names("D54", s))),
        ("research/findings.md", "D55's line says not a significance test, recounted by code audit r49, and review r62 put it in the mock",
         any("not a significance test" in s and "recounted by code audit r49" in s and "review r62 put it in the NeurIPS mock paper" in s
             for s in sentences(findings) if names("D55", s))),
        *[(path, f"r48: no '{D54_Q['50']:.3f}' for the caption row; it is the relabelled row's", f"the caption row scores {D54_Q['50']:.3f}" not in text)
          for path, text in (("research/findings.md", findings), (D54_REPORT, d54_report))],
        (D54_REPORT, "r48 :14: the answer is scoped to the row's level, and the lead is not said to be real",
         "give neither the row's score nor any lead over behaviour on this pool. It does not show that the point lead (+0.021, interval includes 0) is real."
         in d54_report),
        (D54_REPORT, "r48 :22: 'The null sits at B1 random' is gone, and it sits just above", "The null sits at B1 random" not in d54_report
         and "The null sits just above B1 random." in d54_report),
        (D54_REPORT, "r48 :4 and :138: '20 seconds' and '19.7 seconds' are gone", "PT: 20 seconds" not in d54_report and "19.7 seconds" not in d54_report),
        (D54_REPORT, "r48 :71: 'have the highest null medians' is gone", "have the highest null medians" not in d54_report),
        (D54_REPORT, "r48 :88: D46 found the unit, D47 traced it to one group per run", "the unit D46 and D47 found" not in d54_report
         and "the unit D46 found carrying the lead over behaviour (D47 traced it to one group per run)" in d54_report),
        (D54_REPORT, "r48 :95: 'its whole 95% range' is gone", "its whole 95% range" not in d54_report),
        (D54_REPORT, "the note on later edits says r17 applied r48's text and r61 printed the check",
         "Consistency r17 applied them as r48 wrote them" in d54_report and "Review r61 printed this check" in d54_report),
        *[(path, "r48: no paragraph on D54 puts its null near or at B1 random", not [part for part in text.split(" | ") if (names("D54", part) or path == D54_REPORT)
                                                                                  and re.search(B1_NEAR, part)])
          for path, text in (("docs/STATUS.md", status), ("research/findings.md", findings), (D54_REPORT, d54_report))],  # the number's sentence may not name D54
        ("research/research-state.yaml", "H28's note names D55 and code audit r48", "D55" in h28_note and "code audit r48" in h28_note),
        ("research/research-state.yaml", "r48: H28's note does not put D54's null near or at B1 random", not re.search(B1_NEAR, h28_note)),
        (WHAT_BROKE, "the entry on r16's exact-text rows that r61 changed on purpose is there", "two of its rows failed when review r61 changed them on purpose" in broke),
        (WHAT_BROKE, "code audit r48's entry on D54's findings line is there", "D54's proposed findings line called the null row the caption row" in broke),
        (WHAT_BROKE, "review r61's entry on D48's added note is there", "a note the post hoc D48 added beyond its plan was printed under" in broke),
        (WHAT_BROKE, "the entry on the three counts of looks is there", "each counted the looks at H28's pool differently" in broke),
        # round 17, after the merge of main at 81a00891: review r62, cite audit r47, code audit r49 of D55 and the post hoc D56
        ("docs/STATUS.md", "the Next paragraph names review r62, cite audit r47, code audit r49 and D56 as landed",
         all(landed(next_said, pattern) for pattern in (r"[Rr]eview\s+r62\b", r"[Cc]ite\s+audit\s+r47\b", r"[Cc]ode\s+audit\s+r49\b", r"\bD56\b"))),
        ("docs/STATUS.md", "names the reports of review r62, cite audit r47, code audit r49 and D56",
         all(path in status for path in (REVIEW_R62, CITE_R47, CODE_AUDIT_R49, D56_REPORT))),
        ("docs/STATUS.md", "the Next paragraph says D56 is not a look at H28's pool and not in the mock",
         any(names("D56", s) and "not a look at H28's pool" in s and "not in the mock paper" in s for s in next_said)),
        ("docs/STATUS.md", "the D56 paragraph says dev data, not evidence, not a significance test, no recount and not a look",
         "the pool the method search used to choose m23, so it is not evidence" in status
         and "It is not a significance test, it has no independent recount yet, and it is not a look at H28's pool" in status),
        ("research/findings.md", "cites the reports of D56 and code audit r49", D56_REPORT in findings and CODE_AUDIT_R49 in findings),
        ("research/findings.md", "D56's line says dev data, not evidence and not a significance test",
         any("dev data, not evidence" in s and "not a significance test" in s for s in sentences(findings) if names("D56", s))),
        *[(path, f"r62 417: D55's tie ({D55_TIE:.6f}) is not said to be within {D55_TIE:.4f}", not re.search(TIE_WITHIN, text))
          for path, text in (("docs/STATUS.md", status), ("research/findings.md", findings), (D55_REPORT, d55_report))],
        (D55_REPORT, "r49 :115: 'add almost nothing ... on CustomObstacles' is gone", "add almost nothing over random members on CustomObstacles" not in d55_report),
        (D55_REPORT, "r49 :123: 'hand no row a real head start' is gone", "hand no row a real head start" not in d55_report),
        (D55_REPORT, "r49 :125: 'Neither depends on the rows' group sizes' and 'do no better than random' are gone",
         "Neither depends on the rows' group sizes" not in d55_report and "where behaviour's groups do no better than random" not in d55_report),
        (D55_REPORT, "the note on later edits says r17 applied r49's text, with the span fix, and r62 printed the check",
         "Consistency r17 applied them as r49 wrote them" in d55_report and "now reads \"span 0.0040\"" in d55_report and "Review r62 printed this check" in d55_report),
        ("research/research-state.yaml", "H28's note names code audit r49", "code audit r49" in h28_note),
        (WHAT_BROKE, "the entry on 'within' for a rounded tie is there", "\"to within 0.0004\" for a difference of 0.000424" in broke),
        (WHAT_BROKE, "code audit r49's entry on behaviour's CustomObstacles groups is there", "report said behaviour's groups do no better than random on CustomObstacles" in broke),
    ]
    rows += [(path, f"r44's run names ({R44_PLACE_ROUTE}) come with 'from 1'", all("from 1" in s for s in sentences(prose(path)) if R44_PLACE_ROUTE in s))
             for path in ("docs/STATUS.md", "research/findings.md", D51_REPORT)]
    rows += [(path, "W1's Corrections list is there and is the last section",
              CORRECTIONS in (raw := Path(path).read_text()) and "\n## " not in raw.split(CORRECTIONS)[1]) for path in (D51_REPORT, D52_REPORT, D53_REPORT)]
    rows += [(path, "code audit r37's reverse tie order is labelled post hoc (r47)", all("post hoc" in s for s in sentences(prose(path)) if TIES in s))
             for path in OWNED + ["docs/research/comparison-table.md"]]
    for path, text in (("docs/STATUS.md", status), ("research/findings.md", findings)):
        said = sentences(text)
        rows += [(path, f"says {name} is not yet in the mock", any(re.search(NOT_YET, s) for s in said if names(name, s)))
                 for name in TRACKED if PENDING[name] and any(names(name, s) for s in said)]
    rows += [(WHAT_BROKE, name, ok) for name, ok in entry_rows(WHAT_BROKE)]
    week = Path("docs/steps/progress.yaml").read_text().split("steps:")[0]
    start, end = (date.fromisoformat(re.search(rf"{key}: (\S+)", week).group(1)) for key in ("start", "end"))
    reviews = [int(m.group(2)) for path in Path("results/h21").glob("review-*-r*.md")
               if (m := re.match(r"review-(\d{8})-r(\d+)\.md", path.name)) and start <= date(int(m.group(1)[:4]), int(m.group(1)[4:6]), int(m.group(1)[6:])) <= end]
    done, upcoming = week.split("next:")
    said_done = [int(n) for pair in re.findall(r"reviews? (\d+)(?: to (\d+))?", done) for n in pair if n]
    said_next = [int(n) for n in re.findall(r"review (\d+)", upcoming)]
    rows += [
        ("docs/steps/progress.yaml", "week.next lists no review that already has a report",
         not [n for n in said_next if list(Path("results/h21").glob(f"review-*-r{n}.md"))]),
        ("docs/steps/progress.yaml", "week.done reaches the week's latest review", max(said_done, default=0) >= max(reviews, default=0)),
        ("docs/steps/progress.yaml", "week.done has H28", bool(re.search(r"[Cc]aptions? on (five )?fresh", done))),
    ]
    return rows


def kind(path):
    return "OWNED" if path in OWNED or path in D48_FILES or path in (WHAT_BROKE, D49_REPORT, D50_REPORT, D45_REPORT, D51_REPORT, D52_REPORT, D53_REPORT, D54_REPORT, D55_REPORT) else "PROPOSED"


results = [(kind(path), f"{path}: {text}", " ".join(text.split()) in prose(path).replace("&apos;", "'")) for path, text in NUMBERS]
results += [("FACT", name, ok) for name, ok in FACTS.items()]
results += [(kind(path), f"{path}: {name}", ok) for path in OWNED + PROPOSED for name, ok in rule_rows(path)]
results += [(kind(path), f"{path}: {name}", ok) for path, name, ok in exact_rows()]

print(f"NeurIPS mock: post hoc count {COUNT} in {len(COUNT_PLACES)} places, at least {UNREPORTED} not reported; " + ", ".join(f"{name} {'not yet named' if PENDING[name] else 'named'}" for name in TRACKED))
for group, name, ok in results:
    mark = "ok  " if ok else ("OPEN" if group == "PROPOSED" else "FAIL")
    print(mark, f"[{group.lower()}]", name)
failed = sum(not ok for group, _, ok in results if group != "PROPOSED") + bool(r10.returncode)
still_open = sum(not ok for group, _, ok in results if group == "PROPOSED")
print(f"{len(results)} checks: {failed} failed in owned files and facts, {still_open} open in proposed files")
sys.exit(bool(failed))
