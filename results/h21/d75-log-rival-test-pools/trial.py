"""D75's trial: what do made-up pools earn, and does the whole command run on made-up copies of Chris's folders? No real outcome, group or text is read.

Protocol docs/research/experiments/d75-log-rival-test-pools/protocol.md (e8930023), "Tried on made-up pools before Chris is asked". The only data file
is the test pools' public route manifest. Pools are D73's, and lists, scores, deals and words are run.py's own.

    export OMP_NUM_THREADS=1 PYTHONPATH=src
    python results/h21/d75-log-rival-test-pools/trial.py count TEMP SIZE LINE [LINE ...]   # about 100 seconds, then again until it says "done"
    python results/h21/d75-log-rival-test-pools/trial.py winners TEMP SIZE                 # the same for the 1,000 tries on 8 pools
    python results/h21/d75-log-rival-test-pools/trial.py write TEMP                        # trial.json
    python results/h21/d75-log-rival-test-pools/trial.py tables                            # markdown from trial.json
    python results/h21/d75-log-rival-test-pools/trial.py folders FOLDER LINE [broken]      # made-up copies of Chris's folders, and the whole command on them

SIZE is 0 (SimLingo), 1 (TF++) or 2 (UniAD), and LINE is 0 to 6 in the order of lines_of. TEMP and FOLDER lie outside the repository.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import NamedTuple
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("d75_trial_run", HERE / "run.py")
run = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = run
_spec.loader.exec_module(run)
d73, d72, d66, d63, REPO = run.d73, run.d72, run.d66, run.d63, run.REPO
d73_trial = d72.load_module("d75_d73_trial", REPO / "results/h21/d73-list-rule-test-pools/trial.py")
d67, SIZES = d73_trial.d67, d73_trial.SIZES

RESULTS, EXPERIMENTS = HERE / "trial.json", REPO / "docs/research/experiments"
POOLS, RATE_POOLS, DEALS, SECONDS, LIMIT = 200, 8, 999, 100, 0.20
KINDS = np.array([163, 101, 53, 45, 32, 6, 1, 1, 1]) / 403  # D55's plan: the log's groups on H28's drives
SECOND_KIND, WIDTH, MARK = 0.28, 9, "zqx"
TRUE_LEADS = {"SimLingo": (0.3, 0.4), "TF++": (0.6, 0.7), "UniAD": (0.5, 0.6)}


class Line(NamedTuple):
    world: str
    p: tuple  # the chance that a drive is named by its type: captions, log
    q: tuple = (0.6, 0.6)  # else by its pair


def lines_of(size) -> list[Line]:
    return [*(Line("A", (p, p)) for p in (0, 0.3, 0.6)), *(Line("B", (p, 0.3)) for p in TRUE_LEADS[size.name]), Line("C", (0, 0.8)), Line("D", (0, 0), (0.9, 0.3))]


# ---------------------------------------------------------------- one made-up pool

class Signals(NamedTuple):
    names: dict  # failing drive -> what its made-up description names
    log: np.ndarray  # failing drives by kinds, zeros and ones
    points: np.ndarray  # where the captions see each failing drive, before noise
    noise: float


def broken(names: dict, kind_of: dict, rng) -> np.ndarray:
    """Every drive breaks the rule of its name, and some break a second one at random."""
    table = np.eye(WIDTH)[[kind_of[name] for name in names.values()]]
    second = rng.choice(WIDTH, len(table), p=KINDS)
    more = rng.random(len(table)) < SECOND_KIND
    table[np.flatnonzero(more), second[more]] = 1
    return table


def signals(whole, line: Line, rng) -> Signals:
    seen, logged = (d67.shared_names(whole, rng, p, q) for p, q in zip(line.p, line.q))
    every = dict.fromkeys([*seen.values(), *logged.values()])
    kind_of = dict(zip(every, rng.choice(WIDTH, len(every), p=KINDS)))
    log = broken(logged, kind_of, rng)
    if line.world == "A":
        table = broken(seen, kind_of, rng)
        return Signals(dict(zip(seen, map(str, table.tolist()))), log, table, 0.1)  # the plan's note: noise of 0.5 would hide zeros and ones
    place = dict(zip(every, rng.normal(size=(len(every), WIDTH))))
    return Signals(seen, log, np.array([place[name] for name in seen.values()]), 0.5)


def made_up(size, line: Line, rng) -> tuple["d73.Made", list]:
    whole, scored, types = d73_trial.drawn_pool(size, rng)
    fallen, stay = [r["id"] for r in whole.routes if r["failed"]], {r["id"] for r in scored.routes if r["failed"]}
    found = signals(whole, line, rng)
    at = [i for i, drive in enumerate(fallen) if drive in stay]
    ids = [fallen[i] for i in at]
    points = [found.points[at] + rng.normal(0, found.noise, (len(at), WIDTH)) for _ in size.groups]
    captions = [d72.cut_once(x, ids, k) for x, k in zip(points, size.groups)]
    kinds = run.ranked([(f"kind {k}", [fallen[i] for i in np.flatnonzero(found.log[:, k])]) for k in range(WIDTH)])
    bench = d72.Bench("made up", scored, types, {}, {run.ROW: captions}, {})
    return d73.Made(bench, ids, [], None, points), kinds


def one_pool(size, line: Line, rng) -> dict:
    """The words before the limit of four types, so that UniAD's size gets its counts like the other two."""
    made, kinds = made_up(size, line, rng)
    with d73.places_kept(), patch.object(d72, "TRIES", DEALS), patch.object(d73, "LEAST_TYPES", 0):
        board, lists = d73.Board(made.bench), run.lists_of(made, kinds)
        if lists.faults:
            raise RuntimeError(f"check 3 failed on a made-up pool: {lists.faults}")
        forms = {way: lists.forms[name] for way, name in run.WAYS.items()}
        printed = d72.summary(board.lead(lists.forms[run.PRINTED]))
        return {"L0": printed["point"], "L0_side": run.side(printed), "L1": [float(board.lead(form)[0]) for form in forms.values()],
                "joint": run.joint_word(0, {way: run.row_named(board, form)[0] for way, form in forms.items()}),
                "deals": all(run.deal_word(board, form) == d63.ABOVE for form in forms.values()), "groups_of_the_log": len(lists.forms[run.WAY_1].log[0])}


