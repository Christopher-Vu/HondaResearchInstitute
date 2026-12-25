"""F5 fact check, part N: what review r55 (34c4b2cc) changed in docs/mock-paper/neurips/main.tex after parts M, A, B and R.

Run from the repo root: PYTHONPATH=src python results/h21/factcheck-mock-20261225/parts/recount-N.py

r55 landed on main while F5 ran. It rescoped two clauses of Appendix E's H28 paragraph to the locked score, printed code
audit r40's six-seed rereading of D48's copy-as-cluster interval, and widened Appendix G's "audits' rereadings of D46 and
D47" to "D46 to D48". Reads main.tex as committed at NEW (git show), the main commit that carries r55, so line numbers are
NEW's. Every claim asserts that its printed needles are on the named line (or the next two non-comment lines). Writes
claims-N.tsv beside this file. Opens nothing under gaps/sealed/, no UniAD data file and nothing under docs/paper/.
"""
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
NEW = "dacf1307"
OUT = Path(__file__).with_name("claims-N.tsv")
TEX = subprocess.run(["git", "-C", str(ROOT), "show", f"{NEW}:docs/mock-paper/neurips/main.tex"], capture_output=True,
                     text=True, check=True).stdout.splitlines()
rows, LINE_ERRORS = [], []


def text(p):
    return (ROOT / p).read_text(encoding="utf-8")


def load(p):
    return json.loads(text(p))


def shown(line, n=3):
    out, i = [], line - 1
    while len(out) < n and i < len(TEX):
        if not TEX[i].lstrip().startswith("%"):
            out.append(TEX[i])
        i += 1
    t = " ".join(out)
    for a, b in (("{,}", ","), (r"\%", "%"), ("$", ""), ("~", " "), ("{", ""), ("}", "")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t)


def judge(line, sec, claim, needles, value, source, ok, method="recomputed", note=""):
    miss = [n for n in needles if n not in shown(line)]
    if miss:
        LINE_ERRORS.append(f"main.tex:{line} does not show {miss}: {shown(line)[:200]}")
    rows.append((line, sec, claim, needles[0], value, source, "S" if ok else "W", method, note))


def quote(line, sec, claim, needles, src, words, note=""):
    missing = [w for w in words if w not in re.sub(r"\s+", " ", text(src))]
    judge(line, sec, claim, needles, f"quotes {words[0][:70]!r}" if not missing else f"lacks {missing}", src, not missing,
          "quoted", note)
    if missing:
        rows[-1] = rows[-1][:6] + ("U",) + rows[-1][7:]


S = "App E, H28"
D48 = load("results/h21/d48-h28-metric-interval/results.json")
AUDIT = load("results/h21/code-audit-20261224-r40/score.json")
dt = D48["decision_table"]
cell = lambda pool, tie, metric, method: next(r for r in dt if (r["pool"], r["tie"], r["metric"], r["method"]) == (pool, tie, metric, method))
METHODS = ("percentile", "bca", "pair_and_seed", "two_stage")

quote(1798, S, "'the locked score' is the rank-averaged score", ["on the locked score with reversed ties"],
      "docs/research/experiments/d48-h28-metric-interval/protocol.md", ["**rank-averaged** (locked)"])
p2r = {m: cell("P2", "reversed", "rank_averaged", m)["side"] for m in METHODS}
judge(1798, S, "seeds 30-31, locked score, reversed ties: the lead includes 0 under BCa and the two-stage bootstrap",
      ["it includes 0 under BCa and the two-stage bootstrap"], str(p2r),
      "results/h21/d48-h28-metric-interval/results.json decision_table P2 reversed rank_averaged",
      p2r["bca"] == p2r["two_stage"] == "includes 0" and p2r["percentile"] == p2r["pair_and_seed"] == "above 0",
      note="the other two methods put it above 0, so 'under BCa and the two-stage bootstrap' names exactly the two")
p3 = sorted({(r["metric"], r["method"], r["tie"]) for r in dt if r["pool"] == "P3" and r["side"] == "above 0"})
quote(1799, S, "'copy-as-cluster' is D48's method 3a (pair_and_seed)", ["copy-as-cluster interval puts it above 0"],
      "docs/research/experiments/d48-h28-metric-interval/protocol.md", ["**3a, pair-and-seed clusters.** The cluster is one pair on one seed"])
judge(1798, S, "on seeds 27-29 only the copy-as-cluster interval puts the lead above 0 (locked score or any metric, D48's draws)",
      ["on seeds 27 to 29 only the copy-as-cluster interval puts it above 0"], f"P3 cells above 0: {p3}",
      "results/h21/d48-h28-metric-interval/results.json decision_table P3", bool(p3) and all(m == "pair_and_seed" for _, m, _ in p3))
