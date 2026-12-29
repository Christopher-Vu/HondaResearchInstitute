"""D75 (results/h21/d75-log-rival-test-pools): lists and words worked out by hand, the fast scorer against the study's own, and the whole command on
made-up copies of Chris's folders whose files the study's own scripts write. No test pool is read, and no drive of H28 or H29 is opened for a number."""
import importlib.util
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("d75_log_rival_trial", REPO / "results/h21/d75-log-rival-test-pools/trial.py")
trial = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = trial
spec.loader.exec_module(trial)
run, d73, d72, d66, d63 = trial.run, trial.d73, trial.d72, trial.d66, trial.d63
WAY_1, WAY_2 = run.WAYS.values()


# ---------------------------------------------------------------- the log's lists by hand

KINDS = [("a crash", ["1", "2", "3", "4"]), ("a red light", ["3", "4", "5"]), ("off the road", ["5", "6"]), ("x", ["7"])]


def test_the_logs_lists_by_hand():
    """Drives 3 and 4 stay with the crash and 5 with the red light. The mean kinds are (1, 0.5, 0) for 1 to 4, (0, 1, 1) for 5 and (0, 0, 1) for 6, so 5
    and 6 lie 1 apart, 1.5 or more from the rest, and join first. The tree has three groups, so it is cut into two and into three."""
    ids = list("123456")
    kept = run.same_failures(KINDS, ids)
    assert [name for name, _ in kept] == ["a crash", "a red light", "off the road"]  # 7 is not scored, so its kind is empty
    table, separate = run.kinds_table(kept, ids), d72.one_kind_each(kept)
    assert table.tolist() == [[1, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 0], [0, 1, 1], [0, 0, 1]]
    assert separate == [["1", "2", "3", "4"], ["5"], ["6"]]
    nested = run.nested_log(separate, table, ids)
    assert [sorted(group) for group in nested[:2]] == [["1", "2", "3", "4"], ["5", "6"]] and sorted(nested[2:]) == [["5"], ["6"]]
    assert run.whole_groups_only(separate, nested) and not run.whole_groups_only(separate, [["1", "5"]])


def test_kinds_rank_by_size_and_name_after_the_cut():
    kinds = [("a", ["1", "2", "9"]), ("c", ["3", "4"]), ("b", ["1", "4"])]
    assert [name for name, _ in run.same_failures(kinds, list("1234"))] == ["a", "b", "c"]
    assert run.as_printed(kinds, list("1234")) == [[["1", "2"], ["3", "4"], ["1", "4"]]]  # as printed, the places do not move


# ---------------------------------------------------------------- the words

@pytest.mark.parametrize("types, first, second, word", [
    (4, 1, 1, "captions above both ways"), (4, -1, -1, "the log above both ways"), (4, 1, 0, "captions above one way only (way 1)"),
    (4, 0, -1, "the log above one way only (way 2)"), (4, 0, 0, "neither above"), (4, -1, 1, "the ways disagree"), (3, 1, 1, "cannot tell"),
    (4, None, 1, "cannot tell")])
def test_joint_words(types, first, second, word):
    assert run.joint_word(types, {1: first, 2: second}) == word


def by_streams(low: float, high: float, above: int, below: int) -> SimpleNamespace:
    """A board whose streams 0 to 10 give an interval above 0 in `above` cases and below 0 in `below` cases. Stream 0 without a seed is the printed one."""
    ends = [(0.001, 0.05)] * above + [(-0.05, -0.001)] * below + [(-0.05, 0.05)] * (11 - above - below)
    return SimpleNamespace(lead=lambda form, seed=None: np.array([0.0, *np.linspace(*((low, high) if seed is None else ends[seed]), 2000)]))


def test_close_to_the_line_most_streams_decide():
    assert run.row_named(by_streams(0.01, 0.05, 0, 11), None) == (1, None) and run.row_named(by_streams(-0.05, -0.01, 11, 0), None) == (-1, None)
    assert run.row_named(by_streams(0.001, 0.05, 6, 0), None) == (1, 6) and run.row_named(by_streams(0.001, 0.05, 5, 0), None) == (0, 5)
    assert run.row_named(by_streams(-0.05, 0.001, 0, 6), None) == (-1, 6) and run.row_named(by_streams(-0.05, 0.02, 11, 0), None) == (0, None)


def test_support_needs_both_deals_and_fair_counts_for_the_named_row():
    good, bad = {1: d63.ABOVE, 2: d63.ABOVE}, {1: d63.ABOVE, 2: d63.NOT_ABOVE}
    assert not run.too_often(35) and run.too_often(36)  # D66's note
    counts = {WAY_1: (36, 0), WAY_2: (35, 40)}
    assert run.missing_support(1, good, counts) == ["false winners in way 1"]
    assert run.missing_support(-1, bad, counts) == ["the deal of way 2", "false winners in way 2"]
    assert run.missing_support(1, good, {WAY_1: (35, 40), WAY_2: (0, 40)}) == []


