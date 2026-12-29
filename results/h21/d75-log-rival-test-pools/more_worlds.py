"""The second reader's extra made-up pools for D75's words (report.md, "Second reader"). Not in the plan: added after the plan's own counts were known.

    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d75-log-rival-test-pools/more_worlds.py words SIZE LINE   # 200 pools, SIZE 0 or 1, LINE 0 to 6
    OMP_NUM_THREADS=1 PYTHONPATH=src python results/h21/d75-log-rival-test-pools/more_worlds.py deals SIZE        # 1,000 pools, no row knows a type
"""
import importlib.util
import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

spec = importlib.util.spec_from_file_location("d75_trial", Path(__file__).with_name("trial.py"))
trial = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = trial
spec.loader.exec_module(trial)
run, d73, d72, d63, Line = trial.run, trial.d73, trial.d72, trial.d63, trial.Line

KEEPS, LOSES = 0.9, 0.3  # the chance that a row names a drive by its pair, where it does not name it by its type
LINES = {0: ("the log keeps pairs, no types", Line("D", (0, 0), (LOSES, KEEPS))), 1: ("the log keeps pairs, p 0.3", Line("A", (0.3, 0.3), (LOSES, KEEPS))),
         2: ("the log keeps pairs, p 0.6", Line("A", (0.6, 0.6), (LOSES, KEEPS))), 3: ("captions keep pairs, p 0.3", Line("A", (0.3, 0.3), (KEEPS, LOSES))),
         4: ("captions keep pairs, p 0.6", Line("A", (0.6, 0.6), (KEEPS, LOSES))), 6: ("no row keeps pairs, p 0", Line("A", (0, 0))),
         7: ("no row keeps pairs, p 0.6", Line("A", (0.6, 0.6)))}  # 5 gave the captions more knowledge than the log, so it is no test of false words


def words(size: int, line: int) -> dict:
    """How often each word came out in 200 pools."""
    found = {"L0 above 0": 0, "L0 below 0": 0, "above both ways": 0, "above both ways with both deals": 0}
    for i in range(200):
        made, kinds = trial.made_up(trial.SIZES[size], LINES[line][1], np.random.default_rng([7575, size, line, i]))
        with d73.places_kept(), patch.object(d72, "TRIES", 999), patch.object(d73, "LEAST_TYPES", 0):
            board, forms = d73.Board(made.bench), run.lists_of(made, kinds).forms
            ways = {way: forms[key] for way, key in run.WAYS.items()}
            side = run.side(d72.summary(board.lead(forms[run.PRINTED])))
            both = "above both ways" in run.joint_word(0, {way: run.row_named(board, form)[0] for way, form in ways.items()})
            found["L0 above 0"] += side == 1
            found["L0 below 0"] += side == -1
            found["above both ways"] += both
            found["above both ways with both deals"] += both and all(run.deal_word(board, form) == d63.ABOVE for form in ways.values())
    return {"size": trial.SIZES[size].name, "line": LINES[line][0], **found}


def deals(size: int) -> dict:
    """How often `above dealt units` came out for the row that is ahead, in 1,000 pools in which no row knows a type."""
    found = dict.fromkeys(run.WAYS.values(), 0)
    for i in range(1000):
        made, kinds = trial.made_up(trial.SIZES[size], Line("A", (0, 0)), np.random.default_rng([7576, size, 0, i]))
        with d73.places_kept(), patch.object(d72, "TRIES", 999), patch.object(d73, "LEAST_TYPES", 0):
            board, forms = d73.Board(made.bench), run.lists_of(made, kinds).forms
            for key in found:
                found[key] += run.deal_word(board, forms[key]) == d63.ABOVE
    return {"size": trial.SIZES[size].name, **found}


if __name__ == "__main__":
    print(json.dumps({"words": words, "deals": deals}[sys.argv[1]](*map(int, sys.argv[2:]))))