def one_rate(size, line: Line, rng) -> dict:
    made, kinds = made_up(size, line, rng)
    with d73.places_kept():
        board = d73.Board(made.bench)
        return run.false_winners(board, made, {name: form for name, form in run.lists_of(made, kinds).forms.items() if name != run.SAME_FAILURES})


# ---------------------------------------------------------------- the parts

def kept_lines(path: Path) -> list[dict]:
    """The pools so far. Their numbers must run from 0 without a gap, which two calls at one time on the same file would break."""
    pools = [json.loads(text) for text in path.read_text().splitlines()] if path.exists() else []
    if [pool["pool"] for pool in pools] != list(range(len(pools))):
        raise SystemExit(f"{path}: the pools are not numbered in order")
    return pools


def go_on(path: Path, wanted: int, stream: tuple, one) -> None:
    """Goes on where the last call stopped. The random stream of a pool is its number, so a stop changes nothing."""
    end, done = time.time() + SECONDS, len(kept_lines(path))
    with path.open("a") as out:
        while done < wanted and time.time() < end:
            out.write(json.dumps({"pool": done, **one(np.random.default_rng([run.STREAM, *stream, done]))}) + "\n")
            done += 1
    print(f"{path.name}: {done} of {wanted}{', done' if done == wanted else ''}", flush=True)


def tally(pools: list[dict]) -> dict:
    return {"pools": len(pools), "joint": dict(Counter(pool["joint"] for pool in pools)),
            "with_both_deals": dict(Counter(pool["joint"] for pool in pools if pool["deals"])), "L0_above": sum(pool["L0_side"] == 1 for pool in pools),
            "L0_below": sum(pool["L0_side"] == -1 for pool in pools), "mean_L0": float(np.mean([pool["L0"] for pool in pools])),
            "mean_L1": np.mean([pool["L1"] for pool in pools], axis=0).tolist()}


