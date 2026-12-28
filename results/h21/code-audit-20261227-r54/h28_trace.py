"""Code audit r54, part 4: every file D60's run.py opens, from import to the written results, recorded by an audit hook.

D60's main() runs unchanged except for two settings patched for the trace: 20 inner draws instead of 10,000 (cell's default
argument; gate 4's band widens with 1/N by D60's own formula) and the output folder moved to a temporary folder, so the
committed results are not touched. The bytecode cache points at an empty folder, so every imported .py is opened and
recorded. Prints each opened path and any path that names H28, UniAD or gaps/sealed.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261227-r54/h28_trace.py > results/h21/code-audit-20261227-r54/h28_trace.txt
"""
import contextlib
import importlib.util
import io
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


sys.pycache_prefix = tempfile.mkdtemp()  # an empty bytecode cache, so every imported .py is opened and recorded
sys.addaudithook(hook)
spec = importlib.util.spec_from_file_location("d60_run", REPO / "results/h21/d60-margin-d-interval/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules["d60_run"] = run
spec.loader.exec_module(run)
run.cell.__defaults__ = (20,)
with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    run.HERE = Path(tmp)
    run.main()

root = os.path.realpath(REPO)
data = [p for p in opened if not p.endswith((".pyc", ".so", ".dylib")) and "site-packages" not in p
        and "/lib/python" not in p and "__pycache__" not in p and not p.startswith(("/dev", "/private/var", "/var/folders", "/System",
                                                         os.path.realpath(tempfile.gettempdir())))]
print(f"files opened: {len(data)}")
for p in sorted(data):
    print("  " + (os.path.relpath(p, root) if p.startswith(root) else p))
flagged = [p for p in data if any(k in p.lower() for k in ("h28", "uniad", "gaps/sealed"))]
print(f"paths naming h28, uniad or gaps/sealed: {len(flagged)}")
for p in flagged:
    print("  " + (os.path.relpath(p, root) if p.startswith(root) else p))
