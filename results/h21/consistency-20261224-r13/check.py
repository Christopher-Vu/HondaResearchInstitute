"""Consistency round 13: do the documents outside the mock papers agree with review r52's post hoc count and with D48?

Run from the repository root: python results/h21/consistency-20261224-r13/check.py
Round 12's check, carried forward, with:
1. The post hoc count read from the NeurIPS mock's text at run time. Every present-tense count in a checked file must equal it,
   and STATUS.md and findings.md must each state it.
2. One rule per tracked post hoc check (D46, D47, D48): every sentence naming it says post hoc; if the mock names it, no
   sentence still says it is pending; if not, a count that the pending checks in a sentence would raise goes from the mock's
   count to that count plus their number. D48's post hoc rule also covers docs/WHAT_BROKE.md.
3. Each printed D48 number must equal D48's results.json, and D48's facts are rechecked there.
4. Round 12's exact rows that hard-coded "still counts N" are replaced by rows on STATUS.md's Next paragraph, read sentence
   by sentence.
OWNED rows are in the files this round fixes; they set the exit code. PROPOSED rows are in files that other workers or Jerry
own; they print OPEN until the proposed edit lands.
"""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
OWNED = ["research/findings.md", "docs/STATUS.md", "docs/research/comparison-table.md"]
PROPOSED = [
    "dashboard/src/app/research/page.tsx",
    *sorted(str(path) for path in Path("dashboard/src/components/research").glob("*.tsx")),
    "docs/steps/progress.yaml",
    "poster/poster-v3.html",
    "docs/mock-paper/main.tex",
    "research/research-state.yaml",
    "docs/research/experiments/plant-fourth-model/plan.md",
]
WHAT_BROKE = "docs/WHAT_BROKE.md"  # a log of past slips: exact rows only, no stale-statement rules


def load(path):
    return json.loads(Path(path).read_text())


def span(low, high, digits=3):
    return f"[{low:.{digits}f}, {high:.{digits}f}]"


def lead(cell):
    return f"{cell['delta']:+.3f} {span(*cell['interval'])}"


def lead_list(values):
    return f"{values[0]:+.3f} {span(*values[1:])}"


def word(interval):
    """H28's locked rule (protocol.md:40-43), for pools of 300 routes or more."""
    return "replicates" if interval[0] > 0 else "reversed" if interval[1] < 0 else "not_shown"


def prose(path):
    """Text a reader sees, as one line: no LaTeX comments, no markup, no embedded images."""
    raw = Path(path).read_text()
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
d48 = load("results/h21/d48-h28-metric-interval/results.json")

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

# D48: caption minus B3-behaviour on the primary pool, locked percentile interval, by metric
d48_lead = {pool: d48["pools"][pool]["contrasts"] for pool in ("P5", "P3", "P2")}
TOP1 = lead(d48_lead["P5"]["locked"]["B3_behaviour"]["top1"]["percentile"])
TOP5 = lead(d48_lead["P5"]["locked"]["B3_behaviour"]["top5"]["percentile"])
TOP10 = lead(d48_lead["P5"]["locked"]["B3_behaviour"]["top10"]["percentile"])
P2_TOP1 = f"{d48_lead['P2']['locked']['B3_behaviour']['top1']['percentile']['delta']:+.3f}"
P2_TOP5 = f"{d48_lead['P2']['locked']['B3_behaviour']['top5']['percentile']['delta']:+.3f}"
cells = d48["decision_table"]

# The post hoc count, read from the NeurIPS mock's visible text (comments dropped) each run, never typed in here.
paper = prose("docs/mock-paper/neurips/main.tex")
POST_HOC = {int(n) for n in re.findall(r"\b(\d+) post hoc checks\b", paper)}
COUNT = next(iter(POST_HOC)) if len(POST_HOC) == 1 else 0
TRACKED = ("D46", "D47", "D48")  # post hoc checks whose arrival in the mock changes the count
PENDING = {name: not re.search(rf"\b{name}\b", paper) for name in TRACKED}
PRESENT_COUNT = r"post hoc count is (\d+)|\bcounts (\d+) post hoc checks|count of post hoc checks is (\d+)"
RAISED = r"post hoc checks from (\d+) to (\d+)|would make it (\d+)"
NOT_YET = r"not yet in the (NeurIPS )?mock"


def present_counts(text):
    return [int(next(n for n in match if n)) for match in re.findall(PRESENT_COUNT, text, re.I)]


def names(name, sentence):
    return bool(re.search(rf"\b{name}\b", sentence))


