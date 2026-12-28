"""D64 (results/h21/d64-object-words): the word cut on made-up sentences and against the plan's counts, the random cut, the scorer, the likeness and the
reading, and the command for a private pool: run to its end and into a crash on made-up drives, it may print no type, route, group name or word."""
import importlib.util
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

RUN = Path(__file__).resolve().parents[1] / "results/h21/d64-object-words/run.py"
spec = importlib.util.spec_from_file_location("d64_object_words_run", RUN)
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
views, d63 = run.views, run.d63

has_h28 = pytest.mark.skipif(not (run.STORED / "mapping.json").exists() or not (run.d62.POOLS["s27_31"]["res"] / "routes.jsonl").exists(),
                             reason="H28's descriptions or drives are not on this machine")


def text(scene: str) -> list:
    return run.words({"scene": scene, "reason": "", "mode": ""})


def split(scene: str, listed=run.STRICT, never=frozenset()) -> tuple[str, str]:
    found = text(scene)
    masks = run.taken(found, listed, never)
    return tuple(" ".join(w.text for w, taken in zip(found, masks) if taken == want) for want in (True, False))


# ---------------------------------------------------------------- the cut

def test_the_word_table_is_read_whole():
    table = run.word_table()
    assert {family: len(listed) for family, listed in table.items()} == {
        "names": 42, "animals": 33, "people": 19, "road site": 14, "props": 51, "blockers": 10, "vehicles": 37, "giveaways": 9}
    assert "scooter" in table["vehicles"] and not run.NEVER_BEFORE_THE_NOUN & {w for listed in table.values() for w in listed}


@pytest.mark.parametrize("word", ["box", "boxes", "buses", "lorries", "cyclists", "deer", "walking", "workers", "cones", "zone", "children", "trolleys"])
def test_plurals_are_listed(word):
    assert text(word)[0].stem in run.STRICT


@pytest.mark.parametrize("word", ["road", "lane", "oncoming", "lead", "traffic", "stopped", "swerved", "night", "boxed"])
def test_road_and_driving_words_are_not_listed(word):
    assert text(word)[0].stem not in run.STRICT or word == "boxed"


def test_up_to_two_words_before_a_listed_word_go_with_it():
    assert split("two very large brown deer cross here") == ("large brown deer", "two very cross here")
    assert split("wet road, deer cross") == ("deer", "wet road cross")  # a punctuation mark stops it
    assert split("dark and deer cross") == ("deer", "dark and cross")  # and so does a function word
    assert split("wet oncoming car ahead") == ("wet oncoming car", "ahead")


def test_the_lenient_cut_keeps_vehicles_and_traffic_words():
    lenient = lambda s: split(s, run.LENIENT, run.NEVER_BEFORE_THE_NOUN)  # noqa: E731
    assert lenient("wet oncoming car ahead") == ("", "wet oncoming car ahead")
    assert lenient("huge stopped trailer ahead") == ("huge trailer", "stopped ahead")  # the word before a kept word is still looked at


def test_a_field_does_not_run_into_the_next():
    found = run.words({"scene": "a wet bend", "reason": "deer", "mode": "late"})
    assert [w.text for w, taken in zip(found, run.taken(found, run.STRICT)) if taken] == ["deer"]


def test_the_clause_cut_drops_whole_stretches():
    found = text("the road bends left and a deer stands there, so it swerved but recovered")
    assert " ".join(w.text for w, dropped in zip(found, run.in_a_listed_clause(found)) if not dropped) == "the road bends left so it swerved recovered"


def test_a_wrong_cut_stops_the_run():
    texts = run.five_texts([text("a large deer on a wet road"), text("cones block the lane and it stops")])
    run.check_cut(texts)
    for name, broken in ((run.REST, ["a", "deer"]), (run.OBJECT, []), (run.TRAFFIC, ["deer"])):
        with pytest.raises(run.GateFailed) as stopped:
            run.check_cut(texts | {name: [broken, texts[name][1]]})
        assert "deer" not in str(stopped.value)


@has_h28
@pytest.mark.parametrize("letter, count, want, empty", [("f", 315, (87.3, 14.0, 73.3, 81.4, 23.2), 9), ("g", 188, (86.9, 14.1, 72.8, 80.9, 23.1), None),
                                                        ("h", 127, (87.8, 13.7, 74.1, 82.2, 23.3), None)])
def test_the_cut_gives_the_plans_word_counts(letter, count, want, empty):
    items = json.loads((run.STORED / f"groups-{letter}.json").read_text())[letter]["captions"]
    texts = run.five_texts([run.words(item) for item in items])
    assert len(items) == count
    assert [np.mean([len(t) for t in texts[name]]) for name in run.TEXTS] == pytest.approx(want, abs=0.06)
    assert empty in (None, sum(not t for t in texts[run.CLAUSE]))


