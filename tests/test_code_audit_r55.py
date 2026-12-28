"""Code audit r55's own count of D61 and D62 (results/h21/code-audit-20261228-r55/recount.py), which imports nothing from the repository: one
simulated pool of D61 gives its stored record, and D62's places, words and leads come out equal on one pool."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("recount_r55", REPO / "results/h21/code-audit-20261228-r55/recount.py")
r55 = importlib.util.module_from_spec(spec)
sys.modules["recount_r55"] = r55
spec.loader.exec_module(r55)
needs_h21b = pytest.mark.skipif(not (REPO / "results/h21/h21b/routes.jsonl").exists(), reason="H21b dev data not present")


@pytest.mark.parametrize("p, name, f, k", [pytest.param(0, "h21b", 1, 23, marks=needs_h21b), (1, "two_seed", 0, 6)])
def test_one_simulated_pool_gives_its_stored_record(p, name, f, k):
    pool, rival = r55.Pool(r55.D61_POOLS[name]), r55.RIVALS[f]
    levels = {lv: r55.Level(pool, lv, r55.pair_counts(100, 0)) for lv in r55.LEVELS}
    bits = np.random.default_rng((61, p, f, k, 0)).integers(0, 2, size=100)
    rows = r55.swap(pool, pool.rows["m23"][0], pool.rows[rival][0], bits)
    got = r55.d_of(levels, rows, r55.shuffles(pool, (61, p, f, k, 1), r55.INNER))
    for (level, metric), x in got.items():
        stored = r55.stored_records()[name, rival][k]["cells"][f"{level} {metric}"]
        assert [x["d"][0], *r55.ends(x["d"])] == pytest.approx([stored["point"], *stored["interval"]], abs=1e-12)


@pytest.mark.parametrize("key", [pytest.param("h21b", marks=needs_h21b), "s27_28"])
def test_d62_comes_out_equal(key, capsys):
    r55.d62_pool(key, json.loads((r55.D62 / "results.json").read_text())["pools"][key])
    difference = float(capsys.readouterr().out.splitlines()[0].rsplit(" ", 1)[1])
    assert difference < 1e-12
