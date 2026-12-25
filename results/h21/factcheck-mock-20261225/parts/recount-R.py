"""F5 fact check, part R: what review r54 and cite audit r40 added to docs/mock-paper/neurips/main.tex and refs.bib.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261225/parts/recount-R.py

r54 (fd026661, 966a6d17) printed D47 and D49 in Appendix E, defined D46-D49, and raised the post hoc count from 47 to 49
reported plus "at least eight" not, in five places. r40 (f0f0a9ed) added REFLECT's PMLR fields to refs.bib and two source
tags (comments) to main.tex. Reads main.tex and refs.bib as committed at BASE (git show), so line numbers stay fixed while
the working tree is edited. Every claim asserts that its printed needles are on the named line (or the next two
non-comment lines). The post hoc count is recounted from the repo: the folder list in Section 6's tag, the protocol files,
the reports and the lines of main.tex that name each check. A last section judges the changed sentences that parts M, A and B left
without a row (recount.py's coverage check finds them). Writes claims-R.tsv beside this file. It opens nothing under
gaps/sealed/, no UniAD data file and nothing under docs/paper/.
"""
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BASE = "7f65f8a6"
OUT = Path(__file__).with_name("claims-R.tsv")
rows, LINE_ERRORS = [], []


def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout


TEX = git("show", f"{BASE}:docs/mock-paper/neurips/main.tex").splitlines()
BIB = git("show", f"{BASE}:docs/mock-paper/neurips/refs.bib")


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def load(p):
    return json.loads(text(p))


def first_commit(path):
    out = git("log", "--reverse", "--format=%h %ad", "--date=format:%Y-%m-%d %H:%M:%S", "--", path).split("\n")[0]
    return out.split(" ", 1) if out else (None, None)


def shown(line, n=3):
    out, i = [], line - 1
    while len(out) < n and i < len(TEX):
        if not TEX[i].lstrip().startswith("%"):
            out.append(TEX[i])
        i += 1
    t = " ".join(out)
    for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), (r"\,", " "), ("~", " "), ("--", "-"), (r"\_", "_"),
                 (r"\code", ""), ("{", ""), ("}", "")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)


def on_line(line, needles):
    t = shown(line)
    miss = [n for n in needles if n not in t]
    if miss:
        LINE_ERRORS.append(f"main.tex:{line} does not show {miss}: {t[:200]}")


def agrees(printed, value):
    s = printed.replace("−", "-").replace(",", "").lstrip("+").rstrip("%")
    q = 10 ** -(len(s.split(".")[1]) if "." in s else 0)
    return abs(float(s) - value) <= q / 2 + 1e-9


def add(line, sec, claim, printed, value, source, verdict, method, note=""):
    rows.append((line, sec, claim, printed, value, source, verdict, method, note))


def num(line, sec, claim, printed, values, source, needles=None, note=""):
    on_line(line, needles if needles is not None else printed)
    ok = len(printed) == len(values) and all(agrees(p, v) for p, v in zip(printed, values))
    add(line, sec, claim, " ".join(printed), " ".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in values),
        source, "S" if ok else "W", "recomputed", note)


def judge(line, sec, claim, needles, value, source, ok, method="recomputed", note=""):
    on_line(line, needles)
    add(line, sec, claim, needles[0], value, source, "S" if ok else "W", method, note)


def quote(line, sec, claim, needles, src, words, note=""):
    t = re.sub(r"\s+", " ", text(src))
    missing = [w for w in words if w not in t]
    on_line(line, needles)
    add(line, sec, claim, needles[0], f"quotes {words[0][:70]!r}" if not missing else f"lacks {missing}", src,
        "S" if not missing else "U", "quoted", note)


def iv(x):
    return [x["point"] if "point" in x else x["delta"], *x["interval"]]