st = AUDIT["pools"]["P3"]["contrasts"]["reversed"]["B3_behaviour"]["rank_averaged"]
lows = [iv[0] for iv in st["streams"]["pair_and_seed"]["intervals"]]
d48_cell = D48["pools"]["P3"]["contrasts"]["reversed"]["B3_behaviour"]["rank_averaged"]["pair_and_seed"]
d48_iv = d48_cell["interval"] if isinstance(d48_cell, dict) else d48_cell
locked_lows = [iv[0] for iv in AUDIT["pools"]["P3"]["contrasts"]["locked"]["B3_behaviour"]["rank_averaged"]["streams"]["pair_and_seed"]["intervals"]]
judge(1799, S, "seeds 27-29, locked score, reversed ties: copy-as-cluster puts the lead above 0 on three of six bootstrap seeds",
      ["with reversed ties it does so on three of six bootstrap seeds"],
      "lower ends by seed " + ", ".join(f"{x:+.5f}" for x in lows) + f"; above 0 on {sum(x > 0 for x in lows)} of {len(lows)}",
      "results/h21/code-audit-20261224-r40/score.json pools.P3.contrasts.reversed.B3_behaviour.rank_averaged.streams.pair_and_seed",
      len(lows) == 6 and sum(x > 0 for x in lows) == 3 and abs(lows[0] - d48_iv[0]) < 1e-9,
      note=f"seed 0 is D48's draws (D48 lower end {d48_iv[0]:+.5f}); seeds 1-5 the audit's own streams; with locked ties the "
           f"lower end is above 0 on {sum(x > 0 for x in locked_lows)} of 6. score_r40.py rerun 2026-12-25 to a temporary file "
           "gives the same score.json except its run time")
quote(1799, S, "the six-seed rereading is a code audit's, post hoc", ["(code audit, post hoc)"],
      "results/h21/code-audit-20261224-r40/score_r40.py",
      ["`streams` (BCa, 3a and 3b at seeds 1 to 5) is an own Monte Carlo check, not in D48's protocol"],
      note="the audit folder holds no protocol.md, so it is not one of the counted checks (r55 tag, main.tex:2256)")
n_method = sum(1 for P in D48["pools"].values() for T in P["contrasts"].values() for R in T.values() for M in R.values()
               for m in METHODS if m in M)
n_seeds = sum(len(M["monte_carlo"]["intervals"]) - 1 for P in D48["pools"].values() for T in P["contrasts"].values()
              for R in T.values() for M in R.values())
judge(1800, S, "none of these 648 intervals is a reading or corrected, none covers the test pools", ["None of these 648 intervals"],
      f"{n_method} method intervals + {n_seeds} percentile intervals at bootstrap seeds 1-5 = {n_method + n_seeds}; pools {list(D48['pools'])}",
      "results/h21/d48-h28-metric-interval/results.json pools; report.md section 4 caveat", n_method + n_seeds == 648
      and set(D48["pools"]) == {"P5", "P3", "P2"} and "no interval here is corrected" in text("results/h21/d48-h28-metric-interval/report.md"),
      note="the 648 are D48's; the audit's reruns of BCa, 3a and 3b at seeds 1-5, now printed just before, are not among them "
           "and are not readings or corrected either")

S = "App. G"
audits = {"D46": ("r38", 1752), "D47": ("r41", 1760), "D48": ("r40", 1799)}
state = {d: (text(f"results/h21/code-audit-20261224-{r}.md").startswith(f"# Code audit round {r[1:]}: {d}"),
             "(code audit, post hoc)" in shown(line), not (ROOT / f"results/h21/code-audit-20261224-{r}/protocol.md").exists())
         for d, (r, line) in audits.items()}
judge(2257, S, "audits' rereadings of D46 to D48 add more (uncounted)", ["audits' rereadings of D46 to D48 add more"],
      "; ".join(f"{d}: audit {r}, printed main.tex:{line} '(code audit, post hoc)', no protocol" for d, (r, line) in audits.items()),
      "results/h21/code-audit-20261224-r38.md:1, -r41.md:1, -r40.md:1; main.tex at NEW", all(all(v) for v in state.values()),
      note=str(state))

assert not LINE_ERRORS, "\n".join(LINE_ERRORS)
with OUT.open("w", encoding="utf-8") as f:
    f.write("line\tsection\tclaim\tprinted\tsource_value\tsource\tverdict\tmethod\tnote\n")
    for r in rows:
        f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in r) + "\n")
cnt = Counter(r[6] for r in rows)
print(f"{len(rows)} claims: S {cnt['S']}, W {cnt['W']}, U {cnt['U']} (main.tex at {NEW})")
for r in rows:
    print(r[6], f"main.tex:{r[0]}", r[2], "|", str(r[4])[:200])
