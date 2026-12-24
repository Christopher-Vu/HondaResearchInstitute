# Citation audit round 38: text added since r37, 2026-12-24

Scope: `docs/mock-paper/neurips/main.tex` at 42a78fc0 (after review r50). Only text that changed since cite audit r37
(2d976f42, which read a7aa9855; `main.tex` did not change between those two commits) is checked. The diff is
`git diff 2d976f42 42a78fc0 -- docs/mock-paper/neurips/` (reviews r47 to r50). This round judges every changed sentence that cites, names or
describes other work or the caption pipeline, and checks every `\citep`/`\citet` added since r37. Line numbers are at
42a78fc0. Branch `lw/20261224-052402-11372`.

**Nothing under `docs/mock-paper/` was edited.** Review r51 owns it this round, so every change below is a proposal for
review round 52. `docs/paper/` was only read, and `gaps/sealed/` and UniAD files were not opened.

Status: done.

## Counts

- **29 items: 25 S, 3 P, 0 U, 0 W, 1 N.** An item is one claim, or one group of claims with one source.
- S = the source says this. P = stronger, broader or more specific than the source. U = no evidence found. W = the
  source says otherwise. N = needs a citation that it lacks.
- **11 citation keys were added to the text since r37.** All 11 are in the mock paper's `refs.bib`, and their
  Crossref or arXiv records match the entries. Three of them are also in `docs/paper/refs.bib`. Details are in the
  section "Citations added since r37".
- **No printed number changes.** There are 4 proposals (R1 to R4) and no new bib entry. With all four applied in a
  scratch copy, the paper compiles with no undefined citation. It is still 28 pages, and the body still ends on page 9
  (measured).

## Findings to read first

1. **Gupta et al. also compare their crash clusters with an expert typology (L234, P).** The paper says that they
   compare with expert-defined modes "for robots". The source does this by score for manipulation and qualitatively
   for dashcam crashes ("the taxonomy closely aligns with the U.S. DoT Volpe Center's pre-crash typology"). It makes no
   such comparison for indoor navigation, which is also a robot domain. If "for robots," is deleted, the sentence is
   true and one line shorter (R1).
2. **Bench2Drive's paper does not state the low-speed exemption (L337, P).** The text says a route succeeds "without
   any rule infractions", and its Table 7 lists "Too Slow" as an infraction. The exemption is in its merge script, and
   the paper only implies it when it removes the speed check from the driving score. The body can stay as it is if the
   appendix item that it points to says this (R2).
3. **H28's captions did not have exactly the same input (L598, L1662, P).** The model and the describing and grouping
   prompts are the same as for the test pools: I compared them byte for byte with `api.py` (measured). But the
   command-line client adds the system line "You are a helpful assistant." and some account and machine details, and
   the Batch API path sends no system line. H28's own report says this. The paper does not (R3).

## Table