# ================================================================ the post hoc count, recounted
# Section 6's tag lists 41 results/h21 folders plus results/h27/fixed-units = 42; later tags add D44, D45, H28's second
# round and D46 (r53's recount tag) and D47, D49 (r54); D48 came in r53. Each must have its protocol, and each must be
# named in main.tex on a line other than the count's own bookkeeping.
FOLDERS_TAG = next(t for t in TEX if "and results/h27/fixed-units = 42" in t)
LISTED = re.search(r"results/h21/\{([^}]*)\} and results/h27/fixed-units = 42", FOLDERS_TAG).group(1).split(", ")
PROTOCOL = {f: f"results/h21/{f}/protocol.md" for f in LISTED}
PROTOCOL["fixed-units"] = "results/h27/fixed-units/protocol.md"
LATER = {"h27b-pca-solver": "results/h21/h27b-pca-solver/protocol.md", "unit-reliance": "results/h21/unit-reliance/protocol.md",
         "H28 second round": "docs/research/experiments/h28-fresh-captions/second-round.md"}
for d in ("d46-h28-seeds-units", "d47-customobstacles-share", "d48-h28-metric-interval", "d49-h28-other-rivals"):
    LATER[d] = f"docs/research/experiments/{d}/protocol.md"
PROTOCOL.update(LATER)
NAME = {"H28 second round": "second-round.md"}
BOOKKEEPING = re.compile(r"\d+ -> \d+|= 42 \(|uncounted|not counted|recounted here from the tags")


def naming_lines(key):
    needle = NAME.get(key, f"results/h21/{key}" if key in LISTED or key in LATER else key)
    if key == "fixed-units":
        needle = "results/h27/fixed-units"
    return [i + 1 for i, t in enumerate(TEX) if needle in t and not BOOKKEEPING.search(t)]


reported = {k: (ROOT / p).exists() for k, p in PROTOCOL.items()}
unnamed = [k for k in PROTOCOL if not naming_lines(k)]
N_REPORTED = len(PROTOCOL)

R54 = next(t for t in TEX if "eight post hoc checks of the dev pool and fresh seeds are not counted:" in t)
eight_txt = R54.split("are not counted:")[1].split("; also uncounted")[0]
EIGHT = [x.strip() for x in re.split(r",| and ", re.sub(r"\s*\([^)]*\)", "", eight_txt)) if x.strip()]
ALSO = ["test-pool-local-checks", "d27-repro"]


def unreported_ok(f):
    rep = text(f"results/h21/{f}/report.md")
    head = rep + text(f"results/h21/{f}/protocol.md")[:500]
    lines = [i + 1 for i, t in enumerate(TEX) if f in t]
    stray = [n for n in lines if not BOOKKEEPING.search(TEX[n - 1]) and "concern 354" not in TEX[n - 1]]
    # median-reversal is cited once, in a source tag (main.tex:423), only to say that it leaves VARIANTS.md's count alone
    stray = [n for n in stray if not (f == "median-reversal" and "VARIANTS.md's count does not change" in TEX[n - 1])]
    return {"protocol": (ROOT / f"results/h21/{f}/protocol.md").exists(), "post_hoc": "post hoc" in head.lower(),
            "pools": any(w in rep for w in ("H21b", "H27", "dev pool", "fresh")), "not_in_49": f not in PROTOCOL,
            "printed_nowhere": not stray}


EIGHT_STATE = {f: unreported_ok(f) for f in EIGHT}
N_UNREPORTED = sum(all(v.values()) for v in EIGHT_STATE.values())
ALL_H21 = sorted(p.parent.name for p in (ROOT / "results/h21").glob("*/protocol.md"))
rest = sorted(set(ALL_H21) - set(PROTOCOL) - set(EIGHT) - set(ALSO))
COUNT_OK = (len(LISTED) == 41 and N_REPORTED == 49 and all(reported.values()) and not unnamed and len(EIGHT) == 8
            and N_UNREPORTED == 8 and not rest)
COUNT_VALUE = (f"{N_REPORTED} reported ({len(LISTED)} listed + fixed-units + {len(LATER)} later; protocols all present "
               f"{all(reported.values())}; unnamed {unnamed}); {N_UNREPORTED} of {len(EIGHT)} unreported verified; "
               f"results/h21 protocol folders outside 49 + 8 + {ALSO}: {rest}")
