"""results/h21/h27-interval-calibration/run.py: the truth reproduces results/h27/read3.json, and the fixed agreement
rule reads its three components as the protocol says."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "results/h21/h27-interval-calibration/run.py"
spec = importlib.util.spec_from_file_location("h27_interval_calibration", SCRIPT)
run = importlib.util.module_from_spec(spec)
sys.modules["h27_interval_calibration"] = run
spec.loader.exec_module(run)


@pytest.mark.skipif(not (run.H27_RES / "routes.jsonl").exists(), reason="three-seed H27 routes not on this machine")
def test_full_pool_reproduces_the_three_seed_read():
    read3 = json.loads(run.READ3.read_text())
    data = run.h27()
    assert len(data["model"].routes) == read3["routes"] == 589 and int(data["failing"].sum()) == read3["failing"] == 188
    assert data["units"] == read3["primary_units"] and len(data["pairs"]) == 100
    full = run.full_pool(data)
    assert run.truth_misses(full, read3) == []
    reported = {"m23": 2.78, "m40": 2.00, "j09": 1.73, "B3_behaviour": 1.77, "B3_infraction": 2.11}
    assert {row: round(full[row], 2) for row in reported} == reported and round(full["floor"], 4) == 0.0844


def cell(call="under-covers", overcorrects=False, biased_low=True):
    return {"call": call, "overcorrects": overcorrects, "biased_low": biased_low}


def summary(m23_corrections_overcorrect=True, percentile_overcorrects_in=(), calibrated_method=None):
    out = {}
    for method in run.METHODS:
        rows = {row: cell(overcorrects=(method != "percentile" and row == "m23" and m23_corrections_overcorrect)
                          or (method == "percentile" and row in percentile_overcorrects_in))
                for row in run.ROWS}
        out[method] = {"call": "calibrated" if method == calibrated_method else "not calibrated in any row",
                       "rows": rows}
    return out


def test_h21b_pattern_on_both_ends_agrees_and_is_clear():
    out = run.agreement({"rescaled": summary(), "raw": summary()})
    assert out["verdict"] == "agrees" and out["failed"] == [] and out["clear"]


def test_each_component_failing_is_named():
    out = run.agreement({"rescaled": summary(False, ("j09",), "bca"), "raw": summary(False, ("j09",), "bca")})
    assert out["verdict"] == "disagrees in part"
    assert out["failed"] == ["A_no_method_calibrated", "B_corrections_overcorrect_m23",
                             "C_percentile_never_overcorrects"]
    assert out["clear"]


def test_one_correction_short_of_overcorrecting_fails_component_b():
    rescaled = summary()
    rescaled["basic"]["rows"]["m23"]["overcorrects"] = False
    assert run.agreement({"rescaled": rescaled, "raw": summary()})["failed"] == ["B_corrections_overcorrect_m23"]


def test_a_call_that_holds_on_rescaled_ends_only_is_not_clear():
    out = run.agreement({"rescaled": summary(), "raw": summary(m23_corrections_overcorrect=False)})
    assert out["verdict"] == "agrees" and not out["clear"]
    assert out["rests_on_rescaling"] == ["B_corrections_overcorrect_m23"]


def test_concordance_counts_matching_cells():
    mine, theirs = summary(), summary(m23_corrections_overcorrect=False)
    out = run.concordance({"rescaled": mine, "raw": mine}, {"rescaled": theirs, "raw": mine})
    assert out["rescaled"] == {"call": 15, "overcorrects": 13, "biased_low": 15, "cells": 15}
    assert out["raw"]["overcorrects"] == 15
