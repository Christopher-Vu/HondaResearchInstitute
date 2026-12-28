"""Code audit r57, part 3: what the strict cut leaves and takes, read word by word. The samples, the vocabulary and the reader's classes are private.

    export OMP_NUM_THREADS=2 PYTHONPATH=src; A=results/h21/code-audit-20261228-r57; P=/opt/miniconda3/bin/python
    $P $A/words.py sample    # writes the private samples: no type, no route and no score beside a word
    $P $A/words.py score > $A/words.txt    # after classes.json was written by hand: counts, then the second cut
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

import base
import cuts
from base import d64

PRIVATE = Path.home() / "autoresearch-local/data/results/h29/r57"  # the one private folder this audit may write to
SAMPLES = {"left, with the object": (400, True, False), "left, base twins": (200, False, False), "taken, with the object": (300, True, True)}
CUTS = 200


def sampled(src) -> dict:
    """name -> [(text, position)]: random content words, each place in the texts equally likely."""
    out = {}
    for n, (name, (size, seen, want)) in enumerate(SAMPLES.items()):
        places = [(t, i) for t, text in enumerate(src.words) if src.unseen[t] == seen for i, cut in enumerate(d64.taken(text, d64.STRICT))
                  if cut == want and (want or text[i].text not in d64.FUNCTION_WORDS)]
        out[name] = [places[i] for i in base.rng(3, n).choice(len(places), size, replace=False)]
    return out


def in_place(src, t: int, i: int) -> str:
    text, cut = src.words[t], d64.taken(src.words[t], d64.STRICT)
    show = lambda j: (" . " if text[j].after_mark and j else "") + (f"[{text[j].text}]" if cut[j] else text[j].text)
    return " ".join(show(j) for j in range(max(0, i - 8), i)) + f" >>{text[i].text}<< " + " ".join(show(j) for j in range(i + 1, min(len(text), i + 6)))


def vocabulary(src) -> list[str]:
    """The stems of the rest that the weights use: content words in at least two texts."""
    return [s for s in d64.weigher().fit(src.texts[d64.REST]).get_feature_names_out() if s not in d64.FUNCTION_STEMS]


def sample() -> None:
    PRIVATE.mkdir(parents=True, exist_ok=True)
    src = base.source()
    for name, places in sampled(src).items():
        (PRIVATE / f"{name.replace(', ', '-').replace(' ', '-')}.txt").write_text("".join(f"{n}|{in_place(src, t, i)}\n" for n, (t, i) in enumerate(places)))
    both = sorted(set(vocabulary(src)) | set(vocabulary(base.source("s27_31", "second"))))
    (PRIVATE / "vocabulary.txt").write_text(" ".join(both) + "\n")
    print(len(vocabulary(src)), "content stems in the first descriptions' rest,", len(both), "with the second's")


MEANING = {"N": "names a thing", "T": "names a thing (the word traffic)", "K": "hints: what a thing is like or does", "P": "hints: where a thing is, or contact with it", "R": "road or scene", "C": "what the car did",
           "O": "other", "E": "the car itself (ego car)", "D": "describes the thing", "L": "road, traffic or driving word that is lost"}


def second_cut(src, extra: list[str], margin_of) -> str:
    """The strict cut with more words on its list, beside random cuts of equal weight."""
    listed = d64.STRICT | {s for s in extra}
    texts = [[w.stem for w, cut in zip(text, d64.taken(text, listed)) if not cut] for text in src.words]
    weights, cutter = d64.weigher().fit_transform(texts), cuts.Cutter(src, listed)
    speaks = d64.pair_likeness(src, weights, src.unseen)
    lines = [f"    {np.mean([len(t) for t in texts]):.1f} words per text stay, {cutter.target:.2f} of the full text's weight is gone; rest likeness {speaks['value']:.3f}, dealt mean {speaks['dealt_mean']:.3f}, share {speaks['share']:.4f}"]
    where = "from words that neither list has"
    if cutter.share[cutter.free].sum() < cutter.target:
        cutter.free, where = np.flatnonzero([s not in d64.FUNCTION_STEMS for s in cutter.stems]), "from all content words, listed ones too, because the others do not weigh enough"
    drawn = [cutter.cut("as stored", base.rng(3, 9, i))[0] for i in range(CUTS)]
    table, labels, units = base.small_pair_table(src), src.table.labels, len(src.units)
    for name, seeds in (("0 to 5", d64.SEEDS), ("6 to 11", d64.OTHER_SEEDS)):
        cell = base.read(base.Counts(table, base.one_hot(d64.ranked_groups(weights, seeds))), labels, src.deals, units)
        random = np.array([margin_of(w, seeds) for w in drawn])
        lines.append(f"    seeds {name}: score {cell['score']:.3f}, margin {cell['margin']:+.3f}, share {cell['share']:.4f}; {CUTS} random cuts of equal weight ({where}): mean {random.mean():+.3f}, {np.sum(random <= cell['margin'] + base.TIE)} at or below")
    return "\n".join(lines)


def score() -> None:
    classes = json.loads((PRIVATE / "classes.json").read_text())
    print("Measured. One reader, a language model. The samples and the classes are private; SHA-256 of the files:")
    for path in sorted(PRIVATE.glob("*.txt")) + [PRIVATE / "classes.json"]:
        print(f"  {path.name} {hashlib.sha256(path.read_bytes()).hexdigest()[:16]}")
    for name, found in classes["samples"].items():
        assert len(found) == SAMPLES[name][0]
        print(f"\n{name}, {len(found)} random words")
        for letter, n in Counter(found).most_common():
            print(f"  {MEANING[letter]}: {n}, {base.rate(n, len(found), False)}")
    first = base.source()
    stems = set(vocabulary(first))
    lists = {"names": classes["names"], "like or does": classes["like or does"], "place or contact": classes["place or contact"]}
    assert sum(map(len, lists.values())) == len(set().union(*lists.values())), "a stem has two classes"
    weights = d64.weigher().fit(first.texts[d64.REST])
    squares = np.asarray(first.weights[d64.REST].power(2).mean(axis=0)).ravel()
    at = {s: i for i, s in enumerate(weights.get_feature_names_out())}
    print(f"\nThe left-over vocabulary of the first descriptions, {len(stems)} content stems, each by itself")
    for name, found in lists.items():
        mine = [s for s in found if s in stems]
        print(f"  {name}: {len(mine)} stems with {sum(squares[at[s]] for s in mine) / squares.sum():.2f} of the rest's weight")
    print(f"  neither: {len(stems - set().union(*lists.values()))}")
    for which in ("first", "second"):
        src = first if which == "first" else base.source("s27_31", "second")
        print(f"\n{which} descriptions. The strict cut and more")
        for name, extra in (("names", lists["names"]), ("names, and words for what a thing is like or does", lists["names"] + lists["like or does"]), ("every name and hint (the plan's second cut)", sum(lists.values(), []))):
            print(f"  + {name}\n" + second_cut(src, extra, cuts.Margins(src)), flush=True)


if __name__ == "__main__":
    {"sample": sample, "score": score}[sys.argv[1]]()
