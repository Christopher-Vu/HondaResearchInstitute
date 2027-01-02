"""D80: every count of report.md from classes.jsonl. python results/h21/d80-what-a-stranger-can-recompute/count.py"""
import json
from collections import Counter
from pathlib import Path

from scipy.stats import binomtest

CLASSES = ("A", "A-not-run", "B", "C", "D", "E", "F")
ABSTRACT = ("M013", "M015", "M047", "M048", "M059", "M066", "M073")
KEPT_DRIVES = ("outcomes by route", "TF++ test pool, which drives were kept")
# The files that one release would hold. An entry is "opened" if all that it lacks is out, a judgement and not a test. A stored output alone never gives an A.
SETS = {
    "UniAD test pool: outcomes by route and the rows' groups": {("outcomes by route", "UniAD test pool"), ("groups of a row", "UniAD test pool")},
    "TF++ test pool: outcomes by route, the list of kept drives and the rows' groups":
        {("outcomes by route", "TF++ test pool"), KEPT_DRIVES, ("groups of a row", "TF++ test pool")},
    "SimLingo test pool: names of the drives without a result, the rows' groups": {("outcomes by route", "SimLingo test pool"), ("groups of a row", "SimLingo test pool")},
    "SimLingo repeat (seeds 27 to 31): names of the drives without a result, the rows' groups that are not public":
        {("outcomes by route", "SimLingo repeat (seeds 27 to 31)"), ("groups of a row", "SimLingo repeat (seeds 27 to 31)")},
    "SimLingo repeat (seeds 27 to 31): activations and the captions' descriptions":
        {("activations", "SimLingo repeat (seeds 27 to 31)"), ("descriptions", "SimLingo repeat (seeds 27 to 31)")},
    "TF++ repeat (H29): outcomes by route and the rows' groups": {("outcomes by route", "TF++ repeat (H29)"), ("groups of a row", "TF++ repeat (H29)")},
    "TF++ repeat (H29): the captions' descriptions": {("descriptions", "TF++ repeat (H29)")},
    "Closed loop, TF++: result of each test drive": {("outcomes by route", "closed loop, TF++ test drives")},
    "Closed loop, PlanT: result of each test drive": {("outcomes by route", "closed loop, PlanT test drives")},
    "Closed loop: discovery drives and their groups": {("outcomes by route", "closed loop, discovery drives"), ("groups of a row", "closed loop, discovery drives")},
}


def entries() -> list[dict]:
    return [json.loads(line) for line in Path(__file__).with_name("classes.jsonl").read_text().splitlines()]


def by_class(some: list[dict], field: str = "class") -> list[int]:
    found = Counter(one.get(field, one["class"]) for one in some)
    return [found[name] for name in CLASSES]


def marked(some: list[dict], name: str, words: str) -> list[dict]:
    return [one for one in some if one["class"] == name and any(words in mark for mark in one.get("marks", []))]


def lacks(one: dict) -> set[tuple]:
    return {(m["kind"], m["pool"]) for m in one.get("missing_input", []) if m["kind"] != "stored output"}


def opened(some: list[dict], out: set[tuple]) -> list[dict]:
    return [one for one in some if lacks(one) and lacks(one) <= out]


def release_order(some: list[dict]) -> list[tuple[str, int, int]]:
    """Always the set that opens the most further entries, given those before it. The names decide ties."""
    out, left, order = set(), dict(SETS), []
    while left:
        name = min(left, key=lambda n: (-len(opened(some, out | left[n])), n))
        before, out = len(opened(some, out)), out | left.pop(name)
        order.append((name, len(opened(some, out)) - before, len(opened(some, out))))
    return order


def shares(some: list[dict]) -> str:
    return " | ".join(f"{int(100 * one / len(some) + 0.5)}%" for one in by_class(some))


def table(title: str, rows: list[tuple[str, list[dict]]], field: str = "class") -> None:
    print(f"\n{title}\n| | entries | " + " | ".join(CLASSES) + " |\n|---|" + "---|" * (len(CLASSES) + 1))
    for name, some in rows:
        print(f"| {name} | {len(some)} | " + " | ".join(map(str, by_class(some, field))) + " |")


def share(hits: int, of: int) -> str:
    low, high = binomtest(hits, of).proportion_ci(0.95, "exact")
    return f"{hits} of {of}, {hits / of:.1%}, exact 95% interval {low:.1%} to {high:.1%}"


