"""D80 (results/h21/d80-what-a-stranger-can-recompute): every number of the list has one class, the report's tables follow from the classes, and a few entries are
recomputed here from committed files."""
import importlib.util
import json
import re
import subprocess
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
    assert len(rows) == 23 and [row for row in rows if row not in printed] == []


def test_the_shares_beside_the_guesses_follow_from_the_classes(capsys):
    count.main()
    printed = capsys.readouterr().out.splitlines()
    found = [line for line in (STUDY / "report.md").read_text().splitlines() if ", found (" in line]
    assert len(found) == 3 and all(line in printed for line in found)


def test_the_second_attack_changed_only_what_the_report_lists():
    moved = {one["id"]: (one["class_before_attack"], one["class"]) for one in ENTRIES if "class_before_attack" in one}
    ratios = {f"M{n}" for n in (110, 113, 117, 121, 125, 129, 133, 137, *range(139, 147), 153)}
    assert moved == {name: ("D", "C") for name in ratios} | {"M185": ("A", "A-not-run")}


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


def failing_pairs_of_the_test_pool():
    admits = lambda c: c["fail_slice"] >= 5 and c["fail_slice"] / c["slice"] >= 1.5 * c["fail_twin"] / c["twin"]
    units = {gap for gap, c in read("results/h21/rescore-final/simlingo/score.json")["units_rule"]["simlingo"]["counts"].items() if gap != "F2D_Wall" and admits(c)}
    failing = set().union(*groups("results/h21/rescore-final/simlingo/b3_infraction.json").values())
    routes = [route for route in read("configs/rollout/f2d-test-simlingo.manifest.json") if route["id"] in failing and units & set(route["practice_gaps"])]
    return len({route["base_id"].split("-s")[0] for route in routes})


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
    ("A", "M044", failing_pairs_of_the_test_pool),
    ("A", "M180", largest_ten_types),
    ("A", "A008", lambda: len({json.loads(line)["id"] for line in (REPO / "results/h27/routes.jsonl").read_text().splitlines()})),
    ("B", "M005", lambda: f"{scored_routes():,}"),
    ("B", "M157", lambda: len(set((REPO / "results/closed-loop/eval/targeted-T.txt").read_text().split()))),
    ("B", "M163", lambda: share_of("T", "A0")),
    ("B", "M171", lambda: share_of("P", "A1")),
])
def test_an_entry_is_recomputed_from_committed_files(wanted, name, recompute):
    assert BY_ID[name]["class"] == wanted and str(recompute()) == BY_ID[name]["values"][0]


def test_the_ratios_moved_to_c_stand_in_an_output_file():
    rows = {row["id"]: row for row in read("dashboard/src/data/transfer.json")["rows"]}
    names = {"M110": "caption", "M113": "query-mean", "M117": "img-mean", "M121": "m23", "M125": "m40", "M129": "B3-infraction", "M133": "B7-pool", "M137": "B3-behaviour"}
    fits = lambda value, name, unit=1: abs(value * unit - float(BY_ID[name]["values"][0].strip("%"))) <= (0.5 if unit == 100 else 0.005) + 1e-9
    assert [name for name, row in names.items() if not fits(rows[row]["uniadRatio"], name)] == [] and fits(rows["B3-behaviour"]["simlingoRatio"], "M153")
    kept = ("img-mean", "query-mean", "caption", "B3-behaviour", "B7-pool", "m40", "m23", "B3-infraction")
    assert [f"M{n}" for n, row in enumerate(kept, 139) if not fits(rows[row]["uniadRatio"] / rows[row]["simlingoRatio"], f"M{n}", 100 if n == 146 else 1)] == []


def test_the_smallest_share_of_m185_needs_all_forty_cells():
    cells = [cell["no_lead"][2]["yes"] for form in read("results/h21/d77-scatter-of-leads/results.json")["price"]["cells"].values() for cell in form.values()]
    assert len(cells) == 40 and min(cells) == 253


def test_wall_fails_on_every_route_of_tfpps_test_pool():
    wall = {route["id"][3:].lstrip("0") for route in read("configs/rollout/f2d-test-simlingo.manifest.json") if "F2D_Wall" in route["practice_gaps"]}
    counts = [part[name] for part in (read(f"results/closed-loop/r2/{file}.json")["per_route"] for file in ("power-early-30", "power-test-failing")) for name in wall & set(part)]
    assert len(wall) == len(counts) and (sum(one["failed"] for one in counts), sum(one["scored"] for one in counts)) == (30, 30)