COUNT_SRC = "main.tex:1126 folder tag, :2249 r53 recount tag, :1139 r54 tag; protocol files; results/h21/*/report.md"
REPORT = {k: ("results/h28/report.md" if k == "H28 second round" else p.replace("docs/research/experiments", "results/h21")
                                                                        .replace("protocol.md", "report.md")) for k, p in PROTOCOL.items()}
descr = {k: re.search(r"descriptive|exploratory|It cannot change that result", text(p) + text(PROTOCOL[k])[:500], re.I) is not None for k, p in REPORT.items()}

# ================================================================ lines 1-1485
S = "4.2 Finding 2"
judge(717, S, "Section 6's 49 dev-pool and fresh-seed checks, none corrected", ["49 dev-pool and fresh-seed checks, none corrected"],
      COUNT_VALUE, COUNT_SRC, COUNT_OK, note="'none corrected' unchanged since the 2026-12-20 check")
S = "6 Discussion"
judge(1139, S, "post hoc checks add more, all descriptive: 49 reported here and at least eight not",
      ["49 reported here and at least eight not"], COUNT_VALUE + f"; reports say descriptive or exploratory: {sum(descr.values())} of 49",
      COUNT_SRC, COUNT_OK and all(descr.values()),
      note="'at least': the r54 tag searched results/h21 only; 'descriptive' read as 'descriptive', 'exploratory' (three pool-size reports) or, for H28's second round, 'It cannot change that result'")

bib = re.search(r"@inproceedings\{liu2023reflect,(.*?)\n\}", BIB, re.S).group(1)
fields = dict(re.findall(r"(\w+)\s*=\s*\{(.*?)\},?\n", bib + "\n"))
audit = re.sub(r"\s+", " ", text("results/h21/cite-audit-neurips-20261224-r40.md"))
want = {"volume": "229", "pages": "3468--3484", "publisher": "PMLR", "series": "Proceedings of Machine Learning Research",
        "year": "2023"}
ok = all(fields.get(k) == v for k, v in want.items()) and "Proceedings of The 7th Conference on Robot Learning" in fields["booktitle"] \
    and 'volume 229, series "Proceedings of Machine Learning Research", pages 3468--3484, publisher PMLR, 2023' in audit
add("refs.bib", "references", "REFLECT: PMLR volume 229, pages 3468-3484, Proceedings of The 7th Conference on Robot Learning",
    "229 3468--3484", {k: fields.get(k) for k in want}, "results/h21/cite-audit-neurips-20261224-r40.md:25-27, :68 (PMLR page v229/liu23g)",
    "S" if ok else "W", "quoted")

# ================================================================ Appendix E: D46-D49
S = "App E, H28"
H28 = load("results/h28/read-s27-31.json")
h28_time = git("log", "-1", "--format=%ad", "--date=format:%Y-%m-%d %H:%M:%S", "6bbb8252").strip()
order = {}
for d in ("d46-h28-seeds-units", "d47-customobstacles-share", "d48-h28-metric-interval", "d49-h28-other-rivals"):
    pc, pt = first_commit(f"docs/research/experiments/{d}/protocol.md")
    cc, ct = first_commit(f"results/h21/{d}/run.py")
    alone = git("show", "--name-only", "--format=", pc).split() == [f"docs/research/experiments/{d}/protocol.md"]
    order[d] = (pc, pt, cc, ct, alone, (ROOT / f"results/h21/{d}/report.md").exists())
ok = all(pt > h28_time and pt < ct and alone and rep for _, pt, _, ct, alone, rep in order.values())
judge(1745, S, "D46 to D49: four checks after H28's result, each protocol committed before its code, report under results/h21/",
      ["D46 to D49 name four checks made after H28's result"],
      f"H28 result 6bbb8252 {h28_time}; " + "; ".join(f"{d[:3]} protocol {pc} {pt} alone {a}, run.py {cc} {ct}"
                                                      for d, (pc, pt, cc, ct, a, _) in order.items()),
      "git log --reverse per file; results/h21/d4*/report.md", ok,
      note="D47: code audit r41 leaves unverified whether code was written in the 5 minutes before its protocol commit")

