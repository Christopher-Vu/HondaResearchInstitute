"""Consistency round 16: one deliberate wrong edit per new row of check.py, each on a fresh scratch tree.

python mutate.py <repo> <scratch>   # scratch = git archive of the branch, results/savio linked in
Each case names the rows that must fail (FAIL, or OPEN for a proposed file); any other row that fails is printed too.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO, SCRATCH = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
CHECK = SCRATCH / "results/h21/consistency-20261225-r16/check.py"
STATUS, FINDINGS, BROKE = "docs/STATUS.md", "research/findings.md", "docs/WHAT_BROKE.md"
D50R, D45R, MOCK = "results/h21/d50-h28-pair-influence/report.md", "results/h21/unit-reliance/report.md", "docs/mock-paper/neurips/main.tex"
D51J = "results/h21/d51-h28-pair-collapsed/results.json"
R43J, R43C, R43R = "results/h21/code-audit-20261225-r43/score.json", "results/h21/code-audit-20261225-r43/compare.txt", "results/h21/code-audit-20261225-r43.md"
F5T, RELJ, R41 = "results/h21/factcheck-mock-20261225/claims.tsv", "results/h21/unit-reliance/results.json", "results/h21/cite-audit-neurips-20261225-r41.md"
STATE = "research/research-state.yaml"


def text(path, old, new):
    return ("text", path, old, new)


def edit_json(path, change):
    return ("json", path, change)


def set_in(keys, value):
    def change(data):
        node = data
        for key in keys[:-1]:
            node = node[key]
        node[keys[-1]] = value
    return change


def flip_one_verdict(path):
    lines = path.read_text().splitlines(keepends=True)
    index = next(i for i, line in enumerate(lines) if line.split("\t")[8] == "S")
    cells = lines[index].split("\t")
    cells[8] = "W"
    lines[index] = "\t".join(cells)
    path.write_text("".join(lines))


CASES = [
    # NUMBERS rows: D51 in findings.md and STATUS.md
    ("D51 pair lead printed +0.022 (its proposal's rounding)", [text(FINDINGS, "is +0.021 [-0.049, 0.072] (+0.021", "is +0.022 [-0.049, 0.072] (+0.021")],
     ["research/findings.md: the five-seed lead over B3-behaviour is"]),
    ("D51 B3-infraction pair end 0.041", [text(FINDINGS, "+0.004 [-0.030, 0.042]", "+0.004 [-0.030, 0.041]")],
     ["research/findings.md: caption minus B3-infraction, which moves from"]),
    ("D51 FullyBlocked term -0.008 in findings", [text(FINDINGS, "caption row (term +0.014 to -0.009)", "caption row (term +0.014 to -0.008)")],
     ["research/findings.md: caption row (term"]),
    ("D51 CustomObstacles term +0.044", [text(FINDINGS, "the whole lead (+0.043)", "the whole lead (+0.044)")],
     ["research/findings.md: CustomObstacles carries more than the whole lead"]),
    ("D51 majority lead +0.004", [text(FINDINGS, "Under the majority rule the lead is +0.005", "Under the majority rule the lead is +0.004")],
     ["research/findings.md: Under the majority rule the lead is"]),
    ("D51 STATUS route lead end 0.063", [text(STATUS, "+0.021 [-0.049, 0.072] (+0.021 [-0.027, 0.062]\nby route)", "+0.021 [-0.049, 0.072] (+0.021 [-0.027, 0.063]\nby route)")],
     ["docs/STATUS.md: Under the any-copy rule the lead over B3-behaviour is"]),
    ("D51 STATUS B3-infraction +0.003", [text(STATUS, "which moves from -0.0002 to\n+0.004.", "which moves from -0.0002 to\n+0.003.")],
     ["docs/STATUS.md: caption minus B3-infraction, which moves from"]),
    ("D51 STATUS FullyBlocked term +0.013", [text(STATUS, "caption row (term +0.014 to -0.009)", "caption row (term +0.013 to -0.009)")],
     ["docs/STATUS.md: against the caption row (term"]),
    # NUMBERS rows: code audit r43
    ("r43 STATUS 1,571 numbers", [text(STATUS, "recounts all 1,570 numbers", "recounts all 1,571 numbers")], ["docs/STATUS.md: recounts all 1,570 numbers"]),
    ("r43 STATUS 81 sets", [text(STATUS, "80 of 677,040 sets do it", "81 of 677,040 sets do it")], ["docs/STATUS.md: with four pairs removed,"]),
    ("r43 D50 report 81 sets", [text(D50R, "(80 of 677,040 sets)", "(81 of 677,040 sets)")], [f"{D50R}: only `f2d-31` and `f2d-32` of FullyBlocked gone"]),
    ("r43 D50 report literal shift +0.0148", [text(D50R, "would be +0.0149, not +0.0073", "would be +0.0148, not +0.0073")], [f"{D50R}: `f2d-30`'s restrict shift would be"]),
    ("r43 D50 report literal greedy set f2d-21", [text(D50R, "and `f2d-12` (-0.0029)", "and `f2d-21` (-0.0029)")], [f"{D50R}: restrict's greedy set would be"]),
    ("r43 D50 report kept-runs score 0.409", [text(D50R, "the\nscore rises to 0.408", "the\nscore rises to 0.409")], [f"{D50R}: with the full pool's two runs kept"]),
    ("r43 D50 report 140 sets of four", [text(D50R, "all 141 sets of four", "all 140 sets of four")], [f"{D50R}: (the lowest two leave"]),
    # NUMBERS rows: fact check F5, cite audit r41, F5's first fix
    ("F5 STATUS 424 supported", [text(STATUS, "423 are supported and 4 were wrong", "424 are supported and 4 were wrong")], ["docs/STATUS.md: of the 427 claims"]),
    ("r41 STATUS 4 supported", [text(STATUS, "5 are supported, and it\nchanged no file", "4 are supported, and it\nchanged no file")], ["docs/STATUS.md: of the 5 claims it checked"]),
    ("findings bound back to 'at most 0.27'", [text(FINDINGS, "falls by at most about 0.27.", "falls by at most 0.27.")],
     ["research/findings.md: The infraction log falls by at most about", "research/findings.md: no printed bound on the infraction log's fall"]),
    ("findings bound 0.26", [text(FINDINGS, "falls by at most about 0.27.", "falls by at most 0.26.")],
     ["research/findings.md: The infraction log falls by at most about", "research/findings.md: no printed bound on the infraction log's fall"]),
    ("D45 report fall 0.272", [text(D45R, "(0.271 on 27 + 29", "(0.272 on 27 + 29")], [f"{D45R}: infraction log falls by at most about"]),
    ("D45 report bound back to 'at most 0.27'", [text(D45R, "falls by at most about 0.27 (", "falls by at most 0.27 (")],
     [f"{D45R}: infraction log falls by at most about", f"{D45R}: no printed bound"]),
    # FACT rows: D51
    ("D51 label without post hoc", [edit_json(D51J, set_in(["label"], "descriptive; cannot change H28's locked not_shown"))], ["D51 is labelled post hoc"]),
    ("D51 gate lead difference 0.01", [edit_json(D51J, set_in(["gate", "lead_difference"], 0.01))], ["D51 is labelled post hoc"]),
    ("D51 route lead not H28's", [edit_json(D51J, set_in(["readings", "any/rank_averaged", "contrasts", "B3_behaviour", "route", 0], 0.025))],
     ["D51: its route-level lead is H28's", "research/findings.md: the five-seed lead over", "docs/STATUS.md: Under the any-copy rule"]),
    ("D51 headline position kept", [edit_json(D51J, set_in(["answer", "headline"], "position kept"))], ["D51: the headline 'sign flips'"]),
    ("D51 B3-infraction move 0.3 h", [edit_json(D51J, set_in(["readings", "any/rank_averaged", "contrasts", "B3_infraction", "size_over_h"], 0.3))],
     ["D51: B3-infraction's sign flip is a move"]),
    ("D51 m23 pair interval below 0", [edit_json(D51J, set_in(["readings", "any/rank_averaged", "contrasts", "m23", "pair", 3], "below 0"))],
     ["D51: all six intervals of the primary cell include 0"]),
    ("D51 FullyBlocked pair term +0.001", [edit_json(D51J, set_in(["cells", "any", "rank_averaged", "contrasts", "B3_behaviour", "unit_terms", "F2D_FullyBlocked"], 0.001))],
     ["D51: FullyBlocked's term turns against", "research/findings.md: caption row (term", "docs/STATUS.md: against the caption row (term"]),
    ("D51 f2d-30 group Jaccard 0.2", [edit_json(D51J, set_in(["focus_groups", "F2D_FullyBlocked", "any", "rows", "B3_behaviour", 0, 3], [1, 0.2]))],
     ["D51: B3-behaviour's fourth group is the one route of f2d-30"]),
    ("D51 merged top-10 above 0", [edit_json(D51J, set_in(["readings", "merged/top10", "contrasts", "B3_behaviour", "pair", 3], "above 0"))],
     ["D51: the top-10 lead stays above 0"]),
    ("D51 pair lead 0.02152", [edit_json(D51J, set_in(["readings", "any/rank_averaged", "contrasts", "B3_behaviour", "pair", 0], 0.02152))],
     ["D51: the pair-level lead rounds to +0.021", "research/findings.md: the five-seed lead over", "docs/STATUS.md: Under the any-copy rule"]),
    # FACT rows: code audit r43
    ("r43 compare largest difference 8.882e-12", [text(R43C, "numbers compared 1570, largest difference 8.882e-16", "numbers compared 1570, largest difference 8.882e-12")],
     ["r43: every number of D50's results.json", "docs/STATUS.md: recounts all 1,570 numbers"]),
    ("r43 a two-pair set to 0", [edit_json(R43J, set_in(["exhaustive", "keep", "2", "at_or_below_zero"], 1))], ["r43: greedy's three pairs are the only set"]),
    ("r43 a four-pair set without f2d-31 and f2d-32", [edit_json(R43J, set_in(["exhaustive", "keep", "4", "with_f2d31_and_f2d32"], 140))],
     ["r43: every set of four that takes the lead to 0"]),
    ("r43 literal top pair f2d-32", [edit_json(R43J, set_in(["restrict_literal", "Q_b", "top_pair"], "f2d-32"))], ["r43: under the protocol's literal restrict wording"]),
    ("r43 compare three claims failing", [text(R43C, "claims checked 181, failing 2", "claims checked 181, failing 3")], ["r43: every count in its report of D50 claims"]),
    ("r43 report 180 of 181", [text(R43R, "- **179 of 181 checked claims in", "- **180 of 181 checked claims in")], ["r43: every count in its report of D50 claims"]),
    # FACT rows: fact check F5
    ("F5 one S row turned W", [("call", F5T, flip_one_verdict)], ["F5: claims.tsv's verdicts give its report's Total row", "docs/STATUS.md: of the 427 claims"]),
    ("F5 fall below 0.27", [edit_json(RELJ, set_in(["pools", "27+29", "rows", "B3_infraction", "without", "F2D_PedestriansOnRoad"], 1.81))],
     ["F5: the infraction log's largest fall", f"{D45R}: infraction log falls by at most about"]),
    ("F5 fix reverted in the mock", [text(MOCK, "loses at most about 0.27", "loses at most 0.27")],
     ["F5: its four fixes are in the mock", "F5: the mock's infraction-log bound"]),
    ("F5 checklist fix reverted in the mock", [text(MOCK, "states no asset's licence", "states no licence")], ["F5: its four fixes are in the mock"]),
    # FACT rows: review r56 and cite audit r41
    ("r56 five hold the lead up", [text(MOCK, "six hold the lead up and four hold it down", "five hold the lead up and four hold it down")], ["r56 360: the mock prints D50's sentence"]),
    ("r56 seven of twelve", [text(MOCK, "above 0 in six of twelve bootstrap seeds", "above 0 in seven of twelve bootstrap seeds")], ["r56 361: the mock's P2 FullyBlocked clause"]),
    ("r56 pool scope dropped", [text(MOCK, "On the primary pool, leaving out one seed moves", "Leaving out one seed moves")], ["r56 362: the mock scopes"]),
    ("r41 a wrong row", [text(R41, "**5 supported, 0 unsupported, 0 wrong.**", "**4 supported, 0 unsupported, 1 wrong.**")],
     ["cite audit r41: no claim row is wrong or unsupported", "docs/STATUS.md: of the 5 claims it checked"]),
    # exact rows
    ("STATUS D51 not landed", [text(STATUS, "b528a6a7) has landed (below) and is not yet", "b528a6a7) is here (below) and is not yet")],
     ["docs/STATUS.md: the Next paragraph names D51 as landed"]),
    ("STATUS F5 not landed", [text(STATUS, "3de363be) has landed: of the 427", "3de363be) is done: of the 427")], ["docs/STATUS.md: the Next paragraph names fact check F5 as landed"]),
    ("STATUS r41 report path dropped", [text(STATUS, "(`results/h21/cite-audit-neurips-20261225-r41.md`, d60aa347) has landed", "(d60aa347) has landed")],
     ["docs/STATUS.md: names the reports of review r56"]),
    ("STATUS D50 paragraph without r56", [text(STATUS, "Review r56 printed it in the mock paper's Appendix E.", "It is in the mock.")],
     ["docs/STATUS.md: the D50 paragraph says review r56"]),
    ("findings r43 report path dropped", [text(FINDINGS, "code audit r43, `results/h21/code-audit-20261225-r43.md`; review r56", "code audit r43; review r56")],
     ["research/findings.md: item 1 cites the reports of D51 and code audit r43"]),
    ("findings D50 line names r55", [text(FINDINGS, "review r56 put it in the NeurIPS mock paper", "review r55 put it in the NeurIPS mock paper")],
     ["research/findings.md: D50's line says code audit r43 recounted it"]),
    ("findings D50 line without the exhaustive search", [text(FINDINGS, "by code audit r43's exhaustive search", "by greedy search")],
     ["research/findings.md: D50's line names code audit r43's exhaustive search"]),
    ("findings D51 headline without 'only'", [text(FINDINGS, '"sign flips", comes only from', '"sign flips", comes from')],
     ["research/findings.md: D51's headline is said to come only"]),
    ("findings D51 line without post hoc", [text(FINDINGS, "Post hoc and descriptive (D51,", "Descriptive (D51,")], ["research/findings.md: every sentence naming D51 says post hoc"]),
    ("findings D51 count from 49 to 50", [text(FINDINGS, "the post hoc count from 50 to 51", "the post hoc count from 49 to 50")],
     ["research/findings.md: a count that D51 adds to is the mock's 50"]),
    ("STATUS D51 said to be in the mock", [text(STATUS, "and is not yet in the mock paper, where it would\nraise the post hoc count from 50 to 51.", "and is in the mock paper.")],
     ["docs/STATUS.md: says D51 is not yet in the mock"]),
    ("D50 report item 1 reverted", [text(D50R, "Among all sets of up to three scenarios, the lead turns negative only when three of\nFullyBlocked's four are gone (an exhaustive search, code audit r43), and then mostly because one of B3-behaviour's\none-route groups holds one of the two routes that remain. With four scenarios removed it can also turn negative with\nonly `f2d-31` and `f2d-32` of FullyBlocked gone (80 of 677,040 sets), but every set of four that turns it negative\nincludes both.",
                                         "The lead turns negative only when three of FullyBlocked's four\nscenarios are gone, and then mostly because one of B3-behaviour's one-route groups matches the two routes that\nremain.")],
     [f"{D50R}: r43 item 1: the unscoped", f"{D50R}: r43 item 1: 'matches the two routes", f"{D50R}: r43 item 1: the sentence is scoped", f"{D50R}: only `f2d-31` and `f2d-32`"]),
    ("D50 report 'matches the two routes' back", [text(D50R, "holds one of the two routes that remain", "matches the two routes that remain")], [f"{D50R}: r43 item 1: 'matches the two routes"]),
    ("D50 report scope without the search", [text(D50R, "(an exhaustive search, code audit r43)", "(code audit r43)")], [f"{D50R}: r43 item 1: the sentence is scoped"]),
    ("D50 report item 2 reverted", [text(D50R, "In the one case that matters here, `f2d-30`, the scorer skips a copy (group 2\n  then equals group 3) and keeps the emptied group 4. Under the protocol's literal wording group 4 would be skipped\n  too: `f2d-30`'s restrict shift would be +0.0149, not +0.0073, it would be restrict's top pair, and restrict's\n  greedy set would be `f2d-30`, `f2d-32` and `f2d-12` (-0.0029). The size class stays 3, but the protocol's\n  agreement test would then read \"differ\" (code audit r43, measured).",
                                         "The one case that matters here, `f2d-30`, is a skipped copy, not a skipped\n  empty group.")],
     [f"{D50R}: r43 item 2", f"{D50R}: `f2d-30`'s restrict shift", f"{D50R}: restrict's greedy set"]),
    ("D50 report item 3 reverted", [text(D50R, "- **Greedy is not exhaustive,** but code audit r43 searched every set of up to four pairs with a failing route. No\n  set of one or two pairs turns the lead negative (the lowest two leave +0.0054), greedy's three pairs are the only\n  set of three that does, and all 141 sets of four that do include `f2d-31` and `f2d-32`.",
                                         "- **Greedy is not exhaustive.** A set of 2 pairs that turns the lead negative was not searched for. The best 2 that\n  greedy found leave +0.0054. Either way the description would be \"a few pairs\".")],
     [f"{D50R}: r43 item 3", f"{D50R}: (the lowest two leave"]),
    ("D50 report item 4 unnamed split", [text(D50R, "These per-unit scores\nare D46's median-run split", "The per-unit scores\nare D46's median-run split")], [f"{D50R}: r43 item 4"]),
    ("WHAT_BROKE D51 entry retitled", [text(BROKE, "fixed headline read \"sign flips\" from a contrast", "headline read \"sign flips\" for a contrast")],
     ["docs/WHAT_BROKE.md: the post hoc D51's entry"]),
    ("WHAT_BROKE r43 entry retitled", [text(BROKE, "said the restrict wording did not matter", "had two loose sentences")], ["docs/WHAT_BROKE.md: code audit r43's entry"]),
    ("WHAT_BROKE F5 entry without its lesson", [text(BROKE, " Judge an inequality on the unrounded value.", "")], ["docs/WHAT_BROKE.md: fact check F5's entry"]),
    ("WHAT_BROKE D51 entry without a post hoc label", [text(BROKE, "## 2026-12-25 — The post hoc D51's fixed headline", "## 2026-12-25 — D51's fixed headline"),
                                                        text(BROKE, "Expected: the post hoc D51's fixed headline", "Expected: D51's fixed headline"),
                                                        text(BROKE, "the group that the post hoc D50 found", "the group that D50 found")],
     ["docs/WHAT_BROKE.md: every entry naming D51 says post hoc", "docs/WHAT_BROKE.md: every entry naming D50 says post hoc"]),
    # proposed row, on the tree with proposals.patch applied
    ("research-state H28 note names r42 for D50 (patch applied)", [("patch",), text(STATE, "D50, post hoc (recounted by code audit r43)", "D50, post hoc (recounted by code audit r42)")],
     ["research/research-state.yaml: H28's note names D51 and code audit r43"]),
]


def apply(step):
    if step[0] == "patch":
        subprocess.run(["git", "apply", str(REPO / "results/h21/consistency-20261225-r16/proposals.patch")], cwd=SCRATCH, check=True)
        return
    path = SCRATCH / step[1]
    if step[0] == "text":
        body = path.read_text()
        assert body.count(step[2]) == 1, (step[1], step[2][:60], body.count(step[2]))
        path.write_text(body.replace(step[2], step[3]))
    elif step[0] == "json":
        data = json.loads(path.read_text())
        step[2](data)
        path.write_text(json.dumps(data))
    else:
        step[2](path)


import os

PRISTINE = SCRATCH.with_name(SCRATCH.name + "-pristine")
PATCHED = [line.split(" b/")[1] for line in (REPO / "results/h21/consistency-20261225-r16/proposals.patch").read_text().splitlines()
           if line.startswith("diff --git ")]
ENV = {**os.environ, "PYTHONPATH": "src"}


def run():
    out = subprocess.run([sys.executable, str(CHECK)], cwd=SCRATCH, capture_output=True, text=True, env=ENV).stdout
    return [line for line in out.splitlines() if line.startswith(("FAIL", "OPEN"))], out.splitlines()[-1]


BASE, BASE_LAST = run()
print("pristine:", BASE_LAST)
caught = 0
for name, steps, expected in CASES:
    touched = [rel for step in steps for rel in (PATCHED if step[0] == "patch" else [step[1]])]
    for step in steps:
        apply(step)
    bad, _ = run()
    new_bad = [line for line in bad if line not in BASE] if steps[0][0] != "patch" else bad
    for rel in touched:
        shutil.copyfile(PRISTINE / rel, SCRATCH / rel)
    hit = all(any(want in line for line in new_bad) for want in expected)
    extra = [line for line in new_bad if not any(want in line for want in expected)]
    caught += hit
    print(("caught " if hit else "MISSED ") + name + f" ({len(new_bad)} rows)" + ("; also: " + " | ".join(extra) if extra else ""))
    if not hit:
        print("  expected:", expected)
        print("  got:", new_bad)
after, after_last = run()
print(f"{caught} of {len(CASES)} edits caught; scratch restored: {after == BASE}")
