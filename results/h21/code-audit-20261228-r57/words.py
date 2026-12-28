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


if __name__ == "__main__":
    {"sample": sample}[sys.argv[1]]()