def write(temp: Path) -> None:
    found = {}
    for number, size in enumerate(SIZES):
        rows = []
        for at, line in enumerate(lines_of(size)):
            pools = kept_lines(temp / f"{number}-{at}.jsonl")
            if len(pools) != POOLS:
                raise SystemExit(f"{size.name}, line {at}: not done")
            groups = [pool["groups_of_the_log"] for pool in pools]
            rows.append({**line._asdict(), "all": tally(pools), "L0_includes_0": tally([pool for pool in pools if not pool["L0_side"]]),
                         "groups_of_the_log": [min(groups), max(groups)]})
        rates = kept_lines(temp / f"{number}-winners.jsonl")
        if len(rates) != RATE_POOLS:
            raise SystemExit(f"{size.name}: the 1,000 tries are not done")
        found[size.name] = {"lines": rows, "rows_named": rates}
    RESULTS.write_text(json.dumps({"protocol_commit": "e8930023", "deals": DEALS, "tries": run.TRIES, "sizes": found}, indent=1) + "\n")


# ---------------------------------------------------------------- markdown

WORDS = ("captions above both ways", "captions above one way only", "neither above", "the ways disagree", "the log above one way only", "the log above both ways")


def counts_of(joint: dict) -> str:
    return ", ".join(str(sum(count for word, count in joint.items() if word.startswith(name))) for name in WORDS)


def tables() -> None:
    sizes = json.loads(RESULTS.read_text())["sizes"]
    for name, found in sizes.items():
        print(f"\n### {name}'s size\n\n| World | L0 above 0, below 0 | Joint words, all {POOLS} pools | Where L0 includes 0 | `Both ways` with both deals: captions, the log | "
              "Mean L0; L1 of way 1, way 2 |\n" + "|---|" + "---:|" * 5)
        for line in found["lines"]:
            every, tied = line["all"], line["L0_includes_0"]
            both = ", ".join(str(every["with_both_deals"].get(word, 0)) for word in (WORDS[0], WORDS[-1]))
            print(f"| {line['world']}, p {line['p'][0]:g} and {line['p'][1]:g} | {every['L0_above']}, {every['L0_below']} | {counts_of(every['joint'])} | "
                  f"{counts_of(tied['joint'])} (of {tied['pools']}) | {both} | {every['mean_L0']:+.3f}; {every['mean_L1'][0]:+.3f}, {every['mean_L1'][1]:+.3f} |")
    print("\n| Size, 8 pools | Tries | Printed lists: captions; the log | Way 1 | Way 2 |\n|---|---|---:|---:|---:|")
    for name, found in sizes.items():
        for kind in (run.SIGNAL, run.TYPES):
            spans = [[f"{min(counts)} to {max(counts)}" for counts in zip(*(pool[kind][form] for pool in found["rows_named"]))] for form in (run.PRINTED, run.WAY_1, run.WAY_2)]
            print(f"| {name} | {kind} | " + " | ".join("; ".join(span) for span in spans) + " |")


# ---------------------------------------------------------------- made-up copies of Chris's folders

def script(*parts) -> None:
    subprocess.run([sys.executable, *map(str, parts)], check=True, capture_output=True, cwd=REPO)


def feature_file(path: Path, fails: dict, log: dict, whole_names: dict, rng) -> None:
    """Speeds follow behaviour's own names, and `infractions` holds the kinds of the log."""
    pace = {name: 8 * rng.random() for name in dict.fromkeys(whole_names.values())}
    meta = [json.dumps({"success": not failed, "failure_step": 50 if failed else None,
                        "infractions": {f"{MARK}kind{k}": int(failed and log[drive][k]) for k in range(WIDTH)}}) for drive, failed in fails.items()]
    speed = [pace[whole_names[drive]] if failed else 8 * rng.random() for drive, failed in fails.items()]
    np.savez(path, route_id=np.array(list(fails)), meta=np.array(meta), step=np.tile(5.0 * np.arange(12), (len(fails), 1)),
             ego_speed=np.array(speed)[:, None] + rng.normal(0, 0.5, (len(fails), 12)))


