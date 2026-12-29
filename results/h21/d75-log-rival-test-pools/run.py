"""D75 (post hoc for the test pools): do captions rank above the infraction log, as printed and with both lists in one form?

Protocol docs/research/experiments/d75-log-rival-test-pools/protocol.md (e8930023), committed before this file. It has no command of its own: D73's
run.py calls main() after its last line, so Chris runs one command. The pool's reader, the scorer, the deals and the word rules are D66's, D72's and
D73's, imported. This file writes nothing and prints totals only: no route, description, group name, kind of rule break or failure type.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

REPO = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("d75_d73_run", REPO / "results/h21/d73-list-rule-test-pools/run.py")
d73 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = d73
_spec.loader.exec_module(d73)
d72, d66, d63, d62, views, recipe, Stop = d73.d72, d73.d66, d73.d63, d73.d62, d73.views, d73.recipe, d73.Stop
real_pool = d66.real_pool

ROW, RIVAL, LOCKED = d73.ROW, d73.RIVAL, d73.LOCKED
PRINTED, SAME_FAILURES, WAY_1, WAY_2 = "printed lists", "the log's list from the same failures", "Way 1, both lists separate", "Way 2, both lists nested"
WAYS = {1: WAY_1, 2: WAY_2}
CAPTIONS, THE_LOG = "captions", "the log"
TRIES, FAIR, STREAM = 1000, d66.FAIR, 75
SIGNAL, TYPES = "without a signal", "shuffled types"


def log_files(tfpp: Path, dev: Path) -> dict[str, tuple[Path, str]]:
    """The log's list as it was scored, and its score and its lead over behaviour in the record (protocol, gate 2)."""
    savio, uniad = tfpp / "results/savio", dev / "results/savio/f2d-views/uniad-test-final-20261122-1744"
    return {"SimLingo": (savio / "f2d-dev/simlingo/sprint/b3_infraction.json", "0.147, +0.016 [-0.011, 0.051]"),
            "TF++": (savio / "f2d-heldout/tfpp/b3_infraction.json", "0.106, +0.040 [0.013, 0.076]"),
            "UniAD": (uniad / "rows/b3_infraction.json", "0.044, +0.015 [0.002, 0.042]")}


# ---------------------------------------------------------------- the log's kinds: a list of (kind, failing drives), largest first

def ranked(kinds: list) -> list[tuple[str, list[str]]]:
    return sorted(((name, group) for name, group in kinds if group), key=lambda item: (-len(item[1]), item[0]))


def stored_kinds(path: Path) -> list:
    return [(str(axis["name"]), [str(drive) for drive in axis["rollouts"]]) for axis in json.loads(path.read_text())["axes"]]


def kinds_again(path: Path) -> list:
    """The rule of b3_infractions.py, from the two fields of a feature file that it reads."""
    with np.load(path) as cache:
        drives = [(str(route), json.loads(str(meta))) for route, meta in zip(cache["route_id"], cache["meta"], strict=True)]
    groups: dict[str, list[str]] = {}
    for drive, meta in drives:
        if not meta["success"]:
            for kind in [kind for kind, broken in meta["infractions"].items() if broken] or ["no_recorded_infraction"]:
                groups.setdefault(kind, []).append(drive)
    return ranked(list(groups.items()))


def as_printed(kinds: list, scored: list[str]) -> list:
    """The places that the comparison table counts: the first ten different groups, cut to the scored drives after that."""
    return d66.places([[group for _, group in kinds]], set(scored))


def gate_line(board, log: list) -> str:
    lead = d72.summary(board.lead((log, board.bench.stored[RIVAL])))
    return f"{board.bench.row(log)[LOCKED][0]:.3f}, {d62.show(lead)}"


def fault_of(kinds: list, known: set[str], scored: list[str]) -> str | None:
    """What b3_infractions.py never writes. The gate's three decimals can miss it (protocol, gate 3, and D66's rule for unknown routes)."""
    groups = [group for _, group in kinds]
    if any(len(set(group)) < max(len(group), 1) for group in groups):
        return "has a group that is empty or holds a drive twice"
    if len({name for name, _ in kinds}) < len(kinds):
        return "has two groups with one name"
    if d73.drives_of(groups) - known:
        return "names routes that the pool's manifest does not have"
    return "leaves out scored failing drives" if set(scored) - d73.drives_of(groups) else None


