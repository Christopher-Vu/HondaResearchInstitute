# M1: audit of H28's post hoc chain (2026-12-26)

**Answer.** No sentence in the repo turns an above-0 look into a result or changes H28's locked word. Every sentence that
prints one says "post hoc", and nearly all of them restate `not_shown` close by. But r30 also had the paper say how
many post hoc checks there are, so that a reader judges each interval against that number. No text gives that number for H28's pool. Outside the mock paper, no sentence says how many looks there were. The mock
paper said H28's own files hold two looks when they hold three (now fixed). `research/findings.md` and `docs/STATUS.md` still say
the paper counts 49 post hoc checks, but it counts 52. One findings line prints an above-0 interval from a secondary pool
against a rival that was never H28's, and it drops both of those caveats.

No number here is new. Each comes from the ledger (`ledger.md` in this folder, 18 looks) or from a committed file, cited as
`file:line`. Lines in `docs/mock-paper/neurips/main.tex` are those after this audit's fix (8559ec64). Lines in every other file
are those at c758ef60.

Terms. The **locked read** is H28's one planned number: caption minus B3-behaviour on the five-seed pool P5 (seeds 27 to 31),
+0.021 [-0.027, 0.062], word `not_shown` (`results/h28/report.md:3-4`, `:15`). A **look** is a committed analysis, made after
that read, that computed a number on H28's pool that the read did not (`ledger.md`, "What counts as a look"). An interval is
**above 0** when its lower end is above 0 in the caption row's favour. **Top-10** scores the best match among a row's ten groups
in any order. For H28 it was first used after the locked read (`results/h28/report.md:37`, `:66`). P3 is seeds 27 to 29 and P2 is
seeds 30 and 31. These are secondary pools with "no bearing on the result" (`docs/research/experiments/h28-fresh-captions/protocol.md:47`).

## The ledger in four numbers

- **18 looks** came after the locked read. 9 had a plan committed first and 9 had none. 15 were planned after an earlier look,
  and each of those names that look as its reason (`ledger.md`, Counts).
- **12 looks** put an interval on the locked contrast or on a direct variant of it. **All 12 include 0.**
- **13 of 18** put some other interval above 0 for captions: on another metric, a unit's share, one seed or run, a secondary pool
  or another rival.
- **The P5 top-10 lead, +0.106 [0.033, 0.174], is one look printed five times** (looks 2, 9, 15, 17 and 18). D53 (look 18) adds
  one new fact about it: the lead depends on the grouping run. The two runs that put people and animals in one group lead by
  +0.039 [-0.027, 0.083] and +0.031 [-0.034, 0.076], and both intervals include 0
  (`results/h21/d53-h28-run-count/report.md:100-101`; `results.json` `per_run.4` and `per_run.5` `.top10.minus.B3_behaviour`).

## The framing test

r30 concern 10 (`results/h21/review-20261214-r30.md:175-181`) called the m15-source chain's framing right for three
reasons. Each look was printed as post hoc. Every interval on the lead was printed, and each included 0. And the new count
of post hoc checks "makes the chain's place in the family visible" (`:177-179`). That count is study-wide: r30 put "33"
into Section 6 and Appendix G so that "a statistician reads every interval ... against that number" (`:20-23`). Its standing rule (`:179-181`) then asked for context that applies
to m15-source only: the 9-row field, the held-out seed and the intervals with axes fixed and refit. For H28 the brief asks for three
things. P and N carry r30's first and third reasons over to H28's pool, and L is H28's own locked word. Each hit below is
checked against them:

- **P**: the sentence or its paragraph says the number is post hoc.
- **N**: it gives the number of looks, or points to a place that prints it.
- **L**: it restates that the locked word is still `not_shown`.

## Every hit

