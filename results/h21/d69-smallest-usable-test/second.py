"""D69, counted again by a second reader with a program of its own. On made-up pools only.

Written after reading D69's plan, program and report, so it is not blind. It imports nothing of the study: pools, lists, score, deals and the
no-reading rule are written again from the plans of D67 and D69. It opens no data file. The sizes of the types stand below as numbers.

Fixed before the run, and committed before it:
- CELLS are the shapes on which a word of the report hangs: the three pools of this study, and grid shapes beside the 80% or the 20% line.
- 1,600 tries a shape, 199 deals a pool. A try without a reading counts as not found, as in D69's plan.
- Each count of D69 (no reading, 0%, 20%, 30%, 50%) stands beside the one here with a Fisher test. A p below 0.001 means that a fault is looked
  for first. A word of D69 holds if the share here lies on the same side of the line. `at the line` holds in any case.
- Two additions, post hoc and without a word:
  (a) A link that goes with the pair: all failing drives of 20%, 30% or 50% of the pairs name their type, and the other pairs never do. In D69 each
      drive draws for itself. If power falls by more than 10 points here, the report must say that its sizes need drives that name apart.
  (b) A perfect list, whose groups are the true types. If the deal finds it in fewer than 95% of the readable tries, a `no` there can also mean
      that the pool has too few deals, and the report must say so.

Second part, planned after the first 23 shapes were read (commit d9b725b3), and committed before its run. No word of D69 fell. But (a) power fell by up
to 31 points, and (b) the perfect list was found in 79% to 93% of the readable tries at three shapes with 10 pairs. So the other 65 shapes of the grid
are counted too, with the same program and tries:
- (a) `sizes` prints the smallest size for a link that goes with the pair, by D69's rule: the 95% interval of the found links lies above 80%, there and at
  every larger size. With 1,600 tries this needs 1,312 found links. The same table for D69's own link stands beside it.
- (b) `sizes` lists the shapes that D69 calls readable and where the perfect list gets a yes in fewer than 80% of all tries.

    PYTHONPATH=src python results/h21/d69-smallest-usable-test/second.py 80      # counts missing shapes, starts none after 80 seconds
    PYTHONPATH=src python results/h21/d69-smallest-usable-test/second.py read    # beside results.json
    PYTHONPATH=src python results/h21/d69-smallest-usable-test/second.py sizes   # the second part
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass
from itertools import product
from math import ceil, factorial, prod
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, fisher_exact

HERE = Path(__file__).resolve().parent
OUT = HERE / "second.json"
TRIES, DEALS, RUNS, PLACES = 1600, 199, 6, 10
TYPE_PAIRS = np.array([10] * 3 + [5] * 14)  # Fail2Drive's test routes. The last type is Wall, which never counts
TYPES = len(TYPE_PAIRS)
LINKS = (0, 0.2, 0.3, 0.5)
KINDS = [(link, False) for link in LINKS] + [(link, True) for link in LINKS[1:]]  # the link, and whether it goes with the pair
NAMED = {"UniAD's size": (2, 10, 837, 6, 1), "H29's shape": (5, 16, 340, 6, 1), "SimLingo's test pool": (7, 32, 357, 6, 1),
         "many failures, 2 types": (2, 40, 3348, 6, 4)}  # types, pairs, failing drives, seeds, copies of every road
FIRST = [(1, 2, 16), (1, 3, 16), (1, 2, 40), (1, 3, 40), (1, 5, 80), (3, 2, 10), (3, 5, 32), (3, 7, 32), (3, 10, 40), (3, 10, 80), (6, 2, 16),
         (6, 2, 20), (6, 2, 32), (6, 2, 40), (6, 3, 20), (6, 3, 40), (6, 5, 10), (6, 5, 40), (6, 10, 32)]
SEEDS, COUNTED, SIZES = (1, 3, 6), (2, 3, 5, 7, 10), (10, 16, 20, 32, 40, 80, 160)


def is_run(seeds: int, types: int, pairs: int) -> bool:
    """D69's grid: five failing drives a type, two pairs a type, and one shape cut for time."""
    return pairs >= 5 * types if seeds == 1 else pairs >= 2 * types and (types, pairs) != (10, 20)


GRID = FIRST + [cell for cell in product(SEEDS, COUNTED, SIZES) if is_run(*cell) and cell not in FIRST]


