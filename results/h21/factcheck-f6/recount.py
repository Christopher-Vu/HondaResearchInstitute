"""Fact check F6: judge every claim on the side-document lines that changed since fact check F4 landed.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-f6/recount.py > results/h21/factcheck-f6/recount.txt

F4 merged in 03c395d9 (2026-12-24 10:04 PT). Between it and HEAD the side mock (docs/mock-paper/ outside neurips/), the
poster (poster/, dashboard poster files) and the research page (dashboard/src/app/research/, components, data) did not
change, so the changed lines are in research/findings.md (FIND), docs/STATUS.md (STAT), and two more files the task's
grep matches: docs/research/comparison-table.md (TABLE) and research/research-state.yaml (STATE).

Each row: id, document, file:line, claim, printed, value read from the source, source, verdict, note. S = supported,
W = wrong, U = unsupported or not checkable here. A printed number is S when the source value rounds to it at the printed
precision. Every printed needle must sit on the named line or the two after it, and that span must touch a changed line;
otherwise the run stops. The documents are read at HEAD (7daa19a7) with git show; sources are read from the working tree. The last part lists every changed line that holds
a digit, a backticked path or a locked word and that no claim covers.

Reads committed json and md under results/, protocols, the NeurIPS mock's main.tex (read only) and git metadata. It opens
nothing under gaps/sealed/, no UniAD data file, no H29 data (only its protocol, route file, manifest and seed configs, read only)
and no TF++ seed 107-118 output, and not VARIANTS.md.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "03c395d9"
OUT = Path(__file__).resolve().parent


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()


HEAD = "7daa19a7"  # the commit checked (main when this round started); later commits here add only this folder and the journal


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def load(p):
    return json.loads(text(p))


def lines_of(p):
    return text(p).splitlines()


DOCS = {"FIND": "research/findings.md", "STAT": "docs/STATUS.md",
        "TABLE": "docs/research/comparison-table.md", "STATE": "research/research-state.yaml"}
DOC = {k: git("show", f"{HEAD}:{p}").splitlines() for k, p in DOCS.items()}


def changed_lines(path):
    out, new = set(), 0
    for ln in git("diff", "-U0", BASE, HEAD, "--", path).splitlines():
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", ln)
        if m:
            start, count = int(m.group(1)), int(m.group(2) or 1)
            out.update(range(start, start + count))
    return out


CHANGED = {k: changed_lines(p) for k, p in DOCS.items()}
rows, LINE_ERRORS, COVER = [], [], {k: set() for k in DOCS}


def span_text(doc, line, n):
    return re.sub(r"\s+", " ", " ".join(DOC[doc][line - 1:line - 1 + n]))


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
    return abs(float(printed.replace("−", "-").replace(",", "")) - value) <= q / 2 + 1e-9


def add(doc, line, claim, printed, value, source, verdict, note=""):
    rows.append([doc, f"{DOCS[doc]}:{line}", claim, printed, value, source, verdict, note])


def num(doc, line, claim, printed, values, source, needles=None, note=""):
    printed = printed if isinstance(printed, list) else [printed]
    values = values if isinstance(values, list) else [values]
    on_line(doc, line, needles if needles is not None else printed)
    ok = len(printed) == len(values) and all(agrees(p, v) for p, v in zip(printed, values))
    add(doc, line, claim, " ".join(printed), " ".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in values),
        source, "S" if ok else "W", note)


def judge(doc, line, claim, needles, value, source, ok, note="", bad="W"):
    on_line(doc, line, needles)
    add(doc, line, claim, needles[0], value, source, "S" if ok else bad, note)


def quote(doc, line, claim, needles, src, span, words, note=""):
    lo, hi = span if isinstance(span, tuple) else (span, span)
    t = re.sub(r"\s+", " ", " ".join(lines_of(src)[lo - 1:hi]))
    missing = [w for w in words if w not in t]
    where = f"{src}:{lo}" + (f"-{hi}" if hi != lo else "")
    judge(doc, line, claim, needles, where, where, not missing, note or (f"source lacks {missing}" if missing else ""), "U")


def commit(doc, line, claim, needles, sha, subject_words, when=None, note=""):
    """A named commit: it exists, its subject (or the branch it merges) names the work, and its time matches."""
    info = git("show", "-s", "--format=%h|%ad|%s", "--date=format:%Y-%m-%d %H:%M:%S", sha)
    msgs = info + " " + git("log", "--format=%s", f"{sha}^1..{sha}") if info else ""
    ok = bool(info) and all(w in msgs.lower() for w in subject_words)
    if when and info:
        ok = ok and info.split("|")[1].startswith(when)
    judge(doc, line, claim, needles, info.replace("|", " ") if info else "no such commit", "git show " + sha, ok, note)


def landed(sha):
    """The first commit on HEAD's first-parent line that holds sha, and its time (HH:MM)."""
    for m in git("rev-list", "--first-parent", "--reverse", f"{BASE}..{HEAD}").split():
        if subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", sha, m]).returncode == 0:
            return m[:8], git("log", "-1", "--format=%ad", "--date=format:%H:%M", m)
    return "none", ""


def iv(d, a="delta", b="interval"):
    return [d[a], d[b][0], d[b][1]]


def pm(values):
    return [f"{v:+.3f}" if i == 0 else f"{v:.3f}" for i, v in enumerate(values)]


# ---------------------------------------------------------------- sources
D46 = load("results/h21/d46-h28-seeds-units/results.json")
D47 = load("results/h21/d47-customobstacles-share/results.json")
D48 = load("results/h21/d48-h28-metric-interval/results.json")
D49 = load("results/h21/d49-h28-other-rivals/results.json")
D50 = load("results/h21/d50-h28-pair-influence/results.json")
R27_31 = load("results/h28/read-s27-31.json")
R27_29 = load("results/h28/read-s27-29.json")
R30_31 = load("results/h28/read-s30-31.json")
OF = load("results/h28/order-free-s27-31.json")
NEURIPS = "docs/mock-paper/neurips/main.tex"
P_D46, P_D47, P_D48, P_D49, P_D50 = (f"results/h21/{f}/results.json" for f in (
    "d46-h28-seeds-units", "d47-customobstacles-share", "d48-h28-metric-interval", "d49-h28-other-rivals",
    "d50-h28-pair-influence"))
R37, R40, R41, R42 = (f"results/h21/code-audit-2026122{d}.md" for d in ("4-r37", "4-r40", "4-r41", "4-r42"))
T2 = "results/h21/test-health-20261224-t2/report.md"
H29 = "docs/research/experiments/h29-fresh-tfpp-captions/protocol.md"
DT = D48["decision_table"]


def cell(pool, tie, metric, method):
    return next(r for r in DT if (r["pool"], r["tie"], r["metric"], r["method"]) == (pool, tie, metric, method))


def words(pool, tie, metric):
    return {r["method"]: r["word"] for r in DT if (r["pool"], r["tie"], r["metric"]) == (pool, tie, metric)}


def protocol_commit(sha, folder):
    files = git("show", "--name-only", "--format=", sha).split()
    return files == [f"docs/research/experiments/{folder}/protocol.md"]


# NeurIPS mock at HEAD: the count sentence and D50 in Appendix E
NEU = lines_of(NEURIPS)
COUNT_LINE = next(i + 1 for i, t in enumerate(NEU) if "reported here and at least eight not" in t)
COUNT_NOW = int(re.search(r"(\d+) reported here", NEU[COUNT_LINE - 1]).group(1))
D50_LINE = next(i + 1 for i, t in enumerate(NEU) if t.startswith("Post hoc (D50)"))
NEU_SRC = f"{NEURIPS}:{COUNT_LINE} ('{COUNT_NOW} reported here and at least eight not'), :{D50_LINE} (D50 printed in Appendix E); " \
          "review r56, results/h21/review-20261225-r56.md:13-19; review r57 (D51, the 51st), results/h21/review-20261225-r57.md:18-22"

