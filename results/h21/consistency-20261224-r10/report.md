# Consistency pass round 10: do the documents outside the mock paper agree with the H27b result?

**No new computation on scores.** Base: `main` at e163a690; branch `desk/consist10`. H27b had already been carried into the top of
`docs/STATUS.md`, item 8 of `research/findings.md` and one line of `research/research-state.yaml`. This round looked for the
statements that were left behind. `check.py` compares each printed fresh-seed number with its result file: 34 checks, 0 failed.

## A. Fixed

Line numbers are those of the new files.

| # | Where | Old | Now | Source |
|---|---|---|---|---|
| A1 | `research/findings.md`:45 | Item 5 did not say that a second fresh read exists | "item 8 reads two more seeds" | `results/h27b/report.md` |
| A2 | `findings.md`:61 | "seed 29 is high" and "27 + 28 is low" cannot be told apart, and nothing after it | One line added: a pool without seed 29 also reads high, so a high reading does not need seed 29 | H27b's fixed sentence |
| A3 | `findings.md`:79-82 | "28 + 29, the only pair with no A40 seed" (false since seed 30: 28 + 30 is a second one) | "the only pair of these three seeds"; adds 2.51 on 28 + 30 (A5000) and 1.51 on 27 + 31 (A40), and that the gap cannot be pinned on the GPU | `read-s28-30a5k.json`, `read-s27-31a40.json` |
| A4 | `findings.md`:169-171 | Item 8 named no scope | 26 of 400 routes lost, none rerun; SimLingo only; nothing about other models or about whether the search inflated m23 | `results.json` `per_seed`; H27b protocol, "What this cannot show" |
| A5 | `findings.md`:180 | "below every two-seed pool" | "below every two-seed H21b pool" (all that was compared) | `results/h21/h27-pool-size/report.md` |
| A6 | `docs/STATUS.md`:35-36 | No scope beside the result | SimLingo only; nothing about other models or search inflation | as A4 |
| A7 | `STATUS.md`:46, :62-65, :135-138 | H27b "drives", "Running", "collect H27b when its reads finish"; a warning that older paragraphs were out of date | Finished: 374 of 400 scored, 8 and 18 lost; the warning is removed because the paragraphs are fixed. The primary read's path is the committed one | `results/h27b/results.json` |
| A8 | `research/research-state.yaml`:3, :13 | Latest review r47; H27b "high" with no limit | r48; 1.21 without PedestriansOnRoad (post hoc), not shown to beat B3-behaviour, SimLingo only, both check reports | `h27b-check-20261224/results.json`, `h27b-pca-solver/report.md` |
| A9 | `docs/research/comparison-table.md`:118 | No mention of fresh seeds | One pointer line, no number: they are not in this table | the table's own scope |
| A10 | `dashboard/src/components/research/Transfer.tsx`:105 | "the rise comes with that seed" (seed 29) | Removed. H27's text keeps 1.3, 1.9 and 2.8 | H27b's fixed sentence |
| A11 | `Transfer.tsx`:108-109, `transfer.json`:87-99, `app/research/page.tsx`:36 | H27b missing | New item: 2.2 (1.1 to 2.3), high; 1.2 without the pedestrian type; lead over behaviour not shown; says nothing about other models or search inflation. One timeline line | `results/h27b/results.json`; the recount |
| A12 | `poster/poster-v3.html`:1008 | "m23 scored 1.27x (two) and 2.78x (three); the locked test reads no conclusion." | "On fresh SimLingo seeds, one locked test of m23 read no conclusion. A second read high, but one failure type carries it." No ratio, because there is no room for the limits | as A8 |
| A13 | `poster/poster-v3.pdf`, `poster-v3-preview.png`, `poster/README.md`:26-28 | Older than the page: they still showed the pre-2026-12-14 caption | Exported again and looked at: one 36 x 24 in page, same layout, caption now five lines | headless Chrome |

Two tests were added to `dashboard/tests/transfer.test.mjs`. They read the page's H27b numbers from the result files.

**The site was not deployed.** The page was opened on localhost from a scratch copy, and the new text was looked at.

## B. Proposed, not applied

### B1. `README.md`, lines 43 to 73 (shared with Chris)

Replace from "## Where things stand" to the `pytest` line, inclusive, with:

````markdown
## Where things stand

[`docs/STATUS.md`](docs/STATUS.md) has the current position. In short:

