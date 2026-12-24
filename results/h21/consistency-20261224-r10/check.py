"""Compare each fresh-seed number printed outside the mock paper with its result file.

Run from the repository root: python results/h21/consistency-20261224-r10/check.py
Each row is (file, exact printed text, values rebuilt from the result files). The text must be in the file, and the
template filled with the rebuilt values must equal it.
"""
import json
import re
import sys
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text())


b = load("results/h27b/results.json")
check = load("results/h21/h27b-check-20261224/results.json")
pca = load("results/h21/h27b-pca-solver/results.json")
a = load("results/h27/read.json")
three = load("results/h27/read3.json")
reliance = load("results/h21/unit-reliance/results.json")["pools"]["30+31"]  # D45, added after round 10
page = load("dashboard/src/data/transfer.json")["secondFreshSeeds"]

pool = b["pools"]["s30-31"]
primary = pool["primary"]
m23 = primary["ratios"]["m23"]
lead = pool["job_read"]["m23"]["minus_B3_behaviour"]
recount = check["points"]["30+31"]
without = recount["rows"]["m23"]["ratio_without_unit"]["F2D_PedestriansOnRoad"]
gap = check["paired_differences"]["refit | 30+31 minus 27+28 | m23 | primary"]
a40 = load("results/h27b/read-s27-31a40.json")["ratios"]["m23"]
a5000 = load("results/h27b/read-s28-30a5k.json")["ratios"]["m23"]
lost = {seed: row["lost"] for seed, row in b["per_seed"].items()}


without_d45 = reliance["rows"]["m23"]["without"]["F2D_PedestriansOnRoad"]


def span(low, high, digits):
    return f"[{low:.{digits}f}, {high:.{digits}f}]"


R = f"{b['m23_ratio']:.2f}"
R_SPAN = span(*m23["interval"], 2)
LEAD = f"{lead['delta']:+.3f} {span(*lead['interval'], 3)}"
H27 = f"{a['ratios']['m23']:.2f}"

ROWS = [
    ("docs/STATUS.md", f"scores {R} times the random floor (bar 1.7; {primary['routes']} routes, {len(primary['primary_units'])} units)"),
    ("docs/STATUS.md", f"still not shown to beat behaviour there ({LEAD})"),
    ("docs/STATUS.md", f"R's 95% interval is {R_SPAN}"),
    ("docs/STATUS.md", f"m23 falls from {R} to {without_d45:.2f} on seeds 30 + 31"),
    ("docs/STATUS.md", f"{primary['routes']} of 400 routes scored; seed 30 lost {lost['30']} and seed 31 lost {lost['31']}"),
    ("research/findings.md", f"its floor ratio is {R} (bar"),
    ("research/findings.md", f"{R_SPAN}, which the rule does not use"),
    ("research/findings.md", f"{R} to {without_d45:.2f} on 30 + 31 ({without:.2f} in the recount)"),
    ("research/findings.md", f"the pairs is {gap['point']:+.2f} [0.04, 1.25]"),
    ("research/findings.md", f"B3-behaviour there includes 0 ({LEAD})"),
    ("research/findings.md", f"m23 is {a5000:.2f} on the A5000 pair 28 + 30 and {a40:.2f} on the A40 pair 27 + 31"),
    ("research/findings.md", f"{lost['30'] + lost['31']} of the 400 routes were lost"),
    ("research/research-state.yaml", f"high (m23 ratio {R} {R_SPAN} on seeds 30 + 31"),
    ("research/research-state.yaml", f"{without:.2f} without PedestriansOnRoad (post hoc); not shown to beat B3-behaviour, {LEAD}"),
    ("research/research-state.yaml", f"no_conclusion (m23 ratio {H27})"),
    ("results/h21/consistency-20261224-r10/STATUS-proposal.md", f"Seeds 27 + 28 (H27): {H27} times random groups"),
    ("results/h21/consistency-20261224-r10/STATUS-proposal.md", f"{R} {R_SPAN}, `{b['result']}`"),
    ("results/h21/consistency-20261224-r10/STATUS-proposal.md", f"without that type it is {without:.2f}"),
    ("results/h21/consistency-20261224-r10/progress-yaml.patch", f"m23 reads high, {R} times random groups"),
    ("results/h21/consistency-20261224-r10/progress-yaml.patch", f"m23 scores {without:.2f}"),
]

FACTS = {
    "decision is high, and 1.7 <= R": b["result"] == "high" and b["m23_ratio"] >= 1.7,
    "the bar is on the point: the interval holds 1.2 and 1.7": m23["interval"][0] < 1.2 and m23["interval"][1] > 1.7,
    "H27's own decision is no_conclusion": a["result"] == "no_conclusion",
    "m23's lead over behaviour includes 0 on seeds 30 + 31": lead["interval"][0] < 0 < lead["interval"][1],
    "report's paired gap ends [0.036, 1.249] print as [0.04, 1.25]": span(*gap["interval"], 2) == "[0.04, 1.25]",
    "six PCA arms give one m23 ratio": len({round(arm["m23"]["ratio"]["point"], 9) for arm in pca["arms"].values()}) == 1,
    "every PCA arm keeps m23's ten groups": all(arm["m23"]["stored_axes_kept"] == 10 for arm in pca["arms"].values()),
    "D44's own floor stream gives 1.20 without the unit": f"{pca['arms']['exact']['m23']['ratio_without_carrier']:.2f}" == "1.20",
    "three-seed m23 is 2.78": f"{three['ratios']['m23']:.2f}" == "2.78",
    "page: ratio": f"{page['m23']['ratio']:.2f}" == R,
    "page: interval": span(*page["m23"]["interval"], 2) == R_SPAN,
    "page: lead": f"{page['m23']['minusBehaviour'][0]:+.3f} {span(*page['m23']['minusBehaviour'][1:], 3)}" == LEAD,
    "page: routes, failing routes, ratio without the unit": (page["routes"], page["withoutCarrier"]["failingRoutes"], f"{page['withoutCarrier']['ratio']:.2f}")
    == (primary["routes"], recount["counts"]["F2D_PedestriansOnRoad"][0], f"{without:.2f}"),
}

poster = re.sub(r"data:[^\"]+", "", Path("poster/poster-v3.html").read_text())
caption = next(line for line in poster.splitlines() if "On fresh SimLingo seeds" in line)
FACTS["poster v3's fresh-seed sentence holds no digit but m23"] = not re.search(r"\d", caption.split("On fresh")[1].replace("m23", "").replace("</div>", ""))

flat = {path: " ".join(Path(path).read_text().replace("**", "").split()) for path, _ in ROWS}
results = [(f"{path}: {text}", " ".join(text.split()) in flat[path]) for path, text in ROWS] + list(FACTS.items())
for name, ok in results:
    print("ok  " if ok else "FAIL", name)
failed = sum(not ok for _, ok in results)
print(f"{len(results)} checks, {failed} failed")
sys.exit(bool(failed))