# ================================================================ research/findings.md, item 1 (lines 20-59)
F = "FIND"
quote(F, 20, "code audit r37 rescored H28 with separate code and matched every stored cell", ["matched every stored cell"],
      R37, (16, 19), ["It matches every stored cell"])
quote(F, 21, "caption groups of equal size are ranked by name (code audit r37)", ["caption groups of equal size are ranked by name"],
      R37, 35, ["`to_axes.py` ranks caption groups by size and breaks ties in size by name"])
p5r = cell("P5", "reversed", "rank_averaged", "percentile")
num(F, 22, "H28 lead with reversed tie order (P5)", pm(iv(p5r)), iv(p5r), P_D48 + " decision_table P5 reversed rank_averaged percentile",
    note="same as code audit r37's report, code-audit-20261224-r37.md:36")
judge(F, 22, "no pool's word changes under reversed ties (locked metric, percentile)", ["no pool's word changes"],
      {p: (cell(p, "locked", "rank_averaged", "percentile")["word"], cell(p, "reversed", "rank_averaged", "percentile")["word"])
       for p in ("P5", "P3", "P2")}, P_D48 + " decision_table",
      all(cell(p, "locked", "rank_averaged", "percentile")["word"] == cell(p, "reversed", "rank_averaged", "percentile")["word"]
          for p in ("P5", "P3", "P2")))
judge(F, 23, "D46 protocol 5d733478 committed alone", ["D46, protocol 5d733478"], "protocol.md only", "git show 5d733478",
      protocol_commit("5d733478", "d46-h28-seeds-units") and D46["protocol_commit"] == "5d733478")
quote(F, 23, "review r52 put D46 in the NeurIPS mock", ["review r52 put it in the NeurIPS"],
      "results/h21/review-20261224-r52.md", 27, ["D46", "Appendix E"])
loso = D46["q1_leave_one_seed_out"]["P5"]["without_seed"]
ch = [v["change"]["round1"] for v in loso.values()]
quote(F, 24, "no single seed carries the five-seed lead (D46 answer 1)", ["no single seed carries the five-seed lead"],
      "results/h21/d46-h28-seeds-units/report.md", 16, ["No one seed carries the five-seed lead"])
num(F, 25, "leaving one seed out moves the P5 lead by (min, max)", ["-0.016", "+0.006"], [min(ch), max(ch)],
    P_D46 + " q1_leave_one_seed_out.P5")
judge(F, 25, "every leave-one-seed-out interval includes 0 (P5)", ["every interval includes 0"],
      sorted({v["round1"]["word"] for v in loso.values()}), P_D46, all(v["round1"]["word"] == "includes 0" for v in loso.values()))
carriers = {p: D46["q3_units"][p]["carrier"] for p in ("P5", "P3", "P2")}
judge(F, 25, "CustomObstacles carries the lead on all three fresh pools", ["CustomObstacles, carries it on all three fresh pools"],
      carriers, P_D46 + " q3_units.*.carrier", set(carriers.values()) == {"F2D_CustomObstacles"})
sh = D46["q3_units"]["P5"]["shares"]["by_unit"]["F2D_CustomObstacles"]["point"]
num(F, 26, "CustomObstacles share of the P5 lead; lead without it", ["+0.027", "+0.021", "-0.010"],
    [sh, D46["q3_units"]["P5"]["lead"]["delta"], D46["q3_units"]["P5"]["without_unit"]["F2D_CustomObstacles"]["delta"]],
    P_D46 + " q3_units.P5", needles=["+0.027", "+0.021", "-0.010"])
quote(F, 26, "lead without a unit is a locked secondary of H28", ["a locked secondary of H28"],
      "docs/research/experiments/h28-fresh-captions/protocol.md", (47, 48), ["Secondary", "each unit left out"])
ra = D46["q3_units"]["P5"]["ratio_all"]["caption"]
rw = D46["q3_units"]["P5"]["ratio_without"]["F2D_PedestriansOnRoad"]["caption"]
num(F, 27, "caption ratio P5, and without PedestriansOnRoad", ["2.44", "2.36"], [ra, rw], P_D46 + " q3_units.P5.ratio_*")
mins = {p: min(v["caption"] for v in D46["q3_units"][p]["ratio_without"].values()) for p in ("P5", "P3", "P2")}
judge(F, 27, "with any one unit left out the caption ratio stays above 1.9 on every fresh pool", ["stays above 1.9 on every fresh pool"],
      {p: round(v, 3) for p, v in mins.items()}, P_D46 + " q3_units.*.ratio_without", min(mins.values()) > 1.9)
judge(F, 28, "seeds 30 + 31 read replicates in H28 (a secondary pool)", ["The `replicates` on seeds 30 + 31"],
      R30_31["result"], "results/h28/read-s30-31.json result", R30_31["result"] == "replicates")
c = D46["q4_which_seeds"]["ladder"]["30 + 31"]["c_five_seed_groups_five_seed_units"]
num(F, 29, "seeds 30 + 31 lead with the five-seed groups and units", pm(iv(c)), iv(c), P_D46 + " q4_which_seeds.ladder['30 + 31'].c")
judge(F, 30, "D47 protocol 0e5bb005 committed alone", ["D47, protocol 0e5bb005"], "protocol.md only", "git show 0e5bb005",
      protocol_commit("0e5bb005", "d47-customobstacles-share") and D47["protocol_commit"] == "0e5bb005")
g3 = D47["gate"]["G3_weight_0_against_rebuilt_pools"]["holds_as_written"]
judge(F, 31, "D47 reported although gate G3 failed, which the protocol says stops the run", ["although gate G3 failed"],
      f"G3 holds_as_written={g3}; report.md:37-39", P_D47 + " gate.G3; results/h21/d47-customobstacles-share/report.md:37-39",
      g3 is False and "stops and nothing is reported" in text("results/h21/d47-customobstacles-share/report.md"))
quote(F, 31, "D47 recounted by code audit r41", ["recounted by code audit r41"], R41, (21, 24), ["Every number recounts"])
quote(F, 32, "review r54 put D47 in the NeurIPS mock and names the failed gate", ["review r54 put it in the NeurIPS mock paper and names"],
      "results/h21/review-20261224-r54.md", (14, 16), ["D47 is now printed", "stops the run when a gate check fails"])
t1 = {p: {r: D47["pools"][p][r]["q1"]["T1_one_caption_group_per_run"] for r in ("round1", "round2")} for p in ("P5", "P3", "P2")}
names = sorted({g["lead_group"]["name"] for p in ("P5", "P3", "P2") for r in ("round1",) for g in D47["pools"][p][r]["q1"]["caption_runs"]})
judge(F, 33, "inside CustomObstacles one caption group per run, naming a hit on a static obstacle, carries the share",
      ["one group per run that names hitting a static obstacle"], f"T1 {json.dumps(t1)[:120]}; round 1 lead groups {names}",
      P_D47 + " pools.*.*.q1.T1_one_caption_group_per_run, lead_group.name",
      all(v is True for d in t1.values() for v in d.values()) and all("static" in n.lower() for n in names))
runs = [(p, r, g) for p in ("P5", "P3", "P2") for r in ("round1", "round2") for g in D47["pools"][p][r]["q1"]["caption_runs"]]
jac = [g["best_jaccard"] for _, _, g in runs]
rk = sorted({g["lead_group"]["rank"] for _, _, g in runs})
same = all(g["best_match"]["name"] == g["lead_group"]["name"] for _, _, g in runs)
num(F, 34, "caption lead group Jaccard (min, max) over 36 runs", ["0.30", "0.48"], [min(jac), max(jac)], P_D47 + " pools.*.*.q1.caption_runs")
judge(F, 34, "lead group at rank 1 to 3; it is the best match in every run", ["at rank 1 to 3"], f"ranks {rk}; best = lead in all: {same}",
      P_D47, rk == [1, 2, 3] and same and len(runs) == 36)