| # | Line | Claim in the paper | What decides it | Source | V | Fix |
|---|---|---|---|---|---|---|
| 1 | L133 | Example failure group: "crashes into an object that blocks the whole road" | App. A, FullyBlocked: "An object blocks the entire road, forcing the ego vehicle to stop and wait 60 seconds"; §4.2: "FullyBlocked: failure to stop for a clearly obstructed road". Dev pool, recounted here (measured): 11 of 15 FullyBlocked generalisation routes fail, and every one is a collision (8 vehicle, 3 layout) | Fail2Drive, local PDF `docs/source/papers/fail2drive_2604.08535.pdf` | S | - |
| 2 | L233-234 | Gupta et al. "infer failure explanations from robot failure logs and dashcam crash videos with vision-language reasoning, cluster them into failure modes" | Abstract: "first infers structured failure explanations from multimodal inputs using vision language reasoning, then clusters them". §V: "(i) long-horizon robot manipulation in kitchen tasks, (ii) real-world dashcam videos of car crashes, and (iii) vision-based autonomous navigation" | arXiv API 2506.06570v4; PDF via export.arxiv.org | S | - |
| 3 | L234-235 | "...and, for robots, compare these with expert-defined ones" | §V: "In the manipulation domain, where expert-defined taxonomies are available, we quantitatively evaluate ... taxonomy alignment ... In the driving and navigation domains, where large-scale expert annotations are unavailable, we assess qualitative coherence". §V-B: "the taxonomy closely aligns with the U.S. DoT Volpe Center's pre-crash typology [40]". So "for robots" is too broad (no expert comparison for navigation) and too narrow (crashes are compared) | as #2 | P | R1 |
| 4 | L235 | "Our caption row adapts their approach, with frames up to the failure only." | §III: "Each sequence contains frames preceding and following the failure time index"; "We leverage LLMs as optimizers to perform clustering". Ours: `export_frames.py:37` keeps saved frames with `step <= end`, the last 4 | as #2; repo | S | - |
| 5 | L325-326 | UniAD: "we drive Bench2Drive's version, trained on its data" `\citep{jia2024bench2drive}` | Bench2Drive §4.1: "we have implemented several classic E2E-AD methods in Bench2Drive including: UniAD ... we have trained these baseline models on the base subset (1,000 clips)". Fail2Drive §4: "For TCP and UniAD, we use the reimplementations provided by [23], which were trained on the Bench2Drive dataset". `adapters/simlingo/route_run.py:53-54`: `base_e2e_b2d.py`, `uniad_base_b2d.pth` | arXiv 2406.03877v3 PDF; Fail2Drive local PDF; repo | S | - |
| 6 | L337-339 | "A route passes when it finishes with no infraction other than low speed, as in Bench2Drive" `\citep{jia2024bench2drive}` | §3.3: "A route is deemed successful if the ego vehicle reaches its destination without any rule infractions." App. F, Table 7, lists "Too Slow 0.70" among the infractions "designed by Leaderboard v2". §3.3: the speed check "is excluded from the driving score calculation". The exemption from the success rule is in `tools/merge_route_json.py` (r37 and r47 record), not in the text. Our rule: `sweep_local.py:29-31`, 11 kinds, no `min_speed_infractions` | as #5 | P | R2 |
| 7 | L2163-2164 | "Leaving the lane counts as a failure here, as in Bench2Drive's rule" | Table 7 lists "Off-road" as an infraction type, and success needs no rule infraction. `PENALIZED` holds `outside_route_lanes` | as #5 | S | - |
| 8 | L2164 | "but Fail2Drive's own results parser ignores it" | Recorded in r47 (`main.tex` tag above L2163): `tools/f2d_result_parser.py:15`, `IGNORED_INFRACTIONS_FOR_SUCCESS = {"min_speed_infractions", "outside_route_lanes"}`; r37 Findings 1. Not fetched again: GitHub is not one of this round's sources. The paper does not name the file (R2 adds it) | r37/r47 record | S | R2 |
| 9 | L2165-2167 | Lane-only failures: 3 of 357 (test), 3 of 174 (dev), 4 of 126 (H27), 0 of 127 (H27b) | Recounted here (measured), as routes with `success` false whose infractions are exactly `{outside_route_lanes}`: 3/357, 3/174, 4/126, 0/127 | `results/savio/f2d-test-simlingo/`, `results/h21/h21b/`, `results/h27/`, `results/savio/f2d-h27/res-s30-31/` routes.jsonl | S | - |
| 10 | L461-462 | Table 1: "Claude Opus~5.5" `\citep{anthropic2026opus55}` | The entry is in refs.bib (title "Introducing Claude Opus 5.5", Anthropic, 2026, url). Every H28 answer reports `claude-opus-5-5`: 317 describing attempts in round 1, 318 in round 2, and 6 per grouping set (measured, `results/h28/records/`, `round2/records/`). The page was read in r47 and not again here | refs.bib; repo | S | - |
| 11 | L463-464 | "6 independent runs ... into at most 10 modes, ranked largest first" | `docs/prereg-views.md:128`: "Axes are a run's modes, largest first, top 10"; `to_axes.py:37` sorts by member count | repo | S | - |
| 12 | L385-386 | "The approach window and the caption frames end at the first infraction that the log can time, or else at the route's end." | `failure_time.py`: earliest timed infraction, None when "all untimed"; `export_frames.py:58` uses `end if end is not None else last`; `cache_pool.py:38` uses `steps < failed_at`, or all frames if None | repo | S | - |
| 13 | L511 | "a 95\% percentile interval" `\citep{efron1993introduction}` | Crossref 10.1007/978-1-4899-4541-9_13: chapter "Confidence intervals based on bootstrap percentiles", pp. 168-177. `view_score.py:54` takes `np.percentile` 2.5 and 97.5 | Crossref; repo | S | - |
| 14 | L598, L1661-1662 | H28 uses "prompts and model unchanged", "through a command-line client where the test pools used a batch interface" | Measured: the describing and grouping prompts in `results/h28/records/` equal `api.py`'s `DESCRIBE` and `GROUP`, with model `claude-opus-5-5` and effort `medium`. But `caption.py:26` sends the system prompt "You are a helpful assistant.", and `api.py` sends none. `results/h28/report.md`: "the command line adds one neutral system line and some account and machine details. The effect of this on the score was not measured." | repo | P | R3 |
| 15 | L599, L1662-1663 | H28's rule was locked "before any of their frames was captioned"; the plan was "committed on 2026-12-24 before any of these frames was exported" | 7c8b2b77, 2026-12-24 01:34:46 PT. Protocol: "Locked by the commit that adds this file, before any frame of seeds 27 to 31 is exported or shown to a model." The export time is not logged (see Unverified) | repo | S | - |
| 16 | L1115-1116, L2176-2179 | The model "may have seen Fail2Drive's paper in training"; "whose paper was public five months before the model's release"; "on blank frames it named no type" | arXiv API: 2604.08535v1 published 2026-04-09. Model announced 2026-09-22 (r47 record), so 5.4 months. `h25-caption-cluster/protocol.md:37`: "Claude may have seen Fail2Drive's paper". `results/h28/records/blank.json`: mode "undeterminable, blank camera frames"; `f2d-views-caption/protocol.md`, Contamination run | arXiv API; repo | S | - |
| 17 | L2183-2185 | A second set of descriptions moved the lead "from +0.021 to +0.023, and by at most 0.011 on the two parts" | Measured: 0.0208 to 0.0229; seeds 27-29 0.0510 to 0.0448; seeds 30-31 0.0563 to 0.0457 (0.0106) | `results/h28/read-*.json`, `round2/read-*.json` | S | - |
| 18 | L907-908 | PlanT 2.0 "sees no camera image: it drives from a list of the objects around the car, a coarse road map and the route" | Abstract: "The object-level representation ... in contrast to sensor-based models". §3: "inputting a simple BEV rendering of the surrounding 64m of road network at a resolution of 0.5m, encoding it to a single token". App.: route information as "a single input token by encoding 20 route points". PlanT 2.0 is cited at L893 | arXiv 2511.07292v1 PDF | S | - |
| 19 | L2068-2070 | "PlanT's list holds static objects from construction scenarios only" `\citep{gerstenecker2025plant2}` | App.: "(2) Static Objects: Static objects are only included from construction scenarios, as these are the only static obstacles currently relevant in CARLA." | as #18 | S | - |
| 20 | L2095 | "our runners keep CARLA Leaderboard~2.0's minimum-speed penalty, which Bench2Drive's own score drops" (moved to this appendix in r48) | The claim is true. Bench2Drive §3.3: the speed check "is excluded from the driving score calculation"; Table 7: "Too Slow 0.70", one of the penalties "designed by Leaderboard v2". The sentence has no citation in the appendix | as #5 | N | R4 (optional) |
| 21 | L1301 | "The bar of $0.05/16$ is a Bonferroni correction" `\citep{dunn1961multiple}` | Abstract (OpenAlex): m contrasts are picked in advance and estimated "in such a way that the overall confidence level for the m intervals is greater than or equal to a preassigned value". `chance-floor/report.md:21`: "The Bonferroni bar is 0.05 / 16" | Crossref; OpenAlex | S | - |
| 22 | L1302-1303 | The share intervals are "exact binomial (Clopper--Pearson)" `\citep{clopper1934use}` | `chance-floor/chance.py:234-238`: "Exact (Clopper-Pearson) 95% interval", from beta quantiles. Crossref has the record and no abstract | Crossref; repo | S | - |
| 23 | L1561 | "j09 is a hidden Markov model" `\citep{rabiner1989tutorial}` | Abstract: "an overview of the basic theory of hidden Markov models (HMMs)" | Crossref; OpenAlex | S | - |
| 24 | L1774 | "exact PCA in place of the randomized solver" `\citep{halko2011finding}` | The installed scikit-learn 1.9.0 `PCA` docstring: "a randomized truncated SVD by the method of Halko et al. 2009" | Crossref; local sklearn | S | - |
| 25 | L1792 | "double bootstraps" `\citep{hall1988bootstrap}` | Abstract: the approach targets "coverage error or length for confidence intervals" and "leads ... to a very general form of bootstrap iteration" | Crossref; OpenAlex | S | - |
| 26 | L2612-2617 | Licences: CC BY-NC-ND for Bench2Drive, MIT for CARLA's code and CC BY for its assets, CC BY for TF++ weights, MIT for PlanT code and Apache-2.0 for its weights, Apache-2.0 for the UniAD weights and CC BY-NC-ND for their code | These are word for word r37's P13b, which rests on the pages r37 read on 2026-12-23 (r37 table, row 5). They were not read again: GitHub and Hugging Face are not this round's sources | r37 record | S | - |
| 27 | L2607 | "the language model is cited by its announcement page" | Table 1 cites `anthropic2026opus55`, an `@misc` with title "Introducing {Claude Opus 5.5}" and url anthropic.com/news/claude-opus-5-5 | refs.bib | S | - |
| 28 | L791 | "Two locked tests drove Fail2Drive's 100 pairs again" | Abstract: "200 routes", and "Each shifted route is matched with an in-distribution counterpart" | arXiv API 2604.08535 | S | - |
| 29 | L799-800 | m23's gap includes 0, "though not under a second interval method (Appendix~\ref{app:h27})" | The appendix names that method and cites it (BCa, `efron1987better`, L1768 and L1817) | main.tex | S | - |