@has_h28
def test_the_plans_share_of_new_words_between_the_two_seed_sets():
    early, late = ([run.words(item) for item in json.loads((run.STORED / f"groups-{n}.json").read_text())[n]["captions"]] for n in "gh")
    stems = [{w.stem for t in side for w in t} for side in (early, late)]
    assert run.new_word_share(late, stems[0]) == pytest.approx(0.017, abs=0.0005)
    assert run.new_word_share(early, stems[1]) == pytest.approx(0.026, abs=0.0005)
    assert len(run.known_stems(run.STORED)) == 960


# ---------------------------------------------------------------- made-up drives; every name, route and word that must stay private starts with "qz"

TYPES = [f"F2D_QzType{c}" for c in "ABCDEF"]
OBJECTS = ["giraffe", "kiosk", "scooters", "cones", "ambulance", "mural"]
SECRET = re.compile(r"qz|F2D_|giraffe|kiosk|scooter|ambulance|mural", re.I)


def made_up_drives(rng) -> tuple[list[dict], list[dict]]:
    manifest, outcomes = [], []
    for t, kind in enumerate(TYPES):
        for p in range(6):
            fails = rng.choice([0.3, 0.6, 0.9])
            for seed in range(3):
                for unseen in (True, False):
                    route = f"qzroute{t}{p}{seed}{int(unseen)}"
                    manifest.append({"id": route, "pair": f"qzpair-{t * 6 + p}-s{seed}", "role": "pilot_slice" if unseen else "pilot_neighbourhood",
                                     "practice_gaps": [kind] if unseen else [], "neighbourhood_of": [] if unseen else [kind]})
                    outcomes.append({"id": route, "success": bool(rng.random() > (fails if unseen else 0.35))})
    return manifest, outcomes


def made_up_text(entry: dict, rng) -> dict:
    kind, pair = TYPES.index((entry["practice_gaps"] or entry["neighbourhood_of"])[0]), int(entry["pair"].split("-")[1])
    road = f"qzroad{'abcdefghijklmnopqrstuvwxyzabcdefghijkl'[pair]} qzroad{'mnopqr'[kind]}" + "".join(f" qzword{c}" for c in rng.choice(list("abcdefgh"), 4))
    thing = f"a qzlarge {OBJECTS[kind]} ahead" if entry["practice_gaps"] else "qzclear ahead"
    return {"scene": f"{road}, {thing}", "reason": f"it qzdid{rng.choice(list('xyz'))} there", "mode": f"qzmode {OBJECTS[kind] if entry['practice_gaps'] else 'late'}"}


@pytest.fixture(scope="module")
def folder(tmp_path_factory) -> Path:
    """Laid out as H29's private folder: pool/ and a1/."""
    here, rng = tmp_path_factory.mktemp("made-up"), np.random.default_rng(64)
    manifest, outcomes = made_up_drives(rng)
    failing = [e for e, o in zip(manifest, outcomes) if not o["success"]]
    salted = {f"qzsalt{n:04d}": e for n, e in zip(rng.permutation(len(failing)), failing)}
    texts = [{"id": name, **made_up_text(e, rng)} for name, e in salted.items()]
    runs = []
    for _ in range(6):
        groups = np.array_split(rng.permutation(sorted(salted, key=lambda n: (salted[n]["practice_gaps"], salted[n]["pair"]))[:]), 10)
        runs.append({"modes": [{"name": f"qzgroup {i}", "members": g.tolist()} for i, g in enumerate(groups)]})
    axes = [{"run": i, "axes": [[salted[m]["id"] for m in mode["members"]] for mode in r["modes"]]} for i, r in enumerate(runs)]
    rival = [{"name": "qzrival", "rollouts": [e["id"] for e in failing if int(e["pair"].split("-")[1]) % 7 == i]} for i in range(7)]
    for name, content in {"pool/manifest.json": manifest, "pool/mapping.json": {"mapping": {n: {"route": e["id"], "frames": 4} for n, e in salted.items()}},
                          "pool/b3_behaviour.json": {"axes": rival}, "a1/axes.json": {"qzcaption": axes}, "a1/h29/groups.json": {"h29": {"captions": texts, "runs": runs}},
                          "known/groups-f.json": {"f": {"captions": texts[:100]}}}.items():
        (here / name).parent.mkdir(parents=True, exist_ok=True)
        (here / name).write_text(json.dumps(content))
    (here / "pool/routes.jsonl").write_text("\n".join(map(json.dumps, outcomes)))
    return here