b3 = {(p, r): D47["pools"][p][r]["q1"]["B3_behaviour"] for p in ("P5", "P3", "P2") for r in ("round1",)}
bj = [v["best_jaccard"] for v in b3.values()]
brk = sorted({max((g for g in v["groups"] if g["jaccard"] == v["best_jaccard"]), key=lambda g: g["rank"])["rank"] for v in b3.values()})
num(F, 34, "B3-behaviour's best Jaccard (min, max) on the unit", ["0.18", "0.20"], [min(bj), max(bj)], P_D47 + " pools.*.round1.q1.B3_behaviour")
judge(F, 34, "B3-behaviour's best match at rank 9 or 10", ["at rank 9 or 10"], f"ranks {brk}", P_D47, brk == [9, 10])
ks = [D47["pools"][p][r]["q2"]["minimum_count"] for p in ("P5", "P3", "P2") for r in ("round1", "round2")]
num(F, 35, "pairs that must go to bring the share to 0 (min, max of 10)", ["7", "10"], [min(ks), max(ks)], P_D47 + " pools.*.*.q2.minimum_count",
    needles=["7 to 10 of 10 must go"])
quote(F, 35, "k* holds whether removed routes get weight 0 or the pool is rebuilt", ["whether removed routes get"], R41, (37, 40),
      ["holds under both readings"])
q3c = [abs(D47["pools"][p][r]["q3"]["share_change"]) for p in ("P5", "P3", "P2") for r in ("round1", "round2")]
num(F, 36, "largest share move under the reverse tie order", ["0.004"], [max(q3c)], P_D47 + " pools.*.*.q3.share_change",
    needles=["at most 0.004"])
quote(F, 36, "the second description round puts the share in the same groups", ["second description round"],
      "results/h21/d47-customobstacles-share/report.md", (52, 53), ["Round 2's descriptions put the work in the same groups"])
judge(F, 38, "D48 protocol ff9cc553 committed alone", ["D48, protocol ff9cc553"], "protocol.md only", "git show ff9cc553",
      protocol_commit("ff9cc553", "d48-h28-metric-interval") and D48["protocol_commit"] == "ff9cc553")
quote(F, 39, "D48 recounted by code audit r40", ["code audit r40"], R40, (24, 25), ["Every D48 number reproduces"])
quote(F, 39, "review r53 put D48 in the NeurIPS mock", ["review r53 put it in the NeurIPS"], "results/h21/review-20261224-r53.md", 15,
      ["D48 goes in Appendix E"])
p5w = words("P5", "locked", "rank_averaged") | {("r", k): v for k, v in words("P5", "reversed", "rank_averaged").items()}
mc = {t: D48["pools"]["P5"]["contrasts"][t]["B3_behaviour"]["rank_averaged"]["monte_carlo"] for t in ("locked", "reversed")}
judge(F, 40, "P5 not_shown under 4 methods x 2 tie orders, and 6 percentile seeds, on the locked metric",
      ["stays `not_shown` under all four interval methods"], f"{len(p5w)} cells {sorted(set(p5w.values()))}; seeds "
      f"{[len(m['intervals']) for m in mc.values()]} {[m['words'] for m in mc.values()]}", P_D48,
      set(p5w.values()) == {"not_shown"} and len(p5w) == 8 and all(m["words"] == ["not_shown"] and len(m["intervals"]) == 6 for m in mc.values()))
for metric, ln, txt in (("top1", 41, "top-1"), ("top5", 41, "top-5"), ("top10", 41, "top-10")):
    v = iv(cell("P5", "locked", metric, "percentile"))
    num(F, ln, f"P5 lead at {txt} (percentile)", pm(v), v, P_D48 + f" decision_table P5 locked {metric} percentile")
of = OF["top10"]["rows"]["caption"]["minus_B3_behaviour"]
num(F, 41, "top-10 lead equals H28's post hoc order-free score", pm(iv(of)), iv(of), "results/h28/order-free-s27-31.json top10.rows.caption")
judge(F, 41, "only top-10 puts the P5 lead above 0 (all four methods)", ["Only top-10 puts it above 0"],
      {m: sorted(set(words("P5", "locked", m).values())) for m in ("rank_averaged", "top1", "top5", "top10")}, P_D48,
      all(set(words("P5", "locked", m).values()) == {"not_shown"} for m in ("rank_averaged", "top1", "top5"))
      and set(words("P5", "locked", "top10").values()) == {"replicates"})
quote(F, 42, "best matches for Animals and PedestriansOnRoad in groups 6 to 10 in four of six runs", ["groups 6 to 10"],
      "results/h21/d48-h28-metric-interval/report.md", (33, 34), ["In four of P5's six caption runs", "groups 6 to 10"])
for metric, val in (("top1", "+0.002"), ("top5", "-0.041")):
    num(F, 43, f"P2 lead at {metric}", [val], [cell("P2", "locked", metric, "percentile")["delta"]], P_D48 + f" decision_table P2 {metric}")
p2r = words("P2", "reversed", "rank_averaged")
judge(F, 44, "P2's rank-averaged lead includes 0 under BCa and two-stage with reversed ties", ["includes 0 under BCa and two-stage"],
      p2r, P_D48 + " decision_table P2 reversed rank_averaged",
      p2r["bca"] == p2r["two_stage"] == "not_shown" and p2r["percentile"] == p2r["pair_and_seed"] == "replicates")
p3 = {(t, m): w for t in ("locked", "reversed") for m, w in words("P3", t, "rank_averaged").items()}
judge(F, 45, "P3 not_shown becomes replicates only under pair-and-seed clusters", ["only under pair-and-seed clusters"],
      {f"{t}/{m}": w for (t, m), w in p3.items()}, P_D48 + " decision_table P3 rank_averaged",
      all((w == "replicates") == (m == "pair_and_seed") for (t, m), w in p3.items()),
      note="code audit r40: with reversed ties this cell is replicates on 3 of 6 draw streams (code-audit-20261224-r40.md:44-47)")
quote(F, 45, "prereg A1 rules out pair-and-seed clusters", ["which prereg A1 rules out"], "docs/prereg-fail2drive.md", (124, 150),
      ["Amendment A1", "resamples Fail2Drive pairs, each carrying all its seeds"])
judge(F, 45, "no variant is a read", ["No variant is a read"], D48["label"], P_D48 + " label", "no variant is a read" in D48["label"])
judge(F, 46, "D49 protocol fb468311 committed alone", ["D49, protocol fb468311"], "protocol.md only", "git show fb468311",
      protocol_commit("fb468311", "d49-h28-other-rivals") and D49["protocol_commit"] == "fb468311")
quote(F, 47, "D49 recounted by code audit r42", ["code audit r42"], R42, 22, ["Every number recounts"])
quote(F, 47, "review r54 put D49 in the NeurIPS mock", ["review r54 put it in the NeurIPS mock paper"], "results/h21/review-20261224-r54.md",
      17, ["D49 goes in Appendix E"])
judge(F, 47, "the NeurIPS mock 'now counts 49' reported post hoc checks", ["which now counts 49"], f"{COUNT_NOW} at HEAD",
      NEU_SRC, COUNT_NOW == 49, note="stale since review r56 (merged 6b944155, 2026-12-25 12:08 PT) printed D50 and raised the count to 50; review r57 (merged c5d5116c, 16:46 PT) printed D51 and raised it to 51")
judge(F, 48, "at least eight more post hoc checks it does not report", ["at least eight more"], NEU[COUNT_LINE - 1].strip(),
      f"{NEURIPS}:{COUNT_LINE}", "at least eight not" in NEU[COUNT_LINE - 1])
q1i = D49["q1_shares"]["P5"]["B3_infraction"]["F2D_CustomObstacles"]
num(F, 49, "B3-infraction against caption on CustomObstacles (P5)", ["0.346", "0.352"], [q1i["rival_on_unit"], q1i["caption_on_unit"]],
    P_D49 + " q1_shares.P5.B3_infraction.F2D_CustomObstacles", needles=["0.346 against"])