The search covered every printed line of the NeurIPS mock, the side mock (`docs/mock-paper/main.tex`), the poster
(`dashboard/src/components/poster/`, `dashboard/src/app/(berkeley)/poster/`, `poster/`), the research page
(`dashboard/src/app/research/page.tsx`), `research/findings.md`, `docs/STATUS.md` and the 18 newest `docs/JOURNAL.md` entries (its first 400 lines). It
searched for each above-0 interval in the ledger, the words "top-10", "order-free" and "without regard to group order", and the
counts "27 of 31", "56 of 63" and "42 of 63". Lines that are only LaTeX comments are not printed, so they are left out.

| File:line | What it says (shortened) | Look | P | N | L | Verdict |
|---|---|---|---|---|---|---|
| `research/findings.md:17-18` | "Post hoc, scored without regard to group order, captions lead by +0.106 [0.033, 0.174], but not without the Animals unit" | 2 | yes | no | yes (`:14`) | partly framed |
| `research/findings.md:25-26` | CustomObstacles "carries it on all three fresh pools (share +0.027 of +0.021 ...)" | 5 | yes (`:23`) | no | yes (`:14`) | partly framed; the share's interval is not printed |
| `research/findings.md:40-42` | "Only top-10 puts it above 0 (+0.106 [0.033, 0.174], known from H28's post hoc order-free score)" | 2, 9 | yes | no | yes (`:40`) | partly framed |
| `research/findings.md:52-53` | "without that unit the caption row leads m23 ... on seeds 30 + 31, +0.112 [0.040, 0.186]" | 11 | yes (`:46`) | no | no | **not framed** (C3) |
| `research/findings.md:382-384` | "on H28's pool it does (D48, post hoc: only top-10 puts the lead above 0)" | 9 | yes | no | partly (`:382`) | partly framed (C5) |
| `docs/STATUS.md:44-45` | "Post hoc: without regard to group order the lead is +0.106 [0.033, 0.174]" | 2 | yes | no | yes (`:41`) | partly framed |
| `docs/STATUS.md:86-88` | "only top-10 is above 0 (+0.106 [0.033, 0.174], H28's post hoc order-free number). H28 stays `not_shown`" | 2, 9 | yes | no | yes | partly framed |
| `main.tex:1726`, caption `:1732-1734` | Table 4's bold top-10 column, +0.106 [0.033, 0.174] and P2's +0.118 [0.047, 0.218] | 2 | yes | in text (`:1813`) | yes (`:1732`) | framed |
| `main.tex:1741` | P2 without FullyBlocked, "lower end is above 0 in six of twelve bootstrap seeds, code audit" | 12 | yes | no | yes (`:1739-1740`, "not separate evidence") | framed |
| `main.tex:1771` | "On top-10 the lead is above 0 on 27 of the 31." | 17 | yes (`:1768`) | yes (`:1758`, `:2299`) | yes (`:1768`) | framed, but see C5 |
| `main.tex:1802-1803` | "On top-10 the lead stays above 0 unless slice and twin are merged" | 15 | yes (`:1795`) | yes (`:1758`) | yes (`:1795`) | framed |
| `main.tex:1813-1827` | "Under top-10 best match ... +0.106 [0.033, 0.174]"; "something to test on new drives, not a finding" | 2 | yes | **was wrong**, now yes (C1) | yes (`:1739`) | framed after the fix |
| `main.tex:1837-1838` | P3 "only the copy-as-cluster interval puts it above 0"; "None of these 648 intervals is a reading" | 9, 10 | yes | yes (648) | yes (`:1829`) | framed |
| `main.tex:2442` | "is above 0 on top-10, though not without one unit, Animals (..., post hoc)" | 2 | yes | no | yes (`:2441`) | partly framed (C5) |
| `docs/mock-paper/main.tex:271-273` | only the locked read, +0.021 [-0.027, 0.062] | none | | | yes | clean |
| `dashboard/src/app/research/page.tsx:111` | "the caption method's lead over behaviour monitoring is not shown again" | none | | | yes | clean |
| poster sources | no H28 sentence | none | | | | clean |
| `docs/JOURNAL.md:110-112` (D53 entry) | "the four runs ... lead by about +0.11, above 0" | 18 | yes (`:101`) | no | yes (`:101`) | history, left as is |