D47 = load("results/h21/d47-customobstacles-share/results.json")
runs = [(p, rd, r) for p, v in D47["pools"].items() for rd in ("round1", "round2") for r in v[rd]["q1"]["caption_runs"]]
lead = [r["lead_group"] for _, _, r in runs]
names_ok = all("static" in g["name"].lower() and re.match(r"(Hit|Hitting|Drove into)\b", g["name"]) for g in lead)
judge(1754, S, "D47: one caption group per run names hitting a static obstacle", ["names hitting a static obstacle"],
      f"{len(lead)} lead groups, all named 'Hit/Hitting/Drove into ... static ...': {names_ok}",
      "results/h21/d47-customobstacles-share/results.json pools.*.round{1,2}.q1.caption_runs.*.lead_group.name", names_ok,
      note="'Drove into static obstacle' (3 runs) read as hitting one")
best = all(r["best_match"] == r["lead_group"] for _, _, r in runs)
judge(1754, S, "in all 36 grouping runs (three pools, two description sets) it is the best match",
      ["in all 36 grouping runs", "three pools, two description sets"],
      f"{len(runs)} runs over {len(D47['pools'])} pools x 2 rounds; best match = lead group in all: {best}",
      "results/h21/d47-customobstacles-share/results.json q1.caption_runs", best and len(runs) == 36)
rk, jc = [g["rank"] for g in lead], [g["jaccard"] for g in lead]
num(1755, S, "at group 1 to 3 with Jaccard 0.30 to 0.48", ["1", "3", "0.30", "0.48"], [min(rk), max(rk), min(jc), max(jc)],
    "results/h21/d47-customobstacles-share/results.json q1.caption_runs.*.lead_group", needles=["at group 1 to 3 with Jaccard 0.30 to 0.48"],
    note=f"ranks {dict(Counter(rk))}")
bb = [v[rd]["q1"]["B3_behaviour"]["best_match"] for v in D47["pools"].values() for rd in ("round1", "round2")]
num(1755, S, "behaviour's best at group 9 or 10 (0.18 to 0.20)", ["9", "10", "0.18", "0.20"],
    [min(g["rank"] for g in bb), max(g["rank"] for g in bb), min(g["jaccard"] for g in bb), max(g["jaccard"] for g in bb)],
    "results/h21/d47-customobstacles-share/results.json q1.B3_behaviour.best_match", needles=["group 9 or 10 (0.18 to 0.20)"])
ks = [v[rd]["q2"]["minimum_count"] for v in D47["pools"].values() for rd in ("round1", "round2")]
npairs = {len(v[rd]["q2"]["pairs"]) for v in D47["pools"].values() for rd in ("round1", "round2")}
num(1756, S, "taking the unit's term to 0 needs 7 to 10 of its 10 pairs", ["7", "10", "10"], [min(ks), max(ks), npairs.pop() if len(npairs) == 1 else -1],
    "results/h21/d47-customobstacles-share/results.json q2.minimum_count, q2.pairs", needles=["needs 7 to 10 of its 10 pairs"],
    note=f"k* by pool and round {ks}")
G3 = D47["gate"]["G3_weight_0_against_rebuilt_pools"]
miss = {(m["pair"], c["row"]) for m in G3["missed"] for c in m["groups_change_when_rebuilt"]}
P47 = "docs/research/experiments/d47-customobstacles-share/protocol.md"
quote(1756, S, "D47's plan stops the run if a gate check fails; G3 expected weight 0 and the rebuilt pool to agree",
      ["D47's plan stops the run if a gate"], P47,
      ["The run stops, and nothing is reported, unless:", "each single-pair removal gives the same share and lead points by weight 0 as on the rebuilt pool"])