cu = D49["q1_shares"]["P5"]["catch_up"]["F2D_CustomObstacles"]
num(F, 50, "CustomObstacles catch-up (P5)", ["+0.026", "0.012", "0.045"], [cu["point"], *cu["interval"]], P_D49 + " q1_shares.P5.catch_up")
num(F, 50, "B3-infraction's whole lead over B3-behaviour (P5)", ["+0.021"], [R27_31["rows"]["B3_infraction"]["minus_B3_behaviour"]["delta"]],
    "results/h28/read-s27-31.json rows.B3_infraction.minus_B3_behaviour", needles=["whole +0.021"])
judge(F, 49, "the caption row ties B3-infraction on seeds 27 to 31", ["ties B3-infraction on seeds 27 to 31"],
      [round(x, 4) for x in iv(D49["q3_leave_one_unit_out"]["P5"]["B3_infraction"]["full"])], P_D49 + " q3_leave_one_unit_out.P5.B3_infraction.full",
      D49["q3_leave_one_unit_out"]["P5"]["B3_infraction"]["full"]["word"] == "includes 0")
sw = {p: sorted({v["word"] for v in D49["q1_shares"][p]["B3_infraction"].values()}) for p in ("P5", "P3", "P2")}
judge(F, 50, "no unit's share of the tie is above or below 0", ["no unit's share"], sw, P_D49 + " q1_shares.*.B3_infraction",
      all(v == ["includes 0"] for v in sw.values()))
w2 = {r: sorted({v["word"] for v in D49["q2_leave_one_seed_out"]["P5"][r]["contrasts"]["B3_infraction"]["without_seed"].values()})
      for r in ("scorer", "keep")}
w3 = sorted({v["word"] for v in D49["q3_leave_one_unit_out"]["P5"]["B3_infraction"]["without_unit"].values()})
judge(F, 51, "the tie includes 0 with any one seed or unit left out (P5)", ["includes 0 with any one seed or unit left out"],
      {"seed": w2, "unit": w3}, P_D49 + " q2_leave_one_seed_out.P5, q3_leave_one_unit_out.P5",
      all(v == ["includes 0"] for v in w2.values()) and w3 == ["includes 0"])
pr = D49["q1_shares"]["P5"]["m23"]["F2D_PedestriansOnRoad"]
num(F, 52, "PedestriansOnRoad share of caption minus m23; the contrast; m23 on the unit (P5)",
    ["-0.077", "-0.116", "-0.025", "-0.048", "0.742"],
    [pr["point"], *pr["interval"], D49["q3_leave_one_unit_out"]["P5"]["m23"]["full"]["delta"], pr["rival_on_unit"]],
    P_D49 + " q1_shares.P5.m23, q3_leave_one_unit_out.P5.m23.full")
wo = {p: D49["q3_leave_one_unit_out"][p]["m23"]["without_unit"]["F2D_PedestriansOnRoad"] for p in ("P5", "P3", "P2")}
judge(F, 53, "without PedestriansOnRoad the caption row leads m23 at the point on all three pools", ["leads m23 at the point on all three fresh pools"],
      {p: round(v["delta"], 4) for p, v in wo.items()}, P_D49 + " q3_leave_one_unit_out.*.m23", all(v["delta"] > 0 for v in wo.values()))
num(F, 53, "caption minus m23 without PedestriansOnRoad, P5 and P2", ["+0.034", "-0.016", "0.080", "+0.112", "0.040", "0.186"],
    iv(wo["P5"]) + iv(wo["P2"]), P_D49 + " q3_leave_one_unit_out.P5/P2.m23.without_unit.F2D_PedestriansOnRoad")
judge(F, 54, "D50 protocol e1da2892 committed alone", ["D50, protocol e1da2892"], "protocol.md only", "git show e1da2892",
      protocol_commit("e1da2892", "d50-h28-pair-influence") and D50["protocol_commit"] == "e1da2892")
judge(F, 54, "D50 is 'not yet in the NeurIPS mock paper, where it would raise the post hoc count from 49 to 50'", ["not yet in", "from 49 to 50"],
      f"printed at {NEURIPS}:{D50_LINE}; count {COUNT_NOW}", NEU_SRC, COUNT_NOW == 49,
      note="stale: review r56 printed D50 in Appendix E and raised the count to 50; review r57 raised it to 51 with D51")
qb = D50["readings"]["keep"]["quantities"]["Q_b"]
num(F, 56, "leaving one of 100 pairs out leaves the lead between", ["+0.013", "+0.031"],
    [qb["without_spread"]["min"], qb["without_spread"]["max"]], P_D50 + " readings.keep.quantities.Q_b.without_spread")
two = qb["top_k"]["sets"]["2"]
fb = {p for p in two["pairs"] if D50["failing_pairs"][p]["failing_slice_units"].keys() == {"F2D_FullyBlocked"}}
num(F, 57, "two FullyBlocked pairs hold up (drop, of full)", ["+0.015", "+0.021"], [two["drop"], qb["full"]], P_D50 + " Q_b.top_k.sets['2']",
    note=f"share {qb['top_k']['shares']['2']:.3f} ('three quarters'); both FullyBlocked: {len(fb) == 2}")
gr = qb["greedy"]
fbp = sorted(p for p, v in D50["failing_pairs"].items() if "F2D_FullyBlocked" in v["failing_slice_units"])
num(F, 57, "with three of FullyBlocked's four pairs removed (greedy)", ["-0.034"], [gr["steps"][-1]["value"]], P_D50 + " Q_b.greedy",
    note=f"greedy set {gr['set']}; FullyBlocked pairs {fbp}")
judge(F, 58, "both of code audit r38's readings agree", ["both of code audit r38's readings agree"],
      json.dumps(D50["agreement"]["Q_b"]), P_D50 + " agreement.Q_b", D50["agreement"]["Q_b"]["agree"] is True)
quote(F, 58, "CustomObstacles' share is spread over its ten pairs, which pull both ways", ["spread over its ten"],
      "results/h21/d50-h28-pair-influence/report.md", (16, 18), ["spread over its 10 pairs, and they pull both ways",
                                                                 "Six of them hold the lead up and four hold it down"])

# ---------------------------------------------------------------- findings.md, open questions (lines 383-388)
quote(F, 383, "review r50, concern 333: a top-10 caption score on the test pools", ["concern 333"], "results/h21/review-20261224-r50.md",
      42, ["333", "top-10"])
judge(F, 384, "on H28's pool the caption reading depends on the metric: only top-10 puts the lead above 0", ["only top-10 puts the lead above 0"],
      "see FIND:41", P_D48, set(words("P5", "locked", "top10").values()) == {"replicates"})
H29_DATES = git("log", "--format=%h %ad", "--date=short", "--", H29).split("\n")
judge(F, 385, "H29 protocol locked 2026-12-24, amended 2026-12-25 before any drive, not started",
      ["H29", "locked 2026-12-24, amended 2026-12-25 before any drive, not started"], "; ".join(H29_DATES), f"git log -- {H29}; {H29}:3",
      [d.split()[1] for d in H29_DATES] == ["2026-12-25", "2026-12-24"] and "amended on 2026-12-25, before any drive" in lines_of(H29)[2]
      and not (ROOT / "results/h29").exists(), note="'not started': no results/h29/ folder")
num(F, 387, "H28 lead, locked ties then reversed ties", ["+0.021", "+0.016"],
    [cell("P5", "locked", "rank_averaged", "percentile")["delta"], p5r["delta"]], P_D48 + " decision_table P5 rank_averaged percentile")
judge(F, 388, "the reverse order changes no word (code audit r37)", ["changes no word"], "P5/P3/P2 percentile words equal", P_D48,
      all(cell(p, "locked", "rank_averaged", "percentile")["word"] == cell(p, "reversed", "rank_averaged", "percentile")["word"]
          for p in ("P5", "P3", "P2")))

# ================================================================ docs/STATUS.md
S = "STAT"
am = git("log", "-1", "--format=%ad", "--date=format:%Y-%m-%d %H:%M:%S", "fddd4684")
judge(S, 9, "last updated 2026-12-25 PT 18:30 for the H29 amendment", ["2026-12-25 PT 18:30", "H29 amended"], f"fddd4684 and 7daa19a7 {am}",
      "git show fddd4684 7daa19a7", "2026-12-25 18:30" <= am[:16] <= "2026-12-25 18:32",
      note="the amendment and the STATUS edit were committed at 18:31:19; a hand-written time within two minutes")
