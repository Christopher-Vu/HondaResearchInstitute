"""D66 (results/h21/d66-test-pool-checks): every stored number of H28's pools again, a made-up pool against the comparison table's own scorer,
and what the output and the stop messages may say."""
import contextlib
import importlib.util
import io
import json
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("d66_test_pool_checks_run", REPO / "results/h21/d66-test-pool-checks/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = run
spec.loader.exec_module(run)
d62, d63, real_pool = run.d62, run.d63, run.real_pool
VIEW_SCORE = REPO / "docs/research/experiments/f2d-unpooled/view_score.py"
MARK, TYPES = "ZQX", ["F2D_ZQXone", "F2D_ZQXtwo", "F2D_ZQXthree"]


def stored(path: str) -> dict:
    return json.loads((REPO / "results/h21" / path).read_text())


def table_line(routes: int, failing: int, units: int, caption: float, rival: float, lead: dict) -> str:
    return f"{routes} routes, {failing} failing, {units} units, {caption:.3f} vs {rival:.3f}, {run.shown(lead)}"


def close(mine: dict, theirs: dict, tolerance: float = 1e-12) -> bool:
    return bool(np.allclose([mine["delta"], *mine["interval"]], [theirs["delta"], *theirs["interval"]], rtol=0, atol=tolerance))


# ---------------------------------------------------------------- H28's pools: stored numbers only, and none is printed

@pytest.mark.parametrize("key", [pytest.param(key, marks=pytest.mark.skipif(not (d62.POOLS[key]["res"] / "routes.jsonl").exists(),
                                                                           reason="dev data not present")) for key in d63.REHEARSED])
def test_h28_stored_numbers_come_out_again(key, monkeypatch):
    monkeypatch.setattr(run, "TRIES", real_pool.TRIES)  # the stored lines have 200 tries, and more would be a new look at H28's drives
    pool, stream = d62.POOLS[key], list(d62.POOLS).index(key)
    seeds, stem = d63.REHEARSED[key][0], pool["caption"]
    old = {c["metric"]: {rule: {"delta": v["point"], "interval": v["interval"]} for rule, v in c["leads"].items()}
           for c in stored("d62-wasted-list-places/results.json")["pools"][key]["cells"]
           if (c["units"], c["row"], c["rival"]) == ("primary", run.ROW, run.RIVAL)}
    kept_pool = stored("d63-dealt-units-null/results.json")["pools"][key]
    cell = next(c for c in kept_pool["cells"] if (c["metric"], c["row"], c["rival"]) == (d63.LOCKED, run.ROW, run.RIVAL))
    locked = old[d63.LOCKED][d62.STORED]
    found = run.read_pool({"manifest": pool["res"] / "manifest.json", "routes": pool["res"] / "routes.jsonl",
                           run.ROW: d62.H28 / f"axes-{stem}.json", run.RIVAL: pool["axes"] / "b3_behaviour.json"},
                          table_line(*pool["layout"], len(kept_pool["units"]), *(cell["alone"][row]["printed"] for row in (run.ROW, run.RIVAL)), locked),
                          stream)
    ties = stored("code-audit-20261224-r37/score.json")["h27"][stem]["r1_ties_reversed"]
    block = (d63.REHEARSAL / "h28-pools.txt").read_text().split(f"H28, seeds {seeds}\n")[1].split("H28, seeds")[0]
    wasted = stored("d62-wasted-list-places/results.json")["pools"][key]["places"][run.RIVAL]["wasted"][d62.MAIN][0]
    same = {"as read": close(found["as_read"], locked), "without wasted places": close(found["tidy"], old[d63.LOCKED][d62.MAIN]),
            "places lost": found["wasted"][0] == wasted, "top-10": close(found["top10"], old["top10"][d62.STORED]),
            "dealt units": found["dealt"] == {name: value for name, value in cell.items() if name != "calibration"},
            "ties": close(found["other_order"], ties, 5e-7)}
    for name, leads in zip((real_pool.CHANCE, d63.LINE_2), found["fires"].values(), strict=True):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            real_pool.show({name: leads}, found["as_read"]["delta"])
        same[name] = out.getvalue() in block
    assert [name for name, equal in same.items() if not equal] == []  # a failure shows names and no number of H28's


# ---------------------------------------------------------------- made-up drives: 60 pairs, two seeds, three types and Wall

def made_up(folder: Path) -> dict[str, Path]:
    """A pool with marked names. Its rival has two groups that become one after the cut to the kept routes, and one group of one route."""
    rng = np.random.default_rng(66)
    manifest = [{"id": f"{MARK}{pair:02d}{seed}{role[0]}", "pair": f"{MARK}pair{pair:02d}", "seed": seed, "role": role,
                 "practice_gaps": [[*TYPES, "F2D_Wall"][pair % 4]] if role == "pilot_slice" else [],
                 "neighbourhood_of": [] if role == "pilot_slice" else [[*TYPES, "F2D_Wall"][pair % 4]]}
                for pair in range(60) for seed in (1, 2) for role in ("pilot_slice", "neighbour")]
    fails = {r["id"]: bool(rng.random() < (0.6 if r["role"] == "pilot_slice" else 0.1)) for r in manifest}
    failing = [r for r, failed in fails.items() if failed]
    dropped = [r for r in failing if r.startswith(f"{MARK}0")][:3]
    cuts = [[sorted(rng.permutation(failing)[:size].tolist()) for size in (30, 20, 12, 12, 8, 8, 5)] for _ in range(6)]
    same = [r for r in failing if r not in dropped][:9]
    rival = [failing[:25], [*same, dropped[0]], [*same, dropped[1]], failing[30:45], [failing[-1]], failing[45:52]]
    files = {"manifest": json.dumps(manifest), "routes": "\n".join(json.dumps({"id": r, "success": not f}) for r, f in fails.items()),
             "keep": "\n".join(r for r in fails if r not in dropped),
             "crash": json.dumps(manifest).replace(f'"pair": "{MARK}pair07"', f'"pair": ["{MARK}"]'),
             run.ROW: json.dumps({"H25_caption_cluster": [{"run": n, "names": [f"{MARK} mode {i}" for i in range(8)], "axes": axes}
                                                          for n, axes in enumerate(cuts)]}),  # to_axes.py keeps the name of an empty eighth group
             run.RIVAL: json.dumps({"method": "B3_behaviour", "axes": [{"name": f"{MARK} group", "rollouts": group} for group in rival]})}
    for name, text in files.items():
        (folder / f"{name}.json").write_text(text)  # view_score.py knows a group file by this ending
    return {name: folder / f"{name}.json" for name in files}


@pytest.fixture(scope="module")
def pool(tmp_path_factory):
    """The files, and the comparison table's own scorer on them."""
    folder = tmp_path_factory.mktemp("d66")
    files = made_up(folder)
    subprocess.run([sys.executable, VIEW_SCORE, "--manifest", files["manifest"], "--model", "toy", files["routes"],
                    "--restrict", f"toy={files['keep']}", "--gaps", *(f"toy:{t}" for t in TYPES), "--row", run.ROW, f"toy=runs:{files[run.ROW]}",
                    "--row", run.RIVAL, f"toy={files[run.RIVAL]}", "--label", "toy", "--output", folder / "score.json"],
                   check=True, capture_output=True, cwd=REPO)
    score = json.loads((folder / "score.json").read_text())
    rows = score["rows"]
    line = table_line(score["routes"], score["failing"]["toy"], len(score["units"]), *(rows[row]["rabm"] for row in (run.ROW, run.RIVAL)),
                      rows[run.ROW]["vs_primary"]["rabm"])
    return files, line, rows


def test_same_leads_as_the_comparison_tables_scorer(pool):
    files, line, rows = pool
    kept = set(files["keep"].read_text().split())
    (rival,) = run.places(run.views.read_axes(files[run.RIVAL]), kept)
    assert len(rival) == 6 and len(run.first_distinct([frozenset(group) for group in rival])) == 5  # one place is a copy after the cut
    found = run.read_pool(files, line)
    for mine, metric in ((found["as_read"], "rabm"), (found["top10"], "best")):
        assert close(mine, rows[run.ROW]["vs_primary"][metric])
    assert found["wasted"] == (2, 6)


def test_the_output_names_nothing(pool, monkeypatch, capsys):
    files, line, _ = pool
    odd, strangers = (files["manifest"].parent / name for name in ("odd-shape", "strangers"))
    odd.write_text(json.dumps({"H25_caption_cluster": [{"names": [MARK]}]}))
    strangers.write_text(json.dumps({"axes": [{"rollouts": [f"{MARK}001p", f"{MARK}999p"]}]}))
    monkeypatch.setattr(run, "test_pools", lambda *_: {
        "good": (files, line), "wrong table": (files, line.replace("routes", "drives")), "odd": ({**files, run.ROW: odd}, line),
        "strangers": ({**files, run.RIVAL: strangers}, line), "gone": ({**files, "keep": files["keep"].parent / "nowhere"}, line),
        "crash": ({**files, "manifest": files["crash"]}, line)})
    run.main(REPO, REPO)
    out = capsys.readouterr().out
    assert not re.search(f"{MARK}|F2D_|pair\\d|mode|{'|'.join(TYPES)}", out)
    good, *stopped = out.strip().split("\n\n")
    assert good.startswith(f"good: {line}, as in the comparison table") and [n in good for n in ("1. ", "2. ", "3. ", "4. ", "5. ")] == [True] * 5
    assert "the rival loses 2 of 6" in good
    reasons = ("the comparison table has", "odd-shape is missing or does not have the shape", "strangers names 1 routes that", "nowhere is missing", "TypeError")
    for text, reason in zip(stopped, reasons, strict=True):
        assert "stopped, no check is printed" in text and reason in text and "Dealt units" not in text
    assert [f"This pool's files: {files['manifest'].parent}" in text for text in stopped] == [True, False, False, False, True]  # only where no file is named


def dealt_table(*units_by_size: list[int]) -> SimpleNamespace:
    """The matched deal's cards: for each number of failing drives, the unit of every pair that has it."""
    ends = np.cumsum([len(units) for units in units_by_size])
    return SimpleNamespace(labels=np.concatenate(units_by_size), shuffled_together={d63.MATCHED: np.split(np.arange(ends[-1]), ends[:-1])})


def test_a_deal_that_can_give_one_word_only_is_not_read():
    assert "third" in run.unread(dealt_table([0, 0, 1, 1, 0, 1], [0], [1], [0], [1]))  # 4 of 10 pairs are alone
    assert "too few different deals" in run.unread(dealt_table([0, 0, 0, 1, 1, 1]))  # 20 deals, so no share is below 1 in 20
    assert run.unread(dealt_table([0, 0, 0, 1, 1, 1, 1])) is None  # 35 deals


def test_a_pool_without_a_reading_shows_no_matched_share():
    own = {"share": 0.1234, "printed": 0.1, "dealt_mean": 0.1}
    found = {"as_read": {"units": 2}, "unread": "why", "alone": {run.ROW: own},
             "dealt": {"lead": {d63.MATCHED: own, d63.MAIN: {**own, "share": 0.4321}}, "words": {d63.MATCHED: d63.NOT_ABOVE}}}
    (line,) = run.dealt_lines(found)
    assert "no reading" in line and "main share 0.43 (" in line and "0.12" not in line and d63.NOT_ABOVE not in line
    assert "Matched share 0.12 (" in run.dealt_lines({**found, "unread": None})[0]


def test_words():
    """36 of 1,000 is the smallest count whose exact 95% interval lies above 2.5% (the protocol's note), and it was 11 of 200."""
    on, off = {"delta": 0.1, "interval": [0.01, 0.2]}, {"delta": -0.1, "interval": [0.0, 0.2]}
    leads = [on] * 5 + [off] * 964 + [on] * 31
    assert (run.TRIES, run.FIRST) == (1000, 200) == (len(leads), real_pool.TRIES)
    assert "36 of 1,000 tries (5 of the first 200), more often than 2.5%" in run.fires_line(run.LINES[0], leads)
    assert "35 of 1,000 tries (5 of the first 200), not shown to be more often" in run.fires_line(run.LINES[0], leads[:-1] + [off])
    assert "36 of 1,000 tries (5 of the first 200); " in run.fires_line(run.LINES[1], leads)
    assert [d63.interval(count, 200)[0] > run.FAIR for count in (10, 11)] == [False, True]


def test_the_first_200_tries_keep_their_random_streams(pool, monkeypatch):
    files, line, _ = pool
    found = {}
    for tries in (20, 30):
        monkeypatch.setattr(run, "TRIES", tries)
        found[tries] = run.read_pool(files, line)["fires"]
    assert all(found[30][name][:20] == leads for name, leads in found[20].items())


def test_the_gate_lines_are_the_comparison_tables():
    table = (REPO / "docs/research/comparison-table.md").read_text()
    for _, line in run.test_pools(REPO, REPO).values():
        routes, failing, *_ = re.findall(r"\d+", line)
        assert re.search(rf"{int(routes):,} (of 1,200 )?routes[^|]*{failing} failing", table.replace("\n", " "))
        assert re.search(r"[+]0.*", line)[0] in table