def log_kinds(board, made, sources: list[tuple], line: str, known: set[str]) -> tuple[list, str, list[str]]:
    """The first list that gives the log's printed numbers: the stored one, else one made again from a feature file. Also why the others did not serve."""
    reasons = []
    for path, reader, how in sources:
        try:
            kinds = d73.opened(path, reader)
        except Stop as reason:
            reasons.append(str(reason))
            continue
        mine, fault = gate_line(board, as_printed(kinds, made.ids)), fault_of(kinds, known, made.ids)
        if mine == line and not fault:
            return kinds, how, reasons
        reasons.append(f"{path} {fault}" if fault else f"{path} gives the log {mine}, and the record has {line}")
    raise Stop("; ".join(reasons))


def same_failures(kinds: list, scored: list[str]) -> list:
    """Drives that are not scored leave first, then the kinds are ranked again."""
    stay = set(scored)
    return ranked([(name, [drive for drive in group if drive in stay]) for name, group in kinds])


# ---------------------------------------------------------------- the lists

class Form(NamedTuple):
    """Both rows in one form. Each row is a list of runs, and the log has one run."""
    captions: list
    log: list


def kinds_table(kinds: list, ids: list[str]) -> np.ndarray:
    """One row a drive, one column a kind, zeros and ones."""
    at, table = {drive: i for i, drive in enumerate(ids)}, np.zeros((len(ids), len(kinds)))
    for column, (_, group) in enumerate(kinds):
        table[[at[drive] for drive in group], column] = 1
    return table


def nested_log(separate: list, table: np.ndarray, ids: list[str]) -> list:
    """Way 2 for the log: whole groups joined by their mean kinds, and the recipe's cuts up to the number of groups. A later cut could only split a
    group by chance."""
    at, points, last = {drive: i for i, drive in enumerate(ids)}, np.zeros(table.shape), len(separate)
    for group in separate:
        rows = [at[drive] for drive in group]
        points[rows] = table[rows].mean(axis=0)
    cuts = (*(k for k in range(2, last) if k in recipe.CUTS or k > max(recipe.CUTS)), last)
    return d72.groups_of(recipe.axes_from(points, d72.everyone(ids), ids, "", cuts=cuts, budget=1))[:d72.PLACES]


def whole_groups_only(groups: list, nested: list) -> bool:
    return d72.fits_tree(nested, nested) and all(set(group) <= set(big) or not set(group) & set(big) for group in groups for big in nested)


class Lists(NamedTuple):
    forms: dict  # name -> Form, or None where a way is not read
    beside: dict  # way 1 with two other rules for the log
    faults: list  # the lists that check 3 finds wrong


def lists_of(made, kinds: list) -> Lists:
    """Every list of the plan. The ways start from the log's kinds on the scored failures."""
    kept, ids = same_failures(kinds, made.ids), made.ids
    table, separate = kinds_table(kept, ids), d72.one_kind_each(kept)
    captions, nested, joined = made.captions, d73.nested_lists(made), nested_log(separate, table, ids)
    faults = [] if not d72.list_faults(separate, None, ids) else ["way 1"]
    right = whole_groups_only(separate, joined) and (nested is None or d73.nested_is_right(made, nested))
    faults += [] if right else ["way 2"]
    forms = {PRINTED: Form(captions, as_printed(kinds, ids)), WAY_1: None if "way 1" in faults else Form(captions, [separate]),
             WAY_2: Form(nested, [joined]) if nested and not faults else None}
    if d73.drives_of([group for _, group in kinds]) != set(ids):
        forms[SAME_FAILURES] = Form(captions, as_printed(kept, ids))
    beside = {"a drive stays in the smallest group that names it": Form(captions, [d72.one_kind_each(kept, rarest=True)]),
              "the kinds in one tree, cut once": Form(captions, [d72.cut_once(table, ids, k) for k in made.counts])}
    return Lists(forms, beside, faults)


# ---------------------------------------------------------------- the words

def side(cell: dict) -> int:
    """1 if the interval names the captions, -1 if it names the log, else 0."""
    return int(d72.above(cell)) - int(d72.below(cell))


def row_named(board, form: Form) -> tuple[int, int | None]:
    """The row that a way names. Close to 0 at least 6 of 11 random streams must name it, and their number is the second value."""
    cell = d72.summary(board.lead(form))
    if min(map(abs, cell["interval"])) > d72.NEAR:
        return side(cell), None
    sides = [side(d72.summary(board.lead(form, seed=seed))) for seed in d73.STREAMS]
    row = max((1, -1), key=sides.count)
    return row if sides.count(row) >= d73.ENOUGH else 0, sides.count(row)