## Proposals for review round 52

Each `old` text occurs exactly once in `main.tex` at 42a78fc0. I checked this, applied all four in a scratch copy and
compiled it.

**R1, L234 (P, item 3).** It saves words and needs no new citation.

```latex
% old
and dashcam crash videos with vision-language reasoning, cluster them into failure modes and, for robots, compare
these with expert-defined ones.
% new
and dashcam crash videos with vision-language reasoning, cluster them into failure modes and compare
these with expert-defined ones.
```

Tag: §V, "In the manipulation domain, where expert-defined taxonomies are available, we quantitatively evaluate"; §V-B,
"the taxonomy closely aligns with the U.S. DoT Volpe Center's pre-crash typology [40]" (arXiv 2506.06570v4).

**R2, L2164 (P, item 6; also gives item 8 a file).** This changes only the appendix item that Section 3 points to, so the
body keeps its lines.

```latex
% old
        in Bench2Drive's rule, but Fail2Drive's own results parser ignores it. On
% new
        in Bench2Drive's rule, but Fail2Drive's own results parser (\code{tools/f2d\_result\_parser.py}) ignores it.
        Bench2Drive's paper asks for no ``rule infractions'' and drops the speed check from its
        score~\citep{jia2024bench2drive}; the exemption for low speed itself is in its merge script
        (\code{tools/merge\_route\_json.py}). On
```

