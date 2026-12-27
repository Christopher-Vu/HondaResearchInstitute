"""Fact check F10: judge every claim on the side-document lines that changed since fact check F6 landed.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-f10/recount.py > results/h21/factcheck-f10/recount.txt

F6 landed in 4e66aa20 (2026-12-25 21:57 PT; the first commit on main's first-parent line that holds it). Between it and HEAD
the side mock (docs/mock-paper/ outside neurips/), the poster and the research page did not change, and neither did the
comparison table, so the changed lines are in research/findings.md (FIND), docs/STATUS.md (STAT) and
research/research-state.yaml (STATE). The four merges 3d46d007, 5753d727, 367bbc91 and 865373a2 change none of them.

Method as F6's. Each row: id, document, file:line, claim, printed, value read from the source, source, verdict, note.
S = supported, W = wrong, U = unsupported or not checkable here. A printed number is S when the source value rounds to it at
the printed precision. Every printed needle must sit on the named line or the two after it, and that span must touch a
changed line; otherwise the run stops. Documents are read at HEAD with git show; sources from the working tree (clean at
HEAD). The last part lists every changed line that holds a digit, a backticked path or a locked word and that no claim covers.

Reads committed json and md under results/, protocols, the NeurIPS mock's main.tex and PDF (read only) and git metadata. It
opens nothing under gaps/sealed/, no UniAD data file, no H29 output (only its protocol and the route manifest and seed
configs, read only; results/h29 is checked for existence only), no TF++ seed 107-118 file and not VARIANTS.md.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "4e66aa20"
HEAD = "865373a2"
OUT = Path(__file__).resolve().parent


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()


def ok_git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True).returncode == 0


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def load(p):
    return json.loads(text(p))


def lines_of(p):
    return text(p).splitlines()


DOCS = {"FIND": "research/findings.md", "STAT": "docs/STATUS.md", "STATE": "research/research-state.yaml"}
DOC = {k: git("show", f"{HEAD}:{p}").splitlines() for k, p in DOCS.items()}
UNCHANGED = {"side mock": ["docs/mock-paper/main.tex", "docs/mock-paper/mock-paper.pdf"],
             "poster": ["poster", "dashboard/src/components/poster", "dashboard/src/app/(berkeley)/poster", "dashboard/public/poster"],
             "research page": ["dashboard/src/app/research", "dashboard/src/components/research", "dashboard/src/lib/research.ts"],
             "comparison table": ["docs/research/comparison-table.md"]}
UNCHANGED_DIFF = {k: git("diff", "--stat", BASE, HEAD, "--", *v) for k, v in UNCHANGED.items()}
SIDE_MOCK_DIFF = git("diff", "--stat", BASE, HEAD, "--", "docs/mock-paper", ":!docs/mock-paper/neurips")
NAMED_MERGES = {m: git("diff", "--name-only", f"{m}^1", m) for m in ("3d46d007", "5753d727", "367bbc91", "865373a2")}


def changed_lines(path):
    out = set()
    for ln in git("diff", "-U0", BASE, HEAD, "--", path).splitlines():
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", ln)
        if m:
            start, count = int(m.group(1)), int(m.group(2) or 1)
            out.update(range(start, start + count))
    return out


CHANGED = {k: changed_lines(p) for k, p in DOCS.items()}
rows, LINE_ERRORS, COVER = [], [], {k: set() for k in DOCS}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("**", ""))


def span_text(doc, line, n):
    return norm(" ".join(DOC[doc][line - 1:line - 1 + n]))


def on_line(doc, line, needles):
    for n in (1, 2, 3):
        t = span_text(doc, line, n)
        if all(x in t for x in needles):
            span = set(range(line, line + n))
            if not span & CHANGED[doc]:
                LINE_ERRORS.append(f"{DOCS[doc]}:{line} is not a changed line")
            COVER[doc].update(span & CHANGED[doc])
            return
    LINE_ERRORS.append(f"{DOCS[doc]}:{line} does not show {[x for x in needles if x not in span_text(doc, line, 3)]}")


def decimals(s):
    s = s.replace("−", "-").lstrip("+-").replace(",", "").rstrip("%×x")
    return len(s.split(".")[1]) if "." in s else 0


def agrees(printed, value):
    q = 10 ** -decimals(printed)
    return abs(float(printed.replace("−", "-").replace(",", "").rstrip("%")) - value) <= q / 2 + 1e-9


def add(doc, line, claim, printed, value, source, verdict, note=""):
    rows.append([doc, f"{DOCS[doc]}:{line}", claim, printed, value, source, verdict, note])


def num(doc, line, claim, printed, values, source, needles=None, note=""):
    printed = printed if isinstance(printed, list) else [printed]
    values = values if isinstance(values, list) else [values]
    on_line(doc, line, needles if needles is not None else printed)
    good = len(printed) == len(values) and all(agrees(p, v) for p, v in zip(printed, values))
    add(doc, line, claim, " ".join(printed), " ".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in values),
        source, "S" if good else "W", note)


def judge(doc, line, claim, needles, value, source, good, note="", bad="W"):
    on_line(doc, line, needles)
    add(doc, line, claim, needles[0], value, source, "S" if good else bad, note)


def find(src, phrase):
    """Line of the first occurrence of phrase in src, whitespace and ** ignored, or 0."""
    acc, offs = "", []
    for ln in lines_of(src):
        offs.append(len(acc))
        acc = norm(acc + norm(ln) + " ")
    k = acc.find(norm(phrase))
    return 0 if k < 0 else max(i for i, o in enumerate(offs) if o <= k) + 1


def has(doc, line, claim, needles, src, phrases, note="", bad="U"):
    """The source file holds every phrase (whitespace and bold marks ignored)."""
    found = {p: find(src, p) for p in phrases}
    missing = [p for p, n in found.items() if not n]
    where = f"{src}:" + ",".join(str(n) for n in found.values() if n)
    judge(doc, line, claim, needles, where, where, not missing, note or (f"source lacks {missing}" if missing else ""), bad)


def commit(doc, line, claim, needles, sha, words, when=None, path=None, note=""):
    """A named commit: on main's history, its subject or the subjects it merges name the work, the named file exists in it,
    and its commit time starts with `when` (YYYY-MM-DD HH:MM) when one is printed."""
    info = git("show", "-s", "--format=%h|%ad|%s", "--date=format:%Y-%m-%d %H:%M:%S", sha)
    msgs = (info + " " + git("log", "--format=%s", f"{sha}^1..{sha}")).lower() if info else ""
    good = bool(info) and all(w in msgs for w in words) and ok_git("merge-base", "--is-ancestor", sha, HEAD)
    if path:
        good = good and ok_git("cat-file", "-e", f"{sha}:{path}")
    if when and info:
        good = good and info.split("|")[1].startswith(when)
    judge(doc, line, claim, needles, info.replace("|", " ") if info else "no such commit", f"git show {sha}", good, note)


def iv(d, a="delta", b="interval"):
    return [d[a], d[b][0], d[b][1]]


def pm(values):
    return [f"{v:+.3f}" if i == 0 else f"{v:.3f}" for i, v in enumerate(values)]


def protocol_alone(sha, folder):
    return git("show", "--name-only", "--format=", sha).split() == [f"docs/research/experiments/{folder}/protocol.md"]


# ---------------------------------------------------------------- sources
def R(folder):
    return load(f"results/h21/{folder}/results.json")


D45, D48, D50, D51, D52, D53, D54, D55, D56 = (R(f) for f in (
    "unit-reliance", "d48-h28-metric-interval", "d50-h28-pair-influence", "d51-h28-pair-collapsed", "d52-h28-seed-count",
    "d53-h28-run-count", "d54-h28-size-null", "d55-h28-rival-size-null", "d56-h21b-size-null"))
P = {k: f"results/h21/{f}/results.json" for k, f in (
    ("D45", "unit-reliance"), ("D48", "d48-h28-metric-interval"), ("D50", "d50-h28-pair-influence"),
    ("D51", "d51-h28-pair-collapsed"), ("D52", "d52-h28-seed-count"), ("D53", "d53-h28-run-count"),
    ("D54", "d54-h28-size-null"), ("D55", "d55-h28-rival-size-null"), ("D56", "d56-h21b-size-null"))}
REP = {k: v.replace("results.json", "report.md") for k, v in P.items()}
R27_31 = load("results/h28/read-s27-31.json")
CA = {n: f"results/h21/code-audit-2026122{d}-r{n}.md" for n, d in (
    (37, "4"), (40, "4"), (41, "4"), (42, "4"), (43, "5"), (44, "5"), (45, "5"), (46, "6"), (47, "6"), (48, "6"), (49, "6"), (50, "6"))}
RV = {n: f"results/h21/review-2026122{d}-r{n}.md" for n, d in (
    (53, "4"), (54, "4"), (55, "5"), (56, "5"), (57, "5"), (58, "5"), (59, "6"), (60, "6"), (61, "6"), (62, "6"), (63, "6"),
    (64, "6"), (65, "6"))}
CITE = {40: "results/h21/cite-audit-neurips-20261224-r40.md", 41: "results/h21/cite-audit-neurips-20261225-r41.md",
        42: "results/h21/cite-audit-neurips-20261225-r42.md", 43: "results/h21/cite-audit-20261225-r43.md",
        44: "results/h21/cite-audit-20261226-r44.md", 45: "results/h21/cite-audit-20261226-r45.md",
        46: "results/h21/cite-audit-20261226-r46.md", 47: "results/h21/cite-audit-20261226-r47.md"}
M1, M1L = "results/h21/m1-h28-posthoc-chain/report.md", "results/h21/m1-h28-posthoc-chain/ledger.md"
R47L = "results/h21/code-audit-20261226-r47/ledger.tsv"
W1 = "results/h21/w1-report-fixes-20261226.md"
T3 = "results/h21/test-health-20261226-t3/report.md"
F5, F6, F7 = ("results/h21/factcheck-mock-20261225/report.md", "results/h21/factcheck-f6/report.md",
              "results/h21/factcheck-mock-20261226-f7/report.md")
C16, C17 = "results/h21/consistency-20261225-r16/report.md", "results/h21/consistency-20261226-r17/report.md"
H29 = "docs/research/experiments/h29-fresh-tfpp-captions/protocol.md"
NEU = "docs/mock-paper/neurips/main.tex"
NEU_LINES = lines_of(NEU)
DT = D48["decision_table"]


def cell(pool, tie, metric, method):
    return next(r for r in DT if (r["pool"], r["tie"], r["metric"], r["method"]) == (pool, tie, metric, method))


# The NeurIPS mock at HEAD: its count of reported post hoc checks, the uncounted floor and the count of looks at H28's pool
COUNT_LINE = next(i + 1 for i, t in enumerate(NEU_LINES) if re.search(r"\d+ reported here and at least \w+ not", t) and not t.lstrip().startswith("%"))
COUNT_M = re.search(r"(\d+) reported here and at least (\w+) not", NEU_LINES[COUNT_LINE - 1])
COUNT_NOW, UNCOUNTED_NOW = int(COUNT_M.group(1)), COUNT_M.group(2)
LOOKS_LINE = next(i + 1 for i, t in enumerate(NEU_LINES) if "analyses looked at this pool after the result" in t and not t.lstrip().startswith("%"))
LOOKS_NOW = int(re.search(r"at least (\d+) analyses", " ".join(NEU_LINES[LOOKS_LINE - 2:LOOKS_LINE])).group(1))
NEU_SRC = (f"{NEU}:{COUNT_LINE} ('{COUNT_NOW} reported here and at least {UNCOUNTED_NOW} not'); review r63 "
           f"({RV[63]}, 'at least eight' -> 'at least nine', D56 not printed); review r64 ({RV[64]}, 55 -> 56, D57)")


def pdf_pages(rev):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
        tmp.write(subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:docs/mock-paper/neurips/mock-paper-neurips.pdf"],
                                 capture_output=True).stdout)
        tmp.flush()
        out = subprocess.run(["pdfinfo", tmp.name], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))


PAGES = {r: pdf_pages(c) for r, c in (("r59", "417e4111"), ("r60", "f20dd13a"), ("r61", "c228bd6d"), ("r62", "1a35f84e"), ("HEAD", HEAD))}

# ================================================================ research/findings.md
F = "FIND"
p5r = cell("P5", "reversed", "rank_averaged", "percentile")
num(F, 22, "H28 lead with the reverse tie order", pm(iv(p5r)), iv(p5r), P["D48"] + " decision_table P5 reversed rank_averaged percentile")
has(F, 22, "the reverse tie order is post hoc: code audit r37 had no plan", ["order on ties (post hoc)"], M1L,
    ["| 4 | Code audit r37, reverse tie order | bd088ec0 | no plan |"])
same_words = all(cell(p, "locked", "rank_averaged", "percentile")["word"] == cell(p, "reversed", "rank_averaged", "percentile")["word"]
                 for p in ("P5", "P3", "P2"))
judge(F, 22, "no pool's word changes under the reverse tie order", ["no pool's word changes"], "P5/P3/P2 percentile words equal",
      P["D48"] + " decision_table", same_words)
has(F, 22, "on the test pools the tie order's effect is unmeasured", ["on the test pools this is unmeasured"], CA[37],
    ["Its effect on the three test pools is not measured"])
has(F, 47, "D49 recounted by code audit r42", ["code audit r42, `results/h21/code-audit-20261224-r42.md`"], CA[42],
    ["1,147 numbers"])
has(F, 47, "review r54 put D49 in the NeurIPS mock", ["review r54 put it in the NeurIPS mock paper)"], RV[54], ["D49"])

# D50
judge(F, 53, "D50 protocol e1da2892, committed alone", ["D50, protocol e1da2892"], D50["protocol_commit"], P["D50"] + "; git show e1da2892",
      D50["protocol_commit"] == "e1da2892" and protocol_alone("e1da2892", "d50-h28-pair-influence"))
has(F, 53, "D50 recounted by code audit r43", ["recounted by", "code audit r43"], CA[43], ["It matches all 1,570 numbers in D50's"])
has(F, 54, "review r56 put D50 in the NeurIPS mock", ["review r56 put it in the NeurIPS mock paper"], RV[56], ["D50 enters Appendix E"])
qb = D50["readings"]["keep"]["quantities"]["Q_b"]
num(F, 55, "one of 100 pairs left out leaves the lead between", ["+0.013", "+0.031"],
    [qb["without_spread"]["min"], qb["without_spread"]["max"]], P["D50"] + " readings.keep.quantities.Q_b.without_spread")
two = qb["top_k"]["sets"]["2"]
fb2 = all(D50["failing_pairs"][p]["failing_slice_units"].keys() == {"F2D_FullyBlocked"} for p in two["pairs"])
num(F, 56, "two FullyBlocked pairs hold up (drop, of the lead)", ["+0.015", "+0.021"], [two["drop"], qb["full"]],
    P["D50"] + " Q_b.top_k.sets['2']", note=f"share {qb['top_k']['shares']['2']:.3f} ('three quarters'); both FullyBlocked: {fb2}")
gr = qb["greedy"]
num(F, 56, "three of FullyBlocked's four pairs removed (greedy)", ["-0.034"], [gr["steps"][-1]["value"]], P["D50"] + " Q_b.greedy",
    note=f"greedy set {gr['set']}")
has(F, 56, "mostly through a one-route B3-behaviour group", ["mostly", "through a one-route B3-behaviour group"], REP["D50"],
    ["single failing FullyBlocked route"])
has(F, 57, "the greedy set is the only set of up to three pairs (code audit r43's exhaustive search)",
    ["the only such set of up to three pairs, by code audit r43's"], CA[43],
    ["greedy set is the only set of up to three pairs that turns the lead to zero or below"])
judge(F, 58, "both of code audit r38's readings agree", ["both of code audit r38's readings agree"], json.dumps(D50["agreement"]["Q_b"]),
      P["D50"] + " agreement.Q_b", D50["agreement"]["Q_b"]["agree"] is True)
has(F, 58, "CustomObstacles' share is spread over its ten pairs, which pull both ways", ["spread over its ten pairs, which"], REP["D50"],
    ["spread over its 10 pairs, and they pull both ways"])

# D51
judge(F, 60, "D51 protocol 63a1934e, committed alone", ["D51, protocol 63a1934e"], D51["protocol_commit"], P["D51"] + "; git show 63a1934e",
      D51["protocol_commit"] == "63a1934e" and protocol_alone("63a1934e", "d51-h28-pair-collapsed"))
has(F, 61, "D51 recounted by code audit r44", ["code audit r44, `results/h21/code-audit-20261225-r44.md`"], CA[44],
    ["It matches all 1,620"])
has(F, 61, "review r57 put D51 in the NeurIPS mock", ["review r57 put it in the NeurIPS mock paper"], RV[57], ["D51 enters Appendix E"])
C = D51["cells"]
num(F, 62, "any-copy lead over B3-behaviour", pm(iv(C["any"]["rank_averaged"]["contrasts"]["B3_behaviour"])),
    iv(C["any"]["rank_averaged"]["contrasts"]["B3_behaviour"]), P["D51"] + " cells.any.rank_averaged.contrasts.B3_behaviour")
num(F, 63, "route-level lead over B3-behaviour", pm(iv(C["route"]["rank_averaged"]["contrasts"]["B3_behaviour"])),
    iv(C["route"]["rank_averaged"]["contrasts"]["B3_behaviour"]), P["D51"] + " cells.route.rank_averaged.contrasts.B3_behaviour")
ans = D51["answer"]
judge(F, 63, "the fixed headline 'sign flips' comes only from caption minus B3-infraction", ["fixed headline, \"sign flips\", comes only from"],
      json.dumps(ans["contrasts"]), P["D51"] + " answer",
      ans["headline"] == "sign flips" and [k for k, v in ans["contrasts"].items() if v == "sign flips"] == ["B3_infraction"])
bi = C["any"]["rank_averaged"]["contrasts"]["B3_infraction"]
num(F, 64, "caption minus B3-infraction, route then any-copy", ["-0.0002", "+0.004", "-0.030", "0.042"],
    [C["route"]["rank_averaged"]["contrasts"]["B3_infraction"]["delta"]] + iv(bi), P["D51"] + " cells.*.rank_averaged.contrasts.B3_infraction")
num(F, 64, "caption minus m23 at pair level", ["-0.042", "-0.113", "0.045"], iv(C["any"]["rank_averaged"]["contrasts"]["m23"]),
    P["D51"] + " cells.any.rank_averaged.contrasts.m23", needles=["(-0.042", "[-0.113, 0.045]"])
fbt = [C[r]["rank_averaged"]["contrasts"]["B3_behaviour"]["unit_terms"]["F2D_FullyBlocked"] for r in ("route", "any")]
num(F, 65, "FullyBlocked's term, route then any-copy", ["+0.014", "-0.009"], fbt, P["D51"] + " unit_terms.F2D_FullyBlocked")
fg = D51["focus_groups"]["F2D_FullyBlocked"]["any"]
one_route = [g for g in fg["rows"]["B3_behaviour"][0] if g[0] == 1]
judge(F, 66, "B3-behaviour's one-route f2d-30 group holds a quarter of the unit", ["one-route `f2d-30` group then holds a quarter"],
      f"one-route groups (size, Jaccard) {one_route}; unit items {fg['unit_items']}", P["D51"] + " focus_groups.F2D_FullyBlocked.any",
      any(abs(g[1] - 0.25) < 1e-9 for g in one_route) and len(fg["unit_items"]) == 4, note="Jaccard 0.25 with a 4-item unit: one item")
co = C["any"]["rank_averaged"]["contrasts"]["B3_behaviour"]["unit_terms"]["F2D_CustomObstacles"]
num(F, 66, "CustomObstacles' term at pair level, more than the whole lead", ["+0.043"], [co], P["D51"] + " unit_terms.F2D_CustomObstacles",
    note=f"lead {C['any']['rank_averaged']['contrasts']['B3_behaviour']['delta']:.4f}; more: {co > C['any']['rank_averaged']['contrasts']['B3_behaviour']['delta']}")
has(F, 67, "both directions hold whichever caption runs are the middle two (code audit r44)", ["both directions hold whichever caption runs"],
    CA[44], ["Both directions hold"])
num(F, 67, "majority-rule lead", ["+0.005"], [C["majority"]["rank_averaged"]["contrasts"]["B3_behaviour"]["delta"]],
    P["D51"] + " cells.majority.rank_averaged")
sides = {r: C[r]["top10"]["contrasts"]["B3_behaviour"]["side"] for r in ("route", "any", "majority", "merged")}
num(F, 68, "top-10 lead when twin routes merge with their pair", pm(iv(C["merged"]["top10"]["contrasts"]["B3_behaviour"])),
    iv(C["merged"]["top10"]["contrasts"]["B3_behaviour"]), P["D51"] + " cells.merged.top10")
judge(F, 68, "the top-10 lead includes 0 only under the merged rule", ["includes 0 only when twin routes merge"], json.dumps(sides),
      P["D51"] + " cells.*.top10.contrasts.B3_behaviour.side", [r for r, s in sides.items() if s == "includes 0"] == ["merged"])

# D52
judge(F, 69, "D52 protocol 273598c3, committed alone", ["D52, protocol 273598c3"], D52["protocol_commit"], P["D52"] + "; git show 273598c3",
      D52["protocol_commit"] == "273598c3" and protocol_alone("273598c3", "d52-h28-seed-count"))
has(F, 70, "D52 recounted by code audit r45", ["audit r45, `results/h21/code-audit-20261225-r45.md`"], CA[45], ["It matches all 3,060 numbers in D52's"])
has(F, 70, "review r58 put D52 in the NeurIPS mock", ["review r58 put it in the NeurIPS mock paper"], RV[58], ["D52 enters Appendix E"])
subs = D52["subsets"]
judge(F, 70, "all 31 subsets; caption minus B3-behaviour includes 0 on every one", ["all 31 subsets", "includes 0 on every subset"],
      f"{len(subs)} subsets, words {sorted({v['scorer']['rank_averaged']['minus']['B3_behaviour']['word'] for v in subs.values()})}",
      P["D52"] + " subsets", len(subs) == 31 and {v["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["word"] for v in subs.values()} == {"includes 0"})
rd = D52["readings"]


def per_size(key, field):
    return [rd[key]["per_size"][s][field] for s in "12345"]


ms, md = per_size("scorer:rank_averaged:B3_behaviour", "mean_point"), per_size("empty_dropped:rank_averaged:B3_behaviour", "mean_point")
num(F, 72, "mean per size, kept-place rule (min, max)", ["+0.014", "+0.021"], [min(ms), max(ms)], P["D52"] + " readings.scorer:rank_averaged:B3_behaviour.per_size")
num(F, 72, "mean per size, dropped rule (min, max)", ["+0.009", "+0.021"], [min(md), max(md)], P["D52"] + " readings.empty_dropped:rank_averaged:B3_behaviour.per_size",
    needles=["+0.009", "to +0.021 when such groups are dropped"])
has(F, 72, "keeping an emptied group's place is what the scorer does", ["keeps its place, as the scorer does"], REP["D52"],
    ["keeps the first emptied group"], bad="U")
inside = all(rd[k]["against_five"]["by_size"][s]["place"] == "inside the spread" for k in ("scorer:rank_averaged:B3_behaviour",
             "empty_dropped:rank_averaged:B3_behaviour") for s in "1234")
judge(F, 73, "the five-seed point lies inside every smaller size's range under both rules", ["inside every smaller size's range under both"],
      "against_five.by_size.1-4.place", P["D52"] + " readings.*:rank_averaged:B3_behaviour.against_five", inside)
mw = per_size("scorer:rank_averaged:B3_behaviour", "mean_width")
num(F, 74, "mean width on one seed and on five; log-log slope", ["0.124", "0.089", "-0.19"],
    [mw[0], mw[4], rd["scorer:rank_averaged:B3_behaviour"]["width_fit"]["primary_per_size_means"]["slope"]], P["D52"] + " per_size.mean_width, width_fit")
judge(F, 74, "narrows more slowly than 1/sqrt(seeds)", ["narrows more slowly than 1/sqrt(seeds)"],
      rd["scorer:rank_averaged:B3_behaviour"]["width_fit"]["primary_per_size_means"]["word"], P["D52"] + " width_fit",
      rd["scorer:rank_averaged:B3_behaviour"]["width_fit"]["primary_per_size_means"]["word"] == "shrinks slower than 1/sqrt(seeds)")
has(F, 74, "the protocol guessed this because the same pairs are resampled", ["The protocol", "guessed this because the same pairs"],
    "docs/research/experiments/d52-h28-seed-count/protocol.md", ["The bootstrap resamples the same 100 pairs at every size"])
p99 = sorted(k for k, v in subs.items() if v["pairs"] == 99)
judge(F, 75, "100 pairs, or 99 on the seven subsets drawn only from seeds 28 to 30 (fact check F7)", ["(100, or 99 on the seven subsets"],
      f"99 on {p99}", P["D52"] + " subsets.*.pairs; " + F7,
      len(p99) == 7 and all(set(k.split("+")) <= {"28", "29", "30"} for k in p99)
      and all(v["pairs"] == 100 for k, v in subs.items() if k not in p99) and find(F7, "99 on the 7 subsets drawn only from seeds 28 to") > 0)
bim, m23m = per_size("scorer:rank_averaged:B3_infraction", "mean_point"), per_size("scorer:rank_averaged:m23", "mean_point")
judge(F, 76, "minus B3-infraction near 0 and minus m23 near -0.048 at every size", ["stays near 0 and minus m23 near -0.048"],
      f"B3-infraction means {[round(x, 4) for x in bim]}; m23 {[round(x, 4) for x in m23m]}", P["D52"] + " readings per_size.mean_point",
      max(abs(x) for x in bim) < 0.006 and all(abs(x + 0.048) < 0.002 for x in m23m))

# D53
judge(F, 78, "D53 protocol 4e1aa9bb, committed alone", ["D53, protocol 4e1aa9bb"], D53["protocol_commit"], P["D53"] + "; git show 4e1aa9bb",
      D53["protocol_commit"] == "4e1aa9bb" and protocol_alone("4e1aa9bb", "d53-h28-run-count"))
has(F, 79, "D53 recounted by code audit r46", ["audit r46, `results/h21/code-audit-20261226-r46.md`"], CA[46], ["It matches all 3,103 numbers in D53's"])
has(F, 79, "review r59 put D53 in the NeurIPS mock", ["review r59 put it in the NeurIPS mock paper"], RV[59], ["D53 enters Appendix E"])
has(F, 79, "no grouping run carries the caption lead", ["no grouping run carries"], REP["D53"], ["not carried by one run"])
runs = [D53["per_run"][r]["rank_averaged"]["minus"]["B3_behaviour"] for r in "012345"]
num(F, 80, "each run alone leads B3-behaviour by (min, max)", ["+0.012", "+0.029"], [min(r["delta"] for r in runs), max(r["delta"] for r in runs)],
    P["D53"] + " per_run.*.rank_averaged.minus.B3_behaviour", note=f"words {sorted({r['word'] for r in runs})}")
judge(F, 80, "every single-run interval includes 0", ["every interval including 0"], sorted({r["word"] for r in runs}), P["D53"],
      {r["word"] for r in runs} == {"includes 0"})
ra_subs = D53["subsets"]["rank_averaged"]
loo = [v["minus"]["B3_behaviour"]["delta"] - D53["gate"]["lead"] for v in ra_subs.values() if v["size"] == 5]
num(F, 81, "leaving one run out moves the lead by at most", ["0.0005"], [max(abs(x) for x in loo)], P["D53"] + " subsets.rank_averaged size 5",
    note="largest move 0.00046")
sp = D53["readings"]["rank_averaged:B3_behaviour"]["spread"]
num(F, 81, "run-to-run range and the six-run interval width", ["0.017", "0.089"], [sp["range"], sp["six_run_width"]], P["D53"] + " readings.spread",
    note=f"ratio {sp['q']:.3f}, 'a fifth'")
judge(F, 81, "all 63 run subsets include 0", ["all", "63 run subsets include 0"], f"{len(ra_subs)} subsets",
      P["D53"] + " subsets.rank_averaged", len(ra_subs) == 63 and {v["minus"]["B3_behaviour"]["word"] for v in ra_subs.values()} == {"includes 0"})
t10 = {r: D53["per_run"][r]["top10"]["minus"]["B3_behaviour"] for r in "012345"}
num(F, 82, "top-10, the four runs that keep people and animals apart (min, max)", ["+0.104", "+0.119"],
    [min(t10[r]["delta"] for r in "0123"), max(t10[r]["delta"] for r in "0123")], P["D53"] + " per_run.0-3.top10",
    note=f"words {sorted({t10[r]['word'] for r in '0123'})}")
num(F, 83, "top-10, the two runs that merge them", ["+0.031", "+0.039"], sorted(t10[r]["delta"] for r in "45"), P["D53"] + " per_run.4-5.top10",
    note=f"words {sorted({t10[r]['word'] for r in '45'})}")
judge(F, 83, "the two merged runs include 0 on top-10, the four others are above 0", ["including 0"],
      {r: t10[r]["word"] for r in t10}, P["D53"], all(t10[r]["word"] == "above 0" for r in "0123")
      and all(t10[r]["word"] == "includes 0" for r in "45") and find(REP["D53"], "put people and animals into one group") > 0)

# D54
judge(F, 84, "D54 protocol 2e25a8c4, committed alone", ["D54, protocol 2e25a8c4"], D54["protocol_commit"], P["D54"] + "; git show 2e25a8c4",
      D54["protocol_commit"] == "2e25a8c4" and protocol_alone("2e25a8c4", "d54-h28-size-null"))
has(F, 85, "D54 recounted by code audit r48", ["audit r48, `results/h21/code-audit-20261226-r48.md`"], CA[48], ["it gives the same numbers in all 114 fields"])
judge(F, 85, "D54 is not a significance test", ["not a significance test"], D54["label"], P["D54"] + " label", "not a significance" in D54["label"])
has(F, 85, "review r61 put D54 in the NeurIPS mock, review r62 gave it code audit r48's wording", ["review r61 put it in the NeurIPS mock paper"],
    RV[61], ["D54 is printed"])
has(F, 86, "review r62 gave D54's sentence code audit r48's wording", ["review r62 gave it code audit r48's wording"], RV[62],
    ["D54's sentence now carries r48's corrections"])
rr = D54["readings"]["rank_averaged"]
judge(F, 86, "the sizes alone give neither the caption row's score nor its point lead", ["sizes alone give neither the caption row's score"],
      f"null median {rr['null']['quantiles']['50']:.4f} < caption {rr['places']['caption']['value']:.4f}; share beating B3-behaviour {rr['share_beating_B3_behaviour']['share']}",
      P["D54"] + " readings.rank_averaged", rr["null"]["max"] < rr["places"]["B3_behaviour"]["value"] and rr["share_beating_B3_behaviour"]["count"] == 0)
judge(F, 88, "10,000 draws, routes fixed", ["10,000 draws, routes fixed"], f"null_draws {D54['null_draws']}, routes {D54['routes']}",
      P["D54"], D54["null_draws"] == 10000 and D54["routes"] == 963)
q = rr["null"]["quantiles"]
num(F, 88, "the relabelled row's null: median [2.5%, 97.5%]", ["0.073", "0.068", "0.077"], [q["50"], q["2.5"], q["97.5"]],
    P["D54"] + " readings.rank_averaged.null.quantiles")
num(F, 88, "B1 random", ["0.069"], [rr["places"]["B1_random"]["value"]], P["D54"] + " places.B1_random")
pct = 100 * (1 - rr["places"]["B1_random"]["share_at_or_above"])
judge(F, 88, "B1 random sits near the null's 4th percentile", ["near the null's 4th percentile"], f"{pct:.2f}% of draws below B1 random",
      P["D54"] + " places.B1_random.share_at_or_above", 3 <= pct <= 5)
num(F, 89, "B3-behaviour and the real caption row; no draw reaches either", ["0.147", "0.167"],
    [rr["places"]["B3_behaviour"]["value"], rr["places"]["caption"]["value"]], P["D54"] + " places",
    needles=["(0.147) or the real caption row (0.167)"],
    note=f"at-or-above counts {rr['places']['B3_behaviour']['at_or_above_count']}, {rr['places']['caption']['at_or_above_count']}")
num(F, 89, "members add, and sizes alone fall short of behaviour (null median)", ["+0.095", "0.074"],
    [rr["members_part"], -rr["sizes_part"]], P["D54"] + " readings.rank_averaged.members_part, sizes_part")
num(F, 90, "H28 stays not_shown at", pm(iv(R27_31["caption_minus"]["B3_behaviour"])),
    iv(R27_31["caption_minus"]["B3_behaviour"]), "results/h28/read-s27-31.json caption_minus.B3_behaviour; result " + R27_31["result"],
    needles=["H28 stays `not_shown` (+0.021 [-0.027, 0.062])"])

# D55
judge(F, 91, "D55 protocol 83e6b9a6, committed alone", ["D55, protocol 83e6b9a6"], D55["protocol_commit"], P["D55"] + "; git show 83e6b9a6",
      D55["protocol_commit"] == "83e6b9a6" and protocol_alone("83e6b9a6", "d55-h28-rival-size-null"))
has(F, 92, "D55 recounted by code audit r49", ["code audit r49, `results/h21/code-audit-20261226-r49.md`"], CA[49], ["My recount imports no code"])
has(F, 92, "review r62 put D55 in the NeurIPS mock", ["review r62 put it in the NeurIPS mock"], RV[62], ["D55 is printed"])
judge(F, 93, "the NeurIPS mock 'now counts 55 reported post hoc checks and at least eight more that it does not report'",
      ["which now counts 55 reported post hoc checks"], f"{COUNT_NOW} reported, at least {UNCOUNTED_NOW} not", NEU_SRC,
      COUNT_NOW == 55 and UNCOUNTED_NOW == "eight",
      note="true when review r62 landed (1a35f84e); stale since review r63 (98e35b4b) made the floor nine for D56 and review r64 (bc845763) made the count 56 for D57")
rb, rin = D55["readings"]["B3_behaviour"]["rank_averaged"], D55["readings"]["B3_infraction"]["rank_averaged"]
judge(F, 94, "both rivals score above every one of 10,000 draws of their own null", ["above every one of 10,000 random relabellings"],
      f"at-or-above counts {rb['real']['at_or_above_count']}, {rin['real']['at_or_above_count']}; draws {D55['null_draws']}", P["D55"] + " readings.*.rank_averaged.real",
      rb["real"]["at_or_above_count"] == 0 and rin["real"]["at_or_above_count"] == 0 and D55["null_draws"] == 10000)
num(F, 95, "the two rivals' null medians", ["0.069", "0.073"], [rb["null"]["quantiles"]["50"], rin["null"]["quantiles"]["50"]],
    P["D55"] + " readings.*.rank_averaged.null.quantiles.50", needles=["medians 0.069 and 0.073"])
num(F, 96, "middle 95% of each rival's null", ["0.063", "0.082", "0.065", "0.084"],
    [rb["null"]["quantiles"]["2.5"], rb["null"]["quantiles"]["97.5"], rin["null"]["quantiles"]["2.5"], rin["null"]["quantiles"]["97.5"]],
    P["D55"] + " quantiles 2.5 and 97.5", needles=["0.063 and 0.082", "0.065 and 0.084"])
num(F, 96, "real rival rows", ["0.147", "0.168"], [rb["real"]["value"], rin["real"]["value"]], P["D55"] + " readings.*.real.value",
    needles=["real rows of 0.147 and 0.168"])
num(F, 97, "the caption row's null median (from D54)", ["0.073"], [D55["caption_from_d54"]["rank_averaged"]["null_median"]],
    P["D55"] + " caption_from_d54", needles=["median is 0.073"])
cb, ci = D55["comparison"]["B3_behaviour"]["rank_averaged"], D55["comparison"]["B3_infraction"]["rank_averaged"]
num(F, 97, "margin difference against B3-behaviour, of the lead", ["+0.017", "+0.021"], [cb["difference"], cb["caption_minus_rival"]],
    P["D55"] + " comparison.B3_behaviour.rank_averaged")
num(F, 98, "margin difference against B3-infraction", ["0.0004"], [ci["difference"]], P["D55"] + " comparison.B3_infraction.rank_averaged",
    needles=["by 0.0004"], note="+0.000424; review r63 later printed 'less than 0.001' in the NeurIPS mock, after code audit r49's stream gave +0.000472")

judge(F, 98, "H28 stays not_shown (D55 says nothing on whether the lead is real)", ["H28 stays", "`not_shown`."], R27_31["result"],
      "results/h28/read-s27-31.json result; " + P["D55"] + " label", R27_31["result"] == "not_shown" and "cannot change H28's locked not_shown" in D55["label"])

# D45 line
pools = D45["pools"]
drops = {p: v["rows"]["B3_infraction"]["ratio"] - v["rows"]["B3_infraction"]["without"]["F2D_PedestriansOnRoad"]
         for p, v in pools.items() if "F2D_PedestriansOnRoad" in v["rows"]["B3_infraction"].get("without", {})}
worst = max(drops, key=drops.get)
num(F, 254, "the infraction log falls by at most about (without PedestriansOnRoad)", ["0.27"], [drops[worst]], P["D45"] + " pools.*.rows.B3_infraction",
    needles=["falls by at most about 0.27"], note=f"largest on {worst} ({drops[worst]:.3f}); 'about' added since 0.271 > 0.27; report.md:37 says the same")

# D56
judge(F, 378, "D56 is dev data, not evidence (H21b chose m23), not a significance test", ["dev data, not evidence: H21b chose m23"],
      D56["label"], P["D56"] + " label", "not evidence" in D56["label"] and "not a significance test" in D56["label"])
judge(F, 379, "D56 protocol e9a2ef46, committed alone", ["protocol e9a2ef46"], D56["protocol_commit"], P["D56"] + "; git show e9a2ef46",
      D56["protocol_commit"] == "e9a2ef46" and protocol_alone("e9a2ef46", "d56-h21b-size-null"))
R56 = D56["readings"]
prim = {r: R56[r]["primary"]["rank_averaged"] for r in R56}
judge(F, 380, "10,000 draws per row; m23, m40, j09 and both logs above every draw on the primary units", ["(10,000 draws per row, routes fixed), m23, m40"],
      {r: v["real"]["at_or_above_count"] for r, v in prim.items()}, P["D56"] + " readings.*.primary.rank_averaged.real",
      D56["null_draws"] == 10000 and set(prim) == {"m23", "m40", "j09", "B3_behaviour", "B3_infraction"}
      and all(v["real"]["at_or_above_count"] == 0 for v in prim.values()),
      note="code audit r50 (35c1cf9b) found 7 of 100,000 draws on another stream reach B3-behaviour's primary score; the printed claim is about D56's 10,000")
num(F, 381, "m23 primary against its null median [2.5%, 97.5%]", ["0.190", "0.094", "0.083", "0.114"],
    [prim["m23"]["real"]["value"], prim["m23"]["null"]["quantiles"]["50"], prim["m23"]["null"]["quantiles"]["2.5"], prim["m23"]["null"]["quantiles"]["97.5"]],
    P["D56"] + " readings.m23.primary.rank_averaged", needles=["m23 0.190 against 0.094 [0.083, 0.114]"])
meds = [v["null"]["quantiles"]["50"] for v in prim.values()]
num(F, 382, "the five null medians lie within", ["0.006"], [max(meds) - min(meds)], P["D56"] + " readings.*.primary.rank_averaged.null.quantiles.50",
    needles=["within 0.006 of each other"])
nb = R56["B3_behaviour"]["named"]["rank_averaged"]
num(F, 382, "B3-behaviour on the three named units: real, null median, share at or above", ["0.116", "0.106", "17%"],
    [nb["real"]["value"], nb["null"]["quantiles"]["50"], 100 * nb["real"]["share_at_or_above"]], P["D56"] + " readings.B3_behaviour.named.rank_averaged",
    needles=["(0.116 against 0.106, 17%"], note=f"{nb['real']['at_or_above_count']} of 10,000")
cp, cn = D56["comparison"]["primary"]["rank_averaged"], D56["comparison"]["named"]["top10"]
num(F, 383, "m23's dev lead over B3-behaviour is almost all margin, primary", ["+0.053", "+0.057"], [cp["difference"], cp["m23_minus_B3_behaviour"]],
    P["D56"] + " comparison.primary.rank_averaged")
num(F, 383, "named top-10 cell: margin difference of lead", ["+0.239", "+0.242"], [cn["difference"], cn["m23_minus_B3_behaviour"]],
    P["D56"] + " comparison.named.top10")
num(F, 384, "named top-10 cell: m23 and B3-behaviour", ["0.395", "0.152"],
    [R56["m23"]["named"]["top10"]["real"]["value"], R56["B3_behaviour"]["named"]["top10"]["real"]["value"]], P["D56"] + " readings.*.named.top10.real")

lk = cell("P5", "locked", "rank_averaged", "percentile")
num(F, 435, "H28 lead, locked ties then reversed ties", ["+0.021", "+0.016"], [lk["delta"], p5r["delta"]], P["D48"] + " decision_table P5")
judge(F, 435, "the reverse order changes no word (code audit r37, post hoc)", ["changes no word (code audit r37, post hoc)"],
      "P5/P3/P2 percentile words equal; M1 ledger row 4: no plan", P["D48"] + "; " + M1L, same_words)

# ================================================================ research/research-state.yaml
Y = "STATE"
H29_DIFF = git("show", "6bd5d045", "--", H29)
H29_MAN = load("configs/rollout/f2d-h29.manifest.json")
H29_PAIRS = {r["pair"] for r in H29_MAN}
H29_SEEDS = sorted({int(re.search(r"^\s*seed:\s*(\d+)", text(f"configs/rollout/f2d-h29-tfpp-s{k}.yaml"), re.M).group(1)) for k in range(113, 119)})
H29_ROUTES = text("configs/rollout/f2d-h29.xml").count("<route ")
appr = git("show", "-s", "--format=%ad", "--date=format:%Y-%m-%d %H:%M:%S", "6bd5d045")
NOT_STARTED = not (ROOT / "results/h29").exists()
judge(Y, 15, "H29 approved 2026-12-26 up to 2,300 SU, not started", ["approved 2026-12-26 up to 2,300 SU, not started"],
      f"6bd5d045 {appr}; protocol 'up to 2,300 SU', 'Approved: Jerry answered \"Run it\" on 2026-12-26'; results/h29 absent: {NOT_STARTED}",
      f"git show 6bd5d045 -- {H29}", "up to 2,300 SU" in H29_DIFF and 'answered "Run it" on 2026-12-26' in H29_DIFF and NOT_STARTED,
      note="'not started' rests on there being no results/h29/ folder")
num(Y, 15, "all 100 pairs on seeds 113 to 118", ["100", "113", "118"], [len(H29_PAIRS), H29_SEEDS[0], H29_SEEDS[-1]],
    "configs/rollout/f2d-h29.manifest.json pair field; f2d-h29-tfpp-s113..s118.yaml seed", needles=["all 100 pairs on seeds 113 to 118"])
has(Y, 15, "in Jerry's account, about 1,600 to 2,000 SU (estimate)", ["about 1,600 to 2,000 SU (estimate)"], H29,
    ["Every total here is an estimate", "about 1,600 to 2,000 SU"])
judge(Y, 15, "notice to Chris posted 2026-12-26", ["notice to Chris posted 2026-12-26"],
      "protocol: 'the notice was posted on 2026-12-26 at 16:29 PST' (issuecomment-8107520809)", f"git show 6bd5d045 -- {H29}",
      "the notice was posted on 2026-12-26 at 16:29 PST" in H29_DIFF, bad="U",
      note="rests on the protocol's record; the GitHub comment itself was not opened here (see report)")
has(Y, 15, "waits for a Savio login", ["waits for a Savio login"], H29, ["Gate 2, the Savio login"])

# ================================================================ docs/STATUS.md
S = "STAT"
r17 = git("show", "-s", "--format=%ad", "--date=format:%Y-%m-%d %H:%M:%S", "49f533a1")
r17_land = git("show", "-s", "--format=%ad", "--date=format:%Y-%m-%d %H:%M:%S", "9501cd68")
judge(S, 9, "last updated 2026-12-26 PT 19:30 (consistency r17)", ["2026-12-26 PT 19:30 (consistency r17"],
      f"last STATUS commit 49f533a1 {r17}; landed on main in 9501cd68 {r17_land}", "git log -1 -- docs/STATUS.md; git show 9501cd68",
      "2026-12-26 19:2" <= r17[:15] <= "2026-12-26 19:3" or "2026-12-26 19:2" <= r17_land[:15] <= "2026-12-26 19:3",
      note="the time is later than both the commit (18:53) and its landing (19:01)")
has(S, 9, "consistency r17 carried reviews r61 and r62, cite audits r46 and r47, code audits r48 and r49, T3, D55 and D56",
    ["reviews r61 and r62, cite audits r46 and r47, code audits r48 and r49"], C17, ["r61", "r62", "r46", "r47", "r48", "r49", "T3", "D55", "D56"])
judge(S, 9, "H29 as approved at 16:30", ["H29 as approved at 16:30"], f"6bd5d045 {appr}", "git show 6bd5d045",
      appr.startswith("2026-12-26 16:3"), note="hand-written time; the commit is 16:31:15")
judge(S, 34, "2026-12-26 PT 16:30: H29 approved, not started, waits for a Savio login", ["2026-12-26 PT 16:30: H29 is approved, not started"],
      f"6bd5d045 {appr}; results/h29 absent: {NOT_STARTED}", f"git show 6bd5d045 -- {H29}",
      appr.startswith("2026-12-26 16:3") and "Approved:" in H29_DIFF and NOT_STARTED)
num(S, 36, "all 100 pairs on seeds 113 to 118, 1,200 routes", ["100", "113", "118", "1,200"],
    [len(H29_PAIRS), H29_SEEDS[0], H29_SEEDS[-1], H29_ROUTES], "configs/rollout/f2d-h29.xml (<route> count); f2d-h29.manifest.json; seed configs",
    needles=["all 100 pairs on seeds 113 to 118, 1,200 routes"])
has(S, 36, "about 1,600 to 2,000 SU (estimate), cap 2,300", ["about 1,600 to 2,000 SU (estimate), cap 2,300"], H29,
    ["about 1,600 to 2,000 SU, with a cap of 2,300 SU"])
judge(S, 37, "Jerry approved the cost on 2026-12-26 ('Run it')", ["the cost on 2026-12-26 (\"Run it\")"], "protocol gate 2: 'Approved: Jerry answered \"Run it\" on 2026-12-26'",
      f"git show 6bd5d045 -- {H29}", 'answered "Run it" on 2026-12-26' in H29_DIFF)
judge(S, 37, "Chris has been told on issue 9 (comment 8107520809)", ["comment 8107520809"], "protocol: issuecomment-8107520809, posted 16:29 PST",
      f"git show 6bd5d045 -- {H29}", "issuecomment-8107520809" in H29_DIFF, bad="U", note="the comment itself was not opened here")
has(S, 37, "before the first array: a Savio login and the TF++ install in Jerry's account", ["a Savio login and the"], H29,
    ["Gate 2, the Savio login"])
has(S, 38, "before the export: Chris's yes to reading by failure type in private, or Jerry's own decision", ["Chris's yes to reading by failure type in private"],
    H29, ["step 3 waits for Chris's yes, or for Jerry's own decision"])

judge(S, 48, "reviews r50 to r62 put H28 in the mock paper, 30 pages since r62", ["30 pages since r62"],
      f"pages: r59 {PAGES['r59']}, r60 {PAGES['r60']}, r61 {PAGES['r61']}, r62 {PAGES['r62']}, HEAD {PAGES['HEAD']}",
      "git show <rev>:docs/mock-paper/neurips/mock-paper-neurips.pdf | pdfinfo; " + RV[60] + ":34",
      PAGES["r60"] == PAGES["r59"], note="30 pages since review r60 (f20dd13a; 'Build: 30 pages (29 before)'), not since r62")
has(S, 48, "the body ends on page 9", ["the body ends on page 9"], RV[65], ["The body still ends on page 9"])
commit(S, 49, "review r53 (6fe5ad14) put D48 in Appendix E", ["6fe5ad14) put the post hoc D48"], "6fe5ad14", ["r53"], path=RV[53])
has(S, 50, "review r53 applied cite audit r39's P1 to P4", ["applied cite audit r39's"], RV[53], ["r39"])
commit(S, 51, "review r54 (7f65f8a6) put D47 and D49 in Appendix E", ["7f65f8a6) has landed"], "7f65f8a6", ["r54"], path=RV[54])
has(S, 51, "D47 printed under a label that says it broke its own stop rule", ["a label that says", "D47 broke its own stop rule"], RV[54],
    ["stops the run when a gate check fails"])
commit(S, 52, "cite audit r40 (36c46ad5)", ["36c46ad5) has landed"], "36c46ad5", ["r40"], path=CITE[40])
has(S, 53, "of 7 claims, 6 supported and 1 unverified behind a bot check", ["of the 7 claims it checked, 6 are supported"], CITE[40],
    ["7 claim rows: 6 supported, 1 unverified", "bot check"])
has(S, 54, "it completed REFLECT's PMLR pages and proposes a SEDE sentence, not applied", ["REFLECT's PMLR pages"], CITE[40],
    ["REFLECT's PMLR pages", "SEDE: one sentence and one bib entry are proposed (P1 below), not applied"])
has(S, 55, "the SEDE sentence would push Section 6's last bullet onto page 10 (measured by review r55)", ["measured by review r55"], RV[55],
    ["moves Section 6's last bullet to page 10 (measured in a scratch copy)"])
judge(S, 55, "reviews r56 and r57 freed no body line", ["reviews r56 and r57 freed no body line"], "r56 and r57: body ends on page 9 at 707.1 pt (unchanged)",
      f"{RV[56]}; {RV[57]}", find(RV[56], "The body ends on page 9 at 707.1 pt (unchanged)") > 0 and find(RV[57], "The body ends on page 9 at 707.1 pt (unchanged)") > 0)
commit(S, 56, "review r55 (22dcd327)", ["22dcd327) has landed"], "22dcd327", ["r55"], path=RV[55])
has(S, 56, "r55 scoped two D48 clauses, printed code audit r40's six-seed check, kept the Attaoui et al. sentence with a comment for Jerry",
    ["scoped two of the post hoc D48's clauses", "kept the Attaoui et al. sentence"], RV[55], ["The Attaoui et al. sentence is kept, with a source comment (359; a judgment call for Jerry)", "six seeds"])
commit(S, 58, "review r56 (6b944155)", ["6b944155) has landed"], "6b944155", ["r56"], path=RV[56])
has(S, 58, "r56 put D50 in Appendix E and applied the two items of code audit r42 that touch printed sentences", ["put the post hoc D50 in Appendix E"],
    RV[56], ["D50 enters Appendix E", "two printed sentences are affected"])
commit(S, 59, "review r57 (c5d5116c)", ["c5d5116c) has"], "c5d5116c", ["r57"], path=RV[57])
has(S, 60, "r57 printed D51 with 'position kept' and 'sign flips', and the pair lead as +0.021 where D51's report said +0.022",
    ["\"position kept\" for the locked contrast", "+0.021 where D51's report said +0.022"], RV[57], ["reads \"position kept\"", "\"sign flips\"", "It prints +0.022", "The paper prints +0.021"])
commit(S, 62, "review r58 (6c41c2c3)", ["6c41c2c3) has landed"], "6c41c2c3", ["r58"], path=RV[58])
has(S, 62, "r58 put D52 in Appendix E, corrected the seed-cut scorer sentence, printed code audit r44's middle-run terms",
    ["corrected Appendix E's sentence on which of behaviour's groups", "printed code audit r44's middle-run terms"], RV[58],
    ["D52 enters Appendix E", "Appendix E misdescribed the scorer after a seed cut", "Code audit r44's middle-run note touches two printed D51 numbers"])
commit(S, 64, "review r59 (81a77994)", ["81a77994) has landed"], "81a77994", ["r59"], path=RV[59])
has(S, 64, "r59 put D53 in Appendix E (52 to 53) and took code audit r45's wording for D52's width clause", ["raised the post hoc count from 52 to 53", "r45's wording for D52's width clause"],
    RV[59], ["The post hoc count goes from 52 to 53", "D52's width clause now gives the set-up"])
commit(S, 66, "review r60 (5eaba341)", ["5eaba341) has landed"], "5eaba341", ["r60"], path=RV[60])
has(S, 67, "r60 printed M1's count: at least 18, the 12 on the locked lead all including 0", ["(at least 18, the 12 on the locked lead"], RV[60],
    ["at least 18 analyses looked at the pool after the result", "the 12 with an interval on the locked lead or a direct variant all include 0"])
has(S, 67, "r60 framed top-10 as one look cut again, took r46's caution on D53's merge clause, gave the reverse tie order to r37, left the count",
    ["framed every top-10 number as one look cut again", "gave the reverse tie order to code audit r37"], RV[60],
    ["Top-10 is now framed as one look, cut again", "D53's merge clause no longer reads as a cause", "The reverse tie order is now attributed to code audit r37"])
cnt = {c: re.search(r"descriptive: (\d+) reported here", git("show", f"{c}:{NEU}")).group(1) for c in ("417e4111", "f20dd13a")}
judge(S, 68, "r60 left the post hoc count unchanged", ["it left the count unchanged"], f"count at r59 {cnt['417e4111']}, at r60 {cnt['f20dd13a']}",
      f"git show 417e4111 f20dd13a:{NEU}", cnt["417e4111"] == cnt["f20dd13a"] == "53")
commit(S, 69, "review r61 (82e18eab)", ["82e18eab) has landed"], "82e18eab", ["r61"], path=RV[61])
has(S, 69, "r61 put D54 in Appendix E, count 53 to 54", ["from 53 to 54. It raised"], RV[61], ["The post hoc count goes from 53 to 54"])
has(S, 70, "r61: at least 20 looks (r47's 19 and D54), 14 on the locked lead include 0, 16 put some other interval above 0",
    ["to at least 20", "(code audit r47's 19 and the post hoc D54), of which the 14"], RV[61], ["at least 20 looks, 14 of 14 on the locked lead including 0, and 16 putting some other interval above 0"])
has(S, 72, "r61 named what was in view, applied r47's printed-sentence lines, marked D48's per-run note", ["named what was in view"], RV[61],
    ["What was in view is now printed", "Four framing fixes from r47", "\"Added beyond the protocol\""])
commit(S, 73, "review r62 (1a35f84e)", ["1a35f84e) has landed"], "1a35f84e", ["r62"], path=RV[62])
judge(S, 74, "the mock paper 'now counts 55 reported post hoc checks and at least eight more that it does not report'",
      ["so the mock paper now counts 55 reported post hoc checks"], f"{COUNT_NOW} reported, at least {UNCOUNTED_NOW} not", NEU_SRC,
      COUNT_NOW == 55 and UNCOUNTED_NOW == "eight",
      note="true when r62 landed; stale since review r63 (nine, D56 not printed) and review r64 (56, D57 printed)")
has(S, 75, "r62 gave D54's sentence code audit r48's corrections", ["\"just above the random floor\""], RV[62],
    ["\"near the random floor\" became \"just above the random floor\""])
has(S, 76, "ledger rows for looks 21 (r48's stream) and 22 (D55); at least 22 looks, 14 and 16", ["(look 21) and the post hoc D55 (look 22)", "at least 22, of which the 14"], RV[62],
    ["r48's seed-48 stream is look 21 and D55 is look 22", "On the locked cell it stays 14 of 14 including 0, and \"Sixteen\" stays"])
has(S, 78, "r62 settled that 'above every null draw' is not above 0", ["is not above 0, because it is not an interval on a contrast"],
    RV[62], ["\"Above every null draw\" is not above 0 (415, settled)"])
has(S, 79, "r62 printed D55's tie as 'differs ... by 0.0004'; an earlier draft gave 0.000424 as a bound", ["where an earlier draft had given that"],
    RV[62], ["D55's d against the infraction log is +0.000424, so \"to within 0.0004\" was false"],
    note="review r63 later printed 'by less than 0.001' (r49's stream gives +0.000472); the line is past tense about r62")
has(S, 80, "that 22 does not count code audit r49's stream, which counts itself as look 23", ["which counts itself as look", "23."], CA[49],
    ["look 23"], note=f"review r63 (98e35b4b) then counted it: the NeurIPS mock says 'at least {LOOKS_NOW}' ({NEU}:{LOOKS_LINE})")
commit(S, 82, "cite audit r41 (d60aa347)", ["d60aa347) has landed"], "d60aa347", ["r41"], path=CITE[41])
has(S, 82, "r41: 5 of 5 supported, no file changed; Jaccard rests on round 7's read (publisher behind a bot check)",
    ["of the 5 claims it checked, 5 are supported", "Jaccard 1912 rests on round 7's read"], CITE[41], ["5 supported, 0 unsupported, 0 wrong", "round 7's direct read",
                                                                 "No file under `docs/mock-paper/` was edited"])
commit(S, 84, "fact check F5 (3de363be)", ["3de363be) has landed"], "3de363be", ["f5"], path=F5)
has(S, 84, "F5: 427 claims changed since 2026-12-20, 423 supported, 4 wrong, all fixed", ["of the 427 claims", "423 are supported and 4 were wrong"], F5,
    ["Supported 423 / wrong 4 / unsupported 0", "427 claims in the text of the NeurIPS mock added or changed since 2026-12-20"])
commit(S, 86, "cite audit r42 (0e11a49b)", ["0e11a49b) has landed"], "0e11a49b", ["r42"], path=CITE[42])
has(S, 86, "r42: 5 of 5 supported, no file; 'basic' rests on Hesterberg, the book is closed", ["of the 5 claims it checked, 5 are supported, and it"],
    CITE[42], ["5 supported, 0 unsupported, 0 wrong", "The book is still unread"])
commit(S, 88, "cite audit r43 (8744446f)", ["8744446f) has landed"], "8744446f", ["r43"], path=CITE[43])
has(S, 88, "r43: the 4 uses read longest ago, in full texts, 4 supported, no file", ["the 4 citation uses read longest ago"], CITE[43],
    ["4 supported, 0 partly, 0 unsupported.", "All four were read today in their arXiv full texts"])
commit(S, 89, "cite audit r44 (6adb1db1)", ["6adb1db1), with the same result"], "6adb1db1", ["r44"], path=CITE[44])
has(S, 90, "r44: the same result for the next 4", ["with the same result for the next 4"], CITE[44], ["4 supported, 0 partly, 0 unsupported."])
commit(S, 91, "cite audit r45 (9ec97d96)", ["9ec97d96), which found"], "9ec97d96", ["r45"], path=CITE[45])
has(S, 91, "r45: 4 more uses supported; four docs/paper/refs.bib fixes proposed", ["found 4 more uses supported and proposes four"], CITE[45],
    ["4 uses supported", "proposals P1 to P4"])
commit(S, 92, "cite audit r46 (5051c5a8)", ["5051c5a8) has landed"], "5051c5a8", ["r46"], path=CITE[46])
has(S, 93, "r46: KING, AdvSim, ChatScene, Corso et al.; 8 claims supported; one source comment", ["found all 8 of their claims supported", "added one source comment"], CITE[46],
    ["8 supported, 0 partly, 0 unsupported, 0 unverified", "One comment line was added to `main.tex`", "hanselmann2022king"])
commit(S, 95, "cite audit r47 (74ece04a)", ["74ece04a) has landed"], "74ece04a", ["r47"], path=CITE[47])
has(S, 96, "r47: of 7 claims of the next 5 uses, 4 supported (CAT, SPHINX), 3 unverified (bot checks); three source comments",
    ["of the 7 claims of the next 5 citation uses"], CITE[47], ["4 supported, 0 partly, 0 unsupported, 3 unverified", "Three comment lines were added"])
commit(S, 98, "fact check F6 (4e66aa20)", ["4e66aa20) has landed"], "4e66aa20", ["f6"], path=F6)
has(S, 99, "F6: 193 claims, 186 supported, 2 not checkable, 5 wrong = one stale count", ["the 193 claims on lines of", "186 are supported, 2 cannot be checked"], F6,
    ["| **Total** | **143** | **193** | **186** | **5** | **2** |", "All five W are one stale fact"])
judge(S, 101, "consistency r16 corrected F6's stale count", ["consistency r16 corrected"], "findings.md and STATUS.md no longer say 'now counts 49'",
      "git show HEAD:research/findings.md, docs/STATUS.md", not any("now counts 49" in norm(" ".join(DOC[k])) for k in ("FIND", "STAT")))
commit(S, 101, "fact check F7 (5d02bee1)", ["5d02bee1) has landed"], "5d02bee1", ["f7"], path=F7)
has(S, 101, "F7: 51 claims since F5, 50 supported, 1 wrong ('the same pairs'), fixed", ["of the 51", "50 are supported and 1 was wrong"], F7,
    ["Supported 50 / wrong 1 / unsupported 0", "51 claims in the printed text of the NeurIPS mock added or changed since F5"])
commit(S, 103, "audit M1 (7dd4cda4)", ["7dd4cda4) has landed"], "7dd4cda4", ["m1"], path=M1)
has(S, 104, "M1's ledger: 18 looks after the locked read", ["its ledger counts 18 looks"], M1L, ["Looks: 18."])
judge(S, 104, "M1: 'all 12 intervals they put on the locked contrast include 0'", ["all 12 intervals they put on the locked"],
      "M1 counts 12 looks with an interval on the locked cell or a direct variant, and these hold more than 12 intervals",
      M1L + " Counts ('Twelve looks give an interval ...'); rows 1, 5, 9",
      False, note="the conclusion (every such interval includes 0) holds; 12 counts looks, not intervals: look 1 alone prints two locked-cell intervals, look 5 one per left-out seed, look 9 one per method and tie order; 'all 12 looks that put an interval on the locked contrast'")
has(S, 105, "M1: 13 looks put some other interval above 0", ["13 looks put some other interval above 0"], M1L, ["Above 0 for captions somewhere: 13 of 18"])
judge(S, 105, "M1 changed the mock's 'two looks' in H28's own files to three", ["\"two looks\" in H28's own files to"],
      git("show", "-s", "--format=%h %s", "8559ec64"), "git show 8559ec64", "three looks" in git("show", "-s", "--format=%s", "8559ec64"))
has(S, 106, "M1's proposed lines and standing rule wait for Jerry", ["wait for Jerry"], M1, ["Proposed lines for Jerry (not applied)", "Proposed standing rule"])
commit(S, 107, "code audit r47 (f2d02a02)", ["f2d02a02) has landed"], "f2d02a02", ["r47"], path=CA[47])
r47rows = [ln for ln in lines_of(R47L)[1:] if ln.split("\t")[0].isdigit()]
judge(S, 107, "r47: at least 19 looks, one more than M1 for H28's own recount", ["at least 19 looks, not 18"], f"{len(r47rows)} numbered ledger rows (E1 to E3 are extras)",
      R47L + "; " + CA[47] + ":3-5", len(r47rows) == 19 and find(CA[47], "I count 19 looks") > 0)
judge(S, 108, "r47: 'all 14 intervals they put on the locked contrast include 0'", ["all 14 intervals they put on the locked contrast"],
      "r47 counts 14 looks with an interval on the locked cell ('All 14 looks that put an interval on the locked contrast include 0')",
      CA[47] + ":7-8, :68", False, note="as M1's 12: the conclusion holds, but 14 counts looks, not intervals (look 1 alone holds two)")
has(S, 109, "r47: 16 looks put some interval above 0", ["16 looks put some interval above 0"], CA[47], ["16 of 19"])
has(S, 109, "consistency r16 applied only r47's 'post hoc' labels on r37's reverse tie order; its patch proposes it for the comparison table",
    ["Consistency r16 applied only its"], C16, ["only its \"post hoc\" labels applied here", "\"Code audit r37 measured, post hoc, the other order\" (code audit r47)"])
judge(S, 110, "the comparison table still lacks the label (proposed only)", ["its patch proposes the"],
      "comparison-table.md unchanged since F6; r17 patch touches it", "git diff --stat 4e66aa20 HEAD -- docs/research/comparison-table.md; "
      "results/h21/consistency-20261226-r17/proposals.patch", UNCHANGED_DIFF["comparison table"] == ""
      and "docs/research/comparison-table.md" in text("results/h21/consistency-20261226-r17/proposals.patch"))
commit(S, 111, "W1 (7cd3d34d)", ["7cd3d34d) has landed"], "7cd3d34d", ["w1"], path=W1)
has(S, 112, "W1 applied r44, r45 and r46's text to D51, D52 and D53 after rereading every number; no stored file disagreed",
    ["audits r44, r45 and r46's replacement text"], W1, ["Code audits r44 (D51), r45 (D52) and r46 (D53)", "stored file disagreed with an audit's number"])
has(S, 113, "W1 numbers D51's middle runs 0 to 5, as D47 and D53 do", ["middle runs 0 to 5, as the post hoc D47 and D53 do"], W1,
    ["D47 and D53 number", "the same runs 0 to 5"])
commit(S, 114, "D48 (bfbcc4ed)", ["D48 (bfbcc4ed) has landed"], "bfbcc4ed", ["d48"])
commit(S, 114, "code audit r40 of D48 (19351e90)", ["19351e90)"], "19351e90", ["r40"], path=CA[40])
commit(S, 115, "code audit r41 (f9d3ba57) keeps D47 with a narrowed claim", ["f9d3ba57) has landed"], "f9d3ba57", ["r41"], path=CA[41])
commit(S, 116, "D49 (932276a1)", ["D49 (below, 932276a1)"], "932276a1", ["d49"])
commit(S, 116, "T2 (0f290b01)", ["T2 (below, 0f290b01)"], "0f290b01", ["t2"], path="results/h21/test-health-20261224-t2/report.md")
commit(S, 118, "D50 (a6612e95)", ["a6612e95) has landed (below)"], "a6612e95", ["d50"], path=REP["D50"])
commit(S, 119, "code audit r43 (139b29b7) keeps D50", ["139b29b7) has landed and keeps the post hoc D50"], "139b29b7", ["r43"], path=CA[43])
commit(S, 120, "D51 (b528a6a7)", ["b528a6a7) has landed"], "b528a6a7", ["d51"], path=REP["D51"])
commit(S, 121, "code audit r44 (b0df70c4) keeps D51, narrowed", ["b0df70c4) has landed and keeps"], "b0df70c4", ["r44"], path=CA[44])
commit(S, 122, "D52 (093ac176)", ["093ac176) has landed"], "093ac176", ["d52"], path=REP["D52"])
commit(S, 123, "code audit r45 (b7f68bbd) keeps D52, narrowed", ["b7f68bbd) has landed and keeps"], "b7f68bbd", ["r45"], path=CA[45])
commit(S, 124, "D53 (c758ef60)", ["c758ef60) has landed (below)"], "c758ef60", ["d53"], path=REP["D53"])
commit(S, 125, "code audit r46 (76431a7e) keeps D53, narrowed", ["76431a7e), which keeps it"], "76431a7e", ["r46"], path=CA[46])
commit(S, 126, "D54 (ac52e799)", ["ac52e799) has landed"], "ac52e799", ["d54"], path=REP["D54"])
commit(S, 127, "code audit r48 (ea90e2f4) keeps D54 with corrections", ["ea90e2f4), which keeps it"], "ea90e2f4", ["r48"], path=CA[48])
commit(S, 128, "D55 (edca56ed)", ["edca56ed) has landed"], "edca56ed", ["d55"], path=REP["D55"])
commit(S, 129, "code audit r49 (895c5958) keeps D55 with corrections", ["895c5958), which keeps it"], "895c5958", ["r49"], path=CA[49])
commit(S, 129, "health check T3 (431359fe)", ["431359fe) has landed"], "431359fe", ["t3"], path=T3)
commit(S, 130, "D56 (81a00891)", ["81a00891), a size-matched null"], "81a00891", ["d56"], path=REP["D56"])
has(S, 131, "D56 is not a look at H28's pool and is not in the mock paper", ["D56 is not a look at H28's pool and is not in the mock paper"], RV[63],
    ["D56 is not a look at H28's pool", "Decision: not printed"])
has(S, 131, "review r62 leaves the next review to print D56 (55 to 56) or count it among the unreported (eight to nine)",
    ["review r62 leaves the next review"], RV[62], ["decide print or not. Printed, it raises 55 to 56", "\"at least nine not\""],
    note="review r63 has since decided: not printed, nine (results/h21/review-20261226-r63.md, concern 428)")
pub = {p: text(p).count("H28") for p in ("dashboard/src/app/research/page.tsx", "dashboard/src/components/research/ThreeModelsClip.tsx", "docs/steps/progress.yaml")}
judge(S, 132, "the research page's clip title and timeline and the status page's week block do not yet carry H28; r17 proposes edits",
      ["The research page's clip title and timeline"], f"'H28' counts {pub}; r17 patch touches page.tsx, ThreeModelsClip.tsx, progress.yaml",
      "dashboard/src/app/research/page.tsx; ThreeModelsClip.tsx; docs/steps/progress.yaml; consistency-20261226-r17/proposals.patch",
      all(v == 0 for v in pub.values()) and all(f in text("results/h21/consistency-20261226-r17/proposals.patch") for f in
          ("dashboard/src/app/research/page.tsx", "ThreeModelsClip.tsx", "docs/steps/progress.yaml")),
      note="the page and clip carry no 'H28' string; whether they carry its result in words was not read line by line here")
has(S, 133, "r17's patch replaces r16's", ["its patch replaces r16's"], C17, ["apply r16's patch"])
has(S, 144, "r37 corrected the best order's gain to 0.089, not 0.090; caption groups of equal size are ranked by name",
    ["the best order could add 0.089, not 0.090", "Caption groups of equal size are ranked by name"], CA[37],
    ["The most a better order could add is 0.089, not 0.090", "ranks caption groups by size and breaks ties in size by name"])
num(S, 145, "the reverse tie order on the primary pool", pm(iv(p5r)), iv(p5r), P["D48"] + " decision_table P5 reversed")
judge(S, 145, "the reverse order changes no word", ["no word changes"], "P5/P3/P2 percentile words equal", P["D48"], same_words)

# D50 block, r43
has(S, 189, "review r56 printed D50 in Appendix E", ["Review r56 printed it in the mock paper's Appendix E"], RV[56], ["D50 enters Appendix E"])
commit(S, 189, "code audit r43 landed 11:54 PT in 139b29b7", ["landed 11:54 PT, 139b29b7"], "139b29b7", ["r43"], when="2026-12-25 11:54")
has(S, 190, "r43 recounts all 1,570 numbers within 8.9e-16 and keeps D50", ["all 1,570 numbers of the post hoc D50"], CA[43],
    ["1,570 numbers", "within 8.9e-16", "**Keep.**"])
has(S, 191, "r43: greedy's three pairs are the only set of up to three that takes the lead to 0 or below", ["the only set of up to three pairs that takes the lead to 0"],
    CA[43], ["greedy set is the only set of up to three pairs that turns the lead to zero or below"])
has(S, 192, "r43: with four removed, 80 of 677,040 sets do it with two FullyBlocked pairs left; every such set holds f2d-31 and f2d-32",
    ["80 of 677,040 sets"], CA[43], ["With four pairs, 80 sets turn", "leaving two of FullyBlocked's four pairs in the pool",
                                     "Every one of the 141 four-pair sets contains both `f2d-31` and `f2d-32`", "| 4 | 677,040 | 141 |"])
has(S, 193, "two sentences of D50's report said more than its numbers; consistency r16 applied r43's text", ["Two sentences of the post hoc D50's report"],
    CA[43], ["179 of 181 checked claims hold", "one sentence of the plain reading, which is true only up to three pairs"],
    note="r43's second failure is the deviation note on the restrict wording, which it calls wrong rather than too broad")
# D51 block, r44
commit(S, 196, "D51 landed 12:07 PT 2026-12-25 in b528a6a7", ["landed 12:07 PT 2026-12-25, b528a6a7"], "b528a6a7", ["d51"], when="2026-12-25 12:07")
judge(S, 197, "D51 protocol 63a1934e", ["protocol 63a1934e) rescores"], D51["protocol_commit"], P["D51"], D51["protocol_commit"] == "63a1934e")
num(S, 198, "any-copy lead and route lead", pm(iv(C["any"]["rank_averaged"]["contrasts"]["B3_behaviour"])) + pm(iv(C["route"]["rank_averaged"]["contrasts"]["B3_behaviour"])),
    iv(C["any"]["rank_averaged"]["contrasts"]["B3_behaviour"]) + iv(C["route"]["rank_averaged"]["contrasts"]["B3_behaviour"]), P["D51"] + " cells.*.rank_averaged")
judge(S, 199, "the fixed headline 'sign flips' comes only from caption minus B3-infraction", ["flips\", comes only from caption minus B3-infraction"],
      json.dumps(ans["contrasts"]), P["D51"] + " answer", ans["headline"] == "sign flips" and [k for k, v in ans["contrasts"].items() if v == "sign flips"] == ["B3_infraction"])
num(S, 199, "caption minus B3-infraction, route then any-copy", ["-0.0002", "+0.004"],
    [C["route"]["rank_averaged"]["contrasts"]["B3_infraction"]["delta"], bi["delta"]], P["D51"] + " cells.*.contrasts.B3_infraction")
num(S, 200, "FullyBlocked's term, route then any-copy", ["+0.014", "-0.009"], fbt, P["D51"] + " unit_terms.F2D_FullyBlocked")
judge(S, 200, "B3-behaviour's one-route f2d-30 group holds a quarter of the unit", ["one-route `f2d-30` group holds a quarter"],
      f"one-route groups {one_route}", P["D51"] + " focus_groups", any(abs(g[1] - 0.25) < 1e-9 for g in one_route))
judge(S, 201, "CustomObstacles' term is more than the whole lead", ["CustomObstacles' term is more than the whole lead"],
      f"{co:.4f} > {C['any']['rank_averaged']['contrasts']['B3_behaviour']['delta']:.4f}", P["D51"], co > C["any"]["rank_averaged"]["contrasts"]["B3_behaviour"]["delta"])
has(S, 201, "review r57 printed D51 in Appendix E", ["Review r57 printed it in the mock paper's Appendix E"], RV[57], ["D51 enters Appendix E"])
commit(S, 202, "code audit r44 landed 16:46 PT in b0df70c4", ["landed 16:46 PT, b0df70c4"], "b0df70c4", ["r44"], when="2026-12-25 16:46")
has(S, 202, "r44 recounts all 1,620 numbers within 2.2e-16 and keeps D51, narrowed", ["all 1,620 numbers of the post"], CA[44],
    ["It matches all 1,620", "to 2.2e-16"])
has(S, 203, "r44: of 603 checks on D51's report, 598 hold", ["Of 603 checks on its report, 598 hold"], CA[44], ["598 of 603 checks on `report.md` hold"])
num(S, 204, "the pair-level lead to four decimals", ["+0.0215"], [C["any"]["rank_averaged"]["contrasts"]["B3_behaviour"]["delta"]], P["D51"])
has(S, 204, "+0.021 at three decimals, not the +0.022 printed in four places", ["not the +0.022 printed in four places"], CA[44],
    ["printed as \"+0.022\" in four places"])
co_ch = co - C["route"]["rank_averaged"]["contrasts"]["B3_behaviour"]["unit_terms"]["F2D_CustomObstacles"]
num(S, 205, "CustomObstacles' term change offsets this share of FullyBlocked's", ["72%"], [100 * co_ch / -(fbt[1] - fbt[0])],
    P["D51"] + " unit_terms, any minus route", needles=["offsets 72% of FullyBlocked's"])
has(S, 205, "both directions hold whichever caption runs are the middle two", ["Both directions hold whichever caption runs"], CA[44], ["Both directions hold"])
has(S, 206, "with the route level's middle runs kept: +0.035 and -0.011; r44 numbers runs from 1 (3 and 6)",
    ["the terms are +0.035 and -0.011"], CA[44], ["With runs 3 and 6 kept at pair level, CustomObstacles' term is +0.0354", "FullyBlocked's is -0.0107"])
has(S, 206, "the route level's middle runs are 2 and 5 (0-based)", ["route level's runs 2 and 5 kept"], REP["D51"],
    ["two middle runs are runs 2 and 5 at route level"])
has(S, 206, "W1 applied r44's text, runs numbered 0 to 5 by the run field, as in D47 and D53", ["W1", "applied r44's replacement text to that report", "hoc D47 and D53."], W1,
    ["by the axes file's `run` field"])
# D52 block, r45
commit(S, 210, "D52 landed 16:39 PT 2026-12-25 in 093ac176", ["landed 16:39 PT 2026-12-25, 093ac176"], "093ac176", ["d52"], when="2026-12-25 16:39")
judge(S, 211, "D52 protocol 273598c3; all 31 subsets", ["protocol 273598c3) scores H28's caption lead on all 31 subsets"],
      f"{D52['protocol_commit']}, {len(subs)} subsets", P["D52"], D52["protocol_commit"] == "273598c3" and len(subs) == 31)
judge(S, 212, "caption minus B3-behaviour includes 0 on every subset", ["includes 0 on every subset"], "all 31 'includes 0'", P["D52"],
      {v["scorer"]["rank_averaged"]["minus"]["B3_behaviour"]["word"] for v in subs.values()} == {"includes 0"})
num(S, 212, "mean per size, kept-place rule", ["+0.014", "+0.021"], [min(ms), max(ms)], P["D52"] + " readings.scorer", needles=["from +0.014 to +0.021"])
num(S, 213, "mean per size, dropped rule", ["+0.009", "+0.021"], [min(md), max(md)], P["D52"] + " readings.empty_dropped",
    needles=["(+0.009 to +0.021 when such groups are dropped)"])
num(S, 214, "mean interval width on one seed and five; slope", ["0.124", "0.089", "-0.19"],
    [mw[0], mw[4], rd["scorer:rank_averaged:B3_behaviour"]["width_fit"]["primary_per_size_means"]["slope"]], P["D52"],
    needles=["0.124 on one seed to 0.089 on five", "-0.19"])
judge(S, 215, "minus B3-infraction near 0 and minus m23 near -0.048 at every size", ["B3-infraction stays near 0 and minus m23 near -0.048"],
      f"B3-infraction {[round(x, 4) for x in bim]}; m23 {[round(x, 4) for x in m23m]}", P["D52"],
      max(abs(x) for x in bim) < 0.006 and all(abs(x + 0.048) < 0.002 for x in m23m))
has(S, 215, "the brief said 'as D46 does'; D46's code keeps the first emptied group; the protocol made that rule primary", ["but the post hoc D46's code keeps the first emptied group in place"],
    REP["D52"], ["keeps the first emptied group"])
judge(S, 216, "the other rule changes no interval word", ["the other rule", "changes no interval word"], json.dumps({k: v["word_changes"] for k, v in D52["rule_dependence"].items()}),
      P["D52"] + " rule_dependence", all(v["word_changes"] == [] for v in D52["rule_dependence"].values()))
has(S, 217, "review r58 printed D52 and raised the count from 51 to 52", ["raised the post hoc", "count from 51 to 52"], RV[58], ["The post hoc count goes from 51 to 52"])
commit(S, 218, "code audit r45 landed 21:43 PT in b7f68bbd", ["landed 21:43 PT, b7f68bbd"], "b7f68bbd", ["r45"], when="2026-12-25 21:43",
       note="b7f68bbd is the r45 branch tip that F6's merge 4e66aa20 brought onto main at 21:57")
has(S, 218, "r45 recounts all 3,060 numbers within 1.3e-15, keeps D52 narrowed", ["recounts all 3,060"], CA[45], ["It matches all 3,060 numbers", "to 1.3e-15"])
has(S, 219, "r45: of 1,570 checks, 1,566 hold; one mean misrounded, one group count wrong, two lines 'the same 100 pairs'",
    ["Of 1,570 checks on its report", "two proposed lines said \"the same 100 pairs\" where seven"], CA[45], ["1,566 of 1,570 checks on `report.md` hold, and 4 fail", "One mean is misrounded, one count is wrong",
                                                "the phrase \"the same 100 pairs\""])
has(S, 221, "r45: under the dropped rule 8 of the gate's 10 D46 checks would fail", ["8 of the gate's 10 checks"], CA[45],
    ["Under the dropped rule, 8 of the gate's 10 D46 checks would fail"])
has(S, 222, "W1 applied r45's text to D52's report", ["W1 applied r45's replacement text to that report"], W1, ["r45's text to D52's report"])
# D53 block, r46
commit(S, 224, "D53 landed 22:09 PT 2025-12-25 in c758ef60", ["landed 22:09 PT 2026-12-25, c758ef60"], "c758ef60", ["d53"], when="2026-12-25 22:09")
judge(S, 225, "D53 protocol 4e1aa9bb; six grouping runs", ["protocol 4e1aa9bb) asks whether one of the caption row's six grouping runs"],
      f"{D53['protocol_commit']}, runs {len(D53['per_run'])}", P["D53"], D53["protocol_commit"] == "4e1aa9bb" and len(D53["per_run"]) == 6)
num(S, 226, "each run alone leads by", ["+0.012", "+0.029"], [min(r["delta"] for r in runs), max(r["delta"] for r in runs)], P["D53"] + " per_run")
num(S, 226, "leaving one run out moves the lead by at most", ["0.0005"], [max(abs(x) for x in loo)], P["D53"] + " subsets size 5",
    needles=["moves the lead by at most 0.0005"])
num(S, 227, "runs' leads span, and the interval width", ["0.017", "0.089"], [sp["range"], sp["six_run_width"]], P["D53"] + " readings.spread",
    needles=["span 0.017, a fifth of the interval width (0.089)"])
judge(S, 227, "all 63 subsets of runs include 0", ["all 63 subsets of runs include 0"], f"{len(ra_subs)}", P["D53"],
      len(ra_subs) == 63 and {v["minus"]["B3_behaviour"]["word"] for v in ra_subs.values()} == {"includes 0"})
num(S, 228, "top-10: four runs that keep people and animals apart", ["+0.104", "+0.119"], [min(t10[r]["delta"] for r in "0123"), max(t10[r]["delta"] for r in "0123")],
    P["D53"] + " per_run.0-3.top10")
num(S, 228, "top-10: the two runs that put them in one group", ["+0.031", "+0.039"], sorted(t10[r]["delta"] for r in "45"), P["D53"] + " per_run.4-5.top10",
    needles=["by +0.031 and +0.039, including 0"])
has(S, 229, "review r59 printed D53 and raised the count from 52 to 53", ["Review r59 printed it in the mock paper's Appendix E"], RV[59],
    ["The post hoc count goes from 52 to 53"])
commit(S, 230, "code audit r46 landed by 03:02 PT 2026-12-26 in 76431a7e", ["(landed by 03:02 PT 2026-12-26, 76431a7e"], "76431a7e", ["r46"],
       when="2026-12-26 02:5", note="committed on main at 02:54")
has(S, 230, "r46 recounts all 3,103 numbers within 8.9e-16, keeps D53 narrowed", ["recounts all 3,103 numbers of"], CA[46], ["It matches all 3,103 numbers", "to 8.9e-16"])
has(S, 231, "r46: of 1,814 checks, 1,812 hold", ["Of 1,814 checks on its report, 1,812"], CA[46], ["1,812 of 1,814 checks on `report.md` hold"])
num(S, 232, "run 1's PedestriansOnRoad score; runs 4 and 5 lower", ["0.231"], [D53["per_run"]["1"]["per_unit_point"]["rank_averaged"][5]],
    P["D53"] + " per_run.1.per_unit_point.rank_averaged[PedestriansOnRoad]",
    note=f"runs 4 and 5: {D53['per_run']['4']['per_unit_point']['rank_averaged'][5]:.3f}, {D53['per_run']['5']['per_unit_point']['rank_averaged'][5]:.3f}; units {D53['units'][5]}")
num(S, 232, "the run took 0.6 seconds", ["0.6"], [D53["seconds"]], P["D53"] + " seconds", needles=["0.6 seconds, not 0.3"])
has(S, 233, "W1 applied r46's text to D53's report", ["W1 applied r46's replacement text to that report"], W1, ["### D53 (code audit r46"])
# D54 block, r48
commit(S, 235, "D54 landed 08:10 PT 2026-12-26 in ac52e799", ["landed 08:10 PT 2026-12-26, ac52e799"], "ac52e799", ["d54"], when="2026-12-26 08:10")
judge(S, 236, "D54 protocol 2e25a8c4", ["protocol 2e25a8c4) asks whether"], D54["protocol_commit"], P["D54"], D54["protocol_commit"] == "2e25a8c4")
judge(S, 237, "random members from the same seed, over 10,000 draws", ["random members from the same seed. Over 10,000 draws that null row"],
      f"null_draws {D54['null_draws']}", P["D54"], D54["null_draws"] == 10000 and find(REP["D54"], "same seed") > 0)
num(S, 238, "D54 null row over 10,000 draws; B1 random; caption row; B3-behaviour", ["0.073", "0.068", "0.077", "0.069", "0.167", "0.147"],
    [q["50"], q["2.5"], q["97.5"], rr["places"]["B1_random"]["value"], rr["places"]["caption"]["value"], rr["places"]["B3_behaviour"]["value"]],
    P["D54"] + " readings.rank_averaged", note=f"draws {D54['null_draws']}; no draw reaches either (counts {rr['places']['caption']['at_or_above_count']}, {rr['places']['B3_behaviour']['at_or_above_count']})")
judge(S, 239, "the protocol's fixed words 'the lead does not come from the sizes'", ["\"the lead does not come from the sizes\""], D54["answer"],
      P["D54"] + " answer", D54["answer"] == "the lead does not come from the sizes")
judge(S, 241, "not a significance test; designed after the caption scores were read; 963 routes held fixed", ["holds the 963 routes fixed"],
      f"label: {D54['label']}; routes {D54['routes']}", P["D54"], "not a significance" in D54["label"] and D54["routes"] == 963)
has(S, 241, "review r61 printed D54 (53 to 54); review r62 gave it r48's wording", ["Review r61 printed it"], RV[61], ["The post hoc count goes from 53 to 54"])
commit(S, 242, "code audit r48 landed 13:19 PT in ea90e2f4", ["landed 13:19 PT, ea90e2f4"], "ea90e2f4", ["r48"], when="2026-12-26 13:19")
has(S, 243, "r48 matches all 114 compared fields (within 1.7e-07) on D54's seed", ["all 114"], CA[48], ["all 114 fields I compared, to 1.7e-7"])
has(S, 244, "r48: on another seed every quantile within 1.72 Monte Carlo standard errors", ["1.72 Monte Carlo standard errors"], CA[48],
    ["every quantile is within 1.72 standard errors"])
has(S, 245, "r48 keeps D54; the null measures the caption row's level, not the lead", ["the null measures the caption row's level, not the lead"], CA[48],
    ["caption row's level, not the lead"])
num(S, 246, "B1 random: share of draws at or above it", ["96.3%"], [100 * rr["places"]["B1_random"]["share_at_or_above"]], P["D54"] + " places.B1_random",
    needles=["(96.3% of draws at or above it)"])
num(S, 246, "the run took 19.3 seconds", ["19.3"], [D54["seconds"]], P["D54"] + " seconds", needles=["the run took 19.3 seconds"])
judge(S, 246, "D54's proposed findings line called the null row the caption row; consistency r16 had copied it", ["called the null"],
      "e2f1d4d3's findings line: 'the caption row scores 0.073 [0.068, 0.077]'", "git show e2f1d4d3:research/findings.md; " + CA[48] + ":11",
      "caption row scores 0.073 [0.068, 0.077]" in norm(git("show", "e2f1d4d3:research/findings.md")) and find(CA[48], "D54's proposed findings line names the wrong row") > 0)
judge(S, 247, "consistency r17 applied r48's text to D54's report and its findings line", ["Consistency r17 applied r48's replacement"],
      "findings.md D54 line now says 'the relabelled row scores 0.073'", C17 + "; research/findings.md:88",
      find(C17, "r48's seven replacements and its findings line") > 0 and "the relabelled row scores 0.073" in norm(" ".join(DOC["FIND"])))
# D55 block, r49
commit(S, 250, "D55 landed 13:04 PT 2026-12-26 in edca56ed", ["landed 13:04 PT 2026-12-26, edca56ed"], "edca56ed", ["d55"], when="2026-12-26 13:04")
judge(S, 251, "D55 protocol 83e6b9a6; each group's size and every overlap kept on every seed", ["protocol 83e6b9a6) gives H28's two rival rows"],
      D55["protocol_commit"], P["D55"], D55["protocol_commit"] == "83e6b9a6")
num(S, 252, "B3-behaviour's null and B3-infraction's null, median [2.5%, 97.5%]", ["0.069", "0.063", "0.082", "0.073", "0.065", "0.084"],
    [rb["null"]["quantiles"]["50"], rb["null"]["quantiles"]["2.5"], rb["null"]["quantiles"]["97.5"],
     rin["null"]["quantiles"]["50"], rin["null"]["quantiles"]["2.5"], rin["null"]["quantiles"]["97.5"]], P["D55"] + " readings.*.rank_averaged.null")
num(S, 253, "no draw reaches the real rows", ["0.147", "0.168"], [rb["real"]["value"], rin["real"]["value"]], P["D55"] + " readings.*.real",
    note=f"counts {rb['real']['at_or_above_count']}, {rin['real']['at_or_above_count']}")
judge(S, 254, "the protocol's fixed words for both rivals: 'the row scores above its own group sizes'", ["rivals \"the row scores above its own group sizes\""],
      [rb["answer"], rin["answer"]], P["D55"] + " readings.*.rank_averaged.answer",
      rb["answer"] == rin["answer"] == "the row scores above its own group sizes")
num(S, 255, "margin exceeds B3-behaviour's by, of the lead; differs from B3-infraction's by", ["+0.017", "+0.021", "0.0004"],
    [cb["difference"], cb["caption_minus_rival"], ci["difference"]], P["D55"] + " comparison")
judge(S, 256, "not a significance test; 963 routes fixed", ["it holds the 963 routes"], f"label: {D55['label']}; routes {D55['routes']}", P["D55"],
      "not a significance" in D55["label"] and D55["routes"] == 963)
has(S, 257, "review r62 printed D55 and raised the count from 54 to 55", ["raised the post hoc count from 54 to 55"], RV[62], ["The post hoc count goes from 54 to 55"])
commit(S, 258, "code audit r49 landed 18:25 PT in 895c5958", ["landed 18:25 PT, 895c5958"], "895c5958", ["r49"], when="2026-12-26 18:25")
has(S, 259, "r49: largest difference 0 on D55's seed; another seed within 2.48 MC standard errors", ["2.48 Monte Carlo standard errors"], CA[49],
    ["(largest difference 0)", "no quantile is more than 2.48 standard errors"])
has(S, 261, "r49: overlaps kept in 100 of 100 draws; the control fails 100 of 100", ["in 100 of 100 checked draws for each rival"], CA[49],
    ["in 100 of 100 checked draws for each rival", "fails the same check in 100 of 100"])
has(S, 262, "r49: on CustomObstacles behaviour's groups do a little better than random (5 of 10,000); two other plain lines claimed more",
    ["only 5 of 10,000", "two other plain lines claimed more than was measured"], CA[49], ["Only 5 of 10,000 draws", "Three plain-language lines go further than the data", "where behaviour's groups do no better than random"])
judge(S, 264, "consistency r17 applied r49's text to D55's report and put r49's findings line in findings.md", ["Consistency r17 applied r49's replacement text"],
      "r17 report: 'r49's three replacements'; findings.md D55 line present", C17 + "; research/findings.md:91-99",
      find(C17, "r49's three replacements") > 0 and "code audit r49, `results/h21/code-audit-20261226-r49.md`" in norm(" ".join(DOC["FIND"])))
# D56 block
commit(S, 266, "D56 landed 18:25 PT 2026-12-26 in 81a00891", ["landed 18:25 PT 2026-12-26, 81a00891"], "81a00891", ["d56"], when="2026-12-26 18:25")
judge(S, 267, "D56 protocol e9a2ef46; the post hoc D55's kind of null for five rows", ["protocol e9a2ef46) gives the post hoc D55's kind of null to five rows"],
      f"{D56['protocol_commit']}; rows {sorted(R56)}", P["D56"], D56["protocol_commit"] == "e9a2ef46" and len(R56) == 5)
judge(S, 268, "H21b dev pool: SimLingo seeds 24 to 26, 593 routes; five rows", ["(SimLingo seeds 24 to 26, 593 routes)"],
      f"routes {D56['routes']}, seeds {sorted(D56['failing_by_seed'])}, rows {sorted(R56)}", P["D56"],
      D56["routes"] == 593 and sorted(D56["failing_by_seed"]) == ["24", "25", "26"] and len(R56) == 5)
judge(S, 269, "10,000 draws per row; m23, m40, j09 and both logs above every draw on the primary units", ["m23, m40, j09 and both logs sit above every draw"],
      {r: v["real"]["at_or_above_count"] for r, v in prim.items()}, P["D56"], all(v["real"]["at_or_above_count"] == 0 for v in prim.values()))
num(S, 270, "m23 primary against its null", ["0.190", "0.094", "0.083", "0.114"],
    [prim["m23"]["real"]["value"], prim["m23"]["null"]["quantiles"]["50"], prim["m23"]["null"]["quantiles"]["2.5"], prim["m23"]["null"]["quantiles"]["97.5"]],
    P["D56"], needles=["(m23 0.190 against 0.094 [0.083, 0.114])"])
num(S, 270, "the five null medians lie within", ["0.006"], [max(meds) - min(meds)], P["D56"], needles=["within 0.006 of each other"])
num(S, 271, "m23's dev lead is almost all margin", ["+0.053", "+0.057"], [cp["difference"], cp["m23_minus_B3_behaviour"]], P["D56"] + " comparison.primary")
num(S, 272, "named units: draws at or above B3-behaviour", ["1,664"], [nb["real"]["at_or_above_count"]], P["D56"] + " readings.B3_behaviour.named",
    needles=["(1,664 of 10,000 draws at or above it)"])
judge(S, 272, "D56 'has no independent recount yet'", ["it has no", "independent recount yet"],
      "code audit r50 recounts D56 with code that imports nothing from D56, D55 or D54 (612 fields, largest difference 0)",
      CA[50] + ":1-6; git show 35c1cf9b, 424fe047", False,
      note="stale: code audit r50 (35c1cf9b) landed on main in 424fe047 at 18:42 PT, before consistency r17 committed this line (49f533a1, 18:53)")
judge(S, 273, "D56 is not a look at H28's pool", ["it is not a look at H28's pool"], "D56 run.py reads only H21b and dev-pool files (review r63)",
      RV[63], find(RV[63], "D56 is not a look at H28's pool") > 0)
# T3
commit(S, 275, "T3 landed 13:19 PT 2026-12-26 in 431359fe", ["landed 13:19 PT 2026-12-26, 431359fe"], "431359fe", ["t3"], when="2026-12-26 13:19")
has(S, 276, "T3 at 7cd3d34d: 1488 passed, the same 3 sandbox-only failures", ["(1488 passed, the same 3 sandbox-only failures"], T3,
    ["| T3, in the sandbox | 7cd3d34d | 1488 | 3 |"])
has(S, 276, "the 29 test files under results/h21/ (198 tests) pass one file per process", ["the 29 test files under"], T3,
    ["The 29 test files in `results/h21/*/` (198 tests)", "All 198 pass"])
has(S, 277, "D49 to D53 rerun with none of their 10,706 stored numbers moved", ["none of their 10,706 stored numbers moved"], T3,
    ["No number moved.", "10,706"])
has(S, 278, "the D49 to D54 protocols each come before their first result (6 of 6)", ["(6 of 6)"], T3,
    ["Six `docs/research/experiments/*/protocol.md` files were added since T2", "None fails."])
has(S, 278, "the results/h21 tests are still outside testpaths", ["still outside `testpaths`"], T3, ["`pytest.ini` still says `testpaths = tests`"])

# ================================================================ output
if LINE_ERRORS:
    print("LINE ERRORS:\n" + "\n".join(LINE_ERRORS))
    sys.exit(1)

KEY = re.compile(r"\d|`[^`]*[/.][^`]*`|not_shown|replicates|no_conclusion")
uncovered = [(k, n, DOC[k][n - 1].strip()) for k in DOCS for n in sorted(CHANGED[k])
             if n - 1 < len(DOC[k]) and KEY.search(DOC[k][n - 1]) and n not in COVER[k]]
with open(OUT / "claims.tsv", "w", encoding="utf-8") as fh:
    fh.write("id\tdocument\tfile:line\tclaim\tprinted\tsource value\tsource\tverdict\tnote\n")
    for i, r in enumerate(rows, 1):
        fh.write("\t".join([f"C{i:03d}"] + [str(x).replace("\t", " ").replace("\n", " ") for x in r]) + "\n")
count = {v: sum(r[6] == v for r in rows) for v in "SWU"}
print(f"F10 recount at HEAD {HEAD}, base {BASE}: {len(rows)} claims, S {count['S']}, W {count['W']}, U {count['U']}")
for k in DOCS:
    sub = [r for r in rows if r[0] == k]
    print(f"  {DOCS[k]}: {len(sub)} claims, changed lines {len(CHANGED[k])}, covered {len(COVER[k])}, "
          f"S {sum(r[6] == 'S' for r in sub)}, W {sum(r[6] == 'W' for r in sub)}, U {sum(r[6] == 'U' for r in sub)}")
print("Unchanged since F6 (git diff --stat empty): " + ", ".join(f"{k} {'yes' if not v else 'NO'}" for k, v in UNCHANGED_DIFF.items())
      + f"; side mock outside neurips/ {'yes' if not SIDE_MOCK_DIFF else 'NO'}")
print("Files changed by the four named merges, in scope: " + ", ".join(
    f"{m} {sorted(set(v.split()) & set(DOCS.values())) or 'none'}" for m, v in NAMED_MERGES.items()))
print(f"NeurIPS mock at HEAD: {COUNT_NOW} reported post hoc checks, at least {UNCOUNTED_NOW} not ({NEU}:{COUNT_LINE}); "
      f"at least {LOOKS_NOW} looks at H28's pool ({NEU}:{LOOKS_LINE}); pages {PAGES}")
print("\nW and U:")
for i, r in enumerate(rows, 1):
    if r[6] != "S":
        print(f"  C{i:03d} {r[6]} {r[1]}: {r[2]} | printed {r[3]!r} | source {r[4]} | {r[7]}")
print(f"\nChanged lines with a digit, a path or a locked word that no claim covers: {len(uncovered)}")
for k, n, t in uncovered:
    print(f"  {DOCS[k]}:{n}: {t[:150]}")

# ---------------------------------------------------------------- count ledger: the NeurIPS mock's counts at each commit
def mock_counts(rev):
    printed = " ".join(t for t in git("show", f"{rev}:{NEU}").splitlines() if not t.lstrip().startswith("%"))
    m = re.search(r"(\d+) reported here and at least (\w+) not", printed)
    lk = re.search(r"at least (\d+) analyses", printed)
    return (m.group(1), m.group(2)) if m else ("?", "?"), lk.group(1) if lk else "none"


print("\nCount ledger (printed text of the NeurIPS mock at each commit that changed it since F6's base 7daa19a7):")
print("  commit   time (PT)         reported  not reported  looks  subject")
for c in git("log", "--reverse", "--no-merges", "--format=%h", "7daa19a7..HEAD", "--", NEU).split():
    (rep_n, unrep), looks = mock_counts(c)
    print(f"  {c} {git('log', '-1', '--format=%ad', '--date=format:%m-%d %H:%M', c):17} {rep_n:>8}  {unrep:>12}  {looks:>5}  "
          f"{git('log', '-1', '--format=%s', c)[:70]}")
m1_rows = [ln for ln in lines_of(M1L) if re.match(r"\| \d+ \|", ln)]
look_rows = {n: find(src, pat) for n, src, pat in ((20, RV[61], "look 20"), (21, RV[62], "Look 21"), (22, RV[62], "look 22"),
                                                   (23, RV[63], "Ledger row for look 23"), (24, "results/h21/d58-size-null-per-unit/run.py", "look 24"))}
print(f"Look ledger: M1 {len(m1_rows)} numbered rows ({M1L}); r47 {len(r47rows)} numbered rows ({R47L}); "
      f"later rows found at {look_rows} (line numbers; 0 = not found)")
protocols = sorted(set(git("log", "--since=2026-12-24 18:00", "--diff-filter=A", "--name-only", "--format=", "HEAD", "--",
                           "docs/research/experiments/*/protocol.md").split()))
print("Protocols added since 2026-12-24 18:00 (review r62's search): " + ", ".join(Path(x).parent.name for x in protocols))