judge(1757, S, "one gate check failed: without pair f2d-28 one of behaviour's nested groups copies another",
      ["and one did", "pair f2d-28 one of behaviour's nested groups copies another"],
      f"G3 holds as written {G3['holds_as_written']}; held {G3['pairs_held']} of 60; missed (pair, row) {sorted(miss)}",
      "results/h21/d47-customobstacles-share/results.json gate.G3_weight_0_against_rebuilt_pools; code audit r41 Summary",
      not G3["holds_as_written"] and miss == {("f2d-28", "B3_behaviour")} and "B3-behaviour's groups are nested" in text("results/h21/code-audit-20261224-r41.md"))
quote(1758, S, "so the two disagree there and for many sets of pairs", ["for many sets of pairs"],
      "results/h21/code-audit-20261224-r41.md", ["the two readings differ for 368 of 1,024 subsets on P5 and 640 of 1,024 on P2"],
      note="on P2, 128 of the 640 keep f2d-28 (f2d-20 with f2d-25 makes another copy); 'there and' still holds")
quote(1758, S, "printed against that rule because an audit recounted every number and found each statement the same under both",
      ["an audit", "recounted every number and found each statement here the same under both"],
      "results/h21/code-audit-20261224-r41.md",
      ["It matches all 2,822 numbers", "All 1,136 numbers in `report.md`'s tables",
       "Every answer (1 to 4) and every protocol statement (T1, R1, R2, the *better match* word, k\\* and its word) holds under both readings"])

D49 = load("results/h21/d49-h28-other-rivals/results.json")
q1 = D49["q1_shares"]["P5"]
ci = q1["B3_infraction"]["F2D_CustomObstacles"]
num(1761, S, "D49: on CustomObstacles the infraction log 0.346 against captions 0.352; behaviour 0.163", ["0.346", "0.352", "0.163"],
    [ci["rival_on_unit"], ci["caption_on_unit"], q1["B3_behaviour"]["F2D_CustomObstacles"]["rival_on_unit"]],
    "results/h21/d49-h28-other-rivals/results.json q1_shares.P5.*.F2D_CustomObstacles", needles=["0.346 against 0.352; behaviour 0.163"])
cu = q1["catch_up"]["F2D_CustomObstacles"]
inf_lead = H28["rows"]["B3_infraction"]["minus_B3_behaviour"]["delta"]
num(1762, S, "the unit's term alone gives the infraction log +0.026 [0.012, 0.045] over behaviour, more than its lead of +0.021",
    ["+0.026", "0.012", "0.045", "+0.021"], [*iv(cu), inf_lead],
    "results/h21/d49-h28-other-rivals/results.json q1_shares.P5.catch_up.F2D_CustomObstacles; results/h28/read-s27-31.json rows.B3_infraction",
    needles=["+0.026 [0.012, 0.045] over behaviour", "whole lead of +0.021"],
    note=f"more than: {cu['point']:.4f} > {inf_lead:.4f}" if cu["point"] > inf_lead else "NOT more")
inc = {u: v["interval"] for u, v in q1["B3_infraction"].items() if not v["interval"][0] < 0 < v["interval"][1]}
judge(1762, S, "no unit's term in caption minus the infraction log excludes 0", ["no unit's term in caption", "minus the infraction log excludes 0"],
      f"P5 units excluding 0: {inc or 'none'}; all pools: {[p for p in D49['q1_shares'] if any(not v['interval'][0] < 0 < v['interval'][1] for v in D49['q1_shares'][p]['B3_infraction'].values())] or 'none'}",
      "results/h21/d49-h28-other-rivals/results.json q1_shares.*.B3_infraction", not inc and cu["point"] > inf_lead)
pm = q1["m23"]["F2D_PedestriansOnRoad"]
num(1763, S, "m23 leads captions through PedestriansOnRoad, 0.742 against 0.202", ["0.742", "0.202"], [pm["rival_on_unit"], pm["caption_on_unit"]],
    "results/h21/d49-h28-other-rivals/results.json q1_shares.P5.m23.F2D_PedestriansOnRoad", needles=["0.742 against 0.202"])