Tag: Bench2Drive §3.3 and App. F, Table 7. Before applying, read both GitHub files again: this round could not fetch
them (see Unverified 1).

**R3, L1662 (P, item 14).**

```latex
% old
prompts and model on them, through a command-line client where the test pools used a batch interface. All 315 have
% new
prompts and model on them, through a command-line client where the test pools used a batch interface; the client adds one
neutral system line and some account and machine details. All 315 have
```

Tag: `docs/research/experiments/h28-fresh-captions/caption.py:26`; `results/h28/report.md`, What this cannot show.
Section 4.1's "prompts and model unchanged" (L598) can stay: it points to this appendix, and the user prompts did not
change.

**R4 (optional), L2095 (N, item 20).**

```latex
% old
In both lanes' H4 our runners keep CARLA Leaderboard~2.0's minimum-speed penalty, which Bench2Drive's own score drops.
% new
In both lanes' H4 our runners keep CARLA Leaderboard~2.0's minimum-speed penalty, which Bench2Drive's own score drops~\citep{jia2024bench2drive}.
```

## Citations added since r37

The text gained 11 keys. `carla2017` also shows in the diff, but only because its line was reflowed. The paper builds
against `docs/mock-paper/neurips/refs.bib` (`main.tex:1139`).

| Key | Where | Mock refs.bib | docs/paper/refs.bib | CITATION_AUDIT.md | Record checked this round |
|---|---|---|---|---|---|
| anthropic2026opus55 | L462 | yes | no | no row | page not fetched (not an allowed source); r47 read it |
| jia2024bench2drive | L326, L338 | yes | yes | `jia2024bench2drive` [confirmed] (L289) | Crossref 10.52202/079017-0025: title, 5 authors, NeurIPS 37, pp. 819-844, 2024. arXiv API: v3 comment "Accepted by NeurIPS 2024 Datasets and Benchmarks Track" |
| gupta2025caption | L233 (`\citet`, reworded) | yes | yes | no row (step0-trackA-findings:229) | Crossref 10.1109/IROS61738.2026.11777128: title, 3 authors, IROS 2026, pp. 14577-14584 |
| efron1993introduction | L511 | yes | no | no row | Crossref book and chapter 13: title, 2 authors, 1993. Crossref names Springer US for this DOI, and the bib has Chapman & Hall, the 1993 publisher (its comment cites 10.1201/9780429246593). Unchanged since r36 |
| gerstenecker2025plant2 | L2070 | yes | no | no row | arXiv API 2511.07292v1: title, Gerstenecker, Geiger, Renz, 2025-11-10 |
| dunn1961multiple | L1301 | yes | no | no row | Crossref: Dunn, Olive Jean; JASA 56(293):52-64; 1961 |
| clopper1934use | L1303 | yes | no | no row | Crossref: Clopper, C. J.; Pearson, E. S.; Biometrika 26(4):404-413; 1934 |
| rabiner1989tutorial | L1561 | yes | no | no row | Crossref: Rabiner, L.R.; Proc. IEEE 77(2):257-286; 1989 |
| halko2011finding | L1774 | yes | no | no row | Crossref: Halko, N.; Martinsson, P. G.; Tropp, J. A.; SIAM Review 53(2):217-288; 2011 |
| hall1988bootstrap | L1792 | yes | no | no row | Crossref: Hall, Peter; Martin, Michael A.; Biometrika 75(4):661-671; 1988 |