def test_the_one_f_differs_in_the_public_files_too():
    stored = [read("docs/research/experiments/h27-fresh-seeds/in-sample-reference.json")["pools"][seed]["ratios"]["m23"] for seed in ("s24", "s25", "s26")]
    assert BY_ID["M147"]["class"] == "F" and [f"{one:.2f}" for one in stored] == ["1.09", "1.01", "1.04"]


PLACES = {"sec:setup": "Section 3", "tab:models": "Table 1", "fig:forest": "Figure 1", "tab:false": "Table 3", "sec:captions": "Section 4.2", "tab:uniad": "Table 4", "sec:discussion": "Section 6"}
MARKED = (REPO / "docs/mock-paper/neurips/main.tex").read_text().split(r"\label{app:recompute}")[1].split(r"\label{tab:marked}")
MARKED_ROWS = re.findall(r"^% ((?:M\d{3} ?)+).*\n\w+~\\ref\{([\w:]+)\}[^&]*&[^&]*& (\d+) &[^&]*& ([^&]*) &", MARKED[1].split(r"\end{tabular}")[0], re.M)
numbers_in = lambda text: {one.lstrip("+") for one in re.findall(r"(?<![\w.-])[+-]?\d+(?:\.\d+)?(?![\w-])", re.sub(r"(?<=\d),(?=\d{3})", "", text.replace("−", "-")))}


def test_the_papers_table_of_marked_numbers_counts_as_the_classes_do():
    counts = Counter()
    for names, label, printed, _ in MARKED_ROWS:
        assert len(names.split()) == int(printed) and all(BY_ID[name]["place"].startswith(PLACES[label]) for name in names.split())
        counts[PLACES[label]] += int(printed)
    marked = [name for names, *_ in MARKED_ROWS for name in names.split()]
    in_prose = [one for one in ENTRIES if one["part"] == "main" and one["class"] == "D"]
    assert len(marked) == 61 and set(marked) == {one["id"] for one in in_prose}
    assert counts == Counter(next(place for place in PLACES.values() if one["place"].startswith(place)) for one in in_prose)


def lines_named(cell, commit):
    """The text of the lines that a cell of the paper's table names, as they stood in that commit."""
    lines, _, other = cell.partition(r" of \code{")
    file = other.rstrip("}") or "docs/research/comparison-table.md"
    text = subprocess.run(["git", "-C", REPO, "show", f"{commit}:{file}"], check=True, capture_output=True, text=True).stdout.splitlines()
    spans = [(int(first), int(last or first)) for first, last in re.findall(r"(\d+)(?: to (\d+))?", lines)]
    return "\n".join(text[number - 1] for first, last in spans for number in range(first, last + 1))


def test_the_lines_named_in_the_papers_table_state_the_marked_numbers():
    """A number that is a sum has its terms there, by the entry's field `how`; `none` and `two` are words and are not looked for."""
    commit = re.search(r"Lines: in commit \\code\{(\w+)\}", MARKED[0]).group(1)
    if subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True).returncode:
        pytest.skip("this clone does not hold the commit that the table names")
    types = {"F2D_PedestriansOnRoad", "F2D_RightConstruction"}
    planned = {route["pair"] for route in read("configs/rollout/f2d-test-simlingo.manifest.json") if types & set(route["practice_gaps"])}
    is_sum = lambda one: re.search(r"\d.*( \+ | - | plus )", one["how"])
    printed = lambda some: numbers_in(" ".join(value for one in some for value in one["values"]))
    for names, _, _, cell in MARKED_ROWS:
        entries = [BY_ID[name] for name in names.split()]
        stated = numbers_in(lines_named(cell, commit)) | ({str(len(planned))} if cell.endswith("P") else set())
        worked_out = printed(filter(is_sum, entries))
        for one in entries:
            wanted = numbers_in(one["how"]) - worked_out if is_sum(one) else printed([one])
            assert wanted <= stated and (wanted or one["values"] == ["none"]), (one["id"], wanted - stated)