H29_ROUTES = text("configs/rollout/f2d-h29.xml").count("<route ")
H29_MAN = load("configs/rollout/f2d-h29.manifest.json")
H29_PAIRS = {r["pair"] for r in H29_MAN}
H29_SEEDS = sorted({int(re.search(r"^\s*seed:\s*(\d+)", text(f"configs/rollout/f2d-h29-tfpp-s{k}.yaml"), re.M).group(1))
                    for k in range(113, 119)})
judge(S, 34, "H29 amended 2026-12-25 PT 18:30, before any drive, not started", ["2026-12-25 PT 18:30: H29 is amended before any drive, not started"],
      f"fddd4684 {am}; protocol.md:3 'amended on 2026-12-25, before any drive'; results/h29 exists: {(ROOT / 'results/h29').exists()}",
      f"git show fddd4684; {H29}:3", am.startswith("2026-12-25 18:3") and "amended on 2026-12-25, before any drive" in lines_of(H29)[2]
      and not (ROOT / "results/h29").exists(), note="'not started' rests on there being no results/h29/ folder")
quote(S, 35, "H29 asks whether the caption row beats B3-behaviour again on fresh TF++ drives", ["caption row beats B3-behaviour again"],
      H29, 1, ["does the caption row beat behaviour on fresh TF++ drives"])
quote(S, 35, "it no longer uses Chris's round 2 drives", ["no longer uses Chris's round 2 drives"], H29, (23, 25),
      ["The first version reused closed-loop round 2's drives", "Now H29 drives all 100 pairs itself"])
num(S, 36, "all 100 pairs on seeds 113 to 118, 1,200 routes", ["100", "113", "118", "1,200"],
    [len(H29_PAIRS), H29_SEEDS[0], H29_SEEDS[-1], H29_ROUTES], "configs/rollout/f2d-h29.xml (<route> count); f2d-h29.manifest.json "
    "pair field; f2d-h29-tfpp-s113..s118.yaml seed", needles=["all 100 pairs on seeds 113 to 118, 1,200 routes"],
    note=f"seeds {H29_SEEDS}; protocol.md:79 says the same")
quote(S, 36, "Jerry's account drives them", ["Jerry's account drives"], H29, 245, ["Set up and drive on Savio, in Jerry's account"])
quote(S, 36, "about 1,600 to 2,000 SU (estimate), cap 2,300", ["about 1,600 to 2,000 SU (estimate), cap 2,300"], H29, (212, 214),
      ["Every total here is an estimate", "about 1,600 to 2,000 SU, with a cap of 2,300 SU"])
quote(S, 37, "before the first array: Jerry's yes to the cost", ["Jerry's yes to that cost"], H29, (197, 198),
      ["Jerry approves the Savio cost before the first array", "Pending"])
quote(S, 37, "before the first array: a Savio login", ["a Savio login"], H29, 385, ["Gate 2, the Savio login"])
quote(S, 37, "before the first array: the install of TF++ in Jerry's account", ["the install of TF++ in Jerry's account"], H29, 245,
      ["in Jerry's account.** First install TF++"])
quote(S, 37, "before the first array: a notice to Chris on issue 9 that withdraws the request of 2026-12-24",
      ["a notice to Chris on issue 9"], H29, (192, 193),
      ["Chris is told before the first array", "the request of 2026-12-24 for the round 2 drives is withdrawn"])
judge(S, 37, "the notice is drafted, not posted", ["(drafted,", "not posted)"], "no draft in the repository; the post is on GitHub",
      "git grep for a notice draft; docs/JOURNAL.md H29 amendment entry ('Left open: ... the notice to Chris')", False,
      note="'not posted' agrees with the journal; 'drafted' has no committed copy, and issue 9 cannot be read from this sandbox", bad="U")
quote(S, 38, "before the export: Chris's yes to reading by failure type in private, or Jerry's own decision",
      ["Chris's yes to reading by failure type in private"], H29, (194, 196),
      ["reading by failure type in private stays open", "step 3 waits for Chris's yes, or for Jerry's own", "decision to go on without it"])
quote(S, 39, "nobody reads outcomes on these seeds until the last drive ends", ["Nobody reads outcomes on these seeds until the last drive ends"],
      H29, (167, 168), ["Until the last array of step 2 has ended, nobody on this side exports, counts, captions or scores"])
judge(S, 47, "no order of the same groups could add more than 0.089", ["more than 0.089"],
      "0.2566 - 0.1675 = 0.0891", "results/h28/report.md:66; code-audit-20261224-r37.md:32-33",
      "A better ranking rule could gain at most 0.089" in text("results/h28/report.md") and "0.2566 - 0.1675" in text(R37))
pages = subprocess.run(["pdfinfo", str(ROOT / "docs/mock-paper/neurips/mock-paper-neurips.pdf")], capture_output=True, text=True).stdout
npages = int(re.search(r"Pages:\s+(\d+)", pages).group(1)) if pages else None
judge(S, 48, "the mock paper has 29 pages and the body ends on page 9", ["29 pages; the body ends on page 9"],
      f"{npages} pages (pdfinfo); review r56: body ends on page 9, references on page 10",
      "pdfinfo docs/mock-paper/neurips/mock-paper-neurips.pdf; results/h21/review-20261225-r56.md:28-29",
      npages == 29 and "body ends on page 9" in text("results/h21/review-20261225-r56.md"))
commit(S, 49, "the poster's and research page's sources carry H28 (62acaeec)", ["(62acaeec)"], "62acaeec", ["poster", "research page"])
commit(S, 49, "fact check f4 put H28 in the side mock (d382fb52)", ["(d382fb52)"], "d382fb52", ["fact check f4", "side mock"])
commit(S, 50, "review r53 report is 6fe5ad14", ["6fe5ad14"], "6fe5ad14", ["review r53"])
quote(S, 50, "review r53 put D48 in Appendix E and applied cite audit r39's P1 to P4", ["applied cite audit"],
      "results/h21/review-20261224-r53.md", (15, 21), ["D48 goes in Appendix E", "Cite audit r39's P1 to P4 are applied"])
commit(S, 51, "review r54 landed in 7f65f8a6", ["7f65f8a6"], "7f65f8a6", ["review r54"])
quote(S, 51, "r54 printed D47 under a label that says it broke its own stop rule, and D49 in Appendix E", ["broke its own stop rule"],
      "results/h21/review-20261224-r54.md", (14, 17), ["under a label that says it broke its own stop rule", "D49 goes in Appendix E"])
judge(S, 52, "'so the mock paper now counts 49 reported post hoc checks'", ["now counts 49"], f"{COUNT_NOW} at HEAD", NEU_SRC,
      COUNT_NOW == 49, note="true when r54 landed; stale since review r56 (50) and review r57 (51)")
judge(S, 53, "and at least eight more that it does not report", ["at least eight more"], NEU[COUNT_LINE - 1].strip(),
      f"{NEURIPS}:{COUNT_LINE}", "at least eight not" in NEU[COUNT_LINE - 1])
commit(S, 54, "cite audit r40 landed in 36c46ad5", ["36c46ad5"], "36c46ad5", ["cite audit r40"])
CA40 = "results/h21/cite-audit-neurips-20261224-r40.md"
quote(S, 54, "of 7 claims, 6 supported and 1 unverified (publisher's text behind a bot check)", ["of the 7 claims"], CA40, (13, 16),
      ["7 claim rows", "6 supported, 1 unverified", "behind a", "bot check"])
quote(S, 55, "it completed REFLECT's PMLR pages", ["REFLECT's PMLR pages"], CA40, (17, 18), ["liu2023reflect", "PMLR"])
quote(S, 55, "its SEDE sentence is not applied because it would push Section 6's last bullet onto page 10 (r55)", ["SEDE"],
      "results/h21/review-20261225-r55.md", (19, 20), ["SEDE is not added", "moves Section 6's last bullet to page 10"])