Every field of the six entries added in r47 matches Crossref. `CITATION_AUDIT.md` is the 99p ledger and has no row for
any entry added after the handoff. This is expected and is not a gap. The refs.bib header (r47) already records that
14 of its 45 entries are cited only in the mock paper.

## Changed sentences judged out of scope

These changed sentences report only the study's own results, or say where its rules come from. They name no other
work beyond what the table covers, so no citation applies. Reviews r47 to r50 and their fact checks checked the
numbers. This round did not.

- The abstract and contributions on H27b and H28 (L86-112, L176-195); "no method is given" (L145).
- Section 3 on unit wording, pools, UniAD's six seeds and pooled blindness (L286, L310, L362, L504, L516).
- Section 4.1's Figure 1 caption, ties and the H28 paragraph except items 14 and 15 (L550, L571-605), and "What Finding
  1 does and does not mean" (L609-630).
- Section 4.2's floor ratios, H27, H27b and the one-unit paragraph (L678-850).
- Section 5's lane dates, data and losses (L887-1040), except items 18 and 20.
- Section 6 and its limitations (L1063-1135), except item 16.
- Appendices: the word-match counts and recorded rankings (L1232-1244), the subset units (L1407), the H27b, one-unit
  and H28 appendix (L1455-1720, except items 14, 15 and 23), the seed split (L1959), Lane T's dry run (L2106), the new
  limitations items (L2138-2150), top-10 (L2292), the timeline (L2404-2406), and reproducibility and cost
  (L2439-2560).