def post_hoc_rows(said, tracked):
    """For each tracked check: named post hoc, and pending or counted as the mock has it."""
    rows = []
    for name in tracked:
        naming = [s for s in said if names(name, s)]
        rows.append((f"every sentence naming {name} says post hoc", all("post hoc" in s.lower() for s in naming)))
        if PENDING[name]:
            def fits(s):
                step = sum(PENDING[other] and names(other, s) for other in TRACKED)
                return all(tuple(int(n) for n in match if n) in {(COUNT, COUNT + step), (COUNT + step,)} for match in re.findall(RAISED, s))
            rows.append((f"a count that {name} raises starts from the mock's {COUNT} (the mock does not name it)", all(map(fits, naming))))
        else:
            rows.append((f"no sentence still waits for {name} (the mock names it)",
                         not [s for s in naming if (re.search(RAISED, s) and "would" in s) or re.search(NOT_YET, s)]))
    return rows

NUMBERS = [
    ("research/findings.md", f"the lead is {LEAD}, `not_shown`"),
    ("research/findings.md", f"descriptions (post hoc, plan locked first) gives {R2}"),
    ("research/findings.md", f"test pool's {TEST_POOL}"),
    ("research/findings.md", f"the lead barely moves ({NO_PED})"),
    ("research/findings.md", f"captions lead by {OF}, but not without the Animals unit ({OF_ANIMALS})"),
    ("research/findings.md", f"({orders['random_order'][0]:.3f} against {orders['as_ranked'][0]:.3f}; post hoc"),
    ("research/findings.md", f"with the reverse order on ties the lead is {TIES}"),
    ("research/findings.md", f"leaving one out moves it by {SEED_RANGE}"),
    ("research/findings.md", f"(share {SHARE}; without it the lead is {NO_CUSTOM}, a locked secondary of H28)"),
    ("research/findings.md", f"(caption ratio {RATIO_PED})"),
    ("research/findings.md", f"stays above {int(LOWEST_RATIO * 10) / 10:.1f} on every fresh pool"),
    ("research/findings.md", f"({LADDER} with the five-seed ones)"),
    ("research/findings.md", f"at top-1 ({TOP1}) and top-5 ({TOP5})"),
    ("research/findings.md", f"only top-10 puts it above 0 ({TOP10}, known from H28)"),
    ("research/findings.md", f"the lead behind the `replicates` is {P2_TOP1} at top-1 and {P2_TOP5} at top-5"),
    ("docs/STATUS.md", f"leads B3-behaviour by {LEAD}, and by {R2} with a second set of descriptions (post hoc,"),
    ("docs/STATUS.md", f"Without PedestriansOnRoad the lead is {NO_PED}"),
    ("docs/STATUS.md", f"the lead is {OF}, but {OF_ANIMALS} without the Animals unit"),
    ("docs/STATUS.md", f"could add more than {GAIN:.3f}"),  # replaces round 11's two-decimal row
    ("docs/STATUS.md", f"B3-behaviour on seeds 27 to 29 is {B3_27_29:.3f}, not 0.150"),
    ("docs/STATUS.md", f"the best order could add {GAIN:.3f}, not 0.090"),
    ("docs/STATUS.md", f"the reverse order gives {TIES} on the primary pool"),
    ("docs/STATUS.md", f"one unit, CustomObstacles, does on all three fresh pools ({NO_CUSTOM} without it)"),
    ("docs/STATUS.md", f"top-1 ({TOP1}) and top-5 ({TOP5}) also include 0"),
    ("docs/STATUS.md", f"only top-10 is above 0 ({TOP10}, H28's post hoc order-free number)"),
    ("docs/research/comparison-table.md", f"B3-behaviour is {LEAD} on five fresh seeds, against {TEST_POOL} on SimLingo's test pool"),
    ("docs/research/comparison-table.md", f"0.169<br>{TEST_POOL}"),
    ("docs/research/comparison-table.md", f"without it the lead is {NO_CUSTOM_CI}"),
    ("docs/research/comparison-table.md", f"the other order on H28 only: {TIES} instead of {h28['rows']['caption']['minus_B3_behaviour']['delta']:+.3f}"),
    ("research/research-state.yaml", f"caption minus B3-behaviour {LEAD}"),
    ("research/research-state.yaml", f"second description round {R2}"),
    ("research/research-state.yaml", f"order-free {OF}"),
    ("research/research-state.yaml", f"CustomObstacles does ({NO_CUSTOM} without it"),
    ("poster/poster-v3.html", f"do not show the lead again: {LEAD.replace('-', '−')}."),
]