def joint_word(types: int, named: dict[int, int | None]) -> str:
    if types < d73.LEAST_TYPES or None in named.values():
        return d72.CANNOT
    if set(named.values()) == {1, -1}:
        return "the ways disagree"
    for row, name in ((1, CAPTIONS), (-1, THE_LOG)):
        ways = [way for way, found in named.items() if found == row]
        if ways:
            return f"{name} above both ways" if len(ways) == 2 else f"{name} above one way only (way {ways[0]})"
    return "neither above"


def ahead(board, form: Form) -> str:
    """The row that is ahead at the point, whose lead the deals are asked about."""
    return CAPTIONS if board.lead(form)[0] >= 0 else THE_LOG


def deal_word(board, form: Form) -> str | None:
    return None if board.unread else board.dealt_word(form if ahead(board, form) == CAPTIONS else form[::-1])


def share(board, null: np.ndarray, value: float) -> str:
    """D66's rule for the digits: with two types a finer share could tell how each type's failures lie on its pairs."""
    return f"share {float(d63.shares(null, value)):.{4 if len(board.bench.units) > 2 else 2}f}"


# ---------------------------------------------------------------- how often a row is named when nothing is to be found

class Counts:
    """The locked score in every draw from the number of drives that each group has on each pair. A draw weighs whole pairs, and a pair has one type."""

    def __init__(self, board):
        bench, table = board.bench, board.dealer.table
        pairs, card = np.unique([views.pair_key(route) for route in bench.model.routes], return_inverse=True)
        self.index = {drive: i for i, drive in enumerate(bench.model.ids)}
        self.on_pair = np.eye(len(pairs))[card]
        self.of_a_type = self.on_pair * np.array([[d63.in_play(route)] for route in bench.model.routes])
        self.weights = np.zeros((len(pairs), bench.n_draws + 1))
        self.weights[card] = bench.draws(0).T
        self.table, self.units, unit_of = table, len(bench.units), dict(zip(table.pairs, table.labels))
        self.place = [table.pairs.index(pair) if pair in unit_of else -1 for pair in pairs]
        self.real = self.units_of(table.labels)

    def units_of(self, labels: np.ndarray) -> np.ndarray:
        """The type of every pair, from D63's cards."""
        return np.append(labels, d63.NO_UNIT)[self.place]

    def members(self, runs: list) -> np.ndarray:
        """(runs, ten places, drives). A list that is shorter ends in empty groups, which overlap with nothing."""
        full = [[*run, *[[]] * (d72.PLACES - len(run))] for run in runs]
        return np.array([views.membership([frozenset(group) for group in run], self.index) for run in full], float)

    def scores(self, members: np.ndarray, units: np.ndarray) -> np.ndarray:
        """The row's score at the point and in every draw: the median over its runs of the mean over the types."""
        every, inside = members @ self.on_pair, members @ self.of_a_type
        sizes, total = every @ self.weights, 0
        for unit in range(self.units):
            mine = units == unit
            both = inside[..., mine] @ self.weights[mine]
            whole = sizes + self.of_a_type[:, mine].sum(axis=0) @ self.weights[mine] - both
            total = total + np.maximum.accumulate(both / np.maximum(whole, 1), axis=1).mean(axis=1)
        return np.median(total / self.units, axis=0)


def random_captions(made, rng) -> tuple[list, list]:
    """D66's random captions: every run's group sizes, filled with drives in a random order."""
    order = sorted(made.ids)
    return [real_pool.fill([len(group) for group in run], rng.permutation(order)) for run in made.captions]


def filled_again(run: list, filled: list, nested: list) -> list:
    """A nested list joins whole groups of its run. The same groups are joined after they were filled again."""
    return [[drive for group, new in zip(run, filled, strict=True) if group and set(group) <= set(big) for drive in new] for big in nested]


def without_signal(made, forms: dict, attempt: int) -> dict[str, Form]:
    """The three forms with random captions (D66's stream) and with the log's drives shuffled. Sizes and overlaps stay."""
    captions = random_captions(made, np.random.default_rng([3, attempt]))
    swap = dict(zip(made.ids, np.random.default_rng([STREAM, 1, attempt]).permutation(made.ids)))
    out = {}
    for name, form in forms.items():
        row = captions if name != WAY_2 else [filled_again(*lists) for lists in zip(made.captions, captions, form.captions)]
        out[name] = Form(row, [[[swap[drive] for drive in group] for group in run] for run in form.log])
    return out