# ---------------------------------------------------------------- made-up pools

@pytest.fixture
def few(monkeypatch):
    monkeypatch.setattr(d72, "TRIES", 200)
    monkeypatch.setattr(d73, "JOINS", 20)
    monkeypatch.setattr(run, "TRIES", 12)
    monkeypatch.setattr(d66, "TRIES", 12)


@pytest.mark.parametrize("size", trial.SIZES, ids=lambda size: size.name)
def test_the_fast_scorer_is_the_studys_scorer(size, few):
    """On the real lists, on lists without a signal, and on dealt types, in every draw."""
    made, kinds = trial.made_up(size, trial.lines_of(size)[4], np.random.default_rng(75))
    forms = {name: form for name, form in run.lists_of(made, kinds).forms.items()}
    assert (run.SAME_FAILURES in forms) == (size.name == "TF++")
    with d73.places_kept():
        board = d73.Board(made.bench)
        counts, table = run.Counts(board), board.dealer.table
        lists = [*forms.values(), *run.without_signal(made, forms, 5).values()]
        for runs in (runs for form in lists for runs in form):
            assert np.abs(counts.scores(counts.members(runs), counts.real) - made.bench.row(runs)[run.LOCKED]).max() < 1e-12
        dealt = table.deal(d63.MAIN, 3, np.random.default_rng(1))
        for runs in forms[WAY_2]:
            slow = table.scores(dealt, {"row": table.matrices(runs)})[run.LOCKED, "row"]
            assert [counts.scores(counts.members(runs), counts.units_of(labels))[0] for labels in dealt] == pytest.approx(slow, abs=1e-12)


def test_lists_without_a_signal_keep_their_form(few):
    """D66's random captions, the same groups joined in the nested lists, and one shuffle for all forms of the log."""
    made, kinds = trial.made_up(trial.SIZES[0], trial.lines_of(trial.SIZES[0])[1], np.random.default_rng(7))
    forms = run.lists_of(made, kinds).forms
    empty = run.without_signal(made, forms, 3)
    rng = np.random.default_rng([3, 3])
    d66s = [run.real_pool.fill([len(group) for group in groups], rng.permutation(sorted(made.ids))) for groups in made.captions]
    assert empty[run.PRINTED].captions == empty[WAY_1].captions == d66s
    for before, after in zip(forms.values(), empty.values()):
        assert [[len(group) for group in groups] for groups in before.log] == [[len(group) for group in groups] for groups in after.log]
    for filled, joined, old, tall in zip(d66s, empty[WAY_2].captions, made.captions, forms[WAY_2].captions):
        assert run.whole_groups_only(filled, joined) and [len(group) for group in joined] == [len(group) for group in tall]
        assert [[set(group) <= set(big) for group in filled] for big in joined] == [[set(group) <= set(big) for group in old] for big in tall]
    assert run.whole_groups_only(empty[WAY_1].log[0], empty[WAY_2].log[0])


# ---------------------------------------------------------------- the whole command on made-up folders

@pytest.fixture(scope="module")
def copies(tmp_path_factory):
    tfpp, dev = trial.folders(tmp_path_factory.mktemp("d75"), 4)
    return tfpp, dev, trial.lines_for(tfpp, dev)


@pytest.mark.parametrize("name", ["TF++", "UniAD"])
def test_the_printed_lead_is_the_comparison_tables_own(copies, name, tmp_path):
    """view_score.py wrote the comparison table. On TF++ the captions saw fewer failures, so the log's list is cut to them there."""
    files, log = trial.every_file(*copies[:2])[name], run.log_files(*copies[:2])[name][0]
    made, _ = d73.read_made(name, files)
    trial.script(REPO / "docs/research/experiments/f2d-unpooled/view_score.py", "--manifest", files["manifest"], "--model", "toy", files["routes"],
                 "--restrict", f"toy={files['keep']}", "--gaps", *(f"toy:{unit}" for unit in made.bench.units), "--row", run.ROW, f"toy=runs:{files[run.ROW]}",
                 "--row", run.RIVAL, f"toy={files[run.RIVAL]}", "--row", "B3_infraction", f"toy={log}", "--primary-rival", "B3_infraction", "--label", "toy",
                 "--output", tmp_path / "score.json")
    theirs = json.loads((tmp_path / "score.json").read_text())["rows"][run.ROW]["vs_primary"]["rabm"]
    with d73.places_kept():
        form = run.lists_of(made, run.stored_kinds(log)).forms[run.PRINTED]
        mine = d72.summary(d73.Board(made.bench).lead(form))
    assert [mine["point"], *mine["interval"]] == pytest.approx([theirs["delta"], *theirs["interval"]], abs=1e-12)