def arguments(here: Path) -> list[str]:
    return ["--pool", f"{here}/pool/manifest.json", f"{here}/pool/routes.jsonl", "--texts", f"{here}/a1/h29/groups.json", "--mapping", f"{here}/pool/mapping.json",
            "--caption", f"{here}/a1/axes.json", "--rival", f"{here}/pool/b3_behaviour.json", "--known-words", f"{here}/known"]


@pytest.fixture(scope="module")
def source(folder) -> "run.Source":
    old, sys.argv = sys.argv, ["run.py", *arguments(folder)]
    try:
        return run.private_source(run.parsed())
    finally:
        sys.argv = old


def command(here: Path, *more: str) -> subprocess.CompletedProcess:
    """The real command in a process of its own, with fewer deals and cuts."""
    code = (f"import runpy, sys; sys.argv = ['run.py', *{[*arguments(here), *more]!r}]; import importlib.util as u; s = u.spec_from_file_location('d64', {str(RUN)!r}); "
            "m = u.module_from_spec(s); sys.modules['d64'] = m; s.loader.exec_module(m); m.TRIES, m.CUTS, m.CHECK_TRIES = 300, 12, 100; m.main()")
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)


def test_the_scorer_is_d63s_and_the_locked_one(source):
    assert run.gate_scorer(source) <= run.TOL
    runs = run.ranked_groups(run.weigher().fit_transform(run.five_texts(source.words)[run.FULL]), run.SEEDS)
    row = run.Row(source, source.matrices(runs), source.as_routes(runs))  # it stops if score_views.py scores the real units differently
    theirs = source.table.scores(source.deals[:200], {"x": source.matrices(runs)})
    assert row.dealt[run.LOCKED][:200] == pytest.approx(theirs[run.LOCKED, "x"], abs=1e-12)


def test_the_deals_are_d63s(source):
    theirs = source.table.deal(d63.MATCHED, run.TRIES, np.random.default_rng([63, 5, 1]))
    assert np.array_equal(source.deals, theirs)


def test_groups_are_ranked_by_size_then_by_the_smallest_id():
    weights = np.zeros((30, 10))
    member = [3] * 2 + [1] * 5 + [2] * 5 + [0] * 4 + [4] * 4 + [5, 6, 7, 8, 9] * 2
    weights[np.arange(30), member] = 1
    (places,) = run.ranked_groups(weights, (0,))
    assert places[[2, 7, 12, 16, 0, 20, 21, 22, 23, 24]].tolist() == list(range(10))


def test_a_random_cut_equals_cutting_the_words_from_the_texts(source):
    texts = run.five_texts(source.words)
    cuts = run.RandomCuts(source.words, texts, source.rng(0), 5)
    for keep, weights, gone in zip(cuts.kept, cuts, cuts.gone):
        out = set(cuts.stems[~keep])
        again = run.weigher().fit_transform([[stem for stem in text if stem not in out] for text in texts[run.FULL]])
        assert abs(weights - again).max() < 1e-12
        assert gone >= cuts.target - 1e-12 and not out & run.STRICT and not out & run.FUNCTION_STEMS
    assert 0 < cuts.target < 1


def test_the_likeness_by_hand(source):
    weights = run.weigher().fit_transform(run.five_texts(source.words)[run.REST])
    found = run.pair_likeness(source, weights, source.unseen)
    dense, labels = weights.toarray(), source.table.labels
    drives = {p: np.flatnonzero(source.unseen & (source.pair == p)) for p in source.behind}
    couples = [(a, b) for a in source.behind for b in source.behind if a < b]

    def by_hand(unit_of) -> float:
        return float(np.mean([np.mean([dense[i] @ dense[j] for i in drives[a] for j in drives[b]]) for a, b in couples if unit_of[a] == unit_of[b]]))
    assert found["value"] == pytest.approx(by_hand(labels), abs=1e-12) and found["pairs"] == len(source.behind)
    sampled = [by_hand(row) for row in source.deals[:5]]
    null = run.pair_likeness.__globals__["d63"].shares(np.array(sampled), found["value"])
    assert 0 < null <= 1
    assert run.pair_likeness(source, weights, source.unseen & (source.pair == source.behind[0]), 10) == {"read": False}


