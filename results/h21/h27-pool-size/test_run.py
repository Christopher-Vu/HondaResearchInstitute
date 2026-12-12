import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("h27_pool_size_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
H21B_MANIFEST = run.H21B_RES / "manifest.json"


def draw(name, ratio=None, infraction=2.0, units=("a", "b")):
    ratios = None if ratio is None else {row: ratio for row in run.ROWS} | {"B3_infraction": infraction}
    return {"draw": name, "pairs": run.size_of(name), "failing": 10, "units": list(units) if ratio else [],
            "floor": None if ratio is None else 0.1, "ratios": ratios}


@pytest.mark.skipif(not H21B_MANIFEST.exists(), reason="H21b dev data not present")
def test_seed_zero_draws_are_pool_size_plan():
    pairs = sorted({run.pair_key(e) for e in json.loads(run.CORRECTED_MANIFEST.read_text())})
    plan = run.draw_plan(pairs)
    recorded = run.pool_size.draw_plan(H21B_MANIFEST)
    assert len(plan) == 61
    for name, chosen in recorded:
        assert set(plan[name]) == chosen
    assert all(len(plan[f"n{s}-d{k}"]) == s for s in run.SIZES for k in range(20))


def test_summary_leaves_out_draws_without_units_and_marks_untested():
    draws = [draw("n34-d0", 1.0), draw("n34-d1", 3.0), draw("n34-d2"),
             draw("n50-d0"), draw("n50-d1"), draw("n50-d2", 2.0), draw("n100-full", 2.5)]
    cells = run.summarise(draws)
    assert cells[34]["left_out_no_units"] == 1 and not cells[34]["untested"]
    assert cells[34]["rows"]["m23"] == {"median": 2.0, "min": 1.0, "max": 3.0}
    assert cells[50]["untested"] and cells[50]["rows"] is None
    assert run.change(cells, "m23", 34, 100) == 0.5
    assert run.change(cells, "m23", 50, 100) is None


def test_reading_uses_pool_size_bars():
    assert run.reading(0.51) == "size_dependent"
    assert run.reading(0.5) == run.reading(0.3) == run.reading(None) == "no_conclusion"
    assert run.reading(0.29) == "not_size_dependent"


def test_refit_verdict_needs_m23_rise_and_flat_infraction():
    def verdict(m23, infraction):
        return run.refit_verdict({"m23": m23, "B3_infraction": infraction})
    assert verdict("size_dependent", "not_size_dependent") == "replicates"
    assert verdict("size_dependent", "no_conclusion") == "no_conclusion"
    assert verdict("not_size_dependent", "size_dependent") == "does_not_replicate"
    assert verdict("no_conclusion", "not_size_dependent") == "no_conclusion"


def test_answer_a_reads_h27_beside_two_seed_pools():
    no, yes = "does_not_replicate", "replicates"
    assert run.answer_a(yes, [no, no, no]) == "replicates_on_fresh_seeds"
    assert run.answer_a(no, [yes, yes, no]) == "fresh_seeds_differ_from_two_seed_dev"
    assert run.answer_a(no, [yes, no, "no_conclusion"]) == "not_seen_at_two_seeds_per_pair"
    assert run.answer_a("no_conclusion", [yes, yes, yes]) == "no_conclusion"


def test_lower_needs_h27_below_every_two_seed_pool():
    def cells(h27, others):
        def cell(v):
            return {"untested": v is None, "rows": None if v is None else {"m23": {"median": v}}}
        sizes = (*run.SIZES, run.FULL)
        out = {"h27": {s: cell(v) for s, v in zip(sizes, h27)}}
        return out | {p: {s: cell(v) for s, v in zip(sizes, others)} for p in run.TWO_SEED}
    c = cells([1.0, 1.5, 1.0, 1.27], [1.2, 1.5, None, 1.64])
    margins = {s: run.margin(c, "m23", s) for s in (*run.SIZES, run.FULL)}
    flags = run.lower_flags(margins)
    assert flags == {34: "lower", 50: "not_lower", 67: "untested", 100: "lower"}
    assert run.answer_b(flags) == {"verdict": "partial", "lower_at": [34, 100], "untested": [67]}
    assert run.answer_b({34: "not_lower", 50: "untested", 67: "not_lower", 100: "lower"})["verdict"] == "only_at_100"
    assert run.answer_b({s: "lower" for s in (34, 50, 67, 100)})["verdict"] == "all_sizes"


def test_fragile_flags_disagreement_with_paired_count():
    assert run.fragile("lower", {"usable": 20, "h27_below_two_seed_mean": 10})
    assert not run.fragile("lower", {"usable": 20, "h27_below_two_seed_mean": 11})
    assert run.fragile("not_lower", {"usable": 20, "h27_below_two_seed_mean": 15})
    assert not run.fragile("not_lower", {"usable": 20, "h27_below_two_seed_mean": 14})
    assert not run.fragile("untested", {"usable": 0, "h27_below_two_seed_mean": 0})


def test_run_draw_keys_by_plan_name_not_work_dir(monkeypatch, tmp_path):
    counts = {"routes": 3, "failing": 2, "units": ["u"]}
    seen = []

    def one_draw(name, pairs, *rest):
        seen.append(name)
        return {"draw": name, "pairs": len(pairs), **counts, "floor": 0.1, "ratios": {"m23": 1.0}}
    monkeypatch.setattr(run, "load_model", lambda *a: None)
    monkeypatch.setattr(run, "draw_counts", lambda model, pairs: counts)
    monkeypatch.setattr(run.pool_size, "one_draw", one_draw)
    out = run.run_draw("h27", "n34-d5", ["a", "b"], tmp_path, tmp_path, tmp_path)
    assert seen == ["h27-n34-d5"]
    assert (out["pool"], out["draw"]) == ("h27", "n34-d5")
