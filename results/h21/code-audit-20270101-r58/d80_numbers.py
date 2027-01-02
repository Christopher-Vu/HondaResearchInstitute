"""Code audit r58: the numbers in the prose of D80's report and of the mock paper (Appendix G.1, Table 22, Section 6, checklist), rebuilt from classes.jsonl.

    python results/h21/code-audit-20270101-r58/d80_numbers.py

It uses count.py's own helpers for the sets of files (lacks, opened, release_order), because those are tested there. Everything else is counted here. Prints every miss."""
import importlib.util
import json
from collections import Counter
from pathlib import Path

from scipy.stats import binomtest

REPO = Path(__file__).resolve().parents[3]
STUDY = REPO / "results/h21/d80-what-a-stranger-can-recompute"
spec = importlib.util.spec_from_file_location("d80_count", STUDY / "count.py")
count = importlib.util.module_from_spec(spec)
spec.loader.exec_module(count)
E = [json.loads(line) for line in (STUDY / "classes.jsonl").read_text().splitlines()]
REPORT, PAPER = (STUDY / "report.md").read_text(), (REPO / "docs/mock-paper/neurips/main.tex").read_text()
main = [e for e in E if e["part"] == "main"]
sample = [e for e in E if e["part"] == "appendix sample"]
drives = [e for e in main if e["rests_on"] == "drives"]
misses = []


def n(some, cls):
    return sum(e["class"] == cls for e in some)


def has(e, words):
    return any(words in m for m in e.get("marks", []))


def pct(a, b):
    return f"{int(100 * a / b + 0.5)}%"


def check(label, wanted, text):
    if wanted not in text:
        misses.append((label, wanted))