commit(S, 56, "review r55 landed in 22dcd327", ["22dcd327"], "22dcd327", ["review r55"])
quote(S, 57, "r55 scoped two of D48's clauses to the locked score, printed r40's six-seed check, kept Attaoui with a source comment",
      ["scoped two of the post hoc D48's clauses"], "results/h21/review-20261225-r55.md", (14, 21),
      ["only for the", "locked score", "three of six bootstrap seeds (r40's seed check)", "The Attaoui et al. sentence is kept, with a source comment"])
quote(S, 58, "r55 left the count unchanged", ["left the count unchanged"], "results/h21/review-20261225-r55.md", 53, ["the post hoc count stays 49"])
commit(S, 59, "D48 landed in bfbcc4ed", ["D48 (bfbcc4ed)"], "bfbcc4ed", ["d48"])
commit(S, 59, "code audit r40 landed in 19351e90", ["19351e90"], "19351e90", ["code audit r40"])
commit(S, 60, "code audit r41 landed in f9d3ba57", ["f9d3ba57"], "f9d3ba57", ["code audit r41"])
quote(S, 60, "r41 keeps D47 with a narrowed claim", ["keeps the post hoc D47 with a narrowed claim"], R41, 38, ["keep, with a narrowed claim"])
commit(S, 61, "D49 landed in 932276a1", ["932276a1"], "932276a1", ["d49"])
commit(S, 61, "health check T2 landed in 0f290b01", ["0f290b01"], "0f290b01", ["test health t2"])
commit(S, 62, "code audit r42 landed in 73916499", ["73916499"], "73916499", ["code audit r42"])
quote(S, 62, "r42 keeps D49", ["keeps the post hoc D49"], R42, 37, ["Call: keep"])
commit(S, 63, "D50's tip commit a6612e95", ["a6612e95"], "a6612e95", ["d50"])
judge(S, 63, "D50 'is not yet in the mock paper, where it would raise the post hoc count from 49 to 50'", ["is not yet in the mock paper"],
      f"printed at {NEURIPS}:{D50_LINE}; count {COUNT_NOW}", NEU_SRC, COUNT_NOW == 49, note="stale since review r56 printed D50 (count 50); review r57 made it 51")
tm = text("dashboard/src/components/research/ThreeModelsClip.tsx") + text("dashboard/src/app/research/page.tsx")
judge(S, 64, "the research page's clip title and timeline do not yet carry H28", ["clip title and timeline"],
      "ThreeModelsClip.tsx:133 'stays ahead on every model'; page.tsx TIMELINE ends 2026-12-23",
      "dashboard/src/components/research/ThreeModelsClip.tsx:133; dashboard/src/app/research/page.tsx:36",
      'title="Only the caption method stays ahead on every model"' in tm and '"2026-12-24"' not in tm)
judge(S, 64, "the status page's week block does not yet carry H28", ["week block do not yet"], "progress.yaml week.done has no H28 row",
      "docs/steps/progress.yaml:12-19", not re.search(r"(?i)caption|h28", "\n".join(lines_of("docs/steps/progress.yaml")[11:19])))
quote(S, 65, "consistency r15 proposes the edits; its patch replaces r14's", ["its patch replaces r14's"],
      "results/h21/consistency-20261225-r15/report.md", (118, 127), ["The patch replaces round 14's", "ThreeModelsClip.tsx", "progress.yaml"])
quote(S, 65, "whether the live research page carries any of it was not checked", ["Whether the live research page carries any",
      "of it was not checked"], "results/h21/consistency-20261225-r15/report.md", 157, ["Whether the live research page carries any of this was not checked"])
quote(S, 70, "the post hoc count was 45 then (review r50)", ["The post hoc count was 45 then (review r50)"],
      "results/h21/review-20261224-r50.md", 37, ["44 to 45"])
t46 = git("log", "-1", "--format=%ad", "--date=format:%H:%M", "23845874")
t37 = git("log", "-1", "--format=%ad", "--date=format:%H:%M", "bd088ec0")
judge(S, 74, "code audit r37 and D46 landed 05:37 to 05:47 PT", ["landed 05:37 to 05:47 PT"], f"D46 result 23845874 {t46}; r37 bd088ec0 {t37}",
      "git show 23845874 bd088ec0", (t46, t37) == ("05:37", "05:47"), note="commit times; both were merged at 05:52 PT (8d6ec93f, 3c8cfd85)")
quote(S, 74, "r37 rescored H28 with separate code and matched every stored cell", ["matched every stored cell"], R37, (16, 19),
      ["It matches every stored cell"])
num(S, 75, "B3-behaviour on seeds 27 to 29 (r37's correction)", ["0.149", "0.150"], [R27_29["rows"]["B3_behaviour"]["rank_averaged"], 0.150],
    "results/h28/read-s27-29.json rows.B3_behaviour.rank_averaged; code-audit-20261224-r37.md:32", note="0.150 is the old printed value")
judge(S, 76, "the best order could add 0.089, not 0.090", ["0.089, not 0.090"], "0.2566 - 0.1675 = 0.0891", "code-audit-20261224-r37.md:32-33",
      "0.089, not 0.090" in text(R37))
num(S, 77, "reverse tie order on the primary pool", pm(iv(p5r)), iv(p5r), P_D48 + " decision_table P5 reversed rank_averaged percentile")
judge(S, 77, "no word changes under the reverse order", ["no word changes"], "P5/P3/P2 percentile words equal", P_D48,
      all(cell(p, "locked", "rank_averaged", "percentile")["word"] == cell(p, "reversed", "rank_averaged", "percentile")["word"]
          for p in ("P5", "P3", "P2")))
judge(S, 78, "D46: no single seed carries the lead; CustomObstacles does on all three pools", ["no single seed carries"],
      carriers, P_D46, set(carriers.values()) == {"F2D_CustomObstacles"} and all(v["round1"]["word"] == "includes 0" for v in loso.values()))
num(S, 79, "lead without CustomObstacles (P5)", ["-0.010"], [D46["q3_units"]["P5"]["without_unit"]["F2D_CustomObstacles"]["delta"]],
    P_D46 + " q3_units.P5.without_unit")
own = D46["q4_which_seeds"]["ladder"]["30 + 31"]["a_own_groups_own_units"]
judge(S, 79, "seeds 30 + 31 replicates goes with that pool's own groups and units", ["goes with that pool's own"],
      f"own {own['word']}; five-seed groups and units {pm(iv(c))} {c['word']}", P_D46 + " q4_which_seeds.ladder['30 + 31']",
      own["word"] == "above 0" and c["word"] == "includes 0")
quote(S, 80, "the NeurIPS mock counted 45 after r51; review r52 added D46, the 46th", ["counted 45 post hoc checks after review r51"],
      "results/h21/review-20261224-r52.md", 45, ["45 to 46 post hoc checks", "D46 protocol 5d733478"])
m12, t12 = landed("208d05b4")
judge(S, 81, "consistency r12 at about 15:30 PT", ["Consistency r12** (~15:30 PT"], f"commits 15:08-15:17, merged {m12} {t12}",
      "git log -- results/h21/consistency-20261224-r12; first-parent merge holding 208d05b4", "15:20" <= t12 <= "15:40",
      note="'~' read as within 10 minutes of the merge")
commit(S, 84, "D48 landed 15:23 PT in bfbcc4ed", ["landed 15:23 PT, bfbcc4ed"], "bfbcc4ed", ["d48"], "2026-12-24 15:23")
judge(S, 85, "D48 protocol ff9cc553", ["ff9cc553"], D48["protocol_commit"], P_D48, D48["protocol_commit"] == "ff9cc553")
judge(S, 86, "P5 not_shown under all four methods, both tie orders and six bootstrap seeds", ["under all four interval methods, both tie orders and six bootstrap seeds"],
      "see FIND:40", P_D48, set(p5w.values()) == {"not_shown"} and all(m["words"] == ["not_shown"] for m in mc.values()))