def parts(text: str) -> tuple[str, list[str]]:
    """D66's and D73's text, and D75's text for each pool."""
    before, after = text.split("D75: ", 1)
    return before, after.strip().split("\n\n")[1:]


def test_the_command_prints_all_three_parts_and_no_name(copies, few, capsys):
    tfpp, dev, gates = copies
    files = sorted((path, path.stat().st_mtime_ns) for path in tfpp.parent.rglob("*"))
    trial.command(tfpp, dev, gates)
    out = capsys.readouterr().out
    before, pools = parts(out)
    assert before.count("as in the comparison table") == 6 and [text.split(":")[0] for text in pools] == list(gates[0])
    assert files == sorted((path, path.stat().st_mtime_ns) for path in tfpp.parent.rglob("*"))
    assert not re.search(rf"{trial.MARK}|F2D_|\b\d{{8}}\b|\bwet\b|\bdry\b|no_recorded", out, re.IGNORECASE)
    for name, text in zip(gates[0], pools):
        assert "the log's list as stored" in text and f"{name}: the log {gates[1][name]} over behaviour" in text
        assert "not read" not in text and text.count("not shown to be more often") + text.count(", more often than 2.5%") == 6
    assert (run.SAME_FAILURES in pools[1], run.SAME_FAILURES in pools[0]) == (True, False)
    assert "joint word: cannot tell" in pools[2] and "beside way 1" not in pools[2] and "the lead of" not in pools[2]


def test_a_missing_or_broken_file_of_the_log_costs_nothing(copies, few, capsys):
    """The same list comes from a feature file, and the output names the file that did not serve. A pool whose list does not fit stops in D75 only."""
    tfpp, dev, gates = copies
    kept = {path: path.read_text() for path, _ in run.log_files(tfpp, dev).values()}
    wrong = gates[0], {**gates[1], "UniAD": "0.999, +0.999 [0.999, 0.999]"}
    try:
        trial.break_the_log(tfpp, dev)
        trial.command(tfpp, dev, gates)
        _, repaired = parts(capsys.readouterr().out)
        trial.command(tfpp, dev, wrong)
        before, stopped = parts(capsys.readouterr().out)
    finally:
        for path, text in kept.items():
            path.write_text(text)
    assert all("made again from a feature file" in text and "did not serve: " in text for text in repaired)
    assert all(str(path) in text for path, text in zip(kept, repaired)) and trial.MARK not in "".join(repaired)
    assert before.count("as in the comparison table") == 6 and stopped[:2] == repaired[:2]
    assert stopped[2].startswith("UniAD: stopped, D75 prints nothing for this pool. ") and "the record has 0.999" in stopped[2]


@pytest.mark.parametrize("name", ["TF++", "UniAD"])
def test_the_second_program_gives_the_same_leads(copies, name):
    """second.py was written from the plan before run.py was opened, and shares no code with it."""
    spec = importlib.util.spec_from_file_location("d75_second", REPO / "results/h21/d75-log-rival-test-pools/second.py")
    second = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(second)
    files, log = trial.every_file(*copies[:2])[name], run.log_files(*copies[:2])[name][0]
    mine = second.Read({"manifest": files["manifest"], "routes": files["routes"], "keep": files["keep"], "caption": files[run.ROW], "log": log,
                        "texts": files["texts"], "pool": files["pool"], "mapping": files["mapping"]}).leads()
    made, _ = d73.read_made(name, files)
    lists = run.lists_of(made, run.stored_kinds(log))
    with d73.places_kept():
        board = d73.Board(made.bench)
        theirs = {key: d72.summary(board.lead(form)) for key, form in lists.forms.items()}
    pairs = {"printed": run.PRINTED, "way 1": WAY_1, "way 2": WAY_2} | ({"same failures": run.SAME_FAILURES} if name == "TF++" else {})
    assert set(theirs) == set(pairs.values()) and ("same failures" in mine) == (name == "TF++")
    for key, their in pairs.items():
        assert np.allclose(mine[key], (theirs[their]["point"], *theirs[their]["interval"]), rtol=0, atol=1e-9), key


def test_the_logs_last_cut_shows_each_of_its_groups_also_with_four():
    """The second reader's note: behaviour's recipe has no cut into four, and without it two of the four groups would never stand alone."""
    ids, separate = list("12345678"), [["1", "2"], ["3", "4"], ["5", "6"], ["7", "8"]]
    table = np.repeat(np.array([[1, 0, 0, 0], [1, 1, 0, 0], [0, 0, 1, 0], [0, 0, 1, 1]], float), 2, axis=0)
    nested = [sorted(group) for group in run.nested_log(separate, table, ids)]
    assert all(group in nested for group in separate) and ["1", "2", "3", "4"] in nested and len(nested) == 6