- **The main comparison is read.** Each method groups a driving model's failing routes, and is scored on how well its groups
  match Fail2Drive's known failure types. On UniAD, the one model whose results nobody had seen, grouping written
  descriptions of the camera frames beats grouping logged behaviour (+0.048 [0.010, 0.114]). No activation method does.
  Those failure types are visible objects, so this test favours descriptions of what is in view
  ([table](docs/research/comparison-table.md)).
- **Retraining on the found failures is not shown to help.** No pre-registered test passed on either retrained model
  ([results](results/closed-loop/holm.json)).
- **The planted, sealed gaps described above have not been scored.** The results so far use Fail2Drive's public routes.

GPU jobs run on Savio under `ic_cdss170fall`, which ends 2027-01-30.

### Setup

```bash
python -m venv .venv
. .venv/bin/activate      # Windows PowerShell: .venv/Scripts/Activate.ps1
pip install -r requirements.txt
```

`requirements.txt` is the harness only. SimLingo, CARLA and torch are the policy
stack; their setup is in [`adapters/simlingo/`](adapters/simlingo/README.md).

### Running the checks

```bash
python -m pytest -q                        # no GPU needed
````

The rest of that code block stays. No test count is given, because the old one (45) went stale; today it is 1,415 passed, 51
skipped and 1 expected failure on the Mac. One more line is wrong: `README.md`:107 says "CI enforces it", but CI has been off
by default since 2026-10-31 (`CONFLICTS.md` C33). Proposed: "Nothing outside scoring code reads `gaps/sealed/`. Run
`scripts/check_sealed_imports.py` before each commit; CI runs only when started by hand."

H27b is left out of the README on purpose: there is no room for its limits.

### B2. `docs/steps/progress.yaml`

`git log` gives 16 commits to Jerry's side, 4 to Chris and 1 to Catherine Wang, and Jerry's side wrote the last two. It was
still not edited: the live status site reads this file from `main` and refreshes about every 10 minutes
(`dashboard/src/lib/source.ts`), so landing an edit changes the public page without a deploy. `progress-yaml.patch` here has the change
(`git apply --check` passes): a week block for 2026-12-21 to 12-27, the allowance's new end date, and 165,027 SU used on 2026-12-23.

Not in the patch, because a person must decide them: `current: 5`, the open checks of steps 10 and 12 (a fine-tune cycle, the
no-degradation check and a paper draft now exist in some form), and `compute.spent`, whose 6,036 SU leaves out the later runs.

### B3. `docs/STATUS.md`

It is 1,349 lines. `STATUS-proposal.md` here is a one-page version. The old entries need a home: `main.tex` cites STATUS in
37 comment lines, many by dated heading, so move them unchanged to `docs/status-history.md` and repoint those comments. The
"Needs a person" list is copied from STATUS and was not confirmed with Chris.

### B4. `docs/mock-paper/`

No proposal. Its printed H27b sentences were read against the facts above and none disagrees.

## C. Stale, left as is

- `explainer/facts.md`:29 and `explainer/deck/slides/index.tsx`:151, :186 say that the H27 drives are starting. They were out of
  date before H27b. The deck and video are dated 2026-12-08, and a fix means a new export of both.
- `poster/poster-v2.html` is history (round 9, E1).
- Dated protocols, reports, `docs/WHAT_BROKE.md` and older journal entries: no factual error about H27b was seen.
- `docs/steps/*.md` and the older study in `docs/research/` do not mention H27 or m23's fresh seeds.
- `research/research-log.md`, named in the task, does not exist. `docs/research/research-log.md` belongs to the older study.

## D. Not checked

- The live site against the source. It was not opened.
- UniAD values. They were not changed, and no UniAD result file was opened.
- "Without PedestriansOnRoad" is 1.21 in the recount and 1.20 in D44, from different random-floor streams. All documents use 1.21.
- Whether Chris has already done any item on the STATUS list, and the state of closed loop round 2 after 2026-12-15.

## E. Commands

- `python results/h21/consistency-20261224-r10/check.py`: 34 checks, 0 failed.
- `python -m pytest -q`: 1,415 passed, 51 skipped, 1 expected failure. It ran before the edits, which touch no Python code.
- `node --test` on each file in `dashboard/tests/`: 50 passed, 0 failed (48 before the two new tests).
- `next typegen`, `tsc --noEmit`: 0 errors. `eslint` on the research page and tests: 0 errors, the same 2 warnings as round 9.
- `python scripts/check_sealed_imports.py`: passed. `python scripts/check_configs.py`: 89 configs, 0 unresolved.