for metric, ln in (("top1", 86), ("top5", 87), ("top10", 87)):
    v = iv(cell("P5", "locked", metric, "percentile"))
    num(S, ln, f"P5 lead at {metric}", pm(v), v, P_D48 + f" decision_table P5 locked {metric} percentile")
judge(S, 88, "no variant is a read", ["no variant is a read"], D48["label"], P_D48 + " label", "no variant is a read" in D48["label"])
m13, t13 = landed("b03506f4")
commit(S, 81, "consistency r12 carried r37 and D46 into findings, STATUS and the comparison table; no score changes",
       ["carried both into", "No score changes"], "af750a13", ["carry code audit r37 and d46 into findings, status, comparison table"])
commit(S, 89, "consistency r13 carried review r52's count and D48 into findings and STATUS", ["carried review r52's count and the post hoc D48"],
       "132f57a6", ["carry review r52's post hoc count and d48 into findings, status"])
commit(S, 89, "consistency r13 carried D48 into the comparison table", ["this file and the comparison table"], "504cd7e1",
       ["comparison table caveat for d48"])
judge(S, 88, "consistency r13 at about 20:30 PT", ["Consistency r13** (~20:30 PT"], f"commits 20:11-20:21, merged {m13} {t13}",
      "git log -- results/h21/consistency-20261224-r13; first-parent merge holding b03506f4", "20:20" <= t13 <= "20:40", note="'~' read as within 10 minutes of the merge")
commit(S, 92, "code audit r40 landed 20:31 PT in 19351e90", ["landed 20:31 PT, 19351e90"], "19351e90", ["code audit r40"], "2026-12-24 20:31")
quote(S, 93, "r40 reproduces 2,716 numbers within 4e-16", ["2,716 numbers, within 4e-16"], R40, (24, 26), ["2,716 numbers", "within 4e-16"])
nd = sum(r["differs"] for r in DT)
num(S, 93, "variant cells whose word differs from the stored one", [str(nd), str(len(DT))], [nd, len(DT)], P_D48 + " decision_table differs",
    needles=["32 of 96"])
quote(S, 94, "four sentences broader than their numbers", ["Four sentences in its report were broader"], R40, 36,
      ["Four sentences in the report are not borne out by the numbers"])
quote(S, 95, "P3 reversed pair-and-seed is replicates on its stream and not_shown on three of six; no locked or percentile word changes",
      ["not_shown` on three of six"], R40, (43, 47), ["Three of the six streams give `not_shown`", "No locked word and no percentile word changes"])
commit(S, 96, "consistency r14 at about 06:35 PT 2026-12-25", ["Consistency r14** (~06:35 PT 2026-12-25"], "d7e04ecf", ["consistency r14"],
       "2026-12-25 06:35")
quote(S, 97, "r14 applied r40's W1 to W7 to D48's report and check.py and its findings line", ["applied r40's W1 to W7"],
      "results/h21/consistency-20261224-r14/report.md", 14, ["r40's W1 to W7 in D48's report, `check.py`"])
commit(S, 100, "code audit r41 landed 20:25 PT in f9d3ba57", ["landed 20:25 PT, f9d3ba57"], "f9d3ba57", ["code audit r41"], "2026-12-24 20:25")
commit(S, 101, "D47's report landed in 3526178a", ["3526178a"], "3526178a", ["d47"])
quote(S, 101, "every number in D47 recounts; reported although G3 failed", ["recounts, and r41 keeps it"], R41, (21, 38),
      ["Every number recounts", "reports after a failed gate", "keep, with a narrowed claim"])
quote(S, 102, "the failure reaches past the f2d-28 rows into the subset search; no answer changes", ["reaches past the f2d-28 rows"],
      R41, (31, 40), ["The failure reaches past the f2d-28 rows", "Every answer (1 to 4)", "holds under both readings"])
judge(S, 102, "consistency r14 put r41's narrowed line in findings", ["Consistency r14 put r41's narrowed"],
      "findings.md:30-32 names the failed gate; commit 972a8c18 carries code audit r41 into findings",
      "research/findings.md:30-32; git show 972a8c18",
      "although gate G3 failed" in " ".join(DOC["FIND"][29:32]) and "code audits r40 and r41" in git("show", "-s", "--format=%s", "972a8c18"))
quote(S, 103, "review r54 printed D47 with its failed gate named", ["review r54 printed the post hoc D47"],
      "results/h21/review-20261224-r54.md", (14, 16), ["stops the run when a gate check fails"])
quote(S, 106, "D49 asks why the caption row ties B3-infraction and trails m23", ["asks why the caption row ties B3-infraction and trails m23"],
      "results/h21/d49-h28-other-rivals/report.md", 1, ["tie B3-infraction and trail m23"])
commit(S, 105, "D49 landed 20:25 PT in 932276a1", ["landed 20:25 PT, 932276a1"], "932276a1", ["d49"], "2026-12-24 20:25")
num(S, 107, "CustomObstacles catch-up (P5)", ["+0.026", "0.012", "0.045"], [cu["point"], *cu["interval"]], P_D49 + " q1_shares.P5.catch_up")
num(S, 108, "PedestriansOnRoad share of caption minus m23 (P5)", ["-0.077", "-0.116", "-0.025"], [pr["point"], *pr["interval"]],
    P_D49 + " q1_shares.P5.m23")
judge(S, 108, "without that unit the caption row leads m23 at the point on all three pools", ["leads m23 at the point on all three fresh"],
      {p: round(v["delta"], 4) for p, v in wo.items()}, P_D49, all(v["delta"] > 0 for v in wo.values()))
quote(S, 109, "neither rival was H28's locked rival", ["neither of the two was H28's locked rival"], "results/h21/d49-h28-other-rivals/report.md",
      7, ["B3-infraction and m23 were never H28's locked rival"])
commit(S, 110, "code audit r42 landed 06:42 PT 2026-12-25 in 73916499", ["landed 06:42 PT 2026-12-25, 73916499"], "73916499",
       ["code audit r42"], "2026-12-25 06:42")
quote(S, 111, "r42 recounts all 1,147 numbers within 2.8e-17 and keeps D49", ["1,147 numbers"], R42, (23, 25),
      ["1,147 numbers", "within 2.8e-17"])
quote(S, 111, "a second seed changes three interval words, all on ends D49 named within 0.008 of 0", ["changes three"], R42, (27, 28),
      ["the word of three intervals", "D49 had named all", "within 0.008 of 0"])
quote(S, 112, "two sentences contradicted D49's tables, one word change not named, one word rests on such an end",
      ["contradicted its own tables"], R42, (31, 37), ["Two prose sentences are", "wrong against D49's own tables", "not named", "one narrowed"])
quote(S, 113, "consistency r15 applied r42's replacement text to D49's report", ["applied r42's"], "results/h21/consistency-20261225-r15/report.md",
      (44, 50), ["r42"])
quote(S, 114, "the findings line and the mock paper's sentences on D49 need no change (r42's call)", ["need no change"], R42, (198, 200),
      ["The findings line and the paper's sentences are right"], note="r42 noted one nit (the paper's seed sentence named no pool); review r56 scoped it")
commit(S, 116, "D50 committed 06:29 PT 2026-12-25, a6612e95", ["committed 06:29 PT 2026-12-25, a6612e95"], "a6612e95", ["d50"], "2026-12-25 06:29")
judge(S, 117, "D50 protocol e1da2892; removes each of the 100 pairs and rescores the stored groups", ["protocol e1da2892"],
      f"{D50['protocol_commit']}; pairs {D50['pool']['pairs']}", P_D50, D50["protocol_commit"] == "e1da2892" and D50["pool"]["pairs"] == 100)
num(S, 118, "one pair left out: lead between", ["+0.013", "+0.031"], [qb["without_spread"]["min"], qb["without_spread"]["max"]],
    P_D50 + " Q_b.without_spread")
