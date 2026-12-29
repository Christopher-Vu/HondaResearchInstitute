"""D68: from the settled forms to the words of the plan (docs/research/experiments/d68-chance-audit/protocol.md, part 6).

    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d68-chance-audit/read_forms.py SETTLED.json            # words and counts
    PYTHONPATH=src /opt/miniconda3/bin/python results/h21/d68-chance-audit/read_forms.py SETTLED.json --table    # private: every comparison

SETTLED.json is private. It holds {"papers": [...], "reason_4b": how many papers are out for reason 4b}, with the entries that part 3 names.
The program was written and tested on the made-up papers of controls.json before any real paper was opened. It gives no word if an entry is
not understood (entries.py), if a made-up paper does not come out as it must, or if a pair of versions has a sure gap. Without --table it
prints no title, place or score of a paper.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import entries  # noqa: E402
from comparisons import PLAIN, WORDS, read  # noqa: E402

LEAST_PAPERS, LEAST_CHANGES = 10, 2


# Papers and the field.

def more_than_half(words: list[str]) -> str:
    """Whatever the open ones would say. Exactly half is open."""
    yes, still_open = words.count("yes"), words.count("open")
    return "yes" if 2 * yes > len(words) else "no" if 2 * (yes + still_open) < len(words) else "open"


def paper_word(results: list[dict], key: str) -> str | None:
    """A comparison that cannot be computed is open, and so is a paper that has no other. None: no comparison can have this word."""
    said = [word for word in (one.get(key, "open") for one in results) if word is not None]
    return more_than_half(said) if said else None


def most_say(answers: list[str]) -> str:
    """The answer that more than half of a paper's comparisons give."""
    answer, times = Counter(answers).most_common(1)[0]
    return answer if 2 * times > len(answers) else "mixed"


def field(words: list[str]) -> str:
    return "too few papers" if len(words) - words.count("open") < LEAST_PAPERS else more_than_half(words)


def common(gaps: list[str], gaps_every: list[str]) -> str:
    """One word a paper: the gap in the main reading, and in every reading."""
    main, in_every = field(gaps), field(gaps_every)
    if main == "too few papers":
        return main
    if main == "no":
        return "not common"
    if main == "yes" and in_every == "yes":
        return "common"
    return "common only through the choice of samples" if main == "yes" and in_every == "no" else "cannot tell"


def changes(orders: list[str], orders_every: list[str]) -> str:
    """The count is a part of the word."""
    sure, may_be, main, papers = orders_every.count("yes"), orders_every.count("open"), orders.count("yes"), len(orders)
    if papers - orders.count("open") < LEAST_PAPERS:
        return "too few papers"
    if sure >= LEAST_CHANGES:
        return f"the order changes in {sure} of {papers} papers"
    if sure + may_be >= LEAST_CHANGES:
        return "cannot tell"
    if main >= LEAST_CHANGES:
        return f"the order depends on how chance is taken off in {main} of {papers} papers"
    return "leaves the order" if main + orders.count("open") < LEAST_CHANGES else "cannot tell"


def interval(some: int, of: int) -> list[float]:
    """Exact 95% interval for a share (Clopper and Pearson)."""
    return [round(float(end), 2) for end in (binomtest(some, of).proportion_ci() if of else (0.0, 1.0))]


def tally(words: list[str]) -> dict:
    yes = words.count("yes")
    return {"yes": yes, "no": words.count("no"), "open": words.count("open"), "share of yes, 95%": interval(yes, len(words) - words.count("open"))}


def words_of(papers: list[list[dict]], equal: int = 0) -> dict:
    """`papers` holds the comparisons of each paper. `equal` papers use only scores with chance taken off, so they count as `no` twice. The counts
    stand before the words."""
    said = {key: [word for word in (paper_word(one, key) for one in papers if one) if word] + ["no"] * equal for key in WORDS}
    return {"papers": {key: tally(words) for key, words in said.items()}, "levels": common(said["gap"], said["gap_every"]),
            "order": changes(said["order"], said["order_every"])}


def read_papers(papers: list[dict], as_separate: bool = False) -> list[tuple[dict, list[dict]]]:
    """If a printed row of random groups does not fit its computed level, the null is wrong for that paper and all its words are open."""
    found = []
    for paper in papers:
        results = [read(form, as_separate) for form in paper["comparisons"] if not form["control"]]
        if any(one["fits"] == "does not fit" for one in results):
            results = [{**one, **{key: "open" for key in (*WORDS, "order_pools") if one.get(key)}} for one in results]
        found.append((paper, results))
    return found


def plain_counts(papers: list[tuple[dict, list[dict]]]) -> dict:
    """What the top two share, one answer a paper: the one that more than half of its comparisons give."""
    found = {key: Counter(most_say([one["plain"][key] for one in results]) for _, results in papers if results) for key in PLAIN}
    shares = {key: {**counts, "share of different among equal and different, 95%": interval(counts["different"], counts["different"] + counts["equal"])}
              for key, counts in found.items()}
    return shares | {"prints a chance level or a random row": dict(Counter("yes" if paper["prints_chance"] else "no" for paper, _ in papers))}


def cannot_say_yes(one: dict) -> dict:
    """A comparison whose levels are both below the line can only say `no`."""
    return {**one, "gap": "open", "gap_every": "open"} if one.get("both_low") else one


