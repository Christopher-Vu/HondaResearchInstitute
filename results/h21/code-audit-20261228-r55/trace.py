"""Code audit r55: the files that D61's and D62's runners open, and D62's first runner (96e784fd) run again.

D61: its gate and one simulated pool on each pool, with 20 inner draws. D62: every pool, start to finish, once with the first runner and once
with the committed one. Nothing is written to their folders. An empty bytecode cache makes every imported .py show up.

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/code-audit-20261228-r55/trace.py > results/h21/code-audit-20261228-r55/trace.txt
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import types
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
opened: set[str] = set()


def hook(event: str, args: tuple) -> None:
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = os.path.relpath(os.path.abspath(os.fsdecode(args[0])), REPO)
        if not path.endswith(".pyc"):
            opened.add(path)


def runner(name: str, folder: str, commit: str):
    """run.py as committed, executed under its own path."""
    path = f"results/h21/{folder}/run.py"
    source = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True, text=True, check=True).stdout
    module = types.ModuleType(name)
    module.__file__ = str(REPO / path)
    sys.modules[name] = module
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    return module


def report(name: str) -> None:
    mine = sorted(p for p in opened if not p.startswith(".."))
    data = [p for p in mine if not p.endswith(".py")]
    python = os.path.relpath(sys.prefix, REPO)
    outside = sorted(p for p in opened if p.startswith("..") and not p.startswith(python) and p != os.path.relpath(os.devnull, REPO))
    named = {word: [p for p in mine if word.lower() in p.lower()] for word in ("sealed", "uniad", "h29", "h28")}
    print(f"{name}: {len(mine)} files of the repository opened, {len(data)} of them data")
    print(f"  outside the repository and Python's own folder: {', '.join(outside) or 'none'}")
    for word, paths in named.items():
        code, folders = [p for p in paths if p.endswith(".py")], Counter(os.path.dirname(p) for p in paths if not p.endswith(".py"))
        print(f"  path names {word}: code {', '.join(code) or 'none'}; data {', '.join(f'{n} in {f}' for f, n in sorted(folders.items())) or 'none'}")
    opened.clear()


def same(old, new) -> bool:
    """Every value of a run is in the committed file, which may hold more fields."""
    if isinstance(old, dict):
        return all(key in new and same(value, new[key]) for key, value in old.items())
    if isinstance(old, (list, tuple)):
        return len(old) == len(new) and all(map(same, old, new))
    return old == new


def main() -> None:
    sys.dont_write_bytecode, sys.pycache_prefix = True, str(HERE / "no-such-folder")
    sys.addaudithook(hook)
    d61 = runner("r55_d61", "d61-d-interval-coverage", "HEAD")
    d61.INNER = 20
    for pool in d61.POOLS:
        d61.gate(pool)
        d61.simulate(pool, d61.RIVALS[0], 0, 20)
    report("D61, gate and one simulated pool on each pool")
    stored = json.loads((REPO / "results/h21/d62-wasted-list-places/results.json").read_text())["pools"]
    for commit in ("96e784fd", "HEAD"):
        opened.clear()
        d62 = runner(f"r55_d62_{commit}", "d62-wasted-list-places", commit)
        with contextlib.redirect_stdout(io.StringIO()):
            got = json.loads(json.dumps({key: d62.read_pool(key) for key in d62.POOLS}))
        report(f"D62, runner {commit}")
        print(f"  every value it gives is in the committed results.json: {same(got, stored)}")


if __name__ == "__main__":
    main()
