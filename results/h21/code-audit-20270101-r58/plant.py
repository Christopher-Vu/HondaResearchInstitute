"""Code audit r58: plant one error at a time in a scratch copy of the repository and see which tests fail.

    bash results/h21/code-audit-20270101-r58/farm.sh REPO TMP/plant      # a tree of links to REPO, with real copies of the planted files (farm.sh lies beside this file)
    python results/h21/code-audit-20270101-r58/plant.py TMP/plant > results/h21/code-audit-20270101-r58/plant.txt

Each error is one exact replacement that must occur once. The committed files are never touched: the scratch copy is restored from REPO after each run."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PLANT = Path(sys.argv[1])
D80, D81 = "results/h21/d80-what-a-stranger-can-recompute", "results/h21/d81-false-winners-on-digits"
T80, T81 = "tests/test_d80_what_a_stranger_can_recompute.py", "tests/test_d81_false_winners_on_digits.py"
HASH_ONLY = {"test_the_words_follow_from_the_committed_counts"}  # fails for any change to run.py, because results.json holds run.py's SHA-256

ERRORS = [  # (name, file, old, new, tests)
    ("twin takes the inverse permutation", f"{D81}/run.py", "replaced[:, order] = held", "replaced[:] = held[:, order]", T81),
    ("an end on 0 names a winner", f"{D81}/run.py", "np.where(np.asarray(low) > TOL, 1", "np.where(np.asarray(low) >= 0, 1", T81),
    ("simpler score takes the first group, not the best of ten", f"{D81}/run.py", "total[1] += best[:, -1]", "total[1] += best[:, 0]", T81),
    ("the full pool enters the interval", f"{D81}/run.py", "np.percentile(lead[..., 1:], [2.5, 97.5]", "np.percentile(lead[..., :], [2.5, 97.5]", T81),
    ("the shuffle deals by the inverse permutation", f"{D81}/run.py", "return labels[order]", "return labels[np.argsort(order)]", T81),
    ("sureness of Gaussian naive Bayes from predict_proba", f"{D81}/run.py", '("Gaussian naive Bayes", GaussianNB, "predict_joint_log_proba")', '("Gaussian naive Bayes", GaussianNB, "predict_proba")', T81),
    ("part A ranks signed and not absolute differences", f"{D81}/run.py", "rank_correlation([abs(d) for d in differences]", "rank_correlation(differences", T81),
    ("strength of a condition not rounded", f"{D81}/run.py", "return round(float((c[inside].mean() - c[~inside].mean()) * np.sqrt(many * (n - many) / n)), 9)",
     "return float((c[inside].mean() - c[~inside].mean()) * np.sqrt(many * (n - many) / n))", T81),
    ("dark at or above the median", f"{D81}/run.py", "dark = blocks > np.median(blocks, axis=0)", "dark = blocks >= np.median(blocks, axis=0)", T81),
    ("part B too many at 150", f"{D81}/run.py", "if max(counts) > 150:", "if max(counts) >= 150:", T81),
    ("cluster tree cut at 4", f"{D81}/run.py", "itertools.chain((2, 3, 5), range(6", "itertools.chain((2, 3, 4), range(5", T81),
    ("a type counts from 6 failures", f"{D81}/run.py", "(true_digits == digit).sum() >= MIN_FAILING", "(true_digits == digit).sum() > MIN_FAILING", T81),
    ("nearly always counts both directions", f"{D81}/run.py", '"nearly_always": max(first, second) >= NEARLY_ALWAYS', '"nearly_always": first + second >= NEARLY_ALWAYS', T81),
    ("after.py: the shift leaves the lead in", f"{D81}/after.py", "middle = (low + high) / 2 - lead", "middle = (low + high) / 2", T81),
    ("after.py: a held group takes the last best place", f"{D81}/after.py", "np.argmax(one[:k + 1])", "k - np.argmax(one[:k + 1][::-1])", T81),
    ("second.py: percentile points one place off", f"{D81}/second.py", "places = [q * (len(values) - 1) for q", "places = [q * len(values) for q", T81),
    ("count.py: shares rounded down", f"{D80}/count.py", 'f"{int(100 * one / len(some) + 0.5)}%"', 'f"{int(100 * one / len(some))}%"', T80),
    ("count.py: a missing stored output blocks an opening", f"{D80}/count.py", 'if m["kind"] != "stored output"}', "}", T80),
    ("count.py: ties in the order of release go the other way", f"{D80}/count.py", "name = min(left, key=lambda n: (-len(opened(some, out | left[n])), n))",
     "name = max(left, key=lambda n: (len(opened(some, out | left[n])), n))", T80),
    ("count.py: entries without an earlier class count as D", f"{D80}/count.py", 'found = Counter(one.get(field, one["class"]) for one in some)', 'found = Counter(one.get(field, "D") for one in some)', T80),
    ("classes.jsonl: M111 from C to D", f"{D80}/classes.jsonl", '"id": "M111", "class": "C"', '"id": "M111", "class": "D"', T80),
    ("classes.jsonl: M158 (B) and M160 (C) swap classes, first classes too", f"{D80}/classes.jsonl", None, None, T80),
    ("D80 report: 33 of 40 name the same missing files", f"{D80}/report.md", "32 of 40 name the same kinds", "33 of 40 name the same kinds", T80),
    ("D80 report: 54 need nothing else", f"{D80}/report.md", "and 53 of them need nothing else", "and 54 of them need nothing else", T80),
    ("paper, Table 22: 74 on drives in output files", "docs/mock-paper/neurips/main.tex", "& 77 & 75 & 24 \\\\", "& 77 & 74 & 24 \\\\", T80),
    ("paper, Appendix G.1: 152 lack a file", "docs/mock-paper/neurips/main.tex", "Of the 193 numbers, 153 lack a file", "Of the 193 numbers, 152 lack a file", T80),
    ("paper, Table 23: 13 numbers in the UniAD row of Table 4", "docs/mock-paper/neurips/main.tex", "UniAD & 14 & eight scores", "UniAD & 13 & eight scores", T80),
    ("paper, Table 10: 878 for tree leaves against all tree groups", "docs/mock-paper/neurips/main.tex", "\\textbf{887}", "\\textbf{878}", T81),
    ("D81 report: 1,823 for pair 1-4 on pool 0", f"{D81}/report.md", "**1,832 = 91.60% (90.30 to 92.78)**", "**1,823 = 91.15% (89.83 to 92.37)**", T81),
]


def swap(text: str, first: str, second: str) -> str:
    """Swap the class and the first class of two entries of classes.jsonl."""
    entries = [json.loads(line) for line in text.splitlines()]
    a, b = (next(one for one in entries if one["id"] == name) for name in (first, second))
    for field in ("class", "class_first", "class_point"):
        a[field], b[field] = b.get(field), a.get(field)
    return "".join(json.dumps(one) + "\n" for one in entries)


def run_tests(tests: str) -> list[str]:
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", tests], cwd=PLANT, capture_output=True, text=True,
                          env=os.environ | {"PYTHONPATH": "src", "OMP_NUM_THREADS": "1", "LOKY_MAX_CPU_COUNT": "1"})
    summary = done.stdout.strip().splitlines()[-1]
    return sorted(set(re.findall(r"FAILED \S+::(\w+)", done.stdout))), summary


def main() -> None:
    print("before planting:", run_tests(T80)[1], "/", run_tests(T81)[1])
    for name, file, old, new, tests in ERRORS:
        target = PLANT / file
        text = (REPO / file).read_text()
        if old is None:
            changed = swap(text, "M158", "M160")
        else:
            assert text.count(old) == 1, (name, text.count(old))
            changed = text.replace(old, new)
        assert changed != text
        target.write_text(changed)
        try:
            failed, summary = run_tests(tests)
        finally:
            shutil.copyfile(REPO / file, target)
        behaviour = [test for test in failed if test not in HASH_ONLY]
        verdict = "caught" if behaviour else ("caught by the hash check only" if failed else "SLIPS THROUGH")
        print(f"{verdict:30} | {name} | {file} | failing: {', '.join(failed) or 'none'} | {summary}")
    print("after restoring:", run_tests(T80)[1], "/", run_tests(T81)[1])


if __name__ == "__main__":
    main()