## Concerns, ranked

1. **C1. The mock paper undercounted H28's own looks. Factual, fixed.** `main.tex` said "H28's own files hold two looks made
   after the result". But `results/h28/` holds three analyses, in separate commits, made after the result. The second
   description round came first (plan be847861). The order-free score came next, in 1f275c3a at 01:57 PT
   (`results/h28/report.md:37`, "no plan was locked for this"). The order check came last, in 92ed9667 at 02:06 PT
   (`results/h28/check.md:3-4`). It tests the cause that the order-free section proposed (`check.md:23`; `report.md:39-42`). The
   sentence now reads "three looks", and the order check is introduced as "The third look, also without a plan" (`main.tex:1813`,
   `:1820`, with a source tag at `:1812`). r53's tag at `:1811` says the order-free check's file is check.py 92ed9667, but
   order_free.py is in 1f275c3a. The tag is left as history, and the new tag corrects it.
2. **C2. `research/findings.md` and `docs/STATUS.md` give a post hoc count that is out of date. Factual, not edited.**
   `research/findings.md:47-48` says the mock paper "now counts 49 reported post hoc checks". `:54-55` and `docs/STATUS.md:62-64`,
   `:119-121` say D50 is "not yet in the mock paper, where it would raise the post hoc count from 49 to 50". The paper has printed
   D50 (r56), D51 (r57) and D52 (r58), and counts 52 (`main.tex:2299`; tags `:1145-1147`). The count is the one place where a
   reader sees how many looks there were, so an old count weakens the framing. D51, D52 and D53 have no line in
   `research/findings.md` yet. Exact lines are below.
3. **C3. One findings line leans on an above-0 look without its caveats. Framing, not edited.** `research/findings.md:52-53`
   prints caption minus m23 without PedestriansOnRoad on seeds 30 + 31, +0.112 [0.040, 0.186]. It does not say three things.
   This is a secondary pool with no bearing on the result. m23 was never H28's rival, and D49's own report says "nothing here
   tests captions against them" (`results/h21/d49-h28-other-rivals/report.md:7`). And the unit was left out because D45 had shown
   that it carries m23 (`docs/research/experiments/d49-h28-other-rivals/protocol.md:16`). Of all the hits, this one comes closest to leaning on a look the
   way the brief asks about.
4. **C4. No text gives the number of looks at H28's pool. Framing, not edited.** The mock paper gives the parts: three looks in
   H28's own files (`:1813`), "seven checks" D46 to D52 (`:1758`), several "code audit, post hoc" rereadings, and 52 post hoc
   checks over the whole study (`:2299`). But it never adds them up for this pool. `research/findings.md` and `docs/STATUS.md`
   give no count at all. In the ledger's words, 18 looks came after the locked read, the 12 intervals on the locked contrast all
   include 0, and 13 looks put something else above 0. That total is the fact r30's rule asks for.
5. **C5. Top-10 is printed as if it were several results, and its dependence on the grouping run is not printed. Framing, not
   edited.** All of the following come from one post hoc look: Table 4's bold column, D48's "only top-10", D51's "stays above 0",
   D52's "27 of the 31" and D53's split. The 31 subsets in `main.tex:1771` are overlapping cuts of one pool, and the full pool is
   one of them. The sentence also comes 56 lines before the paper says that top-10 was chosen after the locked score was read
   (`:1827`). D53 shows that the top-10 lead depends on the grouping run (2 of 6 runs include 0). No printed sentence says so,
   because D53 is not printed. This is not a factual error.
6. **C6. D53's proposed lines carry no count. Pending.** `results/h21/d53-h28-run-count/report.md:308-317` proposes a findings
   line and an Appendix E line. Both say "above 0" for runs 0 to 3 on top-10, with "post hoc" but without the count or the
   locked word. A framed version is below.
7. **C7. Nit.** `research/research-state.yaml:14` says "order-free +0.106 [0.033, 0.174] is post hoc". It is internal state and
   it is framed, so no change is needed.

## Proposed standing rule (H28, from M1)