A, A_drives, A_sample = n(main, "A"), n(drives, "A"), n(sample, "A")
given = [e for e in drives if e["class"] == "A" and has(e, "groups given")]
typed = [e for e in main if e["class"] == "A" and has(e, "scored types from")]
typed_drives = [e for e in drives if e["class"] == "A" and has(e, "scored types from")]
read = [e for e in main if e["class"] == "A" and has(e, "failing drives read")]
read_drives = [e for e in read if e["rests_on"] == "drives"]
read_sample = [e for e in sample if e["class"] == "A" and has(e, "failing drives read")]
given_main, given_sample = (sum(e["class"] == "A" and has(e, "groups given") for e in some) for some in (main, sample))
neither = [e["id"] for e in drives if e["class"] == "A" and not e.get("marks")]
WORDS = ['none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
markdown = [e for e in main if e["class"] == "C" and has(e, "stands only in Markdown")]
lack = [e for e in main if count.lacks(e)]
every = set().union(*count.SETS.values())
uniad = count.SETS["UniAD test pool: outcomes by route and the rows' groups"]
order = count.release_order(main)
again = [e for e in E if "class_recheck" in e]
made_up = [e for e in E if e["rests_on"] == "made-up"]
before = lambda e: e.get("class_before_attack", e["class"])
ci = binomtest(A_sample, 80).proportion_ci(0.95, "exact")

report = [
    ("headline", f"recompute {A} of the 193 numbers of the main part ({pct(A, 193)})"),
    ("drives", f"it is {A_drives} ({pct(A_drives, 169)}), and {A_drives - len(typed_drives)} ({pct(A_drives - len(typed_drives), 169)}) if we count strictly"),
    ("sample", f"it is {A_sample} of 80 ({pct(A_sample, 80)})"),
    ("C and D", f"{n(main, 'C')} stand in a committed output file, and {n(main, 'D')} only in prose"),
    ("one file", f"Of these {n(main, 'D')}, {sum('docs/research/comparison-table.md' in e['source'] for e in main if e['class'] == 'D')} come from one file"),
    ("markdown", f"{len(markdown)} of the {n(main, 'C')} also start"),
    ("uniad", f"{sum(bool(count.lacks(e) & uniad) for e in main)} of the 193 need UniAD's test drives, and {len(count.opened(main, uniad))} of them need nothing else"),
    ("traced", f"hold {sum(n(main, c) for c in ('A', 'A-not-run', 'B', 'C'))} of 193, {pct(sum(n(main, c) for c in ('A', 'A-not-run', 'B', 'C')), 193)}"),
    ("gap", f"{n(main, 'D') + n(main, 'E')} of 193 ({pct(n(main, 'D') + n(main, 'E'), 193)}) are D or E"),
    ("groups", f"Of the {A} in A, {sum(e['class'] == 'A' and has(e, 'groups given') for e in main)} have the mark"),
    ("read", f"{WORDS[len(read)].capitalize()} more ({', '.join(e['id'] for e in read)}) score no given list"),
    ("read, rest", f"The other {A - given_main - len(read)} need no groups"),
    ("read, sample", f"In the sample it is {given_sample}, {len(read_sample)} and {A_sample - given_sample - len(read_sample)} of {A_sample}"),
    ("read, ten", f"These ten ({', '.join(e['id'] for e in read + read_sample)})"),
    ("read, headline", f"{WORDS[len(read_drives)].capitalize()} more read from such a list which drives failed"),
    ("strict", f"Counted strictly, {len(typed)} of the {A} would be B"),
    ("strict drives", f"{len(typed_drives)} of these {len(typed)} are among the {A_drives} on real drives, which leaves {A_drives - len(typed_drives)} of 169"),
    ("neither", f"Only {len(neither)} of the {A_drives} ({', '.join(neither[:-1])}, {neither[-1]})"),
    ("strict sample", f"move {sum(e['class'] == 'A' and has(e, 'scored types from') for e in sample)} of the {A_sample} to B"),
    ("sample groups", f"Of the {A_sample} in A, {sum(e['class'] == 'A' and has(e, 'groups given') for e in sample)} have the mark"),
    ("sample not drives", f"{sum(e['rests_on'] != 'drives' for e in sample)} of the 80 do not rest on drives, and {sum(e['rests_on'] != 'drives' and e['class'] == 'A' for e in sample)} of those are A"),
    ("sample drives", f"Of the {sum(e['rests_on'] == 'drives' for e in sample)} that do, {sum(e['rests_on'] == 'drives' and e['class'] == 'A' for e in sample)} are A"),
    ("all sets", f"open {len(count.opened(main, every))} of the {len(lack)} main numbers that lack a file, and all but {sum(bool(count.lacks(e)) for e in E) - len(count.opened(E, every))} in both parts"),
    ("kept drives", f"{sum(count.KEPT_DRIVES in count.lacks(e) for e in main)} main numbers and {sum(count.KEPT_DRIVES in count.lacks(e) for e in sample)} of the sample need the list of kept drives"),
    ("score files", f"For at least {sum(e['class'] == 'D' and any(m['kind'] == 'stored output' for m in e.get('missing_input', [])) for e in main)} of the {n(main, 'D')} in D"),
    ("made-up", f"{sum(e['class'] == 'A' for e in made_up)} of {len(made_up)} were recomputed; for {sum(e['class'] == 'A-not-run' for e in made_up)} more"),
    ("source comment", f"it was {sum(has(e, 'needed the source comment') for e in E)} of 273"),
    ("steps", "{} were found by the PDF's own way, {} in the files named there, {} by a search and {} in the source comments".format(*(Counter(e["step"] for e in E)[s] for s in (1, 2, 3, 4)))),
    ("test pools", f"the count is {sum(bool(count.lacks(e) & {i for i in every | set().union(*(count.lacks(x) for x in E)) if 'test pool' in i[1]}) for e in main)}"),
    ("recheck", f"{sum(e['class_first'] == e['class_recheck'] for e in again)} of 40 classes agree"),
    ("recheck files", f"{sum(e['missing_agrees'] for e in again)} of 40 name the same kinds"),
    ("before settling", "the main part had A {}, A-not-run {}, B {}, C {}, D {}, E {}, F {}".format(*(sum(e["class_first"] == c for e in main) for c in count.CLASSES))),
    ("attack", f"{sum('class_before_attack' in e for e in E)} of the 273 classes changed"),
    ("other reading", f"C {n(main, 'C') - len(markdown)} and D {n(main, 'D') + len(markdown)}, and {n(main, 'D') + len(markdown) + n(main, 'E')} of 193 ({pct(n(main, 'D') + len(markdown) + n(main, 'E'), 193)})"),
    ("already C", f"{len(markdown) - sum('class_before_attack' in e for e in markdown)} main numbers with the same kind of source"),
    ("then A", f"{sum(before(e) == 'A' for e in E)} numbers in A, among them all {sum(before(e) == 'A' and e['rests_on'] == 'drives' for e in E)} that rest on real drives"),
    ("then C", f"all {sum(before(e) == 'C' for e in E)} numbers in C"),
    ("A now", f"Every one of the {n(E, 'A')} numbers in A"),
    ("A-not-run", f"The {['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][n(E, 'A-not-run')]} numbers in A-not-run"),
]
for label, wanted in report:
    check(f"report: {label}", wanted, REPORT)
print("release order, main part:", [(name.split(':')[0], more) for name, more, _ in order])
ties = [k for k in range(1, len(order)) if order[k][1] == order[k - 1][1]]
print("places in the order of release that tie with the one before (names decide):", [k + 1 for k in ties])

rows = [("Recompute it", "A"), ("Not settled", "A-not-run"), ("Work it out", "B"), ("Look it up in a stored", "C"), ("Look it up only", "D"), ("Not find it", "E"), ("Find another value", "F")]
table = PAPER.split(r"\label{tab:recompute}")[1].split(r"\end{tabular}")[0]
for start, cls in rows:
    cells = [n(main, cls), n(drives, cls), n(sample, cls)]
    text = [f"{cells[0]} ({pct(cells[0], 193)})", f"{cells[1]} ({pct(cells[1], 169)})", f"{cells[2]} ({pct(cells[2], 80)})"] if cls == "A" else list(map(str, cells))
    line = next(line for line in table.splitlines() if line.startswith(start))
    check(f"Table 22: {cls}", " & " + " & ".join(text).replace("%", r"\%") + r" \\", line)
paper = [
    ("caption", f"The other {193 - 169} numbers on pages 1 to 9 rest on made-up pools"),
    ("G.1 headline", f"recompute {A} of the 193 numbers, and only {A_drives} of the 169"),
    ("G.1 groups", f"{WORDS[len(given)].capitalize()} of these {A_drives} score a stored list of groups, which nobody outside can make again, and {WORDS[len(read_drives)]} more read"),
    ("G.1 strict", f"{WORDS[len(typed_drives)].capitalize()} take the list of scored types"),
    ("G.1 strict left", f"{A_drives - len(typed_drives)} would be left ({pct(A_drives - len(typed_drives), 169)})".replace("%", r"\%")),
    ("G.1 neither", f"{WORDS[len(neither)].capitalize()} of the {A_drives} need none of this"),
    ("G.1 interval", f"{100 * ci.low:.0f}\\% to {100 * ci.high:.0f}\\%"),
    ("G.1 markdown", f"Of the {n(main, 'C')} in output files, {len(markdown)} start"),
    ("G.1 other reading", f"{n(main, 'D') + len(markdown) + n(main, 'E')} of the 193 ({pct(n(main, 'D') + len(markdown) + n(main, 'E'), 193)}) and not {n(main, 'D') + n(main, 'E')} ({pct(n(main, 'D') + n(main, 'E'), 193)})".replace("%", r"\%")),
    ("G.1 one file", f"Of the {n(main, 'D')}, {sum('docs/research/comparison-table.md' in e['source'] for e in main if e['class'] == 'D')} come from one table file"),
    ("G.1 score files", f"For at least {sum(e['class'] == 'D' and any(m['kind'] == 'stored output' for m in e.get('missing_input', [])) for e in main)} of the {n(main, 'D')}"),
    ("G.1 gap", f"It is {pct(n(main, 'D') + n(main, 'E'), 193)}.".replace("%", r"\%")),
    ("G.1 sign", f"all {n(main, 'D')} carry the sign"),
    ("G.1 sample D", f"{n(sample, 'D')} of the 80 in the sample"),
    ("G.1 recheck", f"agreed on {sum(e['class_first'] == e['class_recheck'] for e in again)}"),
    ("G.1 attack", f"{sum('class_before_attack' in e for e in E)} of the 273 answers changed: {sum(e.get('class_before_attack') == 'D' and e['class'] == 'C' for e in E)} moved"),
    ("G.1 lack", f"Of the 193 numbers, {len(lack)} lack a file"),
    ("G.1 uniad", f"{sum(bool(count.lacks(e) & uniad) for e in main)} numbers need them, and {len(count.opened(main, uniad))} of these"),
    ("G.1 simlingo", f"is needed by {sum(bool(count.lacks(e) & count.SETS[order[1][0]]) for e in main)}, and TF++'s"),
    ("G.1 tfpp", f"by {sum(bool(count.lacks(e) & count.SETS[order[2][0]]) for e in main)}."),
    ("G.1 three sets", f"{order[2][2]} more of the 193 could be recomputed, and with seven further sets {order[-1][2]}"),
    ("Section 6", f"recompute {A} of the 193 numbers on pages 1 to 9 of 2026-12-30, and {A_drives} of the 169 that rest on drives, {A_drives - len(typed_drives)} if counted strictly"),
    ("checklist", f"recompute {A} of the 193 numbers that pages 1 to 9 printed on 2026-12-30, and {A_drives} of the 169 that rest on drives, {A_drives - len(typed_drives)} if counted strictly"),
]
for label, wanted in paper:
    check(f"paper: {label}", wanted, PAPER)
print("order of release: the first three sets are", [name.split(':')[0] for name, *_ in order[:3]])
print(f"misses: {len(misses)}")
for label, wanted in misses:
    print(" ", label, "|", wanted)
