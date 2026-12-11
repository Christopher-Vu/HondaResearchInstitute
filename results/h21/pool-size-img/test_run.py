import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("pool_size_img_run", Path(__file__).with_name("run.py"))
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def draw(name, pairs, ratio, failing=10):
    return {"draw": name, "pairs": pairs, "failing": failing, "units": ["a", "b"], "floor": 0.1,
            "ratios": {"img-mean-allseq": ratio, "m23": ratio, "query-mean": ratio, "B3_infraction": 2.0}}


def test_rise_is_full_pool_minus_median_of_34_pair_draws():
    draws = [draw("n34-d0", 34, 1.0), draw("n34-d1", 34, 1.4), draw("n34-d2", 34, 3.0), draw("n100-full", 100, 2.0)]
    summary = run.summarise(draws)
    assert summary[34]["img-mean-allseq"] == {"median": 1.4, "min": 1.0, "max": 3.0}
    assert abs(run.rise(summary, "img-mean-allseq") - 0.6) < 1e-12
    assert run.rise(summary, "B3_infraction") == 0.0


def test_reading_uses_pool_size_bars():
    assert run.reading(0.51) == "size_dependent"
    assert run.reading(0.5) == "no_conclusion"
    assert run.reading(0.3) == "no_conclusion"
    assert run.reading(0.29) == "not_size_dependent"
    assert run.reading(-0.4) == "not_size_dependent"


def test_gate_flags_any_mismatch():
    recorded = [draw("n34-d0", 34, 1.0), draw("n100-full", 100, 2.0)]
    assert run.gate(recorded, recorded)["reproduced"]
    shifted = [draw("n34-d0", 34, 1.0), draw("n100-full", 100, 2.0 + 1e-6)]
    assert not run.gate(shifted, recorded)["reproduced"]