def text_file(names: dict, place: dict, noise: float, size, pool: str, rng) -> tuple[dict, dict]:
    """One marked word for each name, and one run of groups for each number in `size.groups`."""
    number = {drive: f"{MARK}id{i:04d}" for i, drive in enumerate(sorted(names))}
    word = {name: f"{MARK}word{chr(97 + i % 26)}{chr(97 + i // 26 % 26)}" for i, name in enumerate(dict.fromkeys(names.values()))}
    captions = [{"id": number[drive], "scene": f"{word[names[drive]]} road {rng.choice(['wet', 'dry'])}", "reason": f"{MARK}reason", "mode": "stopped"}
                for drive in number]
    middle, runs = np.array([place[drive] for drive in number]), []
    for k in size.groups:
        groups = d72.cut_once(middle + rng.normal(0, noise, middle.shape), list(number.values()), k)
        runs.append({"run": len(runs), "modes": [{"name": f"{MARK}mode {i}", "members": group} for i, group in enumerate(groups)]})
    return {pool: {"captions": captions, "runs": runs}}, {"mapping": {opaque: {"route": drive} for drive, opaque in number.items()}}


def pool_with_its_types(size, rng) -> tuple:
    """D73's made-up pool, drawn again until the study's rule for types counts as many as the real pool has."""
    while True:
        whole, scored, _ = d73_trial.drawn_pool(size, rng)
        if len(d66.read.primary_units(whole)) == size.types:
            return whole, scored


def pool_files(name: str, size, files: dict, log_file: Path, line: Line, rng) -> None:
    """One pool's files, with the real routes' ids. Groups are made by the study's own scripts."""
    manifest = json.loads((REPO / "configs/rollout/f2d-test-simlingo.manifest.json").read_text())
    real = {(run.views.pair_key(r), r["role"], r["seed"] - 101): r["id"] for r in manifest}
    whole, scored = pool_with_its_types(size, rng)
    route = {r["id"]: real[r["pair"].removesuffix(".0"), r["role"], int(r["id"].split()[-1])] for r in whole.routes}
    found, fails = signals(whole, line, rng), dict(sorted((route[r["id"]], bool(r["failed"])) for r in whole.routes))
    drives, behaviour = [route[drive] for drive in found.names], d67.shared_names(whole, rng, 0.1, 0.7)
    for path in [*files.values(), log_file]:
        for one in path if isinstance(path, list) else [path] if isinstance(path, Path) else []:
            one.parent.mkdir(parents=True, exist_ok=True)
    if name == "UniAD":
        files["manifest"].write_text(json.dumps(manifest))
    files["routes"].write_text("\n".join(json.dumps({"id": drive, "success": not failed}) for drive, failed in fails.items()))
    stay = {route[r["id"]] for r in scored.routes}
    if "keep" in files:
        files["keep"].write_text("\n".join(sorted(stay)))
    first = files["features"][0]
    feature_file(first, fails, dict(zip(drives, found.log)), {route[drive]: known for drive, known in behaviour.items()}, rng)
    script(EXPERIMENTS / "f2d-dev-simlingo/b3_behaviour.py", first, "--output", files[run.RIVAL])
    script(EXPERIMENTS / "f2d-dev-simlingo/b3_infractions.py", first, "--output", log_file)
    seen = {drive: known for drive, known in zip(drives, found.names.values()) if drive in stay}
    texts, mapping = text_file(seen, dict(zip(drives, found.points)), found.noise, size, files["pool"], rng)
    files["texts"].write_text(json.dumps(texts))
    files["mapping"].write_text(json.dumps(mapping))
    script(EXPERIMENTS / "h25-caption-cluster/to_axes.py", files["texts"], files["mapping"], "--pool", files["pool"], "--output", files[run.ROW])


def every_file(tfpp: Path, dev: Path) -> dict[str, dict]:
    more = d73.more_files(tfpp, dev)
    return {name: files | more[name] for name, (files, _) in d66.test_pools(tfpp, dev).items()}