## Method notes (no printed change)

- **`main.tex` header (L15-20) is out of date.** It still says that 20 of 38 refs.bib entries match docs/paper and 7 are
  cited only here. Its r14 tag (L135) says that the draft "cites only what docs/paper cites for the same
  claim". Reviews r38 and r47 changed both. `refs.bib`'s own header gives the current count (14 of 45 cited only
  here). These are comments, so nothing printed is wrong.
- **The time between the H28 lock and its result is 14 minutes** (7c8b2b77 at 01:34:46 PT, 6bbb8252 at 01:48:28 PT).
  This covers 315 describing calls, 18 grouping calls, the export and the read. No timestamp was logged, so the
  order "lock, then export" rests on the commit and the protocol text.

## Unverified

1. **GitHub and Hugging Face files were not fetched again.** This round used only Crossref, OpenAlex and arXiv.
   Items 8 and 26 and the merge-script half of item 6 rest on r37's and r47's reads of `fail2drive/tools/f2d_result_parser.py`,
   `Bench2Drive/tools/merge_route_json.py` and the licence pages. Read them again before R2 is applied.
2. **The Anthropic announcement page was not fetched.** The release date 2026-09-22 (item 16) and the bib entry's title
   (items 10 and 27) rest on r47's read.
3. **Full texts came from export.arxiv.org PDFs.** These are arXiv's machine-access copies of 2406.03877v3, 2511.07292v1
   and 2506.06570v4. I take that host to be part of "arXiv APIs". If it is not, items 2 to 6, 18 and 19 rest on the
   abstracts and on the quotes that r37 and r47 recorded. Fail2Drive was read from the local PDF.
4. **Statistics texts were not opened.** Clopper and Pearson 1934 has no abstract in Crossref or OpenAlex. Dunn, Rabiner,
   Halko and Hall and Martin were checked by abstract only. Those marks rest on the abstract and on what our code does.
5. **How much the system line changes H28's score** (item 14) was not measured, as H28's report says.

## Commands

```bash
git log --oneline 2d976f42..HEAD -- docs/mock-paper/neurips/main.tex
git diff 2d976f42 HEAD -- docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib
awk (drop % comment lines from the diff) > main.nocomment.diff
curl "https://export.arxiv.org/api/query?id_list=2506.06570,2604.08535,2406.03877,2511.07292,2212.10156,2503.09594"
curl -L https://export.arxiv.org/pdf/{2406.03877v3,2511.07292v1,2506.06570v4}; pdftotext -layout (also docs/source/papers/fail2drive_2604.08535.pdf)
curl https://api.crossref.org/works/{10.1137/090771806,10.1093/biomet/26.4.404,10.1080/01621459.1961.10482090,10.1109/5.18626,10.1093/biomet/75.4.661,10.1007/978-1-4899-4541-9_13,10.1007/978-1-4899-4541-9,10.52202/079017-0025,10.1109/IROS61738.2026.11777128}
curl "https://api.openalex.org/works/doi:<the five statistics DOIs>"
python: H28 records (model ids, system line, prompts == api.DESCRIBE/GROUP); round-2 deltas; lane-only failure counts in four routes.jsonl; FullyBlocked dev-pool failures
python -c "import sklearn.decomposition as d; print(d.PCA.__doc__)"   # Halko line
tectonic -X compile --only-cached main.tex   # scratch copies, HEAD and HEAD + R1-R4: 28 pages each, References on page 10, no undefined citation
python scripts/check_sealed_imports.py
```