reads = {pool: load(f"results/h28/read-s{pool}.json") for pool in ("27-31", "27-29", "30-31")}
FACTS = {
    "H28 primary is not_shown and its interval includes 0": h28["result"] == "not_shown" and h28["rows"]["caption"]["minus_B3_behaviour"]["interval"][0] < 0,
    "round 2 is also not_shown": round2["result"] == "not_shown",
    "order-free lead clears 0, but not without Animals": order_free["interval"][0] > 0 and check["order_free_minus_behaviour_without_unit"]["caption"]["F2D_Animals"][1] < 0,
    "size minus random order includes 0 on the primary pool": orders["ranked_minus_random"][1] < 0 < orders["ranked_minus_random"][2],
    "the research page's H28 numbers equal the read files": (page["result"], page["routes"], lead_list(page["minusBehaviour"]), lead_list(page["secondRound"]))
    == (h28["result"], h28["routes"], LEAD, R2),
    "the NeurIPS mock gives one post hoc count": len(POST_HOC) == 1,
    "r37: B3-behaviour on 27 to 29 rounds to 0.149, and the gain to 0.089": (f"{B3_27_29:.3f}", f"{GAIN:.3f}") == ("0.149", "0.089"),
    "r37: reversing the tie order changes no pool's word": all(word(audit[f"s{pool}"]["r1_ties_reversed"]["interval"]) == reads[pool]["result"] for pool in reads),
    "D46 is labelled post hoc and its gate passed": "post hoc" in d46["label"] and all(gate["largest_difference"] == 0 for gate in d46["gate"].values()),
    "D46: every five-seed interval with one seed left out includes 0": all(cell["round1"]["word"] == "includes 0" for cell in seeds_out.values()),
    "D46: CustomObstacles carries the lead on all three fresh pools": all(pool["carrier"] == "F2D_CustomObstacles" for pool in units.values()),
    "D46: the leave-one-unit-out lead is read.py's locked secondary": units["P5"]["without_unit"]["F2D_CustomObstacles"]["delta"] == h28["without_unit"]["F2D_CustomObstacles"]["delta"],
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
    return rows + post_hoc_rows(said, TRACKED)


def latest_review():
    return max(int(m.group(1)) for path in Path("results/h21").glob("review-*-r*.md") if (m := re.search(r"-r(\d+)\.md$", path.name)))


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
    main = prose("docs/mock-paper/main.tex")
    broke = prose(WHAT_BROKE)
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
        ("research/research-state.yaml", "H28's order-free note gives the Animals caveat", OF_ANIMALS in next(line for line in state.splitlines() if "H28_" in line)),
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
        ("research/research-state.yaml", "H28's note names D46", "D46" in next(line for line in state.splitlines() if "H28_" in line)),
        # round 13
        ("docs/STATUS.md", f"the Next paragraph names the latest review, r{latest_review()}, as landed",
         any(re.search(rf"[Rr]eview r{latest_review()}\b", s) and "landed" in s for s in next_said)),
        ("docs/STATUS.md", "the Next paragraph names D48 as landed", any(names("D48", s) and "landed" in s for s in next_said)),
        ("docs/STATUS.md", f"the Next paragraph gives the mock's post hoc count, {COUNT}", COUNT in present_counts(next_line)),
        ("docs/STATUS.md", "names D48's report", "d48-h28-metric-interval/report.md" in status),
        ("research/findings.md", "item 1 cites D48's report", "results/h21/d48-h28-metric-interval/report.md" in findings),
        ("docs/research/comparison-table.md", "the caveats give D48's metric reading, scoped to H28's pool",
         "d48-h28-metric-interval/report.md" in table and "above 0 only at top-10" in table),
        ("research/findings.md", "D48's line is labelled post hoc and descriptive", any("post hoc" in s.lower() and "descriptive" in s for s in sentences(findings) if "D48" in s)),
        (WHAT_BROKE, "the entry on round 12's count going stale on landing is there", "passed on its own branch and failed on main" in broke),
        ("research/research-state.yaml", "H28's note names D48", "D48" in next(line for line in state.splitlines() if "H28_" in line)),
    ]
    for path, text in (("docs/STATUS.md", status), ("research/findings.md", findings)):
        if PENDING["D48"]:
            rows.append((path, "says D48 is not yet in the mock", any(re.search(NOT_YET, s) for s in sentences(text) if names("D48", s))))
    rows += [(WHAT_BROKE, name, ok) for name, ok in post_hoc_rows(sentences(broke), ("D48",))[:1]]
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
    return "OWNED" if path in OWNED or path == WHAT_BROKE else "PROPOSED"


results = [(kind(path), f"{path}: {text}", " ".join(text.split()) in prose(path).replace("&apos;", "'")) for path, text in NUMBERS]
results += [("FACT", name, ok) for name, ok in FACTS.items()]
results += [(kind(path), f"{path}: {name}", ok) for path in OWNED + PROPOSED for name, ok in rule_rows(path)]
results += [(kind(path), f"{path}: {name}", ok) for path, name, ok in exact_rows()]

print(f"NeurIPS mock: post hoc count {COUNT}; " + ", ".join(f"{name} {'not yet named' if PENDING[name] else 'named'}" for name in TRACKED))
for group, name, ok in results:
    mark = "ok  " if ok else ("OPEN" if group == "PROPOSED" else "FAIL")
    print(mark, f"[{group.lower()}]", name)
failed = sum(not ok for group, _, ok in results if group != "PROPOSED") + bool(r10.returncode)
still_open = sum(not ok for group, _, ok in results if group == "PROPOSED")
print(f"{len(results)} checks: {failed} failed in owned files and facts, {still_open} open in proposed files")
sys.exit(bool(failed))