> Any sentence that leans on an above-0 interval from a look at H28's pool made after its locked read must (a) say that it is
> post hoc, (b) give the number of looks, or point to where it is printed (18 as of D53, `results/h21/m1-h28-posthoc-chain/ledger.md`;
> all 12 intervals on the locked contrast include 0), and (c) restate that the locked word is `not_shown`
> (+0.021 [-0.027, 0.062]) in the same sentence or paragraph. Such a look can use top-10, a unit's share, one seed or run, a
> secondary pool, a removal, or a rival that is not B3-behaviour. A top-10 number must also say that it is one look, H28's
> order-free score, cut again rather than a separate result, and that it depends on the grouping run (D53). A look on a secondary
> pool must say that the plan gives that pool no bearing. A look against a rival other than B3-behaviour must say that the rival
> was never H28's. Each new look gets a ledger row before its number is printed anywhere.

## Applied (mock paper only)

- `docs/mock-paper/neurips/main.tex:1812-1813`, `:1820`: "two looks" becomes "three looks", and the order check is named as the
  third look (C1). No number changes. Commit 8559ec64.
- The PDF was rebuilt with tectonic: 29 pages, 0 undefined references, and the same 8 overfull or underfull boxes as r58
  (`results/h21/review-20261225-r58.md:282`). A text diff against the committed PDF shows only these words (measured).

## Proposed lines for Jerry (not applied)

**`research/findings.md`**

- `:17-18`. Replace "Post hoc, scored without regard to group order, captions lead by +0.106 [0.033, 0.174], but not without the
  Animals unit (+0.069 [-0.009, 0.131])." with:
  > Post hoc, scored without regard to group order (top-10, chosen after the locked read), captions lead by +0.106 [0.033, 0.174],
  > but not without the Animals unit (+0.069 [-0.009, 0.131]) and not in the two of six grouping runs that put people and animals
  > in one group (+0.039 [-0.027, 0.083] and +0.031 [-0.034, 0.076]; D53). It is one of 18 looks at this pool after the locked
  > read (`results/h21/m1-h28-posthoc-chain/ledger.md`); all 12 that put an interval on the locked contrast include 0, and H28
  > stays `not_shown`.
- `:47-48`. Replace "review r54 put it in the NeurIPS mock paper, which now counts 49 reported post hoc checks and at least
  eight more that it does not report):" with:
  > review r54 put it in the NeurIPS mock paper, which counted 49 reported post hoc checks then and counts 52 after review r58,
  > with at least eight more that it does not report):
- `:52-53`. Replace "(+0.034 [-0.016, 0.080]; on seeds 30 + 31, +0.112 [0.040, 0.186])." with:
  > (+0.034 [-0.016, 0.080]; on seeds 30 + 31, a secondary pool with no bearing on H28's result, +0.112 [0.040, 0.186]). m23
  > was never H28's rival, and the unit was left out because D45 found that it carries m23, so this tests nothing
  > (`results/h21/d49-h28-other-rivals/report.md`, line 7).
- `:54-55`. Replace "not yet in the NeurIPS mock paper, where it would raise the post hoc count from 49 to 50):" with:
  > review r56 put it in the NeurIPS mock paper, which then counted 50 post hoc checks):
- `:382-384`. Replace "on H28's pool it does (D48, post hoc: only top-10 puts the lead above 0)." with:
  > on H28's pool it may (D48, post hoc: only top-10 puts the lead above 0, and D53 finds that this top-10 lead also depends on
  > the grouping run, with two of six runs including 0).
- After D50's sentence, in place of D53's own proposed line (`results/h21/d53-h28-run-count/report.md:309-313`):
  > Post hoc and descriptive (D53, protocol 4e1aa9bb, measured, `results/h21/d53-h28-run-count/report.md`; the 18th look at
  > this pool in `results/h21/m1-h28-posthoc-chain/ledger.md`): no grouping run carries the caption lead. Each of the six runs
  > leads B3-behaviour on its own by +0.012 to +0.029, every interval including 0, and leaving one run out moves the locked
  > +0.021 by at most 0.0005; H28 stays `not_shown`. On top-10, a metric first used here after the locked read, the runs
  > split: the four that keep people and animals apart lead by +0.104 to +0.119, above 0, and the two that merge them lead by
  > +0.039 [-0.027, 0.083] and +0.031 [-0.034, 0.076], including 0. So the post hoc top-10 lead depends on how the captions
  > were grouped.