def test_what_a_half_strength_try_keeps(source):
    tries = run.half_dealt(source, 200, np.random.default_rng(0))
    drives, real = np.bincount(source.table.card, minlength=len(source.table.pairs))[:len(source.table.pairs)], source.table.labels
    moved = (tries != real).sum(axis=1)
    assert 0 < moved.mean() and moved.max() <= len(source.behind) // 2
    for row in tries:
        assert Counter(row) == Counter(real) and np.array_equal(row == d63.NO_UNIT, real == d63.NO_UNIT)
        assert all(drives[row == u].sum() == drives[real == u].sum() for u in range(len(source.units)))


# ---------------------------------------------------------------- the reading

def cells(full=(0.05, 0.001), rest=(0.01, 0.3), traffic=(0.01, 0.3), objects=(0.05, 0.001), caption=0.06) -> dict:
    named = {run.FULL: full, run.REST: rest, run.TRAFFIC: traffic, run.OBJECT: objects, run.CAPTION: (caption, 0.0001)}
    return {name: {"margin": margin, "share": share} for name, (margin, share) in named.items()}


@pytest.mark.parametrize("rows, cut_share, found, road, word", [
    (cells(rest=(0.02, 0.05)), 0.05, 1, True, run.BOTH), (cells(rest=(0.02, 0.05)), 0.06, 1, True, run.FOLLOWS),
    (cells(traffic=(0.02, 0.05)), 0.01, 1, True, run.VEHICLES), (cells(), 0.05, 0.80, True, run.ONLY),
    (cells(), 0.05, 0.79, True, run.UNKNOWN), (cells(), 0.05, 1, False, run.UNKNOWN), (cells(), 0.06, 1, True, run.UNKNOWN),
    (cells(rest=(0.02, 0.06)), 0.05, 1, True, run.UNKNOWN), (cells(objects=(0.01, 0.06)), 0.05, 1, True, run.UNKNOWN),
    (cells(full=(0.05, 0.06), rest=(0.05, 0.001)), 0.01, 1, True, run.UNKNOWN), (cells(full=(0.029, 0.001), rest=(0.05, 0.001)), 0.01, 1, True, run.UNKNOWN)])
def test_the_table_of_words(rows, cut_share, found, road, word):
    got = run.reading(rows, cut_share, {"found": found}, {"passes": road})
    assert got["word"] == word and bool(got["failed"]) == (word == run.UNKNOWN)


def test_the_word_for_the_lead():
    lead = lambda low, share: {"lead": {"interval": [low, 1], "share": share}}  # noqa: E731
    assert run.lead_word({run.FULL: lead(0.01, 0.05), run.REST: lead(0.01, 0.05)}) == run.LEAD_WITHOUT
    assert run.lead_word({run.FULL: lead(0.01, 0.05), run.REST: lead(0.01, 0.06)}) == run.LEAD_LOST
    assert run.lead_word({run.FULL: lead(0.01, 0.05), run.REST: lead(0.0, 0.01)}) == run.LEAD_LOST
    assert run.lead_word({run.FULL: lead(-0.01, 0.01), run.REST: lead(0.01, 0.01)}) == run.LEAD_UNREAD


def test_many_new_words_take_a_yes_back():
    found = {"word": run.BOTH, "failed": [], "additions": ["x"], "lead_word": run.LEAD_WITHOUT}
    assert run.with_new_words(found, 0.05) == found
    changed = run.with_new_words(found, 0.051)
    assert (changed["word"], changed["lead_word"], changed["additions"]) == (run.UNKNOWN, run.UNKNOWN, []) and changed["failed"]
    lost = found | {"word": run.ONLY, "lead_word": run.LEAD_LOST}
    assert run.with_new_words(lost, 0.5) == lost


def test_small_shares_are_cut_off():
    assert [run.cut_off(s) for s in (0.0001, 0.001, 0.0011, 0.0499)] == ["0.001 or less", "0.001 or less", "0.001", "0.050"]


# ---------------------------------------------------------------- the private command

@pytest.fixture(scope="module")
def expected_line(folder) -> str:
    code = (f"import sys; sys.argv = ['run.py', *{arguments(folder)!r}]; import importlib.util as u; s = u.spec_from_file_location('d64', {str(RUN)!r}); "
            "m = u.module_from_spec(s); sys.modules['d64'] = m; s.loader.exec_module(m); m.TRIES = 300; x = m.private_source(m.parsed()); print(m.check_line(x, m.stored_rows(x)))")
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip()


