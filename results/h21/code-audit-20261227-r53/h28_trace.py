"""Code audit r53, part 4: every file D59's run.py opens, from import to the written results, recorded by an audit hook.

D59's main() runs unchanged except for three settings patched for the trace: 50 null draws instead of 10,000, gate 4's band
widened to [0, 1] (50 draws cannot meet it), and the output folder moved to a temporary folder, so the committed results
are not touched. Prints each opened path under the repository and the data folder, and any path that names H28 or UniAD.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261227-r53/h28_trace.py > results/h21/code-audit-20261227-r53/h28_trace.txt
"""
import importlib.util
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
opened: dict[str, None] = {}


def hook(event: str, args: tuple) -> None:
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        opened.setdefault(os.path.realpath(os.fsdecode(args[0])), None)


sys.addaudithook(hook)
spec = importlib.util.spec_from_file_location("d59_run", REPO / "results/h21/d59-collapsed-size-null/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules["d59_run"] = run
spec.loader.exec_module(run)
run.NULL_DRAWS, run.MEDIAN_BAND = 50, (0.0, 1.0)
with tempfile.TemporaryDirectory() as tmp:
    run.HERE = Path(tmp)
    run.main()

root = os.path.realpath(REPO)
data = [p for p in opened if not p.endswith((".pyc", ".so", ".dylib")) and "site-packages" not in p
        and "/lib/python" not in p and not p.startswith(("/dev", "/private/var", "/var/folders", tempfile.gettempdir()))]
print(f"files opened: {len(data)}")
for p in sorted(data):
    print("  " + (os.path.relpath(p, root) if p.startswith(root) else p))
flagged = [p for p in data if any(k in p.lower() for k in ("h28", "uniad", "gaps/sealed"))]
print(f"paths naming h28, uniad or gaps/sealed: {len(flagged)}")
for p in flagged:
    print("  " + p)
