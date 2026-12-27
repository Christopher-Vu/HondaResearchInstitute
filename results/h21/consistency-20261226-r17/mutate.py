"""Consistency round 17: one deliberate wrong edit per new row of check.py (rounds 16 and 17), each on a fresh scratch tree.
Text edits match across line breaks (any run of whitespace), so a rewrap does not break a case; each must match once.

python mutate.py <repo> <scratch>   # scratch = git archive of the branch, results/savio linked in
Each case names the rows that must fail (FAIL, or OPEN for a proposed file); any other row that fails is printed too.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO, SCRATCH = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
CHECK = SCRATCH / "results/h21/consistency-20261226-r17/check.py"
STATUS, FINDINGS, BROKE = "docs/STATUS.md", "research/findings.md", "docs/WHAT_BROKE.md"
D50R, D45R, MOCK = "results/h21/d50-h28-pair-influence/report.md", "results/h21/unit-reliance/report.md", "docs/mock-paper/neurips/main.tex"
D51J = "results/h21/d51-h28-pair-collapsed/results.json"
R43J, R43C, R43R = "results/h21/code-audit-20261225-r43/score.json", "results/h21/code-audit-20261225-r43/compare.txt", "results/h21/code-audit-20261225-r43.md"
F5T, RELJ, R41 = "results/h21/factcheck-mock-20261225/claims.tsv", "results/h21/unit-reliance/results.json", "results/h21/cite-audit-neurips-20261225-r41.md"
STATE = "research/research-state.yaml"
D51R, D52J, R44J = "results/h21/d51-h28-pair-collapsed/report.md", "results/h21/d52-h28-seed-count/results.json", "results/h21/code-audit-20261225-r44/score.json"
D52R = "results/h21/d52-h28-seed-count/report.md"
R45J, R45C, R45R = "results/h21/code-audit-20261225-r45/score.json", "results/h21/code-audit-20261225-r45/compare.txt", "results/h21/code-audit-20261225-r45.md"
R44C, R44R, R42 = "results/h21/code-audit-20261225-r44/compare.txt", "results/h21/code-audit-20261225-r44.md", "results/h21/cite-audit-neurips-20261225-r42.md"
D53J, D53R = "results/h21/d53-h28-run-count/results.json", "results/h21/d53-h28-run-count/report.md"
R46C, R46R = "results/h21/code-audit-20261226-r46/compare.txt", "results/h21/code-audit-20261226-r46.md"
F6T, F7T, M1L = "results/h21/factcheck-f6/claims.tsv", "results/h21/factcheck-mock-20261226-f7/claims.tsv", "results/h21/m1-h28-posthoc-chain/ledger.md"
CITE44 = "results/h21/cite-audit-20261226-r44.md"
D54J, R47L, CITE45 = "results/h21/d54-h28-size-null/results.json", "results/h21/code-audit-20261226-r47/ledger.tsv", "results/h21/cite-audit-20261226-r45.md"
TABLE = "docs/research/comparison-table.md"
D54R, R48C, R48R = "results/h21/d54-h28-size-null/report.md", "results/h21/code-audit-20261226-r48/compare.txt", "results/h21/code-audit-20261226-r48.md"
R62, CITE47, R49R, R49C = "results/h21/review-20261226-r62.md", "results/h21/cite-audit-20261226-r47.md", "results/h21/code-audit-20261226-r49.md", "results/h21/code-audit-20261226-r49/compare.txt"
D55R, D56J = "results/h21/d55-h28-rival-size-null/report.md", "results/h21/d56-h21b-size-null/results.json"
D55J, CITE46, R61 = "results/h21/d55-h28-rival-size-null/results.json", "results/h21/cite-audit-20261226-r46.md", "results/h21/review-20261226-r61.md"
T3R, T3P = "results/h21/test-health-20261226-t3/report.md", "results/h21/test-health-20261226-t3/protocol_pairs.json"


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


def flip_verdict(path):
    """Turn the first S row into W, finding the verdict column by its header (F6's and F7's tables differ in width)."""
    lines = path.read_text().splitlines(keepends=True)
    column = lines[0].rstrip("\n").split("\t").index("verdict")
    index = next(i for i, line in enumerate(lines) if i and line.split("\t")[column] == "S")
    cells = lines[index].split("\t")
    cells[column] = "W"
    lines[index] = "\t".join(cells)
    path.write_text("".join(lines))


def ledger_cell(row_id, column, value):
    """Set one cell of code audit r47's ledger, finding the column by its header."""
    def change(path):
        lines = path.read_text().splitlines(keepends=True)
        index = lines[0].rstrip("\n").split("\t").index(column)
        row = next(i for i, line in enumerate(lines) if line.split("\t")[0] == row_id)
        cells = lines[row].split("\t")
        cells[index] = value
        lines[row] = "\t".join(cells)
        path.write_text("".join(lines))
    return change


def subset_word(word):
    return set_in(["subsets", "rank_averaged", "0", "minus", "B3_behaviour", "word"], word)