judge(S, 118, "two FullyBlocked pairs hold up three quarters", ["three quarters of it"], f"share {qb['top_k']['shares']['2']:.3f}", P_D50,
      0.7 <= qb["top_k"]["shares"]["2"] <= 0.8 and len(fb) == 2)
num(S, 119, "three of FullyBlocked's four pairs gone", ["-0.034"], [gr["steps"][-1]["value"]], P_D50 + " Q_b.greedy")
quote(S, 119, "mostly because a one-route B3-behaviour group then matches half of what is left of the unit", ["one-route B3-behaviour group"],
      "results/h21/d50-h28-pair-influence/report.md", (10, 14), ["single failing FullyBlocked route", "matches half of them"])
quote(S, 120, "no interval was computed under any removal", ["no interval was computed"], "results/h21/d50-h28-pair-influence/report.md",
      (24, 26), ["every value here is a point estimate without an interval"])
judge(S, 121, "D50 'is not yet in the mock paper, where it would raise the post hoc count from 49 to 50'", ["It is not yet in the mock paper"],
      f"printed at {NEURIPS}:{D50_LINE}; count {COUNT_NOW}", NEU_SRC, COUNT_NOW == 49, note="stale since review r56 printed D50 (count 50); review r57 made it 51")
commit(S, 123, "T2 landed 20:22 PT in 0f290b01", ["landed 20:22 PT, 0f290b01"], "0f290b01", ["test health t2"], "2026-12-24 20:22")
quote(S, 123, "at 16ef150a: 1463 passed, 3 sandbox-only failures that pass outside", ["1463 passed"], T2, (16, 20),
      ["16ef150a | 1463 | 3", "The 3 failures alone, outside the sandbox"])
quote(S, 124, "D45 to D48 rerun with no number moved", ["no number moved"], T2, (99, 104), ["| 995 | 0 |", "| 699 | 0 |", "| 3,819 | 0 |", "| 3,027 | 0 |"])
quote(S, 125, "69 of 70 protocol commits pass; the 70th is a dangling hash with a reachable cherry-pick", ["69 of 70"], T2, (137, 142),
      ["70, in 66 reports | 69 | 1", "dangling hash", "cherry-pick"])
quote(S, 126, "156 tests in results/h21/*/ outside testpaths", ["156 tests"], T2, (5, 6), ["22 test files (156 tests)", "collects only `tests/`"])

# ================================================================ docs/research/comparison-table.md
T = "TABLE"
judge(T, 107, "caption's lead on H28's fresh seeds is carried by one unit", ["on H28's fresh SimLingo seeds one unit", "carries it (Caveats, below)"], carriers, P_D46,
      set(carriers.values()) == {"F2D_CustomObstacles"})
wco = R27_31["without_unit"]["F2D_CustomObstacles"]
judge(T, 122, "on those fresh seeds one unit, CustomObstacles, carries the lead", ["one unit, CustomObstacles, carries the lead"],
      carriers["P5"], P_D46 + " q3_units.P5.carrier", carriers["P5"] == "F2D_CustomObstacles")
num(T, 123, "lead without CustomObstacles (H28 secondary)", ["-0.010", "-0.068", "0.043"], iv(wco), "results/h28/read-s27-31.json without_unit")
judge(T, 124, "D46 finds the same unit on all three fresh pools and no seed that carries it alone", ["no seed that carries it alone"],
      carriers, P_D46, set(carriers.values()) == {"F2D_CustomObstacles"} and all(v["round1"]["word"] == "includes 0" for v in loso.values()))
quote(T, 125, "caption groups of equal size are ranked by name (to_axes.py)", ["ranked by name (`to_axes.py`)"], R37, 35,
      ["`to_axes.py` ranks caption groups by size and breaks ties in size by name"])
num(T, 126, "r37's other order on H28: lead, instead of locked", pm(iv(p5r)) + ["+0.021"], iv(p5r) + [cell("P5", "locked", "rank_averaged", "percentile")["delta"]],
    P_D48 + " decision_table P5 rank_averaged percentile")
quote(T, 127, "r37 did not measure the tie order's effect on the test-pool caption cells", ["Its effect on the caption cells above is not measured"],
      R37, (38, 39), ["Its effect on the three test pools is not measured"])
quote(T, 128, "every cell uses the locked rank-averaged metric", ["Every cell uses the locked rank-averaged metric"],
      "docs/research/comparison-table.md", 46, ["Score = rank-averaged best match"])
quote(T, 130, "the test pools' cells were not scored at other metrics; their groups are on Savio", ["not scored at other metrics"],
      "results/h21/d48-h28-metric-interval/report.md", 241, ["The test pools and the other models are not covered", "not on this laptop"])
judge(T, 129, "on H28 the caption lead is above 0 only at top-10 under every interval method tried", ["only at top-10"],
      {m: sorted(set(words("P5", "locked", m).values())) for m in ("rank_averaged", "top1", "top5", "top10")}, P_D48,
      all(set(words("P5", t, m).values()) == {"not_shown"} for t in ("locked", "reversed") for m in ("rank_averaged", "top1", "top5"))
      and all(set(words("P5", t, "top10").values()) == {"replicates"} for t in ("locked", "reversed")))

# ================================================================ research/research-state.yaml
Y = "STATE"
judge(Y, 15, "H29 amended 2026-12-25 before any drive, not started", ["amended 2026-12-25 before any drive, not started"],
      f"fddd4684 {am}", f"git show fddd4684; {H29}:3", am.startswith("2026-12-25") and not (ROOT / "results/h29").exists())
num(Y, 15, "all 100 pairs on seeds 113 to 118", ["100", "113", "118"], [len(H29_PAIRS), H29_SEEDS[0], H29_SEEDS[-1]],
    "configs/rollout/f2d-h29.manifest.json pair field; f2d-h29-tfpp-s113..s118.yaml seed", needles=["all 100 pairs on seeds 113 to 118"])
quote(Y, 15, "in Jerry's account, about 1,600 to 2,000 SU (estimate)", ["about 1,600 to 2,000 SU (estimate)"], H29, (212, 214),
      ["Every total here is an estimate", "about 1,600 to 2,000 SU"])
quote(Y, 15, "waits for Jerry's yes to the cost and a Savio login", ["waits for Jerry's yes to the cost and a Savio login"], H29,
      (197, 198), ["Jerry approves the Savio cost before the first array"],
      note="true but shorter than STATUS.md:37-38, which also lists the TF++ install and the notice to Chris (gate 1, protocol.md:192)")
quote(Y, 17, "Chris's open question for H29: private read by failure type, before the export", ["private read by failure type, before the export"],
      H29, (194, 196), ["reading by failure type in private stays open", "step 3 waits for Chris's yes"])
judge(Y, 17, "issue 9 comment 8044684355, item 2", ["comment 8044684355, item 2"],
      "1b5607cf's state line listed the asks as 'use of round 2 drives, private read by type, whose account drives'",
      "git show 1b5607cf; the comment itself was not read", False,
      note="the comment id and its item numbering are not checkable here (GitHub API fails TLS in the sandbox)", bad="U")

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
print(f"F6 recount at HEAD {HEAD}, base {BASE}: {len(rows)} claims, S {count['S']}, W {count['W']}, U {count['U']}")
for k in DOCS:
    sub = [r for r in rows if r[0] == k]
    print(f"  {DOCS[k]}: {len(sub)} claims, changed lines {len(CHANGED[k])}, covered {len(COVER[k])}, "
          f"S {sum(r[6] == 'S' for r in sub)}, W {sum(r[6] == 'W' for r in sub)}, U {sum(r[6] == 'U' for r in sub)}")
print("\nW and U:")
for i, r in enumerate(rows, 1):
    if r[6] != "S":
        print(f"  C{i:03d} {r[6]} {r[1]}: {r[2]} | printed {r[3]!r} | source {r[4]} | {r[7]}")
print(f"\nChanged lines with a digit, a path or a locked word that no claim covers: {len(uncovered)}")
for k, n, t in uncovered:
    print(f"  {DOCS[k]}:{n}: {t[:150]}")