def test_a_list_with_a_fault_that_the_gate_misses_does_not_serve():
    """Second reader: with an empty group, a drive named twice, a route from elsewhere or a drive left out, the leads can still agree to three decimals."""
    known, scored = set("123456789"), list("123456")
    assert run.fault_of(KINDS, known, scored) is None  # 7 fails too and is not scored, as on TF++
    faults = [run.fault_of([*KINDS, more], known, scored) for more in (("y", []), ("y", ["1", "1"]), ("y", ["0"]), ("x", ["1"]))] + [run.fault_of(KINDS, known, [*scored, "8"])]
    assert ["empty" in faults[0], "twice" in faults[1], "does not have" in faults[2], "one name" in faults[3], "leaves out" in faults[4]] == [True] * 5
    board = SimpleNamespace()
    made, lists = SimpleNamespace(ids=scored), {"stored": KINDS[1:], "features": KINDS}
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(run, "gate_line", lambda *_: "a line")
        patched.setattr(d73, "opened", lambda path, reader: lists[path])
        kinds, how, reasons = run.log_kinds(board, made, [("stored", None, "as stored"), ("features", None, "made again")], "a line", known)
    assert (kinds, how) == (KINDS, "made again") and reasons == ["stored leaves out scored failing drives"]


def test_a_stop_names_a_file(copies, few, capsys):
    """Second reader: errors that no reader catches, one in each part. Each part names the pool's files and gives nothing of the message."""
    tfpp, dev, gates = copies
    files, log = trial.every_file(tfpp, dev)["UniAD"], run.log_files(tfpp, dev)["UniAD"][0]
    kept = {path: path.read_text() for path in (files["manifest"], files["texts"], log)}
    try:
        files["manifest"].write_text(kept[files["manifest"]].replace('"practice_gaps"', f'"{trial.MARK}"'))
        trial.command(tfpp, dev, gates)
        first = capsys.readouterr().out
        files["manifest"].write_text(kept[files["manifest"]])
        found = json.loads(kept[files["texts"]])
        for description in found["e"]["captions"]:
            description |= {"scene": "", "reason": "", "mode": ""}
        files["texts"].write_text(json.dumps(found))
        log.write_text("[" * 100_000)  # too deep for Python's reader
        trial.command(tfpp, dev, gates)
        second = capsys.readouterr().out
    finally:
        for path, text in kept.items():
            path.write_text(text)
    assert "UniAD: stopped, no check is printed. KeyError" in first and str(files["manifest"]) in first and str(files["routes"]) in first
    assert f"check 3: the descriptions in {files['texts']} share no words" in second and f"did not serve: {log} is missing or does not have the shape" in second
    assert "made again from a feature file" in second and trial.MARK not in first + second


def test_one_run_names_every_file_that_is_not_there(tmp_path, capsys):
    d73.main(tmp_path / "tfpp", tmp_path / "dev")
    out = capsys.readouterr().out
    files = trial.every_file(tmp_path / "tfpp", tmp_path / "dev").values(), run.log_files(tmp_path / "tfpp", tmp_path / "dev").values()
    wanted = {path for pool in files[0] for path in d66.paths_of(pool) if path.startswith(str(tmp_path))} | {str(path) for path, _ in files[1]}
    assert len(wanted) == 8 + 8 + 9 and [path for path in wanted if path not in out] == []


def test_a_fault_in_d75_takes_nothing_from_the_text_above(copies, few, capsys, monkeypatch):
    tfpp, dev, gates = copies

    def crash(*_):
        raise ValueError(trial.MARK)
    monkeypatch.setattr(run, "main", crash)
    trial.command(tfpp, dev, gates)
    before, after = capsys.readouterr().out.split("D75: ")
    assert before.count("as in the comparison table") == 6 and after.startswith("stopped. ValueError, its message is withheld") and trial.MARK not in after


def test_the_records_of_the_log_are_the_comparison_tables():
    table = (REPO / "docs/research/comparison-table.md").read_text().replace("\N{MINUS SIGN}", "-")
    lines = [line for _, line in run.log_files(REPO, REPO).values()]
    assert all(line.split(", ", 1)[1] in table for line in lines) and all(line[:5] in table for line in lines[:2])
    assert '"id": "B3-infraction", "score": 0.044' in (REPO / "dashboard/src/data/final-read.json").read_text() and lines[2].startswith("0.044")