low = min(q1["m23"], key=lambda u: q1["m23"][u]["point"])
num(1764, S, "that unit's term -0.077 [-0.116, -0.025] of the -0.048", ["-0.077", "-0.116", "-0.025", "-0.048"],
    [*iv(pm), H28["caption_minus"]["m23"]["delta"]], "results/h21/d49-h28-other-rivals/results.json q1_shares.P5.m23; results/h28/read-s27-31.json caption_minus.m23",
    needles=["-0.077 [-0.116, -0.025] of the -0.048"], note=f"lowest unit term: {low}")
wo = D49["q3_leave_one_unit_out"]["P5"]["m23"]["without_unit"]["F2D_PedestriansOnRoad"]
num(1764, S, "without PedestriansOnRoad captions lead m23 at the point (+0.034 [-0.016, 0.080])", ["+0.034", "-0.016", "0.080"], iv(wo),
    "results/h21/d49-h28-other-rivals/results.json q3_leave_one_unit_out.P5.m23.without_unit.F2D_PedestriansOnRoad",
    needles=["captions lead m23 at the point (+0.034"])
q2 = D49["q2_leave_one_seed_out"]["P5"]
ch = [abs(s["change"]) for rd in ("scorer", "keep") for c in ("B3_infraction", "m23") for s in q2[rd]["contrasts"][c]["without_seed"].values()]
flip = any(s["word_changes"] for rd in ("scorer", "keep") for c in ("B3_infraction", "m23") for s in q2[rd]["contrasts"][c]["without_seed"].values())
judge(1765, S, "leaving out one seed moves either contrast by at most 0.013 and changes neither word",
      ["moves either contrast by at most 0.013 and changes neither word"],
      f"P5, scorer and keep readings: largest move {max(ch):.4f}; a word changes: {flip}",
      "results/h21/d49-h28-other-rivals/results.json q2_leave_one_seed_out.P5", round(max(ch), 3) <= 0.013 and not flip,
      note="P5, the pool of the sentences before; over all three pools caption minus m23 moves up to 0.029 (report.md, Answer 2)")

# ================================================================ Appendix G, Timeline, checklist
judge(2252, "App. G", "the 49 post hoc checks reported here, at least eight more not; audits' rereadings of D46 and D47",
      ["The 49 post hoc checks reported here, at least eight more", "audits' rereadings of D46 and D47"],
      COUNT_VALUE + "; r38 audits D46, r41 audits D47", COUNT_SRC + "; results/h21/code-audit-20261224-r38.md:1, -r41.md:1",
      COUNT_OK and text("results/h21/code-audit-20261224-r38.md").startswith("# Code audit round 38: D46")
      and text("results/h21/code-audit-20261224-r41.md").startswith("# Code audit round 41: D47"))
dates = sorted(first_commit(p)[1] for p in PROTOCOL.values())
judge(2510, "App. H (Timeline)", "2026-12-24: 49 reported post hoc checks since 2026-12-07, and H27b's recount",
      ["49 reported post hoc checks of the dev pool and fresh seeds since 2026-12-07"],
      f"first protocol {dates[0]}, last {dates[-1]}; " + COUNT_VALUE, "git log --reverse per protocol file; " + COUNT_SRC,
      COUNT_OK and dates[0].startswith("2026-12-07") and dates[-1].startswith("2026-12-24"))
judge(2642, "Checklist", "the 42 final intervals, those of the 49 reported and at least eight unreported checks, are not corrected",
      ["those of the 49 reported post hoc checks and at least eight unreported ones"], COUNT_VALUE, COUNT_SRC, COUNT_OK,
      note="'not corrected' unchanged since the 2026-12-20 check")

# ================================================================ changed sentences that parts M, A and B left without a row
# recount.py's coverage check lists every sentence changed since the 2026-12-20 checks; these are the ones with a claim
# that no other part judged.
S = "4.1 Finding 1"
quote(613, S, "heading: Finding 1 not shown again on fresh SimLingo seeds (H28)", ["Not shown again on fresh SimLingo seeds (H28)"],
      "results/h28/report.md", ["not_shown"], note=f"read-s27-31.json result {H28['result']}")