def main_scores(read_once: list[tuple[dict, list[dict]]]) -> list[tuple[dict, list[dict]]]:
    return [(paper, [one for one in results if one["main_score"]]) for paper, results in read_once]


def words_in_order(everything: list, apart: list, reason_4b: int) -> dict:
    fresh = [(paper, results) for paper, results in main_scores(everything) if not paper["seen"]]
    unseen, families = [results for _, results in fresh], sorted({one["family"] for _, results in everything for one in results})
    return {
        "what the top two share, by paper": plain_counts(fresh),
        "each score family": {name: words_of([[one for one in results if one["family"] == name] for paper, results in everything if not paper["seen"]])
                              for name in families},
        "all scores": words_of(unseen),
        "all scores, with overlap that is not said read as separate": words_of([results for paper, results in main_scores(apart) if not paper["seen"]]),
        "with comparisons as open whose levels are both under 0.05": words_of([[cannot_say_yes(one) for one in results] for results in unseen]),
        "with papers seen before": words_of([results for _, results in main_scores(everything)]),
        "with papers of reason 4b as no": words_of(unseen, reason_4b),
        "peer-reviewed papers only": words_of([results for paper, results in fresh if paper["reviewed"]])}


def counts_beside(everything: list) -> dict:
    """What a doubter can check: one count for all papers that were not seen before, and the random rows of every paper."""
    fresh = [(paper, results) for paper, results in main_scores(everything) if not paper["seen"]]
    computed = [[one for one in results if "missing" not in one] for _, results in fresh]
    singles, missing = [one for results in computed for one in results], [one["missing"] for _, results in fresh for one in results if "missing" in one]
    higher = Counter(most_say([one["higher"] for one in results]) for results in computed if results)
    changed = [one for one in singles if one["order"] == "yes"]
    return {
        "papers": len(fresh), "papers without a computed comparison": sum(not results for results in computed),
        "papers read in an older version": sum(paper["older_version"] for paper, _ in fresh),
        "settings chosen by the score": dict(Counter(paper["chosen_by_score"] for paper, _ in fresh)),
        "samples in clumps": dict(Counter(paper["clumps"] for paper, _ in fresh)),
        "comparisons": len(singles) + len(missing), "cannot be computed, by cause": dict(Counter(missing)),
        "both levels under 0.05": sum(one["both_low"] for one in singles), "more places than the pool holds": sum(one["crowded"] for one in singles),
        "shared first place": sum(one["order"] is None for one in singles),
        "higher level, by paper": {**higher, "share of the winner, 95%": interval(higher["winner"], higher["winner"] + higher["runner-up"])},
        "gap larger than the printed lead": sum(one["beyond_lead"] for one in singles),
        "of these with the higher level at the winner": sum(one["beyond_lead"] and one["higher"] == "winner" for one in singles),
        "order changes in the main reading": len(changed),
        "of these also in one pool and with the errors inside the groups": sum(one["order_pools"] == "yes" for one in changed),
        "of these with printed errors that overlap": sum(one["errors_overlap"] for one in changed),
        "random rows": dict(Counter(one["fits"] for _, results in everything for one in results if one["fits"]))}


def report(papers: list[dict], reason_4b: int) -> dict:
    everything = read_papers(papers)
    return words_in_order(everything, read_papers(papers, as_separate=True), reason_4b) | counts_beside(everything)


# What must hold before a word is read.

def versions(papers: list[dict]) -> Counter:
    """Pairs of versions of one method. Their lists are alike, so only a sure gap shows a mistake. `same_shape` says so without a number, which
    tests nothing."""
    pairs = [form for paper in papers for form in paper["comparisons"] if form["control"]]
    return Counter("tests nothing" if form["same_shape"] else read(form).get("gap", "not computed") for form in pairs)


def failures(papers: list[dict], controls: list[dict]) -> list[str]:
    """What stops the reading: a made-up paper that does not come out as planned, and a pair of versions with a sure gap."""
    by_title, wrong = {paper["paper"]: paper for paper in papers}, []
    for control in controls:
        found = [read(form) for form in by_title.get(control["paper"], {"comparisons": []})["comparisons"]]
        if [{key: one.get(key) for key in control["expected"]} for one in found] != [control["expected"]]:
            wrong.append(f"made-up paper {control['paper']}")
    return wrong + ["pair of versions"] * versions(papers)["yes"]


def main(path: str, table: bool = False) -> int:
    settled, controls = json.loads(Path(path).read_text()), json.loads(Path(__file__).with_name("controls.json").read_text())
    if unclear := entries.problems(settled):
        print("No word is read. These entries go back to settling:", *unclear, sep="\n")
        return 1
    if wrong := failures(settled["papers"], controls):
        print("No word is read. These controls did not come out as planned:", *wrong, sep="\n")
        return 1
    papers = [paper for paper in settled["papers"] if paper["paper"] not in {control["paper"] for control in controls}]
    for paper, results in read_papers(papers) if table else ():
        for form, one in zip((form for form in paper["comparisons"] if not form["control"]), results):
            print(json.dumps({"paper": paper["paper"], "comparison": form["id"], **one}))
    if not table:
        print(json.dumps(report(papers, settled["reason_4b"]) | {"pairs of versions, by their gap": dict(versions(papers))}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], "--table" in sys.argv[2:]))