def main() -> None:
    every = entries()
    main_part, sample = ([one for one in every if one["part"] == part] for part in ("main", "appendix sample"))
    drives = [one for one in main_part if one["rests_on"] == "drives"]
    table("Settled", [("main part", main_part), ("of these, resting on drives", drives), ("appendix sample", sample), ("sample, resting on drives", [one for one in sample if one["rests_on"] == "drives"])])
    table("Before settling", [("main part", main_part), ("appendix sample", sample)], "class_first")
    table("Before the second attack", [("before: main part", main_part), ("before: resting on drives", drives), ("before: appendix sample", sample)], "class_before_attack")
    print("moved by the second attack:", ", ".join(f"{one['id']} {one['class_before_attack']} to {one['class']}" for one in every if "class_before_attack" in one))
    print(f"\n| Main part, found ({len(main_part)}) | {shares(main_part)} |\n| Drives only, found ({len(drives)}) | {shares(drives)} |\n| Sample, found ({len(sample)}) | {shares(sample)} |")
    for name, some in (("main part", main_part), ("resting on drives", drives), ("sample", sample)):
        given, read = len(marked(some, "A", "groups given")), len(marked(some, "A", "failing drives read"))
        print(f"class A in the {name}: groups given {given}, failing drives read from stored groups {read}, neither {by_class(some)[0] - given - read}")
    typed = [len(marked(some, "A", "scored types from")) for some in (main_part, drives, sample)]
    print(f"class A whose list of scored types comes from stored totals or the route plan: main part {typed[0]}, resting on drives {typed[1]} (without them {by_class(drives)[0] - typed[1]}), sample {typed[2]}")
    print("class A on drives without any mark:", [one["id"] for one in drives if one["class"] == "A" and not one.get("marks")])
    prose = [len(marked(some, "C", "stands only in Markdown")) for some in (main_part, drives, sample)]
    print(f"class C that starts from a score or total in Markdown: main part {prose[0]}, resting on drives {prose[1]}, sample {prose[2]}; if these were D, the main part would have C {by_class(main_part)[3] - prose[0]} and D {by_class(main_part)[4] + prose[0]}")
    a_or_b = [sum(by_class(some)[n] for n in (0, 2)) for some in (main_part, sample)]
    print(f"A plus B: main part {a_or_b[0]} of {len(main_part)}; sample {share(a_or_b[1], len(sample))}; A alone in the sample {share(by_class(sample)[0], len(sample))}")
    table("Main part by finding", [(name, [one for one in main_part if one["finding"] == name]) for name in dict.fromkeys(one["finding"] for one in main_part)])
    table("Main part by table and figure", [(name, [one for one in main_part if one["place"].startswith(name)]) for name in ("Table 1", "Table 2", "Table 3", "Table 4", "Figure 1", "Section")])
    print("\nAbstract:", ", ".join(f"{one['id']} {one['class']}" for one in every if one["id"] in ABSTRACT))
    in_one_file = [one for one in main_part if one["class"] == "D" and "docs/research/comparison-table.md" in one["source"]]
    print(f"class D of the main part that comes from docs/research/comparison-table.md: {len(in_one_file)}")
    print("class D of the main part that names a stored score file:", sum(one["class"] == "D" and any(m["kind"] == "stored output" for m in one.get("missing_input", [])) for one in main_part))
    print("steps:", Counter(one["step"] for one in every), "needed the source comment:", [one["id"] for one in every if "needed the source comment" in one.get("marks", [])])
    print("not A:", ", ".join(f"{name} {[one['id'] for one in every if one['class'] == name]}" for name in ("A-not-run", "E", "F")))

    again = [one for one in every if "class_recheck" in one]
    print(f"\nrecheck: {sum(one['class_first'] == one['class_recheck'] for one in again)} of {len(again)} agree; pairs", Counter((one["class_first"], one["class_recheck"]) for one in again))
    print(f"same missing kinds and pools: {sum(one['missing_agrees'] for one in again)} of {len(again)}")

    print("\nMissing files, all entries below A\n| kind | pool | main part | sample | the only thing missing (both parts) |\n|---|---|---|---|---|")
    items = Counter(item for one in every for item in lacks(one))
    for item, _ in items.most_common():
        print(f"| {item[0]} | {item[1]} | " + " | ".join(str(sum(item in lacks(one) for one in some)) for some in (main_part, sample)) + f" | {sum(lacks(one) == {item} for one in every)} |")
    test_pools = {item for item in items if "test pool" in item[1]}
    print(f"name routes or groups of one of the three test pools: main part {sum(bool(lacks(one) & test_pools) for one in main_part)}, sample {sum(bool(lacks(one) & test_pools) for one in sample)}")
    names = {("outcomes by route", "SimLingo test pool"), ("outcomes by route", "SimLingo repeat (seeds 27 to 31)")}
    print("opened by the names of SimLingo's drives without a result alone:", [one["id"] for one in opened(every, names)])
    whole = next(name for name, files in SETS.items() if KEPT_DRIVES in files)
    without = SETS | {whole: SETS[whole] - {KEPT_DRIVES}}
    everything = lambda sets: set().union(*sets.values())
    print(f"the TF++ set without the list of kept drives: alone {len(opened(main_part, without[whole]))}; all sets then open {len(opened(main_part, everything(without)))} of the main part, against {len(opened(main_part, everything(SETS)))} with it; entries that need the list: main part {sum(KEPT_DRIVES in lacks(one) for one in main_part)}, sample {sum(KEPT_DRIVES in lacks(one) for one in sample)}")
    for name, some in (("main part", main_part), ("both parts", every)):
        print(f"\nOrder of release, {name}: set, entries that it opens given the sets before, entries open in all")
        for n, (what, more, all_) in enumerate(release_order(some), 1):
            alone = sum(bool(lacks(one) & SETS[what]) for one in some)
            print(f"{n}. {what}: {more}, {all_} (named by {alone}; opened if released alone {len(opened(some, SETS[what]))})")
    print("stay closed whatever is released:", [one["id"] for one in every if lacks(one) and not lacks(one) <= set().union(*SETS.values())])


if __name__ == "__main__":
    main()