def rows_named(counts: Counts, forms: dict, units: np.ndarray) -> list[int]:
    """The row that the interval of each form names in one try. Lists that two forms share are scored once."""
    scored: dict[int, np.ndarray] = {}
    for runs in (runs for form in forms.values() for runs in form):
        if id(runs) not in scored:
            scored[id(runs)] = counts.scores(runs if isinstance(runs, np.ndarray) else counts.members(runs), units)
    return [side(d72.summary(scored[id(form.captions)] - scored[id(form.log)])) for form in forms.values()]


def false_winners(board, made, forms: dict) -> dict[str, dict[str, tuple[int, int]]]:
    """For no signal and for shuffled types: how often each form names the captions, and how often the log."""
    counts, table = Counts(board), board.dealer.table
    fixed = {id(runs): counts.members(runs) for form in forms.values() for runs in form}
    real = {name: Form(fixed[id(form.captions)], fixed[id(form.log)]) for name, form in forms.items()}
    for name, form in real.items():
        gap = counts.scores(form.captions, counts.real) - counts.scores(form.log, counts.real) - board.lead(forms[name])
        if np.abs(gap).max() > d72.CHECK_TOL:
            raise Stop("gate 3: the fast scorer gives another lead")
    found = {SIGNAL: [], TYPES: []}
    for attempt in range(TRIES):
        found[SIGNAL].append(rows_named(counts, without_signal(made, forms, attempt), counts.real))
        dealt = table.deal(d63.MAIN, 1, np.random.default_rng([STREAM, 2, attempt]))[0]
        found[TYPES].append(rows_named(counts, real, counts.units_of(dealt)))
    return {kind: {name: tuple(int(np.sum(np.array(tries)[:, i] == row)) for row in (1, -1)) for i, name in enumerate(forms)} for kind, tries in found.items()}


def too_often(count: int) -> bool:
    return d63.interval(count, TRIES)[0] > FAIR


def missing_support(row: int, deals: dict[int, str | None], named: dict[str, tuple[int, int]]) -> list[str]:
    """What a word for this row lacks: the deals of both L1, and fair counts in both forms (1 are the captions, -1 is the log)."""
    return [*(f"the deal of way {way}" for way, word in deals.items() if word != d63.ABOVE),
            *(f"false winners in way {way}" for way, name in WAYS.items() if too_often(named[name][row < 0]))]


# ---------------------------------------------------------------- output

def score_line(board, forms: dict) -> str:
    rows = {CAPTIONS: forms[PRINTED].captions, THE_LOG: forms[PRINTED].log}
    rows |= {"the log separate": forms[WAY_1].log} if forms[WAY_1] else {}
    rows |= {"captions nested": forms[WAY_2].captions, "the log nested": forms[WAY_2].log} if forms[WAY_2] else {}
    found = {name: board.score(runs) for name, runs in rows.items()}
    why = f"no mean over matched deals, because {board.unread}" if board.unread else f"in brackets the mean over {d72.TRIES:,} matched deals"
    return f"scores, {why}: " + ", ".join(f"{name} {score:.3f}" + (f" ({level:.3f})" if level is not None else "") for name, (score, level) in found.items())


def printed_lines(board, forms: dict) -> list[str]:
    """L0 with its word and its deal, and the log alone."""
    form = forms[PRINTED]
    lead, cell = board.lead(form)[0], d72.summary(board.lead(form))
    head = f"{PRINTED}: L0 {d62.show(cell)}, {d62.lead_word(cell['interval'])}"
    if board.unread:
        lines = [f"{head}; no reading of the matched deal, because {board.unread}"]
    else:
        null, own = board.dealt(form.captions) - board.dealt(form.log), board.dealt(form.log)
        score = board.bench.row(form.log)[LOCKED][0]
        follows = "follows the types" if d63.shares(own, score) <= d63.LEVEL else "not shown to follow the types"
        lines = [f"{head}; {board.dealt_word(form)}, matched {share(board, null, lead)} (mean lead {null.mean():+.3f})",
                 f"the log alone: {follows}, {share(board, own, score)}"]
    if SAME_FAILURES in forms:
        lines.append(f"{SAME_FAILURES}: L0 {d62.show(d72.summary(board.lead(forms[SAME_FAILURES])))}, no word rests on it")
    return lines


def way_line(board, form: Form | None, name: str, enough: bool) -> str:
    if form is None:
        return f"{name}: not read"
    head = f"{name}: L1 {d62.show(d72.summary(board.lead(form)))}"
    word = deal_word(board, form) if enough else None
    if word:
        return f"{head}; the lead of {ahead(board, form)} is {word}"
    return head + ("; the matched deal cannot be read for L1, which is no support" if enough else "")