CASES = [
    # NUMBERS rows: D51 in findings.md and STATUS.md
    ("D51 pair lead printed +0.022 (its proposal's rounding)", [text(FINDINGS, "is +0.021 [-0.049, 0.072], as at route level", "is +0.022 [-0.049, 0.072], as at route level")],
     ["research/findings.md: the five-seed lead over B3-behaviour is"]),
    ("D51 B3-infraction pair end 0.041", [text(FINDINGS, "+0.004 [-0.030, 0.042]", "+0.004 [-0.030, 0.041]")],
     ["research/findings.md: caption minus B3-infraction, which moves from"]),
    ("D51 FullyBlocked term -0.008 in findings", [text(FINDINGS, "caption row (term +0.014 to -0.009)", "caption row (term +0.014 to -0.008)")],
     ["research/findings.md: caption row (term"]),
    ("D51 CustomObstacles term +0.044", [text(FINDINGS, "term (+0.043) is more than the whole lead", "term (+0.044) is more than the whole lead")],
     ["research/findings.md: CustomObstacles' term ("]),
    ("D51 majority lead +0.004", [text(FINDINGS, "Under the majority rule the lead is +0.005", "Under the majority rule the lead is +0.004")],
     ["research/findings.md: Under the majority rule the lead is"]),
    ("D51 STATUS route lead end 0.063", [text(STATUS, "+0.021 [-0.049, 0.072] (+0.021 [-0.027, 0.062] by route)", "+0.021 [-0.049, 0.072] (+0.021 [-0.027, 0.063] by route)")],
     ["docs/STATUS.md: Under the any-copy rule the lead over B3-behaviour is"]),
    ("D51 STATUS B3-infraction +0.003", [text(STATUS, "which moves from -0.0002 to +0.004.", "which moves from -0.0002 to +0.003.")],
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
    ("r41 STATUS 4 supported", [text(STATUS, "5 are supported, and it changed no file; Jaccard 1912", "4 are supported, and it changed no file; Jaccard 1912")],
     ["changed no file; Jaccard"]),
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
     ["D51: its route-level lead is H28's", "research/findings.md: the five-seed lead over", "docs/STATUS.md: Under the any-copy rule",
      f"{D51R}: five-seed lead over", f"{D51R}: The caption row leads B3-behaviour by", "r44: D51's unit terms change by +0.0007"]),
    ("D51 headline position kept", [edit_json(D51J, set_in(["answer", "headline"], "position kept"))], ["D51: the headline 'sign flips'"]),
    ("D51 B3-infraction move 0.3 h", [edit_json(D51J, set_in(["readings", "any/rank_averaged", "contrasts", "B3_infraction", "size_over_h"], 0.3))],
     ["D51: B3-infraction's sign flip is a move"]),
    ("D51 m23 pair interval below 0", [edit_json(D51J, set_in(["readings", "any/rank_averaged", "contrasts", "m23", "pair", 3], "below 0"))],
     ["D51: all six intervals of the primary cell include 0"]),
    ("D51 FullyBlocked pair term +0.001", [edit_json(D51J, set_in(["cells", "any", "rank_averaged", "contrasts", "B3_behaviour", "unit_terms", "F2D_FullyBlocked"], 0.001))],
     ["D51: FullyBlocked's term turns against", "research/findings.md: caption row (term", "docs/STATUS.md: against the caption row (term",
      "r44: D51's unit terms change by +0.0007", "docs/STATUS.md: offsets ", f"{D51R}: offsets about 70%"]),
    ("D51 f2d-30 group Jaccard 0.2", [edit_json(D51J, set_in(["focus_groups", "F2D_FullyBlocked", "any", "rows", "B3_behaviour", 0, 3], [1, 0.2]))],
     ["D51: B3-behaviour's fourth group is the one route of f2d-30"]),
    ("D51 merged top-10 above 0", [edit_json(D51J, set_in(["readings", "merged/top10", "contrasts", "B3_behaviour", "pair", 3], "above 0"))],
     ["D51: the top-10 lead stays above 0"]),
    ("D51 pair lead 0.02152", [edit_json(D51J, set_in(["readings", "any/rank_averaged", "contrasts", "B3_behaviour", "pair", 0], 0.02152))],
     ["D51: the pair-level lead rounds to +0.021", "research/findings.md: the five-seed lead over", "docs/STATUS.md: Under the any-copy rule",
      "docs/STATUS.md: Of 603 checks", f"{D51R}: five-seed lead over", f"{D51R}: then carries more",
      f"{D51R}: leaves the primary lead at", "r57 363", "r44: D51's unit terms change by +0.0007"]),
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
    ("STATUS D51 not landed", [text(STATUS, "b528a6a7) has landed (below). Code audit r44", "b528a6a7) is here (below). Code audit r44")],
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
    # round 16, after the merge: NUMBERS rows for code audit r44 (STATUS.md, D51's report), D52 and cite audit r42
    ("r44 STATUS 1,621 numbers", [text(STATUS, "recounts all 1,620 numbers", "recounts all 1,621 numbers")], ["docs/STATUS.md: recounts all 1,620 numbers of the post hoc D51"]),
    ("r44 STATUS 599 hold", [text(STATUS, "Of 603 checks on its report, 598 hold", "Of 603 checks on its report, 599 hold")], ["docs/STATUS.md: Of 603 checks"]),
    ("r44 STATUS 70% offset", [text(STATUS, "offsets 72% of FullyBlocked's", "offsets 70% of FullyBlocked's")], ["docs/STATUS.md: offsets "]),
    ("r44 STATUS kept-runs term +0.036", [text(STATUS, "the terms are +0.035 and -0.011", "the terms are +0.036 and -0.011")], ["docs/STATUS.md: (with the route level's runs"]),
    ("r44 D51 report +0.0165 against", [text(D51R, "(+0.0164 against -0.0227)", "(+0.0165 against -0.0227)")], [f"{D51R}: offsets about 70%"]),
    ("r44 D51 report Animals -0.0131", [text(D51R, "Animals moves the lead by -0.0132", "Animals moves the lead by -0.0131")], [f"{D51R}: Animals moves the lead by"]),
    ("r44 D51 report kept term +0.0355", [text(D51R, "CustomObstacles' term is +0.0354 and", "CustomObstacles' term is +0.0355 and")], [f"{D51R}: The two middle runs are runs"]),
    ("r44 D51 report rise 0.050", [text(D51R, "by 0.051 to 0.065", "by 0.050 to 0.065")], [f"{D51R}: On CustomObstacles runs 0 to 3 rise"]),
    ("r44 D51 report item 3 reverted", [text(D51R, "by +0.0208 at route level and by +0.0215 at pair level", "by +0.021 at route level and by +0.022 at pair level")],
     [f"{D51R}: The caption row leads B3-behaviour by", f"{D51R}: r44 item 3", f"{D51R}: r44 items 4, 6, 7"]),
    ("r44 D51 report item 4 reverted", [text(D51R, "(+0.043 of +0.021)", "(+0.043 of +0.022)")], [f"{D51R}: then carries more", f"{D51R}: r44 items 4, 6, 7"]),
    ("r44 D51 report findings line +0.022", [text(D51R, "is +0.021 [-0.049, 0.072], as at route level", "is +0.022 [-0.049, 0.072], as at route level")],
     [f"{D51R}: five-seed lead over", f"{D51R}: r44 items 4, 6, 7"]),
    ("r44 D51 report Appendix E +0.022", [text(D51R, "at $+0.021$ $[-0.049, 0.072]$", "at $+0.022$ $[-0.049, 0.072]$")], [f"{D51R}: leaves the primary lead at", f"{D51R}: r44 items 4, 6, 7"]),
    ("D52 findings mean +0.015", [text(FINDINGS, "Its mean per size is +0.014 to", "Its mean per size is +0.015 to")], ["research/findings.md: Its mean per size is"]),
    ("D52 findings dropped mean +0.010", [text(FINDINGS, "and +0.009 to +0.021 when such groups are dropped", "and +0.010 to +0.021 when such groups are dropped")],
     ["research/findings.md: Its mean per size is"]),
    ("D52 findings width 0.125", [text(FINDINGS, "(mean width 0.124 on one seed", "(mean width 0.125 on one seed")], ["research/findings.md: (mean width"]),
    ("D52 findings 30 subsets", [text(FINDINGS, "scored on all 31 subsets", "scored on all 30 subsets")], ["research/findings.md: scored on all 31 subsets"]),
    ("D52 findings m23 -0.047", [text(FINDINGS, "minus m23 near -0.048 at every", "minus m23 near -0.047 at every")], ["research/findings.md: minus m23 near"]),
    ("D52 STATUS mean +0.013", [text(STATUS, "Its mean per size runs from +0.014", "Its mean per size runs from +0.013")], ["docs/STATUS.md: Its mean per size runs from"]),
    ("D52 STATUS slope -0.18", [text(STATUS, "(log-log slope -0.19)", "(log-log slope -0.18)")], ["docs/STATUS.md: (log-log slope"]),
    ("r42 STATUS 4 supported", [text(STATUS, "5 are supported, and it changed no file; the name", "4 are supported, and it changed no file; the name")],
     ["changed no file; the name"]),
    # FACT rows: review r57, cite audit r42, code audit r44, D52
    ("r57 mock prints +0.022", [text(MOCK, "the primary lead stays at $+0.021$", "the primary lead stays at $+0.022$")], ["r57 363"]),
    ("mock header back to nine checks", [text(MOCK, "D46 to D55 name ten checks", "D46 to D54 name nine checks")], ["r57 to r59: Appendix E's header"]),
    ("r42 a wrong row", [text(R42, "**5 supported, 0 unsupported, 0 wrong.**", "**4 supported, 0 unsupported, 1 wrong.**")],
     ["cite audit r42: no claim row is wrong or unsupported", "changed no file; the name"]),
    ("r44 compare largest difference 2.22e-12", [text(R44C, "largest difference 2.22e-16", "largest difference 2.22e-12")],
     ["r44: every number of D51's results.json", "docs/STATUS.md: recounts all 1,620 numbers of the post hoc D51"]),
    ("r44 compare a leaf without recount", [text(R44C, "leaves with no recount: 0", "leaves with no recount: 1")], ["r44: every number of D51's results.json"]),
    ("r44 report 599 of 603", [text(R44R, "**598 of 603 checks on `report.md` hold", "**599 of 603 checks on `report.md` hold")], ["r44: its report's '598 of 603'"]),
    ("r44 CustomObstacles route term 0.030", [edit_json(D51J, set_in(["cells", "route", "rank_averaged", "contrasts", "B3_behaviour", "unit_terms", "F2D_CustomObstacles"], 0.030))],
     ["r44: D51's unit terms change by +0.0007", "docs/STATUS.md: offsets ", f"{D51R}: offsets about 70%"]),
    ("r44 B3-behaviour part of the change -0.01", [edit_json(R44J, set_in(["extras", "fullyblocked_term_change_parts", "B3_behaviour"], -0.01))], ["r44: B3-behaviour's rise is most"]),
    ("r44 same middle runs at both levels", [edit_json(R44J, set_in(["extras", "caption_middle_runs", "any"], [3, 6]))],
     ["r44: the caption's middle runs differ", f"{D51R}: The two middle runs are runs"]),
    ("r44 kept-runs FullyBlocked term above 0", [edit_json(R44J, set_in(["extras", "route_middle_runs_kept", "units", "F2D_FullyBlocked", "term"], 0.001))],
     ["r44: the caption's middle runs differ", "docs/STATUS.md: (with the route level's runs", f"{D51R}: The two middle runs are runs"]),
    ("r44 a tau of 21/28", [edit_json(D51J, set_in(["readings", "any/top10", "tau_b"], 0.75))], ["r44: Kendall's tau"]),
    ("D52 gate difference 0.01", [edit_json(D52J, set_in(["gate", "largest_difference"], 0.01))], ["D52 is labelled post hoc"]),
    ("D52 label without descriptive", [edit_json(D52J, set_in(["label"], "post hoc; cannot change H28's locked not_shown"))], ["D52 is labelled post hoc"]),
    ("D52 one subset above 0", [edit_json(D52J, set_in(["subsets", "28", "scorer", "rank_averaged", "minus", "B3_behaviour", "word"], "above 0"))],
     ["D52: caption minus B3-behaviour includes 0 on all 31"]),
    ("D52 fits disagree", [edit_json(D52J, set_in(["readings", "scorer:rank_averaged:B3_behaviour", "width_fit", "words_agree"], False))], ["D52: the width shrinks slower"]),
    ("D52 B3-infraction mean 0.01", [edit_json(D52J, set_in(["readings", "scorer:rank_averaged:B3_infraction", "per_size", "1", "mean_point"], 0.01))], ["D52: B3-infraction's mean"]),
    ("D52 rule changes a word", [edit_json(D52J, set_in(["rule_dependence", "rank_averaged:B3_behaviour", "word_changes"], ["27"]))], ["D52: the empty-group rule changes no interval word"]),
    # exact and count rows: review r57, code audit r44, D52
    ("STATUS reviews r50 to r61", [text(STATUS, "reviews r50 to r62 put this", "reviews r50 to r61 put this")], ["docs/STATUS.md: the Next paragraph opens with reviews r50 to r62"]),
    ("STATUS r59 not landed", [text(STATUS, "81a77994) has landed: it put the post hoc D53", "81a77994) is done: it put the post hoc D53")],
     ["docs/STATUS.md: the Next paragraph names reviews r59 and r60"]),
    ("STATUS cite r44 not landed", [text(STATUS, "and changed no file; so has cite audit r44", "and changed no file, as did cite audit r44")],
     ["docs/STATUS.md: the Next paragraph names reviews r59 and r60", "docs/STATUS.md: it read the 4 citation uses"]),
    ("STATUS r44 not landed", [text(STATUS, "b0df70c4) has landed and keeps the post hoc D51", "b0df70c4) keeps the post hoc D51")],
     ["docs/STATUS.md: the Next paragraph names review r56, cite audit r41 and code audits r43 and r44 as landed"]),
    ("STATUS D52 not landed", [text(STATUS, "093ac176) has landed (below)", "093ac176) is in (below)")], ["docs/STATUS.md: the Next paragraph names D52 as landed"]),
    ("STATUS r57 report path dropped", [text(STATUS, "(`results/h21/review-20261225-r57.md`, c5d5116c)", "(c5d5116c)")], ["docs/STATUS.md: names the reports of review r57"]),
    ("STATUS D51 paragraph without r57", [text(STATUS, "Review r57 printed it in the mock paper's Appendix E.", "It is in the mock.")], ["docs/STATUS.md: the D51 paragraph says review r57"]),
    ("STATUS count back to 54", [text(STATUS, "now counts 55 reported post hoc checks", "now counts 54 reported post hoc checks")],
     ["docs/STATUS.md: every present-tense post hoc count is the mock's, 55", "docs/STATUS.md: states the mock's post hoc count, 55", "docs/STATUS.md: the Next paragraph gives the mock's post hoc count, 55"]),
    ("STATUS D52 waits again", [text(STATUS, "093ac176) has landed (below). Code audit r45", "093ac176) has landed (below) and is not yet in the mock paper, where it would raise the post hoc count from 52 to 53. Code audit r45")],
     ["docs/STATUS.md: no sentence still waits for D52"]),
    ("findings count back to 54", [text(FINDINGS, "which now counts 55 reported post hoc checks", "which now counts 54 reported post hoc checks")],
     ["research/findings.md: every present-tense post hoc count is the mock's, 55", "research/findings.md: states the mock's post hoc count, 55"]),
    ("findings r44 report path dropped", [text(FINDINGS, "code audit r44, `results/h21/code-audit-20261225-r44.md`; review r57", "code audit r44; review r57")],
     ["research/findings.md: item 1 cites the reports of D52 and code audit r44"]),
    ("findings D51 line names r56", [text(FINDINGS, "review r57 put it in the NeurIPS mock paper", "review r56 put it in the NeurIPS mock paper")],
     ["research/findings.md: D51's line says code audit r44 recounted it"]),
    ("findings D51 m23 a tie", [text(FINDINGS, "the caption row still trails m23 at the point", "the caption row still ties m23")],
     ["research/findings.md: D51's line says the m23 contrast trails", "research/findings.md: the caption row still trails m23 at the point"]),
    ("findings D51 without 'mostly'", [text(FINDINGS, "mostly because B3-behaviour's one-route `f2d-30` group", "because B3-behaviour's one-route `f2d-30` group")],
     ["research/findings.md: D51's line says B3-behaviour's group is mostly"]),
    ("findings D52 line without post hoc", [text(FINDINGS, "Post hoc and descriptive (D52,", "Descriptive (D52,")], ["research/findings.md: every sentence naming D52 says post hoc"]),
    ("findings D52 waits again", [text(FINDINGS, "; review r58 put it in the NeurIPS mock paper): scored", "; not yet in the NeurIPS mock paper, where it would raise the post hoc count from 52 to 53): scored")],
     ["research/findings.md: no sentence still waits for D52", "research/findings.md: D52's line says review r58"]),
    ("D51 report item 1 reverted", [text(D51R, "and offsets about 70% of that change (+0.0164 against -0.0227). The caption row", "and makes up the difference: the caption row")],
     [f"{D51R}: r44 item 1", f"{D51R}: offsets about 70%"]),
    ("D51 report item 5 reverted", [text(D51R, "Without ties, Kendall's tau over eight rows changes in steps of 1/14, because each swapped pair of rows moves it by 2/28. "
                                           "Over the four question rows it changes in steps of 1/3.",
                                     "Kendall's tau over eight rows moves in steps of 1/28. Over the four question rows it moves in steps of 1/6.")], [f"{D51R}: r44 item 5"]),
    ("D51 report item 6 without r44", [text(D51R, "recounted by code audit r44): when the seed copies", "): when the seed copies")], [f"{D51R}: r44 item 6"]),
    ("WHAT_BROKE D52 entry retitled", [text(BROKE, "but D46's code keeps the first one in place", "but D46 differs")], ["docs/WHAT_BROKE.md: the post hoc D52's entry"]),
    ("WHAT_BROKE r44 entry retitled", [text(BROKE, "depend on which caption runs are the middle two", "depend on the runs")], ["docs/WHAT_BROKE.md: code audit r44's entry"]),
    ("WHAT_BROKE D52 entry without a post hoc label", [text(BROKE, "## 2026-12-25 — The post hoc D52's brief", "## 2026-12-25 — D52's brief"),
                                                        text(BROKE, "Expected: the post hoc D52's brief", "Expected: D52's brief")],
     ["docs/WHAT_BROKE.md: every entry naming D52 says post hoc"]),
    # round 16, second merge: code audit r45 of D52
    ("STATUS r43 not landed", [text(STATUS, "139b29b7) has landed and keeps the post hoc D50", "139b29b7) keeps the post hoc D50")],
     ["docs/STATUS.md: the Next paragraph names review r56, cite audit r41 and code audits r43 and r44 as landed"]),
    ("r45 STATUS 3,061 numbers", [text(STATUS, "recounts all 3,060 numbers", "recounts all 3,061 numbers")], ["docs/STATUS.md: recounts all 3,060 numbers of the post hoc D52"]),
    ("r45 STATUS 1,567 hold", [text(STATUS, "Of 1,570 checks on its report, 1,566 hold", "Of 1,570 checks on its report, 1,567 hold")], ["docs/STATUS.md: Of 1,570 checks"]),
    ("r45 STATUS six subsets", [text(STATUS, "the same 100 pairs\" where seven subsets hold 99", "the same 100 pairs\" where six subsets hold 99")], ["docs/STATUS.md: said \"the same 100 pairs\" where seven subsets hold 99"]),
    ("r45 STATUS not landed", [text(STATUS, "b7f68bbd) has landed and keeps the post hoc D52", "b7f68bbd) keeps the post hoc D52")],
     ["docs/STATUS.md: the Next paragraph names reviews r57 and r58, cite audits r42 and r43, code audit r45"]),
    ("STATUS r57 not landed", [text(STATUS, "c5d5116c) has landed: it put the post hoc D51", "c5d5116c) is done: it put the post hoc D51")],
     ["docs/STATUS.md: the Next paragraph names reviews r57 and r58"]),
    ("STATUS cite r42 not landed", [text(STATUS, "0e11a49b) has landed: of the 5", "0e11a49b) is done: of the 5")], ["docs/STATUS.md: the Next paragraph names reviews r57 and r58"]),
    ("r45 STATUS paragraph without the audit", [text(STATUS, "**Code audit r45** (landed 21:43 PT", "**Code audit r45** (21:43 PT")], ["docs/STATUS.md: the D52 paragraph says code audit r45"]),
    ("r45 STATUS report path dropped", [text(STATUS, "(`results/h21/code-audit-20261225-r45.md`, b7f68bbd) has landed", "(b7f68bbd) has landed"),
                                        text(STATUS, "b7f68bbd; `results/h21/code-audit-20261225-r45.md`)", "b7f68bbd)")],
     ["docs/STATUS.md: names the report of code audit r45"]),
    ("r45 findings report path dropped", [text(FINDINGS, "code audit r45, `results/h21/code-audit-20261225-r45.md`; review r58", "code audit r45; review r58")],
     ["research/findings.md: item 1 cites code audit r45's report"]),
    ("r45 findings D52 not recounted", [text(FINDINGS, "recounted by code audit r45, `results/h21/code-audit-20261225-r45.md`; review r58", "`results/h21/code-audit-20261225-r45.md`; review r58")],
     ["research/findings.md: D52's line says code audit r45 recounted it"]),
    ("r45 findings reason as cause", [text(FINDINGS, "The protocol guessed this because the same pairs are resampled at every size (100, or 99 on the seven subsets drawn only from seeds 28 to 30; fact check F7), but that reason is not tested.",
                                           "This is as expected when the same 100 pairs are resampled at every size.")],
     ["research/findings.md: D52's line marks the protocol's reason"]),
    ("r45 D52 report item 1 reverted", [text(D52R, "+0.009, +0.009, +0.013, +0.017 and +0.021", "+0.009, +0.010, +0.013, +0.017 and +0.021")],
     [f"{D52R}: +0.009, ", f"{D52R}: r45 item 1"]),
    ("r45 D52 report item 2 reverted", [text(D52R, "moves every later kept group up a place (3 to 6 groups, by subset; code audit r45)", "moves six later groups up a place")],
     [f"{D52R}: so dropping it moves", f"{D52R}: r45 item 2"]),
    ("r45 D52 report 2 to 6 groups", [text(D52R, "(3 to 6 groups, by subset;", "(2 to 6 groups, by subset;")], [f"{D52R}: so dropping it moves"]),
    ("r45 D52 report item 3 reverted", [text(D52R, "resamples the same pairs at every size (100, or 99 on the seven subsets drawn only from seeds 28 to 30),", "resamples the same 100 pairs at every size,")],
     [f"{D52R}: (100, or 99 on the", f"{D52R}: r45 items 3, 6, 7"]),
    ("r45 D52 report item 4 reverted", [text(D52R, "no subset of any size puts the lead above 0 (all 31 intervals include 0), and", "no subset of any size carries it either, because every one of the 31 intervals includes 0, and")],
     [f"{D52R}: r45 item 4"]),
    ("r45 D52 report item 5 reverted", [text(D52R, "every row's rank-averaged point score and the three contrasts' points", "every row's point score and all three contrasts")], [f"{D52R}: r45 item 5"]),
    ("r45 D52 report findings line +0.010", [text(D52R, "and +0.009 to +0.021 when such groups are dropped", "and +0.010 to +0.021 when such groups are dropped")], [f"{D52R}: Its mean per size is"]),
    ("r45 D52 report findings line reason back", [text(D52R, "but that reason is not tested", "as expected")], [f"{D52R}: r45 item 6"]),
    ("r45 D52 report Appendix E 100 pairs", [text(D52R, "where the bootstrap resamples the same pairs at every size.", "with the same 100 pairs resampled at every size.")],
     [f"{D52R}: r45 items 3, 6, 7"]),
    ("r45 compare largest difference 1.33e-13", [text(R45C, "largest difference over the other numbers: 1.33e-15", "largest difference over the other numbers: 1.33e-13")],
     ["r45: every number of D52's results.json", "docs/STATUS.md: recounts all 3,060 numbers of the post hoc D52"]),
    ("r45 compare an unequal word", [text(R45C, "mismatches above 1e-06 or unequal: 0", "mismatches above 1e-06 or unequal: 1")], ["r45: every number of D52's results.json"]),
    ("r45 report 1,567 of 1,570", [text(R45R, "**1,566 of 1,570 checks on `report.md` hold", "**1,567 of 1,570 checks on `report.md` hold")], ["r45: its report's '1,566 of 1,570'"]),
    ("r45 a 99-pair subset with seed 27", [edit_json(R45J, set_in(["audit_facts", "missing_pairs", "27"], ["f2d-59"]))],
     ["r45: the dropped rule's two-seed mean", "docs/STATUS.md: said \"the same 100 pairs\" where ", f"{D52R}: (100, or 99 on the"]),
    ("r45 dropped two-seed mean +0.0096", [edit_json(D52J, set_in(["readings", "empty_dropped:rank_averaged:B3_behaviour", "per_size", "2", "mean_point"], 0.0096))],
     ["r45: the dropped rule's two-seed mean", f"{D52R}: +0.009, "]),
    ("r45 always six groups", [("call", R45J, lambda path: path.write_text(json.dumps({**json.loads(path.read_text()), "audit_facts": {
        **json.loads(path.read_text())["audit_facts"], "b3_behaviour_first_emptied": {key: {**cell, "moved_up_if_dropped": 6}
        for key, cell in json.loads(path.read_text())["audit_facts"]["b3_behaviour_first_emptied"].items()}}})))],
     ["r45: dropping B3-behaviour's emptied fourth group", f"{D52R}: so dropping it moves"]),
    ("WHAT_BROKE r45 entry retitled", [text(BROKE, "the post hoc D52's proposed line gave an untested reason", "D52's line had slips")], ["docs/WHAT_BROKE.md: code audit r45's entry"]),
    # round 16, third merge: D53 in findings.md and STATUS.md
    ("findings D53 run leads from +0.013", [text(FINDINGS, "Each of the six runs leads B3-behaviour on its own by +0.012 to +0.029", "Each of the six runs leads B3-behaviour on its own by +0.013 to +0.029")],
     ["research/findings.md: Each of the six runs leads B3-behaviour on its own by"]),
    ("findings D53 at most 0.0004", [text(FINDINGS, "moves the locked +0.021 by at most 0.0005", "moves the locked +0.021 by at most 0.0004")],
     ["research/findings.md: Each of the six runs leads B3-behaviour on its own by"]),
    ("findings D53 range 0.018", [text(FINDINGS, "The run-to-run range (0.017)", "The run-to-run range (0.018)")], ["research/findings.md: The run-to-run range ("]),
    ("findings D53 62 subsets", [text(FINDINGS, "all 63 run subsets include 0", "all 62 run subsets include 0")], ["research/findings.md: The run-to-run range ("]),
    ("findings D53 top-10 +0.105", [text(FINDINGS, "apart lead by +0.104 to +0.119, above 0", "apart lead by +0.105 to +0.119, above 0")], ["research/findings.md: the four that keep people and animals apart"]),
    ("STATUS D53 at most 0.0006", [text(STATUS, "leaving one run out moves the lead by at most 0.0005", "leaving one run out moves the lead by at most 0.0006")], ["docs/STATUS.md: Each run leads B3-behaviour on its own by"]),
    ("STATUS D53 width 0.090", [text(STATUS, "a fifth of the interval width (0.089)", "a fifth of the interval width (0.090)")], ["docs/STATUS.md: The runs' leads span"]),
    ("STATUS D53 merged +0.038", [text(STATUS, "in one group by +0.031 and +0.039, including 0", "in one group by +0.031 and +0.038, including 0")], ["docs/STATUS.md: lead by +0.104 to +0.119"]),
    # code audit r46 in STATUS.md and D53's report
    ("r46 STATUS 3,104 numbers", [text(STATUS, "recounts all 3,103 numbers", "recounts all 3,104 numbers")], ["docs/STATUS.md: recounts all 3,103 numbers of the post hoc D53"]),
    ("r46 STATUS 1,813 hold", [text(STATUS, "Of 1,814 checks on its report, 1,812 hold", "Of 1,814 checks on its report, 1,813 hold")], ["docs/STATUS.md: Of 1,814 checks"]),
    ("r46 STATUS run 1 0.213", [text(STATUS, "PedestriansOnRoad (0.231, above runs 4 and 5)", "PedestriansOnRoad (0.213, above runs 4 and 5)")], ["docs/STATUS.md: Of 1,814 checks"]),
    ("r46 D53 report run 1 0.232", [text(D53R, "higher still on PedestriansOnRoad (0.231)", "higher still on PedestriansOnRoad (0.232)")], [f"{D53R}: Run 1 scores higher still"]),
    ("r46 D53 report gap 0.078", [text(D53R, "trail the other four by 0.077 on top-10", "trail the other four by 0.078 on top-10")], [f"{D53R}: trail the other four by"]),
    ("r46 D53 report 0.7 seconds", [text(D53R, "The run took 0.6 seconds (`run.log`).", "The run took 0.7 seconds (`run.log`).")], [f"{D53R}: The run took 0.6 seconds"]),
    # cite audits r43 and r44, F6, F7 and M1 in STATUS.md
    ("STATUS cite r43 3 supported", [text(STATUS, "in\ntheir full texts, found 4 supported", "in their full texts, found 3 supported")], ["docs/STATUS.md: it read the 4 citation uses"]),
    ("STATUS F6 185 supported", [text(STATUS, "186 are supported, 2 cannot be checked here", "185 are supported, 2 cannot be checked here")], ["docs/STATUS.md: of the 193 claims on lines"]),
    ("STATUS F7 49 supported", [text(STATUS, "50 are supported and 1 was wrong", "49 are supported and 2 were wrong")], ["docs/STATUS.md: of the 51 claims in the mock paper's text"]),
    ("STATUS M1 17 looks", [text(STATUS, "its ledger counts 18 looks", "its ledger counts 17 looks")], ["docs/STATUS.md: its ledger counts 18 looks"]),
    # FACT rows: D53 and code audit r46
    ("D53 gate difference 0.01", [edit_json(D53J, set_in(["gate", "largest_difference"], 0.01))], ["D53 is labelled post hoc"]),
    ("D53 label without descriptive", [edit_json(D53J, set_in(["label"], "post hoc; cannot change H28's locked not_shown"))], ["D53 is labelled post hoc"]),
    ("D53 one run subset above 0", [edit_json(D53J, subset_word("above 0"))], ["D53: every single-run and every run-subset interval"]),
    ("D53 carried by one run", [edit_json(D53J, set_in(["readings", "rank_averaged:B3_behaviour", "leave_one_run_out", "word"], "carried by one run"))],
     ["D53: every single-run and every run-subset interval"]),
    ("D53 spread sizeable", [edit_json(D53J, set_in(["readings", "rank_averaged:B3_behaviour", "spread", "word"], "a sizeable part of the interval"))], ["D53: the runs' spread is"]),
    ("D53 run 4 above 0 on top-10", [edit_json(D53J, set_in(["per_run", "4", "top10", "minus", "B3_behaviour", "word"], "above 0"))], ["D53: on top-10 the two runs"]),
    ("D53 run 1 PedestriansOnRoad 0.2", [edit_json(D53J, set_in(["per_run", "1", "per_unit_point", "rank_averaged", 5], 0.2))],
     ["r46: run 1 scores above runs 4 and 5", "docs/STATUS.md: Of 1,814 checks", f"{D53R}: Run 1 scores higher still"]),
    ("D53 seconds 0.7", [edit_json(D53J, set_in(["seconds"], 0.7))], ["r46: run 1 scores above runs 4 and 5", "docs/STATUS.md: Of 1,814 checks", f"{D53R}: The run took "]),
    ("r46 compare largest difference 8.88e-13", [text(R46C, "largest difference over the other numbers: 8.88e-16", "largest difference over the other numbers: 8.88e-13")],
     ["r46: every number of D53's results.json", "docs/STATUS.md: recounts all 3,103 numbers of the post hoc D53"]),
    ("r46 compare an unequal word", [text(R46C, "mismatches above 1e-06 or unequal: 0", "mismatches above 1e-06 or unequal: 1")], ["r46: every number of D53's results.json"]),
    ("r46 report 1,813 of 1,814", [text(R46R, "**1,812 of 1,814 checks on `report.md` hold", "**1,813 of 1,814 checks on `report.md` hold")], ["r46: its report's '1,812 of 1,814'"]),
    # FACT rows: reviews r58 and r59, F6, F7, M1, cite audit r44, against the mock and the audits' files
    ("r58 369 reverted", [text(MOCK, "so the\nfirst group the cut leaves empty keeps its place and matches nothing", "so the first group the cut leaves empty is skipped")], ["r58 369"]),
    ("r58 370 without D52's word", [text(MOCK, "lies ``inside the spread'' of each smaller size", "lies inside the spread of each smaller size")], ["r58 370"]),
    ("r58 371 term -0.012", [text(MOCK, "the terms are $-0.011$ and $+0.035$ (code audit, post hoc)", "the terms are $-0.012$ and $+0.035$ (code audit, post hoc)")], ["r58 371"]),
    ("r59 380 without D53's word", [text(MOCK, "so it is ``not carried by one run'' in its plan's words", "so it is not carried by one run")], ["r59 380"]),
    ("r59 380 merged lead +0.038", [text(MOCK, "lead by $+0.031$ and $+0.039$", "lead by $+0.031$ and $+0.038$")], ["r59 380"]),
    ("r59 381 and F7 reverted", [text(MOCK, "where the bootstrap\nresamples the subset's pairs at every size (100, or 99 on the seven subsets drawn only from seeds 28 to 30)",
                                     "with the same pairs resampled at every size")], ["r59 381 and F7"]),
    ("F6 one S row made W", [("call", F6T, flip_verdict)], ["F6: its claims.tsv gives its report's Total row", "docs/STATUS.md: of the 193 claims on lines"]),
    ("F7 one S row made W", [("call", F7T, flip_verdict)], ["F7: its claims.tsv gives", "docs/STATUS.md: of the 51 claims in the mock paper's text"]),
    ("M1 ledger counts 19 looks", [text(M1L, "**Looks: 18.**", "**Looks: 19.**")], ["M1: the ledger's rows run", "docs/STATUS.md: its ledger counts "]),
    ("M1 mock back to two looks", [text(MOCK, "H28's own files hold three looks", "H28's own files hold two looks")], ["M1: the ledger's rows run"]),
    ("cite r44 one use partly", [text(CITE44, "**4 supported, 0 partly, 0 unsupported.**", "**3 supported, 1 partly, 0 unsupported.**")], ["cite audits r43 to r45"]),
    # exact rows: landed, report paths, paragraphs, findings lines, D53's report, WHAT_BROKE
    ("STATUS r58 not landed", [text(STATUS, "6c41c2c3) has landed: it put the post hoc D52", "6c41c2c3) is done: it put the post hoc D52")],
     ["docs/STATUS.md: the Next paragraph names reviews r57 and r58"]),
    ("STATUS cite r43 not landed", [text(STATUS, "8744446f) has landed: it read the 4", "8744446f) is done: it read the 4")],
     ["docs/STATUS.md: the Next paragraph names reviews r57 and r58"]),
    ("STATUS D53 and r46 not landed", [text(STATUS, "c758ef60) has landed (below), and so has code audit r46", "c758ef60) is in (below), and code audit r46 is too")],
     ["docs/STATUS.md: the Next paragraph names reviews r57 and r58", "docs/STATUS.md: the Next paragraph names reviews r59 and r60"]),
    ("STATUS F6 not landed", [text(STATUS, "4e66aa20) has landed: of", "4e66aa20) is done: of")], ["docs/STATUS.md: the Next paragraph names reviews r57 and r58"]),
    ("STATUS F7 not landed", [text(STATUS, "5d02bee1) has landed: of the 51", "5d02bee1) is done: of the 51")], ["docs/STATUS.md: the Next paragraph names reviews r57 and r58"]),
    ("STATUS M1 not landed", [text(STATUS, "7dd4cda4) has landed: its ledger", "7dd4cda4) is done: its ledger")], ["docs/STATUS.md: the Next paragraph names reviews r57 and r58"]),
    ("STATUS M1 report path dropped", [text(STATUS, "(`results/h21/m1-h28-posthoc-chain/report.md`, 7dd4cda4)", "(7dd4cda4)")], ["docs/STATUS.md: names the reports of reviews r58 and r59"]),
    ("STATUS D52 paragraph without r58", [text(STATUS, "Review r58 printed it in the mock paper's Appendix E and raised the post hoc count from 51 to 52.", "It is in the mock.")],
     ["docs/STATUS.md: the D52 paragraph says review r58"]),
    ("STATUS D53 paragraph without r59", [text(STATUS, "Review r59 printed it in the mock paper's Appendix E and raised the post hoc count from 52 to 53.", "It is in the mock.")],
     ["docs/STATUS.md: the D53 paragraph says review r59"]),
    ("findings r46 report path dropped", [text(FINDINGS, "audit r46, `results/h21/code-audit-20261226-r46.md`; review r59", "audit r46; review r59")],
     ["research/findings.md: item 1 cites the reports of D53 and code audit r46"]),
    ("findings D52 line names r57", [text(FINDINGS, "review r58 put it in the NeurIPS mock paper): scored", "review r57 put it in the NeurIPS mock paper): scored")],
     ["research/findings.md: D52's line says review r58"]),
    ("findings D53 line names r58", [text(FINDINGS, "review r59 put it in the NeurIPS mock paper): no grouping run", "review r58 put it in the NeurIPS mock paper): no grouping run")],
     ["research/findings.md: D53's line says code audit r46 recounted it and review r59"]),
    ("findings D53 line without post hoc", [text(FINDINGS, "Post hoc and descriptive (D53,", "Descriptive (D53,")], ["research/findings.md: every sentence naming D53 says post hoc"]),
    ("findings same pairs without the 99", [text(FINDINGS, "at every size (100, or 99 on the seven subsets drawn only from seeds 28 to 30; fact check F7), but", "at every size, but")],
     ["research/findings.md: every 'same pairs are resampled' clause gives the 99"]),
    ("r46 D53 report item 1 reverted", [text(D53R, "Runs 4 and 5 score higher than runs 0 to 3 on Animals, and higher than runs 0, 2 and 3 on PedestriansOnRoad, because their merged "
                                                   "group comes early. Run 1 scores higher still on PedestriansOnRoad (0.231), because its people group sits at place 6. Runs 4 and "
                                                   "5 score lower on FullyBlocked:",
                                              "Runs 4 and 5 score higher on Animals and PedestriansOnRoad, because their merged group comes early, and lower on FullyBlocked:")],
     [f"{D53R}: r46 item 1: 'score higher", f"{D53R}: r46 item 1: the per-unit sentence", f"{D53R}: Run 1 scores higher still"]),
    ("r46 D53 report item 2 reverted", [text(D53R, "The run took 0.6 seconds (`run.log`).", "The run took 0.3 seconds.")], [f"{D53R}: r46 item 2", f"{D53R}: The run took 0.6 seconds"]),
    ("r46 D53 report item 3 reverted", [text(D53R, "so the two runs that put people and animals in one group trail the other four by 0.077 on top-10, 0.068 of it on Animals and PedestriansOnRoad (code audit r46).",
                                              "so whether a run puts people and animals in one group moves its top-10 lead by about 0.08.")],
     [f"{D53R}: r46 item 3", f"{D53R}: trail the other four by"]),
    ("r46 D53 report item 4 reverted", [text(D53R, "More grouping runs like these are not expected to turn H28's `not_shown` into `replicates` on their own.",
                                              "More grouping runs alone cannot turn H28's `not_shown` into `replicates`.")], [f"{D53R}: r46 item 4"]),
    ("r46 D53 report item 5 reverted", [text(D53R, "its caption point and the three contrasts' points, on both metrics", "its caption score and all three contrasts, on both metrics")], [f"{D53R}: r46 item 5"]),
    ("r46 D53 report item 6 reverted", [text(D53R, "At the point, the median of each of these is run 4, run 5 or, for runs 4 + 5, their mean.", "In each of these the median falls on run 4 or run 5.")],
     [f"{D53R}: r46 item 6"]),
    ("r46 D53 report item 7 reverted", [text(D53R, " As on the primary, this is not like for like: a single seed holds a fifth of the routes.", "")], [f"{D53R}: r46 item 7"]),
    ("WHAT_BROKE M1 entry retitled", [text(BROKE, "hold two looks made after the result; they hold three", "undercounted looks")], ["docs/WHAT_BROKE.md: audit M1's entry"]),
    ("WHAT_BROKE r46 entry retitled", [text(BROKE, "but run 1 does too", "but not only they")], ["docs/WHAT_BROKE.md: code audit r46's entry"]),
    ("WHAT_BROKE D53 entry retitled", [text(BROKE, "the order-free lead depends on the run", "the runs differ")], ["docs/WHAT_BROKE.md: the post hoc D53's entry"]),
    ("WHAT_BROKE D53 entry without a post hoc label", [text(BROKE, "two of the post hoc D53's six grouping runs include 0", "two of D53's six grouping runs include 0"),
                                                        text(BROKE, "Expected: H28's post hoc top-10 lead", "Expected: H28's top-10 lead"),
                                                        text(BROKE, "What happened (the post hoc D53, `results/h21/d53-h28-run-count/report.md`", "What happened (D53, `results/h21/d53-h28-run-count/report.md`")],
     ["docs/WHAT_BROKE.md: every entry naming D53 says post hoc"]),
    ("WHAT_BROKE F7 entry retitled", [text(BROKE, "but kept \"the same pairs\"", "but kept a phrase")], ["docs/WHAT_BROKE.md: fact check F7's entry"]),
    ("WHAT_BROKE F6 entry retitled", [text(BROKE, "was wrong from the second it landed", "went stale")], ["docs/WHAT_BROKE.md: fact check F6's entry"]),
    # the latest review, cite audit and code audit rows read the folder: a new report file must be named
    ("a file code-audit-20261226-r50.md added", [("new", "results/h21/code-audit-20261226-r50.md")], ["docs/STATUS.md: the Next paragraph names the latest code audit, r50"]),
    ("a file cite-audit-20261226-r48.md added", [("new", "results/h21/cite-audit-20261226-r48.md")], ["docs/STATUS.md: the Next paragraph names the latest cite audit, r48"]),
    ("a file review-20261226-r63.md added", [("new", "results/h21/review-20261226-r63.md")],
     ["docs/STATUS.md: the Next paragraph names the latest review, r63", "docs/STATUS.md: the Next paragraph opens with reviews r50 to r63",
      "research/research-state.yaml: the latest review named is r63"]),
    # proposed row, on the tree with proposals.patch applied
    ("research-state H28 note names r42 for D50 (patch applied)", [("patch",), text(STATE, "D50, post hoc (recounted by code audit r43)", "D50, post hoc (recounted by code audit r42)")],
     ["research/research-state.yaml: H28's note names D51 and code audit r43"]),
    ("research-state H28 note names r43 for D51 (patch applied)", [("patch",), text(STATE, "D51, post hoc (recounted by code audit r44)", "D51, post hoc (recounted by code audit r43)")],
     ["research/research-state.yaml: H28's note names D52 and code audit r44"]),
    ("research-state H28 note without r45 (patch applied)", [("patch",), text(STATE, "D52, post hoc (recounted by code audit r45)", "D52, post hoc")],
     ["research/research-state.yaml: H28's note names code audit r45"]),
    ("research-state latest review r61 (patch applied)", [("patch",), text(STATE, "# latest review: r62 (2026-12-26), results/h21/review-20261226-r62.md", "# latest review: r61 (2026-12-26), results/h21/review-20261226-r61.md")],
     ["research/research-state.yaml: the latest review named is r62"]),
    ("progress.yaml week.next review 62 (patch applied)", [("patch",), text("docs/steps/progress.yaml", '{text: "Mock paper review 63"', '{text: "Mock paper review 62"')],
     ["docs/steps/progress.yaml: week.next lists no review that already has a report"]),
    ("progress.yaml week.done to 61 (patch applied)", [("patch",), text("docs/steps/progress.yaml", "Mock paper reviews 46 to 62:", "Mock paper reviews 46 to 61:")],
     ["docs/steps/progress.yaml: week.done reaches the week's latest review"]),
    ("research-state H28 note without D53 (patch applied)", [("patch",), text(STATE, "D53, post hoc (recounted by code audit r46): no one of the six", "no one of the six")],
     ["research/research-state.yaml: H28's note names D53 and code audit r46"]),
    # fourth merge: D54, code audit r47 and cite audit r45 in findings.md and STATUS.md
    ("findings D54 null median 0.074", [text(FINDINGS, "the relabelled row scores 0.073 [0.068, 0.077]", "the relabelled row scores 0.074 [0.068, 0.077]")],
     ["research/findings.md: the relabelled row scores 0.073"]),
    ("findings D54 members +0.096", [text(FINDINGS, "At the null median the members add +0.095", "At the null median the members add +0.096")], ["research/findings.md: At the null median the members add"]),
    ("findings D54 1,000 draws", [text(FINDINGS, "same seed (10,000 draws, routes fixed)", "same seed (1,000 draws, routes fixed)")], ["research/findings.md: random members from the same seed ("]),
    ("STATUS D54 B1 random 0.070", [text(STATUS, "just above B1 random (0.069), against 0.167", "just above B1 random (0.070), against 0.167")], ["docs/STATUS.md: Over 10,000 draws that null row scores"]),
    ("STATUS D54 936 routes", [text(STATUS, "caption scores were read and it holds the 963 routes fixed", "caption scores were read and it holds the 936 routes fixed")], ["docs/STATUS.md: designed after the caption scores were read and it holds the 963"]),
    ("STATUS r47 20 looks", [text(STATUS, "it counts at least 19 looks, not 18", "it counts at least 20 looks, not 18")], ["docs/STATUS.md: under M1's own rule it counts at least 19"]),
    ("STATUS r47 15 looks above 0", [text(STATUS, "include 0, and 16 looks put some interval above 0", "include 0, and 15 looks put some interval above 0")],
     ["docs/STATUS.md: all 14 intervals they put"]),
    ("STATUS r45 3 uses", [text(STATUS, "which found 4 more uses supported", "which found 3 more uses supported")], ["docs/STATUS.md: which found 4 more uses supported"]),
    ("findings D55 line waits for the mock again", [text(FINDINGS, "review r62 put it in the NeurIPS mock paper, which now counts 55 reported post hoc checks and at least eight more that it does not report",
                                                                "not yet in the NeurIPS mock paper, where it would raise the post hoc count from 54 to 55")],
     ["research/findings.md: no sentence still waits for D55 (the mock names it)", "research/findings.md: D55's line says not a significance test, recounted by code audit r49, and review r62"]),
    # FACT rows: D54, code audit r47, cite audit r45, review r60, the run numbers
    ("D54 label without post hoc", [edit_json(D54J, set_in(["label"], "descriptive; not a significance test"))], ["D54 is labelled post hoc"]),
    ("D54 gate lead interval moved", [edit_json(D54J, set_in(["gate", "lead", "interval"], [-0.03, 0.06]))], ["D54 is labelled post hoc, descriptive and not a significance test, and its gate passed"]),
    ("D54 three draws reach behaviour", [edit_json(D54J, set_in(["readings", "rank_averaged", "places", "B3_behaviour", "at_or_above_count"], 3))], ["D54: no null draw reaches"]),
    ("D54 parts do not sum", [edit_json(D54J, set_in(["readings", "rank_averaged", "sizes_part"], -0.07))], ["D54: the members' part and the sizes' part sum"]),
    ("r47 ledger: a locked cell above 0", [("call", R47L, ledger_cell("1", "locked_cell", "+0.023 [0.001, 0.067], above 0"))], ["r47: the ledger's looks are numbered"]),
    ("cite audit r45 one use partly", [text(CITE45, "4 uses supported, 0 partly", "3 uses supported, 1 partly")], ["cite audits r43 to r45: every use in scope is supported"]),
    ("mock top-10 called separate results", [text(MOCK, "so none of them is a separate result", "so each of them is a separate result")], ["r60 389 to 393"]),
    ("r44 middle runs read as counted from 0", [edit_json(R44J, set_in(["extras", "caption_middle_runs", "route"], [2, 5]))],
     ["run numbers: the caption file's runs are 0 to 5"]),
    # exact rows: landed names, W1, the run numbers, the Corrections log, the tie-order label
    ("STATUS W1 not said to land", [text(STATUS, "7cd3d34d) has landed: it applied code", "7cd3d34d) applied code")],
     ["docs/STATUS.md: the Next paragraph names reviews r59 and r60, cite audits r44 and r45, code audits r46 and r47, D54 and W1 as landed"]),
    ("STATUS r47 not said to land", [text(STATUS, "f2d02a02) has landed: under M1's own rule", "f2d02a02) says: under M1's own rule")],
     ["docs/STATUS.md: the Next paragraph names reviews r59 and r60"]),
    ("STATUS without W1's report", [text(STATUS, "W1 (`results/h21/w1-report-fixes-20261226.md`, 7cd3d34d)", "W1 (7cd3d34d)")], ["docs/STATUS.md: names W1's report"]),
    ("STATUS D52 paragraph credits r16", [text(STATUS, "would fail. W1 applied r45's replacement text", "would fail. Consistency r16 applied r45's replacement text")],
     ["docs/STATUS.md: the D51, D52 and D53 paragraphs say W1 applied"]),
    ("STATUS D54 paragraph without 'not a significance test'", [text(STATUS, "It is not a significance test, because it was designed after the caption", "It is descriptive, because it was designed after the caption")],
     ["docs/STATUS.md: the D54 paragraph says it is not a significance test"]),
    ("findings without D54's report", [text(FINDINGS, "`results/h21/d54-h28-size-null/report.md`; recounted by code audit r48", "recounted by code audit r48")], ["research/findings.md: item 1 cites D54's report"]),
    ("WHAT_BROKE r46 entry credits r16", [text(BROKE, "W1 applied r46's replacement text to D53's", "consistency r16 applied r46's replacement text to D53's")],
     ["docs/WHAT_BROKE.md: code audits r44 to r46's entries say W1 applied"]),
    ("WHAT_BROKE run-number entry retitled", [text(BROKE, "copied code audit r44's run numbers, which count from 1,", "copied code audit r44's numbering")],
     ["docs/WHAT_BROKE.md: the entry on r44's run numbers is there"]),
    ("WHAT_BROKE r44 entry back to r44's numbers", [text(BROKE, "runs 2 and 5 at route level and runs 1 and 2 at pair level (numbered", "runs 3 and 6 at route level and runs 2 and 3 at pair level (numbered")],
     ["docs/WHAT_BROKE.md: code audit r44's entry names the middle runs from 0"]),
    ("WHAT_BROKE r47 entry retitled", [text(BROKE, "audit M1's ledger missed one look", "audit M1's ledger was short")], ["docs/WHAT_BROKE.md: code audit r47's entry on the missed look"]),
    ("D51 report middle runs in r44's numbers", [text(D51R, "two middle runs are runs 2 and 5 at route level and runs 1 and 2 at pair level.", "two middle runs are runs 3 and 6 at route level and runs 2 and 3 at pair level.")],
     [f"{D51R}: The two middle runs are runs 2 and 5", f"{D51R}: r44's run names (3 and 6) come with 'from 1'"]),
    ("D51 report rising runs 1 to 4", [text(D51R, "On CustomObstacles runs 0 to 3 rise", "On CustomObstacles runs 1 to 4 rise")], [f"{D51R}: On CustomObstacles runs 0 to 3 rise"]),
    ("STATUS middle runs in r44's numbers", [text(STATUS, "route level's runs 2 and 5 kept", "route level's runs 3 and 6 kept")], ["docs/STATUS.md: (with the route level's runs 2 and 5 kept"]),
    ("findings names runs 3 and 6 without 'from 1'", [text(FINDINGS, "short of behaviour (point numbers).", "short of behaviour (point numbers). Runs 3 and 6 are the middle two.")],
     ["research/findings.md: r44's run names (3 and 6) come with 'from 1'"]),
    ("D51 report: a section after the Corrections list", [text(D51R, "## Corrections (W1, 2026-12-26)", "## Corrections (W1, 2026-12-26)\n\n## Notes\n")],
     [f"{D51R}: W1's Corrections list is there and is the last section"]),
    ("D51 report: +0.022 back in the body, above the Corrections list", [text(D51R, "leaves the primary lead at $+0.021$", "leaves the primary lead at $+0.022$")],
     [f"{D51R}: r44 items 4, 6, 7: no '+0.022' is left"]),
    ("D52 report: 'the same 100 pairs' back in the body", [text(D52R, "where the bootstrap resamples the same pairs at every size.", "where the bootstrap resamples the same 100 pairs at every size.")],
     [f"{D52R}: r45 items 3, 6, 7: 'the same 100 pairs' is gone"]),
    ("findings tie order without post hoc", [text(FINDINGS, "order on ties (post hoc) the lead is", "order on ties the lead is")],
     ["research/findings.md: code audit r37's reverse tie order is labelled post hoc"]),
    ("STATUS tie order without post hoc", [text(STATUS, "the reverse order (post hoc) gives", "the reverse order gives")],
     ["docs/STATUS.md: code audit r37's reverse tie order is labelled post hoc"]),
    ("comparison table tie order without post hoc (patch applied)", [("patch",), text(TABLE, "Code audit r37 measured, post hoc, the other order", "Code audit r37 measured the other order")],
     [f"{TABLE}: code audit r37's reverse tie order is labelled post hoc"]),
    ("research-state H28 note without D54 (patch applied)", [("patch",), text(STATE, "D54, post hoc and not a significance test (recounted by code audit r48): random members", "random members")],
     ["research/research-state.yaml: H28's note names D54"]),
    # round 17. NUMBERS rows: D54 as code audit r48 words it, in findings.md, STATUS.md and D54's report
    ("D54 report percentile 5th", [text(D54R, "near the null's 4th percentile", "near the null's 5th percentile")], [f"{D54R}: the relabelled row scores 0.073"]),
    ("D54 report lead end 0.063", [text(D54R, "H28 stays `not_shown` (+0.021 [-0.027, 0.062]).", "H28 stays `not_shown` (+0.021 [-0.027, 0.063]).")],
     [f"{D54R}: At the null median the members add"]),
    ("STATUS D54 back to 'near B1 random'", [text(STATUS, "just above B1 random (0.069), against 0.167", "near B1 random (0.069), against 0.167")],
     ["docs/STATUS.md: Over 10,000 draws that null row scores", "docs/STATUS.md: r48: no paragraph on D54 puts its null near or at B1 random"]),
    ("findings D54 back to 'near B1 random'", [text(FINDINGS, "just above B1 random (0.069, near", "near B1 random (0.069, near")],
     ["research/findings.md: the relabelled row scores 0.073", "research/findings.md: r48: no paragraph on D54 puts its null near or at B1 random"]),
    ("STATUS r48 115 fields", [text(STATUS, "matches all 114 compared fields", "matches all 115 compared fields")], ["docs/STATUS.md: on D54's generator seed it matches all 114"]),
    ("STATUS r48 96.4%", [text(STATUS, "low end (96.3% of draws at or above it)", "low end (96.4% of draws at or above it)")], ["docs/STATUS.md: B1 random sits near the null's low end"]),
    ("D54 report back to 20 seconds", [text(D54R, "Run 2026-12-26 PT: 19.3 seconds", "Run 2026-12-26 PT: 20 seconds")],
     [f"{D54R}: Run 2026-12-26 PT: 19.3", f"{D54R}: r48 :4 and :138"]),
    ("D54 report back to 19.7 seconds", [text(D54R, "took 19.3 seconds (`results.json`", "took 19.7 seconds (`results.json`")], [f"{D54R}: took 19.3 seconds", f"{D54R}: r48 :4 and :138"]),
    ("D54 report 2.5% quantile 0.0685", [text(D54R, "2.5% quantile is 0.0684", "2.5% quantile is 0.0685")], [f"{D54R}: near the null's low end: 96.3%"]),
    ("D54 report top-10 B1 share 56.6%", [text(D54R, "null's median (55.6% of draws", "null's median (56.6% of draws")], [f"{D54R}: On top-10, B1 random (0.0848)"]),
    ("D54 report central range 0.0090", [text(D54R, "(2.5% to 97.5%) is 0.0091 wide", "(2.5% to 97.5%) is 0.0090 wide")], [f"{D54R}: its central 95% range"]),
    ("D54 report top-10 lowest run 4", [text(D54R, "on top-10 run 5's is the lowest", "on top-10 run 4's is the lowest")], [f"{D54R}: Runs 4 and 5, which hold"]),
    # NUMBERS rows: the post hoc D55 in findings.md and STATUS.md
    ("findings D55 B3-behaviour null end 0.083", [text(FINDINGS, "between 0.063 and 0.082, and", "between 0.063 and 0.083, and")], ["research/findings.md: Their nulls have medians"]),
    ("findings D55 tie 0.0005", [text(FINDINGS, "from B3-infraction's by 0.0004 (points", "from B3-infraction's by 0.0005 (points")], ["research/findings.md: So the caption row's margin over its null exceeds"]),
    ("STATUS D55 B3-behaviour null 0.070", [text(STATUS, "B3-behaviour's null scores 0.069 [0.063, 0.082]", "B3-behaviour's null scores 0.070 [0.063, 0.082]")],
     ["docs/STATUS.md: Over 10,000 draws each"]),
    ("STATUS D55 B3-infraction difference 0.0005", [text(STATUS, "differs from B3-infraction's by 0.0004; these", "differs from B3-infraction's by 0.0005; these")],
     ["docs/STATUS.md: exceeds B3-behaviour's by"]),
    ("STATUS D55 936 routes", [text(STATUS, "rows' scores were read and it holds the 963 routes fixed", "rows' scores were read and it holds the 936 routes fixed")],
     ["docs/STATUS.md: designed after the rows' scores were read"]),
    # NUMBERS rows: review r61, cite audit r46 and health check T3 in STATUS.md
    ("STATUS r61 13 on the locked lead", [text(STATUS, "D54), of which the 14 on the locked lead", "D54), of which the 13 on the locked lead")], ["docs/STATUS.md: It raised the count of looks"]),
    ("STATUS cite r46 7 claims", [text(STATUS, "found all 8 of their claims supported", "found all 7 of their claims supported")], ["docs/STATUS.md: it read the next 4 citation uses"]),
    ("STATUS T3 1487 passed", [text(STATUS, "(1488 passed, the same 3", "(1487 passed, the same 3")], ["docs/STATUS.md: at 7cd3d34d the suite has no real failure (1488"]),
    ("STATUS T3 197 tests", [text(STATUS, "under `results/h21/` (198 tests)", "under `results/h21/` (197 tests)")], ["docs/STATUS.md: the 29 test files"]),
    ("STATUS T3 10,707 numbers", [text(STATUS, "none of their 10,706 stored", "none of their 10,707 stored")], ["docs/STATUS.md: rerun with none of their"]),
    ("STATUS T3 5 of 6", [text(STATUS, "first result (6 of 6)", "first result (5 of 6)")], ["docs/STATUS.md: each come before their first result"]),
    # FACT rows: review r61's fixes in the mock and its D54 ledger row
    ("mock r44 terms without post hoc", [text(MOCK, "$-0.011$ and $+0.035$ (code audit, post hoc)", "$-0.011$ and $+0.035$ (code audit)")], ["r58 371"]),
    ("mock looks back to 21", [text(MOCK, "at least 22 analyses looked at this pool", "at least 21 analyses looked at this pool")],
     ["r60 389 to 393", "docs/STATUS.md: the Next paragraph says the mock's count of looks"]),
    ("mock locked looks 13", [text(MOCK, "The 14 that put an interval on the", "The 13 that put an interval on the")], ["r60 389 to 393"]),
    ("mock above-0 looks fifteen", [text(MOCK, "Sixteen put some other interval above 0", "Fifteen put some other interval above 0")], ["r60 389 to 393"]),
    ("mock D54 random floor 0.070", [text(MOCK, "just above the random floor of 0.069", "just above the random floor of 0.070")], ["r61 404"]),
    ("mock D54 back to 'near the random floor'", [text(MOCK, "just above the random floor of 0.069", "near the random floor of 0.069")], ["r61 404"]),
    ("mock D54 answer word changed", [text(MOCK, "``the lead does not come from the sizes''", "``the sizes do not explain the lead''")], ["r61 404"]),
    ("mock without D48's added-note clause", [text(MOCK, ", a note D48 added beyond its plan", "")], ["r61 399, 401, 403, 406"]),
    ("mock second round without post hoc", [text(MOCK, "One rerun, post hoc, has measured it", "One rerun has measured it")], ["r61 399, 401, 403, 406"]),
    ("mock without the in-view clause", [text(MOCK, "each with the locked read known", "each after the result")], ["r61 399, 401, 403, 406"]),
    ("r61 D54 ledger row counts as above 0", [text(R61, "| above 0 for captions | no.", "| above 0 for captions | yes.")],
     ["r61: D54's ledger row is look 20", "docs/STATUS.md: It raised the count of looks"]),
    # FACT rows: code audit r48 and D54
    ("r48 call changed", [text(R48R, "**Call: keep, with corrections in wording.**", "**Call: keep.**")], ["r48: its call is"]),
    ("r48 seed 54 off by 1.7e-3", [text(R48C, "seed 54: 114 fields; largest difference 1.72e-07", "seed 54: 114 fields; largest difference 1.72e-03")],
     ["r48: seed 54 matches D54 within 1e-6", "docs/STATUS.md: on D54's generator seed it matches all 114"]),
    ("r48 seed 48 a quantile 2.72 SEs off", [text(R48C, "z -1.72", "z -2.72")], ["r48: seed 54 matches D54 within 1e-6", "docs/STATUS.md: on D54's generator seed"]),
    ("r48 seed 48 a draw reaches behaviour", [text(R48C, "rank_averaged B3_behaviour at or above D54 0.000000 r48 0.000000", "rank_averaged B3_behaviour at or above D54 0.000000 r48 0.000100")],
     ["r48: seed 54 matches D54 within 1e-6"]),
    ("D54 run took 19.7 s", [edit_json(D54J, set_in(["seconds"], 19.7))],
     ["r48: B1 random is inside D54's null", "docs/STATUS.md: B1 random sits near the null's low end", f"{D54R}: Run 2026-12-26 PT:"]),
    ("D54 B1 random above the null median", [edit_json(D54J, set_in(["readings", "rank_averaged", "places", "B1_random", "value"], 0.0730))],
     ["r48: B1 random is inside D54's null"]),
    ("D54 run 5's top-10 null median not the lowest", [edit_json(D54J, set_in(["per_run", "top10", 5, "null_quantiles", "50"], 0.0860))],
     ["r48: runs 4 and 5 have the highest", f"{D54R}: Runs 4 and 5, which hold"]),
    # FACT rows: the post hoc D55
    ("D55 label without post hoc", [edit_json(D55J, set_in(["label"], "descriptive; not a significance test"))], ["D55 is labelled post hoc"]),
    ("D55 gate row off H28's", [edit_json(D55J, set_in(["gate", "rows", "B3_behaviour", "rank_averaged"], 0.15))], ["D55 is labelled post hoc, descriptive and not a significance test, and its gate"]),
    ("D55 two top-10 draws reach B3-infraction", [edit_json(D55J, set_in(["readings", "B3_infraction", "top10", "real", "at_or_above_count"], 2))], ["D55: no null draw reaches"]),
    ("D55 gap does not add up", [edit_json(D55J, set_in(["comparison", "B3_infraction", "top10", "null_median_gap"], 0.01))], ["D55: caption minus rival is"]),
    ("D55 B3-infraction word changed", [edit_json(D55J, set_in(["comparison", "B3_infraction", "rank_averaged", "word"], "the caption row's margin is the larger"))],
     ["D55: the caption row's margin is the larger against"]),
    # FACT rows: cite audit r46 and health check T3
    ("cite r46 one claim partly", [text(CITE46, "8 supported, 0 partly, 0 unsupported, 0 unverified.", "7 supported, 1 partly, 0 unsupported, 0 unverified.")],
     ["cite audit r46: every claim judged is supported"]),
    ("T3 197 pass", [text(T3R, "All 198 pass, in about", "All 197 pass, in about")], ["T3: all of the uncollected tests pass"]),
    ("T3 one protocol pair fails", [edit_json(T3P, lambda data: data["pairs"][0].update(verdict="fail"))],
     ["T3: all of the uncollected tests pass", "docs/STATUS.md: each come before their first result"]),
    # exact rows: landed names, reports, paragraphs
    ("STATUS r61 not said to land", [text(STATUS, "82e18eab) has landed: it put the post hoc D54", "82e18eab) is merged: it put the post hoc D54")],
     ["docs/STATUS.md: the Next paragraph names review r61, cite audit r46"]),
    ("STATUS cite r46 not said to land", [text(STATUS, "5051c5a8) has landed: no citation", "5051c5a8) says: no citation")],
     ["docs/STATUS.md: the Next paragraph names review r61, cite audit r46"]),
    ("STATUS r48 not said to land", [text(STATUS, "and so has code audit r48", "and code audit r48 too")],
     ["docs/STATUS.md: the Next paragraph names review r61, cite audit r46"]),
    ("STATUS D55 not said to land", [text(STATUS, "edca56ed) has landed (below), and so has code audit r49", "edca56ed) is in (below), and so has code audit r49")],
     ["docs/STATUS.md: the Next paragraph names review r61, cite audit r46"]),
    ("STATUS T3 not said to land", [text(STATUS, "Health check T3 (below, 431359fe) has landed.", "Health check T3 (below, 431359fe) is in.")],
     ["docs/STATUS.md: the Next paragraph names review r61, cite audit r46"]),
    ("STATUS without T3's report", [text(STATUS, "431359fe; `results/h21/test-health-20261226-t3/report.md`, measured", "431359fe, measured")],
     ["docs/STATUS.md: names the reports of review r61, cite audit r46"]),
    ("STATUS D54 paragraph: r48's text not applied", [text(STATUS, "Consistency r17 applied r48's replacement text to that report", "Consistency r17 left r48's text")],
     ["docs/STATUS.md: the D54 paragraph says review r61 printed it"]),
    ("STATUS looks count 21", [text(STATUS, "That 22 does not count", "That 21 does not count")], ["docs/STATUS.md: the Next paragraph says the mock's count of looks"]),
    ("STATUS D55 paragraph: r49's text not applied", [text(STATUS, "Consistency r17 applied r49's replacement text to that report", "Consistency r17 left r49's text")],
     ["docs/STATUS.md: the D55 paragraph says it is not a significance test, review r62 printed it"]),
    ("STATUS T3 open item dropped", [text(STATUS, "Open: the `results/h21` tests are still outside `testpaths`.", "Open: none.")],
     ["docs/STATUS.md: T3's open item matches pytest.ini"]),
    ("findings without D55's report", [text(FINDINGS, "`results/h21/d55-h28-rival-size-null/report.md`; recounted by code audit r49", "recounted by code audit r49")], ["research/findings.md: item 1 cites the reports of D55"]),
    ("findings D54 line names r60", [text(FINDINGS, "review r61 put it in the NeurIPS mock paper,", "review r60 put it in the NeurIPS mock paper,")],
     ["research/findings.md: D54's line says code audit r48 recounted it"]),
    ("findings D55 line without r49", [text(FINDINGS, "recounted by code audit r49, `results/h21/code-audit-20261226-r49.md`; not a significance test; review r62", "not a significance test; review r62")],
     ["research/findings.md: D55's line says not a significance test, recounted by code audit r49", "research/findings.md: cites the reports of D56 and code audit r49"]),
    ("findings D54 null called the caption row", [text(FINDINGS, "the relabelled row scores 0.073", "the caption row scores 0.073")],
     ["research/findings.md: r48: no '0.073' for the caption row", "research/findings.md: the relabelled row scores 0.073"]),
    ("D54 report null called the caption row", [text(D54R, "the relabelled row scores 0.073", "the caption row scores 0.073")], [f"{D54R}: r48: no '0.073' for the caption row"]),
    ("D54 report answer unscoped", [text(D54R, "It does not show that the point lead (+0.021, interval includes 0) is real.", "")], [f"{D54R}: r48 :14"]),
    ("D54 report back to 'sits at B1 random'", [text(D54R, "The null sits just above B1 random.", "The null sits at B1 random.")],
     [f"{D54R}: r48 :22", f"{D54R}: r48: no paragraph on D54 puts its null near or at B1 random"]),
    ("D54 report median clause unscoped", [text(D54R, "have the highest rank-averaged null medians", "have the highest null medians")], [f"{D54R}: r48 :71", f"{D54R}: Runs 4 and 5, which hold"]),
    ("D54 report D47 found the unit", [text(D54R, "the unit D46 found carrying the lead over behaviour (D47 traced it to one group per run)", "the unit D46 and D47 found carrying the lead over behaviour")],
     [f"{D54R}: r48 :88"]),
    ("D54 report back to 'whole 95% range'", [text(D54R, "its central 95% range (2.5% to 97.5%) is", "its whole 95% range is")], [f"{D54R}: r48 :95", f"{D54R}: its central 95% range"]),
    ("D54 report note on later edits changed", [text(D54R, "Consistency r17 applied them as r48 wrote them", "Consistency r17 applied some of them")], [f"{D54R}: the note on later edits"]),
    ("WHAT_BROKE r16 entry retitled", [text(BROKE, "two of its rows failed when review r61 changed them on purpose", "two of its rows failed")], ["docs/WHAT_BROKE.md: the entry on r16's exact-text rows"]),
    ("WHAT_BROKE r48 entry retitled", [text(BROKE, "D54's proposed findings line called the null row the caption row", "D54's proposed findings line was wrong")], ["docs/WHAT_BROKE.md: code audit r48's entry"]),
    ("WHAT_BROKE r61 entry retitled", [text(BROKE, "a note the post hoc D48 added beyond its plan was printed under", "a note was printed under")], ["docs/WHAT_BROKE.md: review r61's entry on D48's added note"]),
    ("WHAT_BROKE looks entry retitled", [text(BROKE, "each counted the looks at H28's pool differently", "disagreed")], ["docs/WHAT_BROKE.md: the entry on the three counts of looks"]),
    # proposed rows, with the patch applied
    ("research-state H28 note without D55 (patch applied)", [("patch",), text(STATE, "D55, post hoc and not a significance test (recounted by code audit r49): B3-behaviour", "B3-behaviour")],
     ["research/research-state.yaml: H28's note names D55 and code audit r48", "research/research-state.yaml: H28's note names code audit r49"]),
    ("research-state D54 near B1 random (patch applied)", [("patch",), text(STATE, "just above B1 random, so the sizes alone", "near B1 random, so the sizes alone")],
     ["research/research-state.yaml: r48: H28's note does not put D54's null"]),
    # round 17, after the merge of main at 81a00891. NUMBERS rows: D55 (code audit r49's line), review r62, cite audit r47, code audit r49, D56
    ("findings D55 1,000 relabellings", [text(FINDINGS, "every one of 10,000 random relabellings", "every one of 1,000 random relabellings")], ["research/findings.md: also score above every one of 10,000"]),
    ("STATUS r62 13 on the locked lead", [text(STATUS, "at least 22, of which the 14 on the locked lead", "at least 22, of which the 13 on the locked lead")], ["docs/STATUS.md: After ledger rows"]),
    ("STATUS r62 tie 0.000425", [text(STATUS, "that difference of 0.000424 as a bound", "that difference of 0.000425 as a bound")], ["docs/STATUS.md: where an earlier draft had given"]),
    ("STATUS cite r47 3 supported", [text(STATUS, "4 are supported (CAT and SPHINX", "3 are supported (CAT and SPHINX")], ["docs/STATUS.md: of the 7 claims of the next 5"]),
    ("STATUS r49 2.49 SEs", [text(STATUS, "no quantile is more than 2.48 Monte", "no quantile is more than 2.49 Monte")], ["docs/STATUS.md: on D55's generator seed every compared field"]),
    ("STATUS r49 99 of 100", [text(STATUS, "between groups in 100 of 100 checked draws", "between groups in 99 of 100 checked draws")], ["docs/STATUS.md: keeps every overlap between groups"]),
    ("STATUS r49 6 draws", [text(STATUS, "(only 5 of 10,000 null draws reach its score there)", "(only 6 of 10,000 null draws reach its score there)")], ["docs/STATUS.md: (only 5 of 10,000"]),
    ("D55 report CustomObstacles +0.024", [text(D55R, "CustomObstacles (+0.023, though only 5", "CustomObstacles (+0.024, though only 5")], [f"{D55R}: on CustomObstacles (+0.023"]),
    ("D55 report span end 0.0734", [text(D55R, "span 0.0040 (0.0693 to 0.0733)", "span 0.0040 (0.0693 to 0.0734)")], [f"{D55R}: So the three null medians span"]),
    ("D55 report gap +0.0035", [text(D55R, "The gaps between the null medians, +0.0034 and", "The gaps between the null medians, +0.0035 and")], [f"{D55R}: The gaps between the null medians"]),
    ("D55 report caption CustomObstacles +0.241", [text(D55R, "and the caption row's add +0.242 and +0.086", "and the caption row's add +0.241 and +0.086")], [f"{D55R}: where behaviour's members add"]),
    ("findings D56 null end 0.115", [text(FINDINGS, "(m23 0.190 against 0.094 [0.083, 0.114])", "(m23 0.190 against 0.094 [0.083, 0.115])")], ["research/findings.md: (m23 0.190 against"]),
    ("STATUS D56 null end 0.115", [text(STATUS, "(m23 0.190 against 0.094 [0.083, 0.114])", "(m23 0.190 against 0.094 [0.083, 0.115])")], ["docs/STATUS.md: (m23 0.190 against"]),
    ("findings D56 within 0.005", [text(FINDINGS, "lie within 0.006 of each other", "lie within 0.005 of each other")], ["research/findings.md: the five null medians lie within 0.006"]),
    ("STATUS D56 within 0.005", [text(STATUS, "lie within 0.006 of each other", "lie within 0.005 of each other")], ["docs/STATUS.md: the five null medians lie within 0.006"]),
    ("findings D56 16%", [text(FINDINGS, "(0.116 against 0.106, 17% of draws", "(0.116 against 0.106, 16% of draws")], ["research/findings.md: B3-behaviour sits inside its null on the reports'"]),
    ("findings D56 margin +0.054", [text(FINDINGS, "(+0.053 of +0.057 primary;", "(+0.054 of +0.057 primary;")], ["research/findings.md: almost all margin"]),
    ("STATUS D56 lead +0.058", [text(STATUS, "(+0.053 of +0.057; points, no interval)", "(+0.053 of +0.058; points, no interval)")], ["docs/STATUS.md: almost all margin"]),
    ("STATUS D56 1,665 draws", [text(STATUS, "(1,664 of 10,000 draws at or above it)", "(1,665 of 10,000 draws at or above it)")], ["docs/STATUS.md: B3-behaviour sits inside its own null"]),
    ("STATUS D56 595 routes", [text(STATUS, "seeds 24 to 26, 593 routes)", "seeds 24 to 26, 595 routes)")], ["docs/STATUS.md: dev pool (SimLingo seeds 24 to 26"]),
    # FACT rows: review r62, code audit r49, cite audit r47, D55 and D56
    ("mock D55 tie back to 'within'", [text(MOCK, "and differs from the infraction log's by 0.0004", "and lies within 0.0004 of the infraction log's")], ["r62 413, 417"]),
    ("mock D55 B3-infraction median 0.074", [text(MOCK, "their nulls' medians, 0.069 and 0.073, lie near", "their nulls' medians, 0.069 and 0.074, lie near")], ["r62 413, 417"]),
    ("mock count rule without searches", [text(MOCK, "a new reading, random stream or search as well", "a new reading or random stream as well")], ["r62 415, 418"]),
    ("mock nulls said to add an interval", [text(MOCK, "put no new interval on any contrast", "put one new interval on a contrast")], ["r62 415, 418"]),
    ("r62 D55 row counted above 0", [text(R62, "| above 0 for captions | no (settled below, concern 415) | no (settled below, concern 415) |",
                                         "| above 0 for captions | no (settled below, concern 415) | yes (settled below, concern 415) |")],
     ["r62: its two ledger rows", "docs/STATUS.md: After ledger rows", "r60 389 to 393"]),
    ("r49 seed 55 gate failed", [text(R49C, "== seed 55, 10000 draws, gate True", "== seed 55, 10000 draws, gate False")], ["r49: seed 55 matches D55 exactly"]),
    ("r49 seed 55 a real row off", [text(R49C, "B1_random: largest |difference| 0.00e+00\n  B3_behaviour rank_averaged MC SE: median 0.00007, 2.5% 0.00005",
                                         "B1_random: largest |difference| 1.00e-04\n  B3_behaviour rank_averaged MC SE: median 0.00007, 2.5% 0.00005")], ["r49: seed 55 matches D55 exactly"]),
    ("r49 seed 49 2.58 SEs", [text(R49C, "largest z -2.48 at 0.5%", "largest z -2.58 at 0.5%")], ["r49: seed 55 matches D55 exactly", "docs/STATUS.md: on D55's generator seed"]),
    ("r49 call changed", [text(R49R, "**Call: keep, with corrections in wording.**", "**Call: keep.**")], ["r49: its call is"]),
    ("r49 own stream look 24", [text(R49R, "this audit's seed-49 stream is look 23", "this audit's seed-49 stream is look 24")],
     ["r49: its own stream is look 23", "docs/STATUS.md: the Next paragraph says the mock's count of looks"]),
    ("D55 behaviour adds +0.05 on CustomObstacles", [edit_json(D55J, set_in(["per_unit", "B3_behaviour", "F2D_CustomObstacles", "real_minus_null_mean"], 0.05))],
     ["r49: B3-behaviour's members add a little"]),
    ("D55 medians 0.0038 apart", [edit_json(D55J, set_in(["comparison", "B3_infraction", "rank_averaged", "rival_null_median"], 0.0731))],
     ["D55: the three null medians are more than 0.004 apart"]),
    ("cite r47 one claim partly", [text(CITE47, "**4 supported, 0 partly, 0 unsupported, 3 unverified.**", "**4 supported, 1 partly, 0 unsupported, 2 unverified.**")],
     ["cite audit r47: of the claims judged"]),
    ("D56 label without dev data", [edit_json(D56J, set_in(["label"], "post hoc, descriptive; not a significance test"))], ["D56 is labelled post hoc, dev data"]),
    ("D56 a draw reaches m23", [edit_json(D56J, set_in(["readings", "m23", "primary", "rank_averaged", "real", "at_or_above_count"], 1))], ["D56: every row sits above every draw"]),
    ("D56 named top-10 gap does not add up", [edit_json(D56J, set_in(["comparison", "named", "top10", "null_median_gap"], 0.01))], ["D56: the five null medians lie within 0.006, and m23"]),
    ("D56 j09 null median 0.0970", [edit_json(D56J, set_in(["readings", "j09", "primary", "rank_averaged", "null", "quantiles", "50"], 0.0970))],
     ["D56: the five null medians lie within 0.006, and m23"]),
    # exact rows: landed names, reports, paragraphs, D55's report, the tie, WHAT_BROKE
    ("STATUS r62 not said to land", [text(STATUS, "1a35f84e) has landed: it put the post hoc D55", "1a35f84e) is merged: it put the post hoc D55")],
     ["docs/STATUS.md: the Next paragraph names review r62, cite audit r47", "docs/STATUS.md: the Next paragraph names the latest review, r62"]),
    ("STATUS cite r47 not said to land", [text(STATUS, "74ece04a) has landed: no citation", "74ece04a) says: no citation")],
     ["docs/STATUS.md: the Next paragraph names review r62, cite audit r47", "docs/STATUS.md: the Next paragraph names the latest cite audit, r47"]),
    ("STATUS r49 not said to land", [text(STATUS, "and so has code audit r49", "and code audit r49 too")],
     ["docs/STATUS.md: the Next paragraph names review r62, cite audit r47", "docs/STATUS.md: the Next paragraph names the latest code audit, r49"]),
    ("STATUS D56 not said to land", [text(STATUS, "a size-matched null on the H21b dev pool, has landed (below);", "a size-matched null on the H21b dev pool, is in (below);")],
     ["docs/STATUS.md: the Next paragraph names review r62, cite audit r47"]),
    ("STATUS without cite r47's report", [text(STATUS, "(`results/h21/cite-audit-20261226-r47.md`, 74ece04a)", "(74ece04a)")], ["docs/STATUS.md: names the reports of review r62, cite audit r47"]),
    ("STATUS D56 called a look", [text(STATUS, "D56 is not a look at H28's pool and is not in the mock paper", "D56 is not in the mock paper")],
     ["docs/STATUS.md: the Next paragraph says D56 is not a look"]),
    ("STATUS D56 paragraph without its limits", [text(STATUS, "It is not a significance test, it has no independent recount yet, and it is not a look at H28's pool.", "It has no recount yet.")],
     ["docs/STATUS.md: the D56 paragraph says dev data"]),
    ("findings without D56's report", [text(FINDINGS, "`results/h21/d56-h21b-size-null/report.md`): with each", "with each")], ["research/findings.md: cites the reports of D56 and code audit r49"]),
    ("findings D56 line without dev data", [text(FINDINGS, "(D56, post hoc, descriptive, dev data, not evidence: H21b chose m23; not a significance test;", "(D56, post hoc, descriptive;")],
     ["research/findings.md: D56's line says dev data"]),
    ("STATUS D55 tie 'to within'", [text(STATUS, "differs from B3-infraction's by 0.0004; these", "matches B3-infraction's to within 0.0004; these")], ["docs/STATUS.md: r62 417"]),
    ("findings D55 tie 'equals ... to'", [text(FINDINGS, "differs from B3-infraction's by 0.0004 (points", "equals B3-infraction's to +0.0004 (points")], ["research/findings.md: r62 417"]),
    ("D55 report tie 'within'", [text(D55R, "*about the same margin*. The tie of -0.0002", "*about the same margin*, to within 0.0004. The tie of -0.0002")], [f"{D55R}: r62 417"]),
    ("D55 report back to 'add almost nothing'", [text(D55R, "add little over random members on CustomObstacles", "add almost nothing over random members on CustomObstacles")], [f"{D55R}: r49 :115"]),
    ("D55 report 'real head start' back", [text(D55R, "So the three null medians span 0.0040", "So the group shapes hand no row a real head start, and the three null medians span 0.0040")], [f"{D55R}: r49 :123"]),
    ("D55 report 'Neither depends' back", [text(D55R, "The gaps between the null medians, +0.0034 and -0.0006,", "Neither depends on the rows' group sizes. The gaps between the null medians, +0.0034 and -0.0006,")],
     [f"{D55R}: r49 :125"]),
    ("D55 report note on later edits changed", [text(D55R, "Consistency r17 applied them as r49 wrote them", "Consistency r17 applied some of them")], [f"{D55R}: the note on later edits says r17 applied r49's"]),
    ("WHAT_BROKE tie entry retitled", [text(BROKE, '"to within 0.0004" for a difference of 0.000424', '"to within 0.0004"')], ["docs/WHAT_BROKE.md: the entry on 'within' for a rounded tie"]),
    ("STATUS D55 paragraph waits for the mock again", [text(STATUS, "Review r62 printed it in the mock paper's Appendix E and raised the post hoc count from 54 to 55.",
                                                            "The post hoc D55 is not yet in the mock paper.")],
     ["docs/STATUS.md: no sentence still waits for D55 (the mock names it)", "docs/STATUS.md: the D55 paragraph says it is not a significance test, review r62"]),
    ("WHAT_BROKE r49 entry retitled", [text(BROKE, "report said behaviour's groups do no better than random on CustomObstacles", "report was loose")], ["docs/WHAT_BROKE.md: code audit r49's entry"]),
]


def apply(step):
    if step[0] == "patch":
        subprocess.run(["git", "apply", str(REPO / "results/h21/consistency-20261226-r17/proposals.patch")], cwd=SCRATCH, check=True)
        return
    path = SCRATCH / step[1]
    if step[0] == "new":
        path.write_text("placeholder for a mutation case\n")
    elif step[0] == "text":
        body = path.read_text()
        pattern = r"\s+(?:>\s+)?".join(re.escape(word) for word in step[2].split())  # a line break inside a quote carries "> "
        found = len(re.findall(pattern, body))
        assert found == 1, (step[1], step[2][:60], found)
        path.write_text(re.sub(pattern, lambda _: step[3], body))
    elif step[0] == "json":
        data = json.loads(path.read_text())
        step[2](data)
        path.write_text(json.dumps(data))
    else:
        step[2](path)


import os

PRISTINE = SCRATCH.with_name(SCRATCH.name + "-pristine")
PATCHED = [line.split(" b/")[1] for line in (REPO / "results/h21/consistency-20261226-r17/proposals.patch").read_text().splitlines()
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
        if (PRISTINE / rel).exists():
            shutil.copyfile(PRISTINE / rel, SCRATCH / rel)
        else:
            (SCRATCH / rel).unlink()
    hit = all(any(want in line for line in new_bad) for want in expected)
    extra = [line for line in new_bad if not any(want in line for want in expected)]
    caught += hit
    print(("caught " if hit else "MISSED ") + name + f" ({len(new_bad)} rows)" + ("; also: " + " | ".join(extra) if extra else ""))
    if not hit:
        print("  expected:", expected)
        print("  got:", new_bad)
after, after_last = run()
print(f"{caught} of {len(CASES)} edits caught; scratch restored: {after == BASE}")