D51's and D52's findings lines are for the reviewer who applies them. Code audit r45 gave D52's exact text
(`results/h21/code-audit-20261225-r45.md`, part 4). Under the rule above, each of those lines must carry the count.

**`docs/STATUS.md`**

- `:44-45`. After "but +0.069 [-0.009, 0.131] without the Animals unit," add:
  > one of 18 looks at this pool after the locked read (`results/h21/m1-h28-posthoc-chain/ledger.md`), none of which moves the
  > locked word,
- `:62-64`. Replace "has landed (below) and is not yet in the mock paper, where it would raise the post hoc count from 49 to 50." with:
  > has landed (below); review r56 put it in the mock paper, which counts 52 post hoc checks after review r58.
- `:119-121`. Replace "It is not yet in the mock paper, where it would raise the post hoc count from 49 to 50." with:
  > Review r56 put it in the mock paper (count 50 then, 52 after r58).
- In "Current position", a new paragraph:
  > **2026-12-26: M1 audited H28's post hoc chain** (`results/h21/m1-h28-posthoc-chain/report.md`). 18 looks came after the
  > locked read. All 12 intervals they put on the locked contrast include 0, and 13 looks put something else above 0. H28 stays
  > `not_shown`. The mock paper now counts three looks in H28's own files, not two. The proposed lines for
  > `research/findings.md` and this file wait for Jerry.

**Mock paper, framing only** (for the reviewer who prints D53; not applied, because none of these is a factual error)

- `main.tex:1771`. After "On top-10 the lead is above 0 on 27 of the 31." add "These are cuts of one pool and of one post hoc look,
  not separate results; top-10 was first used here after the locked read (below)."
- `main.tex:2442`. After "though not without one unit, Animals" add ", or on two of the six grouping runs alone (D53)". Do this
  only when D53 is printed.
- If D53 goes into Appendix E, its sentence must carry the count. Section 6's 52 becomes 53 (`main.tex:2299`), and the paragraph
  at `:1758` becomes "D46 to D53 name eight checks".

**Poster and research page.** No change. Neither prints a post hoc H28 number. The research page states only the locked read
(`dashboard/src/app/research/page.tsx:111`).

## Unverified

- That no number existed before a plan's commit rests on each worker's word and on commit times (`ledger.md`, Unverified).
- The count of looks is a floor. Analyses kept outside `results/h21/`, `results/h28/` and `docs/research/experiments/` were not
  searched, and neither was `docs/paper/`, which this audit does not touch.
- The search for hits used fixed strings and the words listed above. A sentence that paraphrases an above-0 look without a
  number or one of those words could have been missed. The H28 paragraphs of every file in scope were also read in full.
- The live research page and the exported poster PDF were not checked. Only their sources in the repo were.

## Commands

```bash
git fetch origin lw/20261225-214845-4516 && git reset --hard FETCH_HEAD   # branch was at main, with no commits of its own
git merge --no-edit origin/main                                           # c758ef60
git apply --3way --check ~/autoresearch-local/wip/20261225-214845-4516/uncommitted.patch   # conflicts; r58 already fixed it, so dropped
grep -nEf <patterns> <files in scope>                                     # the hit search above
tectonic -X compile main.tex --keep-logs --outdir $TMPDIR/m1-build        # in docs/mock-paper/neurips; 29 pages
grep -ci undefined $TMPDIR/m1-build/main.log                              # 0
pdftotext -layout ... && diff                                             # only the C1 words differ
/opt/miniconda3/bin/python scripts/check_sealed_imports.py                # ok, before each commit
```