def folders(root: Path, line: int, seed: int = 0) -> tuple[Path, Path]:
    """Made-up copies of both clones, with every file that the command opens."""
    tfpp, dev = root / "tfpp", root / "dev"
    for number, (name, files) in enumerate(every_file(tfpp, dev).items()):
        size = SIZES[number]
        pool_files(name, size, files, run.log_files(tfpp, dev)[name][0], lines_of(size)[line], np.random.default_rng([run.STREAM, 9, seed, number, line]))
    return tfpp, dev


def lines_for(tfpp: Path, dev: Path) -> tuple[dict, dict]:
    """The two gate lines of each made-up pool, which stand in for the comparison table's."""
    first, second, pools = {}, {}, every_file(tfpp, dev)
    for name, files in pools.items():
        made, _ = d73.read_made(name, files)
        with d73.places_kept():
            board, bench = d73.Board(made.bench), made.bench
            rows = bench.captions[run.ROW], bench.stored[run.RIVAL]
            scores = " vs ".join(f"{bench.row(row)[run.LOCKED][0]:.3f}" for row in rows)
            first[name] = f"{len(bench.whole.ids)} routes, {len(made.ids)} failing, {len(bench.units)} units, {scores}, {d63.d62.show(d72.summary(board.lead(rows)))}"
            second[name] = run.gate_line(board, run.as_printed(run.stored_kinds(run.log_files(tfpp, dev)[name][0]), made.ids))
    return first, second


def command(tfpp: Path, dev: Path, gates: tuple[dict, dict]) -> None:
    """D73's own main on made-up folders. Only the numbers of the comparison table are other ones."""
    tables_line, logs, load = d66.test_pools, run.log_files, d72.load_module

    def loaded(name: str, path: Path):
        return run if path == HERE / "run.py" else load(name, path)
    with patch.object(d66, "test_pools", lambda *at: {name: (files, gates[0][name]) for name, (files, _) in tables_line(*at).items()}), \
            patch.object(run, "log_files", lambda *at: {name: (path, gates[1][name]) for name, (path, _) in logs(*at).items()}), \
            patch.object(d72, "load_module", loaded):
        d73.main(tfpp, dev)


def break_the_log(tfpp: Path, dev: Path) -> None:
    """The first pool's file is missing, the second one is broken, and the third belongs to another list."""
    gone, odd, other = (path for path, _ in run.log_files(tfpp, dev).values())
    gone.unlink()
    odd.write_text('{"axes": [{"name": "' + MARK)
    kinds = json.loads(other.read_text())
    other.write_text(json.dumps({**kinds, "axes": kinds["axes"][1:]}))


def on_folders(root: Path, line: int, broken_log: bool) -> None:
    tfpp, dev = folders(root, line)
    gates = lines_for(tfpp, dev)
    if broken_log:
        break_the_log(tfpp, dev)
    before = sorted((str(path), path.stat().st_mtime_ns) for path in root.rglob("*"))
    start = time.time()
    command(tfpp, dev, gates)
    same = before == sorted((str(path), path.stat().st_mtime_ns) for path in root.rglob("*"))
    print(f"[trial: {time.time() - start:.0f} seconds; the folders are {'unchanged' if same else 'CHANGED'}]")


def main(part: str, *rest: str) -> None:
    if part == "count":
        for line in map(int, rest[2:]):
            size = SIZES[int(rest[1])]
            go_on(Path(rest[0]) / f"{rest[1]}-{line}.jsonl", POOLS, (int(rest[1]), line), lambda rng, size=size, line=line: one_pool(size, lines_of(size)[line], rng))
    elif part == "winners":
        size = SIZES[int(rest[1])]
        go_on(Path(rest[0]) / f"{rest[1]}-winners.jsonl", RATE_POOLS, (int(rest[1]), 7), lambda rng: one_rate(size, lines_of(size)[1], rng))
    elif part == "write":
        write(Path(rest[0]))
    elif part == "tables":
        tables()
    elif part == "folders":
        on_folders(Path(rest[0]), int(rest[1]), "broken" in rest)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*(sys.argv[1:] or [""]))