def grid_shape(seeds: int, types: int, pairs: int) -> tuple:
    copies = ceil(pairs * (2 if seeds == 1 else 1) / (6 * types))
    return types, pairs, round(357 * seeds * copies / 6), seeds, copies


CELLS = {**NAMED, **{f"{s} seeds, {t} types, {p} pairs": grid_shape(s, t, p) for s, t, p in GRID}}


@dataclass
class Failures:
    """The failing drives of one pool. `card` is the drive's place among the failing pairs behind the counted types, or -1."""
    type: np.ndarray
    pair: np.ndarray
    has_object: np.ndarray
    card: np.ndarray
    label: np.ndarray  # for each failing pair behind the types: which counted type
    hits: np.ndarray   # and how many of its drives fail


# ---------------------------------------------------------------- pools

def split_pairs(rng, sizes: np.ndarray, types: int, pairs: int) -> tuple[np.ndarray, np.ndarray]:
    """The counted types, and how many failing pairs each has. Pairs of one type are alike, so numbers are enough."""
    drawn = rng.permutation(TYPES - 1)[:types]
    while sizes[drawn].sum() < pairs:
        drawn = rng.permutation(TYPES - 1)[:types]
    split = rng.multivariate_hypergeometric(sizes[drawn], pairs)
    while split.min() < 2:
        split = rng.multivariate_hypergeometric(sizes[drawn], pairs)
    return drawn, split


def failing_drives(rng, pairs: int, seeds: int) -> np.ndarray:
    """Failing drives of each pair, at least one a pair and five in all."""
    hits = np.zeros(pairs, int)
    while hits.sum() < 5:
        hits[:] = 0
        while (none := hits == 0).any():
            hits[none] = rng.binomial(seeds, rng.beta(0.8, 0.9, none.sum()))
    return hits


