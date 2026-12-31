"""D80 (results/h21/d80-what-a-stranger-can-recompute): every number of the list has one class, the report's tables follow from the classes, and a few entries are
recomputed here from committed files."""
import importlib.util
import json
from collections import Counter, defaultdict
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
STUDY = REPO / "results/h21/d80-what-a-stranger-can-recompute"
spec = importlib.util.spec_from_file_location("d80_count", STUDY / "count.py")
count = importlib.util.module_from_spec(spec)
spec.loader.exec_module(count)

ENTRIES = count.entries()
BY_ID = {one["id"]: one for one in ENTRIES}
read = lambda path: json.loads((REPO / path).read_text())
groups = lambda path: {axis["name"]: set(axis["rollouts"]) for axis in read(path)["axes"]}


def test_every_number_of_the_list_has_one_class():
    listed = [json.loads(line)["id"] for line in (REPO / "docs/research/experiments/d80-what-a-stranger-can-recompute/numbers.jsonl").read_text().splitlines()]
    assert [one["id"] for one in ENTRIES] == listed and len(BY_ID) == 273
    assert Counter(one["part"] for one in ENTRIES) == {"main": 193, "appendix sample": 80}
    assert all(one["class"] in count.CLASSES and one["class_first"] in count.CLASSES for one in ENTRIES)


def test_what_is_below_a_names_what_is_missing():
    assert [one["id"] for one in ENTRIES if one["class"] in "BCDE" and one["rests_on"] == "drives" and not one.get("missing_input")] == []
    assert all(one.get("class_without_program") for one in ENTRIES if one["class"] == "A-not-run")
    assert all(one["class"] == one["class_first"] or one.get("settled") for one in ENTRIES)


def test_the_tables_of_the_report_follow_from_the_classes(capsys):
    count.main()
    printed = set(capsys.readouterr().out.splitlines())
    lines = (STUDY / "report.md").read_text().splitlines()
    rows = [line for line in lines if line.startswith("| ") and line.count("|") == len(count.CLASSES) + 3 and line.split("|")[2].strip().isdigit()]
    assert len(rows) == 17 and [row for row in rows if row not in printed] == []


def test_the_table_of_missing_files_follows_from_the_classes():
    main, sample = ([one for one in ENTRIES if one["part"] == part] for part in ("main", "appendix sample"))
    named = lambda some, files: sum(bool(count.lacks(one) & files) for one in some)
    wanted = [[name, f"{named(main, count.SETS[name])}, {named(sample, count.SETS[name])}", str(len(count.opened(main, count.SETS[name]))), str(more)] for name, more, _ in count.release_order(main)]
    rows = [[cell.strip() for cell in line.split("|")[1:5]] for line in (STUDY / "report.md").read_text().splitlines() if line.startswith("| ")]
    assert [row for row in rows if row[0] in count.SETS] == wanted


def test_the_headline_sentences_follow_from_the_classes():
    report = (STUDY / "report.md").read_text()
    main, sample = ([one for one in ENTRIES if one["part"] == part] for part in ("main", "appendix sample"))
    a_or_b = sum(one["class"] in "AB" for one in sample)
    assert count.share(a_or_b, len(sample)) in report
    assert f"{sum(one['class'] == 'A' for one in main)} of the 193" in report
    again = [one for one in ENTRIES if "class_recheck" in one]
    assert len(again) == 40 and f"{sum(one['class_first'] == one['class_recheck'] for one in again)} of 40" in report


def test_a_release_opens_only_what_lacks_nothing_else():
    one = lambda *missing: {"missing_input": [{"kind": kind, "pool": pool} for kind, pool in missing]}
    routes, lists, stored = ("outcomes by route", "UniAD test pool"), ("groups of a row", "UniAD test pool"), ("stored output", "UniAD test pool")
    some = [one(routes), one(routes, lists), one(routes, stored), one(lists, ("descriptions", "TF++ repeat (H29)")), one()]
    assert count.opened(some, {routes}) == [some[0], some[2]]
    assert count.release_order(some)[0][1:] == (3, 3) and count.release_order(some)[-1][2] == 4


def failing_dev():
    scored = set((REPO / "results/h21/reaudit-20261122-050757-21391/all-ids.txt").read_text().split())
    return len(scored), len(set().union(*groups("results/h21/j103/axes/b3_infraction.json").values()) & scored)


def largest_ten_types():
    pairs = defaultdict(set)
    for route in read("configs/rollout/f2d-test-simlingo.manifest.json"):
        for gap in route["practice_gaps"] if route["role"] == "pilot_slice" else ():
            pairs[gap].add(route["base_id"].split("-s")[0])
    return sum(sorted(map(len, pairs.values()))[-10:])


def share_of(lane: str, arm: str):
    found = read(f"results/closed-loop/score-{lane}.json")["arms"][arm]
    return f"{found['failures'] / found['valid']:.1%}"


scored_routes = lambda: sum(part[1] for by_type in read("results/h21/rescore-final/simlingo/score.json")["units_rule"]["simlingo"]["counts"].values() for part in totals(by_type))
totals = lambda by_type: [(by_type["fail_slice"], by_type["slice"]), (by_type["fail_twin"], by_type["twin"])]


@pytest.mark.parametrize("wanted, name, recompute", [
    ("A", "M003", lambda: failing_dev()[0]),
    ("A", "M004", lambda: failing_dev()[1]),
    ("A", "M006", lambda: len(set().union(*groups("results/h21/rescore-final/simlingo/b3_infraction.json").values()))),
    ("A", "M180", largest_ten_types),
    ("A", "A008", lambda: len({json.loads(line)["id"] for line in (REPO / "results/h27/routes.jsonl").read_text().splitlines()})),
    ("B", "M005", lambda: f"{scored_routes():,}"),
    ("B", "M157", lambda: len(set((REPO / "results/closed-loop/eval/targeted-T.txt").read_text().split()))),
    ("B", "M163", lambda: share_of("T", "A0")),
    ("B", "M171", lambda: share_of("P", "A1")),
])
def test_an_entry_is_recomputed_from_committed_files(wanted, name, recompute):
    assert BY_ID[name]["class"] == wanted and str(recompute()) == BY_ID[name]["values"][0]


def test_the_one_f_differs_in_the_public_files_too():
    stored = [read("docs/research/experiments/h27-fresh-seeds/in-sample-reference.json")["pools"][seed]["ratios"]["m23"] for seed in ("s24", "s25", "s26")]
    assert BY_ID["M147"]["class"] == "F" and [f"{one:.2f}" for one in stored] == ["1.09", "1.01", "1.04"]
