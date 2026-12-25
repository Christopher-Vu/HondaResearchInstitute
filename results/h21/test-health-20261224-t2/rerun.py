"""Run a results/h21/<folder>/<script>.py with its output folder (HERE) pointed elsewhere, so the committed outputs stay put.

usage: rerun.py <script.py> <scratch folder>    (stdout is the script's run.log)
"""
import importlib.util
import sys
from pathlib import Path

script, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("rerun_target", script)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.HERE = out
module.main()
