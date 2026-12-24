"""Consistency round 11: do the documents outside the mock paper agree with H28 and review r50?

Run from the repository root: python results/h21/consistency-20261224-r11/check.py
1. Round 10's check runs unchanged (fresh-seed m23 numbers).
2. Each printed H28 number must equal its result file.
3. Rules for each kind of stale statement round 11 found, applied to every checked file.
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


def load(path):
    return json.loads(Path(path).read_text())


def span(low, high, digits=3):
    return f"[{low:.{digits}f}, {high:.{digits}f}]"


def lead(cell):
    return f"{cell['delta']:+.3f} {span(*cell['interval'])}"


def lead_list(values):
    return f"{values[0]:+.3f} {span(*values[1:])}"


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

LEAD = lead(h28["rows"]["caption"]["minus_B3_behaviour"])
R2 = lead(round2["rows"]["caption"]["minus_B3_behaviour"])
NO_PED = lead(h28["without_unit"]["F2D_PedestriansOnRoad"])
OF = lead(order_free)
OF_ANIMALS = lead_list(check["order_free_minus_behaviour_without_unit"]["caption"]["F2D_Animals"])
TEST_POOL = "+0.038 [0.006, 0.077]"  # SimLingo test pool, comparison table; its groups are not on this machine

paper = prose("docs/mock-paper/neurips/main.tex")
POST_HOC = {int(n) for n in re.findall(r"\b(\d+) post hoc checks\b", paper)}

NUMBERS = [
    ("research/findings.md", f"the lead is {LEAD}, `not_shown`"),
    ("research/findings.md", f"descriptions (post hoc, plan locked first) gives {R2}"),
    ("research/findings.md", f"test pool's {TEST_POOL}"),
    ("research/findings.md", f"the lead barely moves ({NO_PED})"),
    ("research/findings.md", f"captions lead by {OF}, but not without the Animals unit ({OF_ANIMALS})"),
    ("research/findings.md", f"({orders['random_order'][0]:.3f} against {orders['as_ranked'][0]:.3f}; post hoc"),
    ("docs/STATUS.md", f"leads B3-behaviour by {LEAD}, and by {R2} with a second set of descriptions (post hoc,"),
    ("docs/STATUS.md", f"Without PedestriansOnRoad the lead is {NO_PED}"),
    ("docs/STATUS.md", f"the lead is {OF}, but {OF_ANIMALS} without the Animals unit"),
    ("docs/STATUS.md", f"could add more than {orders['best_order'] - orders['as_ranked'][0]:.2f}"),
    ("docs/research/comparison-table.md", f"B3-behaviour is {LEAD} on five fresh seeds, against {TEST_POOL} on SimLingo's test pool"),
    ("docs/research/comparison-table.md", f"0.169<br>{TEST_POOL}"),
    ("research/research-state.yaml", f"caption minus B3-behaviour {LEAD}"),
    ("research/research-state.yaml", f"second description round {R2}"),
    ("research/research-state.yaml", f"order-free {OF}"),
    ("poster/poster-v3.html", f"do not show the lead again: {LEAD.replace('-', '−')}."),
]

FACTS = {
    "H28 primary is not_shown and its interval includes 0": h28["result"] == "not_shown" and h28["rows"]["caption"]["minus_B3_behaviour"]["interval"][0] < 0,
    "round 2 is also not_shown": round2["result"] == "not_shown",
    "order-free lead clears 0, but not without Animals": order_free["interval"][0] > 0 and check["order_free_minus_behaviour_without_unit"]["caption"]["F2D_Animals"][1] < 0,
    "size minus random order includes 0 on the primary pool": orders["ranked_minus_random"][1] < 0 < orders["ranked_minus_random"][2],
    "the research page's H28 numbers equal the read files": (page["result"], page["routes"], lead_list(page["minusBehaviour"]), lead_list(page["secondRound"]))
    == (h28["result"], h28["routes"], LEAD, R2),
    "the NeurIPS mock gives one post hoc count": len(POST_HOC) == 1,
}
COUNT = POST_HOC.pop() if len(POST_HOC) == 1 else None


def rule_rows(path):
    """(name, passed) for each stale-statement rule on one file."""
    text = prose(path)
    said = sentences(text)
    about_captions = [s for s in said if "caption" in s.lower() or "finding 1" in s.lower()]
    rows = [
        ("no caption lead claimed on every model or everywhere",
         not [s for s in about_captions if re.search(r"(beats?|ranks above|stays ahead|ahead)\b[^.]*\b(on every model|on all three models|everywhere)\b(?! on UniAD)", s)]),
        ("captions not called a strong baseline", not [s for s in said if re.search(r"\bstrong\b[^.]*\bbaseline", s)]),
        ("a caption sentence about fresh seeds names SimLingo",
         not [s for s in about_captions if re.search(r"\bfresh (seeds|drives)\b", s) and "SimLingo" not in s]),
        ("the withdrawn ranking explanation is absent", not re.search(r"rank(s)? (them|their groups|the groups) badly|find the (types|groups) and rank", text)),
        ("the order-free lead is labelled post hoc", all("post hoc" in s.lower() for s in said if OF in s)),
        ("the second description round is labelled", all(re.search(r"post hoc|afterwards", s, re.I) for s in said if R2 in s)),
        (f"a present-tense post hoc count is {COUNT}", all(int(n) == COUNT for n in re.findall(r"post hoc count is (\d+)", text, re.I))),
    ]
    return rows


def exact_rows():
    """Stale statements that only an exact text can catch: (file, name, passed)."""
    status = prose("docs/STATUS.md")
    table = prose("docs/research/comparison-table.md")
    research = prose("dashboard/src/app/research/page.tsx")
    state = Path("research/research-state.yaml").read_text()
    main = prose("docs/mock-paper/main.tex")
    rows = [
        ("docs/STATUS.md", "no 'mock paper (r50), poster and research page carry this'", "the mock paper (r50), poster and research page carry this" not in status),
        ("docs/STATUS.md", "no 'then review r50 of the mock paper'", "then review r50 of the mock paper" not in status),
        ("docs/STATUS.md", "no 'review r49, 27 pages'", "review r49, 27 pages" not in status),
        ("docs/STATUS.md", f"states the post hoc count, {COUNT}", f"post hoc count is {COUNT}" in status.lower()),
        ("docs/STATUS.md", "the final-comparison task names H28", "decide what to present. H28 did not show" in status),
        ("research/findings.md", "no 'clears B3-behaviour on SimLingo, TF++, UniAD and pooled'", "clears B3-behaviour on SimLingo, TF++, UniAD and pooled" not in prose("research/findings.md")),
        ("docs/research/comparison-table.md", "names H28 beside the fresh-seed reports", "results/h28/report.md" in table),
        ("dashboard/src/app/research/page.tsx", "the timeline has H28's read", 'date: "2026-12-24"' in research),
        ("research/research-state.yaml", "F1's line gives its scope", "test pools" in next(line for line in state.splitlines() if "F1_caption" in line)),
        ("docs/mock-paper/main.tex", "names H28's fresh-seed result", "fresh SimLingo seeds" in main),
        ("docs/mock-paper/main.tex", "points to the NeurIPS mock for later results", "docs/mock-paper/neurips/" in main),
        ("docs/mock-paper/main.tex", "the timeline no longer lists Lane T as open", "Open & Lane T" not in main),
        ("dashboard/src/components/research/ThreeModelsClip.tsx", "the clip says the fresh seeds are not plotted",
         "fresh SimLingo seeds" in prose("dashboard/src/components/research/ThreeModelsClip.tsx")),
        ("research/research-state.yaml", "H28's order-free note gives the Animals caveat", OF_ANIMALS in next(line for line in state.splitlines() if "H28_" in line)),
    ]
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


results = [(f"{path}: {text}", " ".join(text.split()) in prose(path).replace("&apos;", "'")) for path, text in NUMBERS]
results = [("OWNED" if r[0].split(":")[0] in OWNED else "PROPOSED", *r) for r in results]
results += [("FACT", name, ok) for name, ok in FACTS.items()]
results += [("OWNED" if path in OWNED else "PROPOSED", f"{path}: {name}", ok) for path in OWNED + PROPOSED for name, ok in rule_rows(path)]
results += [("OWNED" if path in OWNED else "PROPOSED", f"{path}: {name}", ok) for path, name, ok in exact_rows()]

for kind, name, ok in results:
    word = "ok  " if ok else ("OPEN" if kind == "PROPOSED" else "FAIL")
    print(word, f"[{kind.lower()}]", name)
failed = sum(not ok for kind, _, ok in results if kind != "PROPOSED") + bool(r10.returncode)
still_open = sum(not ok for kind, _, ok in results if kind == "PROPOSED")
print(f"{len(results)} checks: {failed} failed in owned files and facts, {still_open} open in proposed files")
sys.exit(bool(failed))
