"""The seed cut and the stored readings of D45."""
import json
from pathlib import Path

import run


def test_dev_seed_24_has_no_suffix():
    assert run.seed_of({"base_id": "f2d-75"}) == 24
    assert run.seed_of({"base_id": "f2d-75-s26"}) == 26


def test_level_uses_h27_bars_inclusive():
    assert [run.level(x) for x in (1.7, 1.2, 1.5)] == ["at or above 1.7", "at or below 1.2", "between"]


def test_stored_carrier_is_the_unit_whose_removal_lowers_the_ratio_most():
    pools = json.loads((Path(run.__file__).parent / "results.json").read_text())["pools"]
    for pool in pools.values():
        for row in pool["rows"].values():
            lowest = min(row["without"].values())
            assert row["carrier_is_pedestrians"] == (row["without"][run.CARRIER] == lowest < row["ratio"])
