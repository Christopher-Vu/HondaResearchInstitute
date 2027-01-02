# Consistency round 21: plan

2027-01-02. Written and committed before any claim is judged.

The question: do the public texts outside the Neurips mock paper say what that paper says on main at 9d78d1af? Round 19
(2026-12-28, commit 978fdf5b) last compared these texts. Round 20 and citation audits r58 and r59 compared the paper
with its sources. Since round 19, D72 to D81, reviews r72 and r73 and many wording fixes changed the paper.

## Source of truth

For a number, the committed result file decides, and then the mock paper (`docs/mock-paper/neurips/main.tex`). Where
the paper and its result file differ, the report says so and `main.tex` is not edited. For a word about a limit, the
paper decides: a text that leaves out a limit that the paper states, where a reader would be misled, gets the limit in
a few words.

## Files and how much of each is read

| File | What is read |
|---|---|
| `poster/poster-v3.html` | all visible text, with the text of its inlined figures |
| `dashboard/src/app/research/page.tsx`, `dashboard/src/components/research/*.tsx`, `dashboard/src/lib/research.ts` | all visible text, and each value of `dashboard/src/data/*.json` that these files print |
| `docs/mock-paper/main.tex` (the side draft) | in full, comments left out |
| `docs/research/comparison-table.md` | in full |
| `research/findings.md` | in full |
| `research/research-state.yaml` | in full |
| `docs/STATUS.md` | lines 1 to 160: the last-updated line, "Needs Chris" and the entries dated 2026-12-28 or later; this holds every line changed since round 19. Older dated entries are history and are only searched for statements that the paper has since corrected (step 4). |
| notes that `research/findings.md` points to | the summary and verdict lines of each note on D62 to D81, reviews r72 and r73, and H29's rehearsal check, set beside the paper's words and beside findings.md's own words on that note. Notes are sources: a difference is reported, and a dated note is not edited. |

Not read or not touched: `docs/paper/`, `gaps/sealed/`, `README.md`, `docs/steps/progress.yaml`, `configs/`, the
Neurips `main.tex` (read, not edited), old journal entries, old dated reports, and any raw UniAD file.

## How claims are counted

- **One claim** is one checkable thing as printed in one place: a number with the thing that it counts, an interval
  with its point estimate (one claim), a locked word, a date, or one statement about a result or a limit (for
  example "not shown over the infraction log", "post hoc", "blind on UniAD").
- A sentence with three numbers is three claims. A table cell with a number is one claim. The same number repeated
  in one sentence is one claim.
- Not counted: headings, links, navigation, descriptions of a method that state no result, and job numbers or cluster
  state that the paper does not mention.
- A claim that the paper does not make is checked against its result file alone.

## Verdicts

- **agrees**: same number, same thing counted, same strength.
- **stale**: was right once; the paper or a later committed file now says something else.
- **wrong**: differs from its source and never matched it.
- **says more**: stronger than the paper, or the paper states a limit that this text leaves out and a reader would
  be misled.

Each claim is one row of `claims.tsv`: file, line, claim, source (file and line), verdict, note.

## Who reads

Six readers, one for each part: the poster with the research page; the side draft; findings.md, "Current
understanding"; the rest of findings.md with research-state.yaml and the comparison table; STATUS.md; the notes.
The writer of the round opens the source of every verdict other than "agrees" before changing a word. A critic then
reads every changed sentence against its source and searches all the listed files for the same old statement.

## What stays out of every committed file

Caption text; names of groups or failure modes of the locked drives; any H29 result by failure type; how H29's
failing pairs split over its units; the number of distinct matched deals; the example paper of the D68 audit and
anything from the D68 lists. Where a listed public file holds such a thing, the report says only that the file needs
Jerry's eye. Claims are paraphrased in `claims.tsv` so that no such thing is quoted.

## Fixes

The smallest change of words. No new sections. The poster's PDF and preview are made again only with tools already
on this laptop (headless Chrome, `pdfinfo`, `pdftoppm`), and then checked for one page and for text inside its boxes.
The dashboard is not built, because its packages are not installed here.