def count_lines(found: dict) -> list[str]:
    def text(name: str, count: int) -> str:
        return f"{name} {count}, {'more often than 2.5%' if too_often(count) else 'not shown to be more often'}"
    dealt = "; ".join(f"{name}: {CAPTIONS} {up}, {THE_LOG} {down}" for name, (up, down) in found[TYPES].items())
    return [f"rows named in {TRIES:,} tries {SIGNAL} (random captions, the log's drives shuffled); a fair rule names each in about 2.5%",
            *(f"  {name}: {text(CAPTIONS, up)}; {text(THE_LOG, down)}" for name, (up, down) in found[SIGNAL].items()),
            f"the same tries with the real lists and {TYPES}, no word: {dealt}"]


def joint_line(word: str, board, forms: dict, streams: dict, found: dict) -> str:
    close = [f"way {way} in {count} of {len(d73.STREAMS)} streams" for way, count in streams.items() if count is not None]
    text = f"joint word: {word}" + (f" (close to the line, the row is named: {', '.join(close)})" if close else "")
    if not word.endswith("above both ways"):
        return text
    lacks = missing_support(1 if word.startswith(CAPTIONS) else -1, {way: deal_word(board, forms[name]) for way, name in WAYS.items()}, found[SIGNAL])
    return text + (f". No support, because of {' and '.join(lacks)}" if lacks else ". It has the support that the plan asks for")


def report(name: str, line: str, how: str, notes: list[str], board, made, lists: Lists) -> str:
    forms, enough = lists.forms, len(board.bench.units) >= d73.LEAST_TYPES
    main_forms = {key: forms[key] for key in (PRINTED, WAY_1, WAY_2) if forms[key]}
    named = {way: row_named(board, forms[key]) if enough and forms[key] else (None, None) for way, key in WAYS.items()}
    found = false_winners(board, made, main_forms)
    sizes = ", ".join(f"{len(form.log[0])} {words}" for key, words in ((PRINTED, "as printed"), (WAY_1, "separate"), (WAY_2, "nested")) if (form := forms[key]))
    lines = [f"{how}; groups of the log: {sizes}", *(f"did not serve: {note}" for note in notes), *(f"failed gate 3: {fault}" for fault in lists.faults),
             score_line(board, forms), *printed_lines(board, forms), *(way_line(board, forms[key], key, enough) for key in WAYS.values())]
    if enough:
        lines += [f"  beside way 1, no word rests on it: {key}: L1 {d62.show(d72.summary(board.lead(form)))}" for key, form in lists.beside.items()]
    word = joint_word(len(board.bench.units), {way: row for way, (row, _) in named.items()})
    lines += [joint_line(word, board, forms, {way: count for way, (_, count) in named.items()}, found), *count_lines(found)]
    return "\n".join([f"{name}: the log {line} over behaviour, as in the record", *(f"  {text}" for text in lines)])


def pool_text(name: str, files: dict, found: dict | None, stored: Path, line: str) -> str:
    if found is None:
        return d66.with_gone(f"{name}: D75 prints nothing, because D66's part did not finish on this pool", {"log": stored})
    made, failed = d73.read_made(name, files)
    sources = [(stored, stored_kinds, "the log's list as stored"),
               *((path, kinds_again, "the log's list made again from a feature file") for path in files["features"])]
    known = d73.opened(files["manifest"], lambda path: {str(route["id"]) for route in json.loads(path.read_text())})
    with d73.places_kept():
        board = d73.Board(made.bench)
        d73.same_as_d66(board, found["as_read"])
        kinds, how, notes = log_kinds(board, made, sources, line, known)
        return report(name, line, how, notes + [reason for reason in failed if reason.startswith("check 3")], board, made, lists_of(made, kinds))


def main(tfpp: Path, dev: Path, pools: dict[str, tuple[dict, dict | None]]) -> None:
    """`pools` holds each pool's files and what D66's reader found there, None where D66 stopped."""
    print("D75: captions against the infraction log, which groups failures by the kind of rule break and needs no model. L0 is the printed lead, L1 the lead "
          "when both lists have one form.\n", flush=True)
    for name, (stored, line) in log_files(tfpp, dev).items():
        try:
            text = pool_text(name, *pools[name], stored, line)
        except Stop as reason:
            text = d66.with_files(f"{name}: stopped, D75 prints nothing for this pool. {reason}", pools[name][0] | {"log": stored})
        except Exception as error:  # its message could hold a route or a name
            text = d66.with_files(f"{name}: stopped, D75 prints nothing for this pool. {type(error).__name__}, its message is withheld because it could hold a name",
                                  pools[name][0] | {"log": stored})
        print(text, end="\n\n", flush=True)