quote(630, S, "the caption row reads frames through an outside model, so it says nothing about the driving model's internals",
      ["says nothing about the driving model's internals"], "docs/research/comparison-table.md",
      ['"describe what\'s in view" baseline, not a readout of the driving model\'s internals'])
quote(632, S, "every admitted type is defined by an object placed in the scene, likely in the frames (not checked frame by frame)",
      ["Every admitted type is defined by an", "not checked frame by frame"], "docs/prereg-views.md",
      ["The frames show what defines each Fail2Drive type, because the inserted object is in view",
       "Every mode name is matched mechanically"], note="only mode names are matched to type words; no frame-by-frame check exists")
S = "4.2 Finding 2"
quote(762, S, "window-mean views fixed after the unpooled experiment was read; reuse m03; count as tries",
      ["after the unpooled experiment", "m03 recipe", "count as tries"], "docs/prereg-views.md",
      ["Drafted 2026-11-19 after the unpooled experiment was read", "discovery step is m03", "New views. Each counts as a try"])
quote(855, S, "H27b planned after the H27 reads, to test a pool without seed 29, locked before any of its routes ran",
      ["planned after those reads to test a pool without seed 29", "before any of its routes ran"],
      "docs/research/experiments/h27b-seeds-30-31/protocol.md",
      ["Written 2026-12-23", "Every outcome of seeds 27 to 29", "Two more seeds give a second pool without seed 29",
       "before any seed 30 or 31 route drives"])
UR = load("results/h21/unit-reliance/results.json")["pools"]
judge(867, S, "heading: one unit carries much of m23's level on fresh seeds (post hoc)", ["One unit carries much of m23's level"],
      f"m23 without PedestriansOnRoad: 30+31 {UR['30+31']['rows']['m23']['ratio']:.2f} -> {UR['30+31']['rows']['m23']['without']['F2D_PedestriansOnRoad']:.2f}; "
      f"27+28+29 {UR['27+28+29']['rows']['m23']['ratio']:.2f} -> {UR['27+28+29']['rows']['m23']['without']['F2D_PedestriansOnRoad']:.2f}",
      "results/h21/unit-reliance/results.json; report.md:3 'Post hoc'",
      UR["30+31"]["rows"]["m23"]["without"]["F2D_PedestriansOnRoad"] < 0.6 * UR["30+31"]["rows"]["m23"]["ratio"]
      and "Post hoc" in text("results/h21/unit-reliance/report.md")[:400])
S = "5 Closed loop"
quote(1006, S, "in the plan's wording for a tie, fine-tuning did not measurably change failures on the targeted routes",
      ["In the plan's wording for a tie, fine-tuning on the discovered modes did not measurably change"], "docs/prereg-closed-loop.md",
      ["Fine-tuning on the discovered modes did not measurably change failures on held-out Fail2Drive routes",
       "The caption-targeted arm (A2) fails less than the base model (A0) on the lane's targeted Fail2Drive route set"],
      note="the plan's H1 is tested on the targeted route set (:26), so 'targeted routes' names the same held-out routes")
quote(2278, "App. G", "caption intervals resample pairs over one set of descriptions and six fixed grouping runs",
      ["one set of descriptions and six fixed", "leave out how much a fresh run of that model"], "docs/prereg-views.md",
      ["one describing agent per failing route, then 6 independent", "The row's score is the median of its 6 runs' scores, taken within every bootstrap draw"])

# ================================================================ output
assert not LINE_ERRORS, "\n".join(LINE_ERRORS)
with OUT.open("w", encoding="utf-8") as f:
    f.write("line\tsection\tclaim\tprinted\tsource_value\tsource\tverdict\tmethod\tnote\n")
    for r in rows:
        f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in r) + "\n")
cnt = Counter(r[6] for r in rows)
print(f"{len(rows)} claims: S {cnt['S']}, W {cnt['W']}, U {cnt['U']}")
print("count:", COUNT_VALUE)
for f, v in EIGHT_STATE.items():
    print("  unreported", f, v)
for r in rows:
    if r[6] != "S":
        print(r[6], f"main.tex:{r[0]}", r[2], "|", r[4])