def made_up_failures(rng, types: int, pairs: int, failing: int, seeds: int, copies: int) -> Failures:
    sizes = TYPE_PAIRS * copies
    drawn, split = split_pairs(rng, sizes, types, pairs)
    while seeds == 1 and split.min() < 5:
        drawn, split = split_pairs(rng, sizes, types, pairs)
    hits = np.concatenate([failing_drives(rng, n, seeds) for n in split])
    first, type_of = np.cumsum(sizes) - sizes, np.repeat(np.arange(TYPES), sizes)
    behind = np.concatenate([first[t] + np.arange(n) for t, n in zip(drawn, split)])
    weight = rng.gamma(0.5, size=(2, len(type_of))) + 0.01  # row 0 with the object, row 1 the twins
    weight[0, np.isin(type_of, drawn)] = 0
    with np.errstate(divide="ignore"):
        finish = rng.exponential(size=weight.size * seeds) / np.repeat(weight.ravel(), seeds)
    role, other = np.divmod(np.argsort(finish)[:failing - hits.sum()] // seeds, len(type_of))
    pair = np.concatenate([np.repeat(behind, hits), other])
    card = np.concatenate([np.repeat(np.arange(pairs), hits), np.full(len(other), -1)])
    return Failures(type_of[pair], pair, np.concatenate([np.ones(hits.sum(), bool), role == 0]), card, np.repeat(np.arange(types), split), hits)


# ---------------------------------------------------------------- lists, as (groups, failing drives) of True and False

def names(rng, pool: Failures, link: float, with_the_pair: bool, follow: float) -> np.ndarray:
    """What each failing drive is known by, as a number: its type, else its pair, else nothing that another drive shares."""
    drives, pairs = len(pool.pair), pool.pair.max() + 1
    draw = rng.random(pairs)[pool.pair] if with_the_pair else rng.random(drives)
    name = np.where(rng.random(drives) < follow, TYPES + pool.pair, TYPES + pairs + np.arange(drives))
    return np.unique(np.where((draw < link) & pool.has_object, pool.type, name), return_inverse=True)[1]


def caption_run(rng, name: np.ndarray) -> np.ndarray:
    share = rng.dirichlet(np.full(rng.integers(8, 11), 5.0))
    groups = rng.choice(len(share), name.max() + 1, p=share)[name] == np.arange(len(share))[:, None]
    groups = groups[groups.any(axis=1)]
    return groups[np.argsort(-groups.sum(axis=1), kind="stable")]


def rival_list(rng, name: np.ndarray) -> np.ndarray:
    """Three single drives come off first, then the largest part is cut in two again and again. Cuts into 2, 3, 5, 6, 7 ... parts fill ten places."""
    parts, found = [np.lexsort((rng.random(len(name)), rng.random(name.max() + 1)[name]))], {}
    for cut in range(2, 14):
        at = int(np.argmax([len(part) for part in parts]))
        whole = parts[at]
        if cut < 5:
            taken = np.isin(np.arange(len(whole)), rng.integers(len(whole)))
        else:
            taken = np.arange(len(whole)) < round(len(whole) * rng.uniform(0.25, 0.75))
        parts[at] = whole[~taken]
        parts.append(whole[taken])
        if cut != 4:
            found.update((frozenset(part.tolist()), None) for part in sorted(parts, key=len, reverse=True))
    return np.array([np.isin(np.arange(len(name)), list(part)) for part in list(found)[:PLACES]])


# ---------------------------------------------------------------- the score, the deal and its reading

def scores(groups: np.ndarray, card: np.ndarray, hits: np.ndarray, dealt: np.ndarray) -> np.ndarray:
    """For every deal (deals, pairs, types): the best overlap among the first k groups, averaged over k = 1 to 10 and over the types."""
    behind = card >= 0
    in_pair = groups[:, behind].astype(float) @ np.eye(len(hits))[card[behind]]
    both = in_pair @ dealt
    either = groups.sum(axis=1)[None, :, None] + (hits @ dealt)[:, None, :] - both
    best = np.maximum.accumulate(both / either, axis=1)
    return ((best.sum(axis=1) + (PLACES - len(groups)) * best[:, -1]) / PLACES).mean(axis=1)


def deals(rng, label: np.ndarray, hits: np.ndarray, tries: int = DEALS) -> np.ndarray:
    """The true types first, then deals in which only pairs with equally many failing drives trade."""
    labels = np.tile(label, (tries + 1, 1))
    labels[1:, np.argsort(hits, kind="stable")] = label[np.argsort(hits + rng.random((tries, len(hits))), axis=1)]
    return np.eye(label.max() + 1)[labels]


def no_reading(label: np.ndarray, hits: np.ndarray) -> str | None:
    together = [np.bincount(label[hits == n]) for n in np.unique(hits)]
    if 3 * sum(c.sum() for c in together if np.count_nonzero(c) == 1) > len(hits):
        return "cannot trade"
    unchanged = prod(prod(factorial(int(n)) for n in c) / factorial(int(c.sum())) for c in together)
    return "too few deals" if unchanged >= 0.05 else None


def says_yes(lead: np.ndarray) -> bool:
    return int((lead[1:] >= lead[0] - 1e-12).sum()) + 1 <= 0.05 * len(lead)


def one_try(cell: int, attempt: int) -> tuple[str | None, list[bool]]:
    rng = np.random.default_rng([6902, cell, attempt])
    pool = made_up_failures(rng, *list(CELLS.values())[cell])
    dealt, found = deals(rng, pool.label, pool.hits), []

    def score(groups):
        return scores(groups, pool.card, pool.hits, dealt)

    for link, with_the_pair in KINDS:
        name = names(rng, pool, link, with_the_pair, 0.6)
        rival = score(rival_list(rng, names(rng, pool, 0, False, 0.7)))
        found.append(says_yes(np.median([score(caption_run(rng, name)) for _ in range(RUNS)], axis=0) - rival))
    perfect = np.array([(pool.card >= 0) & (pool.label[pool.card] == t) for t in range(pool.label.max() + 1)])
    return no_reading(pool.label, pool.hits), [*found, says_yes(score(perfect) - rival)]


def count(cell: int) -> dict:
    with Pool(2) as workers:
        tries = workers.starmap(one_try, [(cell, attempt) for attempt in range(TRIES)], chunksize=20)
    read = [found for reason, found in tries if reason is None]
    return {"no_reading": {why: sum(reason == why for reason, _ in tries) for why in ("cannot trade", "too few deals")},
            "yes": np.sum(read, axis=0).tolist()}


# ---------------------------------------------------------------- beside D69

def holds(name: str, old: dict, new: dict) -> list[str]:
    """The words of D69 (800 tries) that fall on the other side of their line here."""
    unread, wrong = sum(old["no_reading"].values()), []
    if (unread > 160) != (sum(new["no_reading"].values()) > 0.2 * TRIES):
        wrong.append(f"{name}: read or not")
    for n, link in enumerate(LINKS[1:], 1):
        side = 0 if unread > 160 else 1 if old["yes"][n] >= 663 else -1 if old["yes"][n] <= 617 else 0
        if side * (new["yes"][n] - 0.8 * TRIES) < 0:
            wrong.append(f"{name}: {link:.0%} link")
    return wrong


def beside(before: dict, now: dict) -> str:
    lines = ["| Shape | No reading | 0% | 20% link | 30% link | 50% link | The link goes with the pair: 20%, 30%, 50% | Perfect list, of the readable |",
             "|---|---|---|---|---|---|---|---|"]
    ps, wrong = [], []
    for name, new in now.items():
        old, cells = before[name], []
        wrong += holds(name, old, new)
        for a, b in [(sum(old["no_reading"].values()), sum(new["no_reading"].values())), *zip(old["yes"], new["yes"])]:
            ps.append((float(fisher_exact([[a, 800 - a], [b, TRIES - b]]).pvalue), name))
            cells.append(f"{a / 8:.1f}, {b / TRIES:.1%}" + (f" (p {ps[-1][0]:.3f})" if ps[-1][0] < 0.05 else ""))
        readable = TRIES - sum(new["no_reading"].values())
        lines.append(f"| {name} | {' | '.join(cells)} | {', '.join(f'{n / TRIES:.0%}' for n in new['yes'][4:7])} | {new['yes'][7] / readable:.1%} |")
    below = {limit: sum(p < limit for p, _ in ps) for limit in (0.05, 0.01, 0.001)}
    return "\n".join([*lines, "", f"{len(ps)} comparisons, p below: {below}, smallest {min(ps)}", f"words that do not hold: {wrong or 'none'}"])


def smallest(now: dict, seeds: int, types: int, kind: int) -> str:
    """D69's rule for the smallest usable size, with the tries of this program, and how often the next smaller size finds the link."""
    found = {p: now[f"{seeds} seeds, {types} types, {p} pairs"]["yes"][kind] for p in SIZES if is_run(seeds, types, p)}
    enough = [p for p in found if all(binomtest(n, TRIES).proportion_ci(0.95, method="exact").low > 0.8 for q, n in found.items() if q >= p)]
    if not enough:
        return "more than 160"
    below = [n for p, n in found.items() if p < enough[0]]
    return f"{enough[0]} ({f'{below[-1] / TRIES:.0%}' if below else 'smallest run'})"


def sizes(now: dict) -> str:
    lines = []
    for title, kinds in (("Each drive draws for itself, as in D69", (3, 2, 1)), ("The link goes with the pair", (6, 5, 4))):
        lines += [title, "| Seeds | Types | 50% link | 30% link | 20% link |", "|---:|---:|---|---|---|"]
        lines += [f"| {s} | {t} | " + " | ".join(smallest(now, s, t, kind) for kind in kinds) + " |" for s, t in product(SEEDS, COUNTED)]
    lines += ["", "Readable by D69's rule, but a perfect list gets a yes in fewer than 80% of all tries:"]
    lines += [f"{name}: no reading {unread / TRIES:.1%}, perfect list {cell['yes'][7] / TRIES:.1%}" for name, cell in now.items()
              if (unread := sum(cell["no_reading"].values())) <= 0.2 * TRIES and cell["yes"][7] < 0.8 * TRIES] or ["none"]
    return "\n".join(lines)


def main(part: str) -> None:
    now, start = json.loads(OUT.read_text()) if OUT.exists() else {}, time.monotonic()
    if part == "read":
        print(beside(json.loads((HERE / "results.json").read_text()), now))
        return
    if part == "sizes":
        print(sizes(now))
        return
    for cell, name in enumerate(CELLS):
        if name not in now and time.monotonic() - start < float(part):
            now[name] = count(cell)
            OUT.write_text(json.dumps(now) + "\n")
    print(f"{len(now)} of {len(CELLS)} shapes counted, {time.monotonic() - start:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1])