def test_the_private_command_runs_to_its_end_and_prints_no_name(folder, expected_line):
    done = command(folder, "--check-line", expected_line)
    assert done.returncode == 0, done.stderr
    assert "check line: equal" in done.stdout and "\nword: " in done.stdout and "twin likeness" in done.stdout and "\nlead: " in done.stdout
    assert not SECRET.search(done.stdout + done.stderr)
    assert len(re.findall(r"^(?:rest|twin) likeness: (?:share [0-9.]+(?: or less)?|not read)$", done.stdout, flags=re.M)) == 2
    assert not re.search(r"\bpairs\b", done.stdout) and "0.000" not in re.sub(r"[-+]0\.000", "", done.stdout.split("matched share")[-1].split("half strength")[0])


def test_another_pool_than_the_expected_one_gives_no_number(folder):
    done = command(folder)
    assert done.stdout.strip() == "check line: not equal. Stopped, no number was made." and not done.stderr


@pytest.mark.parametrize("file, spoil", [
    ("pool/mapping.json", lambda d: d["mapping"].pop(sorted(d["mapping"])[3])), ("a1/h29/groups.json", lambda d: d["h29"]["captions"][5].pop("mode")),
    ("pool/manifest.json", lambda d: d[0].pop("role")), ("pool/b3_behaviour.json", lambda d: d["axes"][2].pop("rollouts"))])
def test_a_crash_prints_no_name(folder, tmp_path, expected_line, file, spoil):
    for path in folder.rglob("*.json*"):
        copy = tmp_path / path.relative_to(folder)
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_text(path.read_text())
    content = json.loads((tmp_path / file).read_text())
    spoil(content)
    (tmp_path / file).write_text(json.dumps(content))
    done = command(tmp_path, "--check-line", expected_line)
    assert done.returncode != 0 and "message withheld" in done.stderr and not done.stdout
    assert not SECRET.search(done.stdout + done.stderr)


# ---------------------------------------------------------------- the second reader's recount of a private pool

SECOND = RUN.parent / "second_read.py"


@pytest.fixture
def second(folder, monkeypatch):
    spec = importlib.util.spec_from_file_location("d64_second_read", SECOND)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for name, value in {"H29": folder, "DEALS": 300, "DRAWS": 60, "CUTS": 6, "TRIES": 60, "MANY_DEALS": 400, "MANY_DRAWS": 80, "REPEATS": 2}.items():
        monkeypatch.setattr(module, name, value)
    return module


@pytest.mark.filterwarnings("ignore")
def test_the_recounts_public_text_holds_no_name_and_no_small_share(second):
    for part in second.PARTS:
        lines, _ = json.loads(second.private_part(part))
        public = second.told("\n".join(lines), public=True)
        assert not SECRET.search(public) and "<" not in public and not re.search(r"\d pairs\b", public)
    assert second.told(f"share {second.marked(0.0004)}, {second.marked(0.0123)}", public=True) == "share 0.001 or less, 0.012"


def test_the_recount_stops_on_another_pool_and_a_crash_prints_no_name(folder, tmp_path):
    home = tmp_path / "autoresearch-local/data/results/h29"
    for path in folder.rglob("*.json*"):
        copy = home / path.relative_to(folder)
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_text(path.read_text())

    def recount():
        return subprocess.run([sys.executable, str(SECOND), "private"], capture_output=True, text=True, env={**os.environ, "HOME": str(tmp_path)})
    done = recount()
    assert done.stdout.strip() == "check line: not equal. Stopped, no number was made." and not done.stderr
    mapping = home / "pool/mapping.json"
    mapping.write_text(json.dumps({"mapping": dict(list(json.loads(mapping.read_text())["mapping"].items())[1:])}))
    done = recount()
    assert done.returncode != 0 and "message withheld" in done.stderr and not done.stdout and not SECRET.search(done.stderr)
    assert not (home / "d64-second-read.txt").exists()


# ---------------------------------------------------------------- the stored result

@pytest.mark.skipif(not (run.HERE / "results.json").exists(), reason="D64 has not run yet")
def test_the_stored_words_follow_from_the_stored_numbers_and_hold_no_name():
    raw = (run.HERE / "results.json").read_text()
    stored = json.loads(raw)
    assert not re.search(r"F2D_|f2d-\d", raw)
    for sets in stored["pools"].values():
        for found in sets.values():
            for seeds in (found["first_seeds"], found["other_seeds"]):
                assert run.reading(seeds["rows"], seeds["random_cuts"]["cut_share"], seeds["half_strength"], seeds["road"]) == seeds["reading"]
            same = found["first_seeds"]["reading"]["word"] == found["other_seeds"]["reading"]["word"]
            assert found["word"] == (found["first_seeds"]["reading"]["word"] if same else run.UNKNOWN)
            assert found["lead_word"] == run.lead_word(found["first_seeds"]["rows"])
    assert stored["word"] == stored["pools"][run.DECIDES]["first"]["word"]
