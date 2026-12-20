# Citation audit round 24: NeurIPS mock paper, 2026-12-19

Scope: every citation and uncited attribution in `docs/mock-paper/neurips/main.tex` that review rounds r31 and r32
added or reworded since r23 (e9189e62); r23's still-open items that web access can reach; a claims-to-sources sweep
of the sections that r19 to r23 read least; the metadata of bib entries edited since r23; and the build. Worker branch
`lw/20261219-024254-25452`, cloned at 95773edd (= origin/main). **Line numbers refer to `main.tex` at 95773edd**
unless marked "now".

Status: done.

## Summary

- **Task 1: no citation was added, removed or reworded by r31 or r32.** At e9189e62 and at 95773edd the paper has 39
  citation commands, 46 uses and 38 keys. `git diff -U0 e9189e62 95773edd` has no `\cite` on any added or removed
  line. The rounds changed 7 printed passages. One applies a cited method: r32's new D27 interval applies the pair
  bootstrap (`efron1979bootstrap`, `field2007bootstrapping`, L447). It matches `results.json` to two decimals and
  the method that the report describes: **supported**. The other 6 passages name no outside work. 0 wrong.
- **Task 2: 5 of r23's carried items closed with a primary text, 2 partly closed, 5 still unreachable.** Read today:
  Gretton et al. 2012 (JMLR PDF), Perronnin, Sánchez and Mensink 2010 (the authors' copy on Naver Labs Europe's site),
  Jégou et al. 2010 (HAL), and Arandjelović and Zisserman 2013 (CVF open access). Every method claim that r20 and r21
  marked "partly verified" for these four now holds against the primary text. The open j168 question (does any VLAD
  paper apply the signed square root after intra-normalisation) is answered for the 2013 paper: it treats the two as
  **alternatives**, so j168's order is its own choice. fpc's default subset size is closed: `floor(nrow(data)/2)`.
  Rodriguez and Laio 2014 is partly closed through **the authors' released code** (`cluster_dp.m`, June 2014). Its
  default density is a Gaussian kernel with the width at the 2% point of the pairwise distances. It computes
  gamma = rho × delta, but it picks centres with a rectangle on the decision graph. This settles r23's open gamma
  question for the code, not for the paper. It also shows that one sentence of the 2026-12-14 attribution correction
  in j188 is wrong: the authors' own 2014 code already used j188's Gaussian option. Fixes are proposed for the owner
  (outside this round's edit scope).
- **Task 3: claims sweep of the Introduction, Related work, Setup and Section 5: 0 overstatements.** In r19 to r23 these
  sections were read for 0, 0, 3 and 1 lines (counted below). Every one of their 39 citation uses (of the paper's 46)
  and 10 uncited attribution lines was checked: against 29 arXiv abstracts (one request), the Fail2Drive PDF and the
  TF++ paper's full text, all read today, and, for 8 lines, against evidence that earlier rounds quoted in the tags. All hold, so the printed text is unchanged. Two evidence comments were
  added where a sentence had no tag that quotes its source (Fail2Drive's pairing, TF++'s sensors).
- **Task 4: no bib entry was added or edited since r23** (`git diff e9189e62 HEAD -- refs.bib` is empty for both
  `docs/mock-paper/neurips/refs.bib` and `docs/paper/refs.bib`). There was nothing to recheck.
- **Task 5: build.** 24 pages, 0 undefined references, 0 BibTeX warnings, 0 `[?]`/`??`, 0 overfull boxes and 4
  underfull. The body ends and References start on page 9, and Appendix A starts on page 12. The `pdftotext -layout`
  text of the new build equals the base build's text and the committed PDF's text, so **no page changed**. The PDF was
  copied as the task asks; it differs from the committed one in metadata only.
- **Counts.** Citation uses checked: 39 in the sweep, plus 2 in Task 1 (the pair bootstrap, also in the sweep). Uncited
  attributions checked: 10 in the sweep. Wrong: 0. Fixed in print: 0. Evidence comments added: 2. Outside the paper:
  4 primaries newly read, with 0 claims wrong, and 1 attribution sentence wrong in j188 (proposed fix 1).

## Task 1: r31 and r32 changes (e9189e62 to 95773edd)

`git log -p e9189e62..origin/main -- docs/mock-paper/neurips/` lists ab529f71 (r31), 6041f195 (merge), 225809e4 and
1d9b7bbc (r32). `refs.bib` is unchanged. Each changed printed passage:

| Line (95773edd) | Commit | Passage | Outside attribution | Evidence | Verdict |
|---|---|---|---|---|---|
| L688-689 | 225809e4 | "A third check, H27, locked its reading before driving two fresh SimLingo seeds that no method or person had seen" | none | reword of r31's sentence, same facts (tag: `docs/research/experiments/h27-fresh-seeds/protocol.md`) | not an attribution |
| L695-697 | 225809e4 | "a gap whose post hoc paired interval, groups fixed, includes 0 (+0.67 [−0.21, 1.38])" | pair bootstrap, cited at L447 (`efron1979bootstrap`, `field2007bootstrapping`) | `results/h21/h27-three-seed-robust/results.json`, `A.rows.m23.three_minus_h21b` read today: point 0.6706, interval [−0.2124, 1.3848]. `report.md`, Part A: "the 2.5th to 97.5th percentile over 2,000 pair-bootstrap draws. Axes and units are fixed"; Gates: "Both pools have the same 100 pair keys, so the draws are paired" | **supported**. Same method and citation as the paper's other intervals; "groups fixed" matches L452 ("Each row's axes are fit once and held fixed") |
| L963, L1772, L2092 | 225809e4 | "The 34 post hoc checks" (was 33), three places | none | tag lists 34 folders | not an attribution |
| L1894-1895 | 225809e4 | "Neither difference has an interval." | none | `score-P.json`, `score-T.json` have no A2 − A1 comparison (tag) | not an attribution |
| L1938 (column width), L1967-1971 | ab529f71, 225809e4 | Timeline rows 2026-12-11, 2026-12-14 and 2026-12-18 ("Post hoc paired interval on m23's three-seed gap to the dev pool"); event column widened | the 2026-12-18 row names the pair bootstrap | as L695-697 | **supported** / not an attribution |
| L1983-1984 | ab529f71 | "a byte-identical plan file, unchanged since. Both freeze tags, `closed-loop-freeze-P` (15:16 PT that day)" | none | git facts (tag) | not an attribution |
| L2092-2093 | ab529f71, 225809e4 | checklist: "Neither the 42 final intervals nor those of the 34 post hoc checks are corrected for each other" | none (Holm is not named here) | Section 6 tag | not an attribution |

r32's 1d9b7bbc changed only a comment (Table 7's tag pointers). The unchanged Timeline row "2026-12-09 ... H1 not
supported after Holm" keeps its r18/r23 verdict: supported, with the primary unreachable.

## Task 2: r23's still-open items

One request per source, generic User-Agent. Holm 1979, Efron 1987 and Davison and Hinkley 1997 were not retried, as
instructed.

| Item (from r23 "Still open") | Source reached today | Quoted passage | Verdict |
|---|---|---|---|
| Gretton et al. 2012: primary body not read (r21) | `https://jmlr.org/papers/volume13/gretton12a/gretton12a.pdf` (JMLR 13 (2012) 723-773, 51 pages) | Lemma 4: "MMD²[F, p, q] = ‖µp − µq‖²_H", introduced by "We next show that the MMD may be expressed as the distance in H between mean embeddings". After eq. (5), the biased statistic obtained by "Substituting the empirical estimates µX ... and µY ... of the feature space means": "Note that the U-statistics of (3) have been replaced by V-statistics". Sec. 8: "We set σ to be the median distance between points in the aggregate sample ... this remains a heuristic". Sec. 2: "Fukumizu et al. establish that Gaussian and Laplace kernels are characteristic on R^d" | **closed**. j183's mean-embedding form, its "biased (V-statistic) form" and the median width all hold against the 2012 text. "Characteristic" stays credited to Fukumizu et al. as cited by Gretton (Fukumizu not read) |
| Perronnin et al. 2010: primary body not read (r21) | `https://europe.naverlabs.com/wp-content/uploads/2010/09/PSM10_0766.pdf`, linked from the paper's page on the authors' lab site (XRCE is now Naver Labs Europe); 14 pages, title and authors as the bib record | eqs. (7)-(8): G_µ,i = 1/(T√w_i) Σ_t γ_t(i) (x_t − µ_i)/σ_i and G_σ,i = 1/(T√(2w_i)) Σ_t γ_t(i) [(x_t − µ_i)²/σ_i² − 1]; eq. (15): "f(z) = sign(z)\|z\|^α"; "we found that α = 0.5 was a reasonable value"; "When combining the power and the L2 normalizations, we apply the power normalization first and then the L2 normalization" | **closed**. j178's formulas and its "signed square root, then unit length" hold against the primary text. The authors' copy, not the typeset Springer chapter. The paper says "power normalization", not "improved Fisher kernel" (that phrase is a paraphrase of the title, as r21 said) |
| Jégou et al. 2010: primary body not read (r20) | `https://inria.hal.science/inria-00548637/document` (HAL, 9 pages; r20's HAL request hit a bot check, today's did not) | "Each local descriptor x is associated to its nearest visual word c_i = NN(x). The idea of the VLAD descriptor is to accumulate, for each visual word c_i, the differences x − c_i of the vectors x assigned to c_i"; eq. (1); "The vector v is subsequently L2-normalized by v := v/‖v‖₂" | **closed**. j168's residual sum and the final unit length hold |
| Arandjelović and Zisserman 2013: primary body not read (r20) | `https://openaccess.thecvf.com/content_cvpr_2013/papers/Arandjelovic_All_About_VLAD_2013_CVPR_paper.pdf` | Sec. 4: "We propose here a new normalization, termed intra-normalization, where the sum of residuals is L2 normalized within each VLAD block (i.e. sum of residuals within a coarse cluster) independently. As in the original VLAD and SSR, this is followed by L2 normalization of the entire vector" | **closed**. j168's intra-normalisation holds |
| j168: does any VLAD paper apply the signed square root after intra-normalisation? (r21) | the same 2013 paper | Sec. 2.1: "In the original scheme [8] the VLAD vectors are L2 normalized. Subsequently, a signed square rooting (SSR) normalization was introduced [5, 9], following its use by Perronnin et al. [12] for Fisher vectors". Fig. 2 compares "(ii) intra-normalization, ... (v) baseline: signed square rooting SSR, (vi) aided baseline: adapt followed by SSR"; Sec. 4: "While SSR reduces the burstiness effect, it is limited by the fact that it only discounts it. In contrast, intra-normalization fully suppresses bursts" | **answered for the 2013 paper: no.** It treats SSR and intra-normalisation as alternatives and never chains them. j168's "signed square root after intra-normalisation" stays its own choice, as its docstring already says ("has no verified source"). Note: the 2013 paper credits SSR for Fisher vectors to [12] = Perronnin, Liu, Sánchez and Poirier, CVPR 2010, not to the ECCV 2010 paper; the ECCV paper also defines it (eq. 15 above), so j168's credit holds |
| Hennig 2007: default subset size of `clusterboot` not read (r22) | `https://rdrr.io/cran/fpc/man/clusterboot.html` | Usage: "subtuning=floor(nrow(data)/2)"; "subtuning: integer. Size of subsets for "subset""; on the 0.6 / 0.75 / 0.85 guides: "All of this refers to bootstrap; for the other resampling schemes it depends on the tuning constants, though their default values should grant similar interpretations in most cases" | **closed**. fpc's default subset is half the data. j194's 80% subsets are not the default, so the 0.6 guide applies to its 0.537 Wall axis only loosely (r22's note stands, for j193's owner) |
| Hennig 2007: body not read | none. Search found no author copy (IDEAS/RePEc gives the record only) | — | **still open** |
| Rodriguez and Laio 2014: does the paper define gamma, use a Gaussian kernel, or give a 1-2% rule? (r22, r23) | the authors' page `https://people.sissa.it/~laio/Research/Res_clustering.php` and its linked `Clustering_source_code/cluster_dp.tgz` (`cluster_dp.m`, file date 2014-06-23; read as text only, not run) | page: "This information is summarized in the so called decision graph ... A simple analysis of this graph allows finding directly and intuitively the number of clusters". Code: `percent=2.0; ... dc=sda(position)` with `sda=sort(xx(:,3))` (dc is the 2% point of the sorted pairwise distances); `fprintf('Computing Rho with gaussian kernel of radius ...')`; `rho(i)=rho(i)+exp(-(dist(i,j)/dc)*(dist(i,j)/dc))`, with the "Cut off" kernel commented out; `gamma(i)=rho(i)*delta(i)` computed; then `disp('Select a rectangle enclosing cluster centers')` and centres are the routes with `(rho(i)>rhomin) && (delta(i)>deltamin)`; each other point takes the cluster of `nneigh`, its nearest denser point | **partly closed (code, not paper).** The authors' 2014 code uses a Gaussian kernel exp(−(d/d_c)²) with d_c at the 2% point by default, computes gamma, and picks centres by thresholds on rho and delta, not by ranking gamma. The Science text is still unread (closed; the course-site copy needs a login). So "the centres are the routes with the largest gamma" still over-credits the 2014 method (r23 fix 2 stands), and "its authors later ran it with an exponential kernel" is wrong for the code (proposed fix 1 below) |
| Du, Ding and Jia 2016: no abstract reachable (r22) | Semantic Scholar API, DOI 10.1016/j.knosys.2016.02.001: record matches (DBLP journals/kbs/DuDJ16; Mingjing Du, Shifei Ding, Hong-Jie Jia; Knowledge-Based Systems 2016) | "The following paper fields have been elided by the publisher: {'abstract'}"; open access "CLOSED" | **still open** |
| Webber and Zbilut 1994 (r21) | `journals.physiology.org/doi/pdf/10.1152/jappl.1994.76.2.965`: HTTP 403 | — | **still open** (not retried) |
| Bandt and Pompe 2002: is (4, 7, 9, 10, 6, 11, 3) the paper's example? (r21) | search found no open copy and no quotation of the series | — | **still open** |

Not web items, carried unchanged: j194's Wall axis stability (owner), j143's and j133's wording, `docs/paper/refs.bib`
(Chris), the checklist licence sentence, Cochran, `freeze-rule/report.md:20`, the replay route list, r13 item 4, and
Leung, Zhang and Xu 2000 (no longer cited; not retried).

## Task 3: claims-to-sources sweep

**Which sections, and why.** Lines that r19 to r23 read, by section:

| Section | r19 | r20 | r21, r22 | r23 | Total |
|---|---|---|---|---|---|
| Introduction (L112-180) | 0 (r18's) | 0 | method audits, no `main.tex` | 0 | **0** |
| Related work (L181-229) | 0 (r18's) | 0 | — | 0 | **0** |
| Setup (L230-470) | 0 (r18's) | 1 (L359) | — | 3 (L332, L372, L447) | **4** |
| Section 4 | all uncited prose | 3 | — | 1 | many |
| Section 5 (L744-923) | 0 (r18's) | 1 (L894-895) | — | 0 | **1** |
| Section 6, Appendices A-H, checklist | all uncited prose | 3 | — | 3 | many |

So this round swept the Introduction, Related work, Setup and Section 5: every sentence that says what a cited work is,
did or found (39 of the paper's 46 citation uses), and every uncited attribution there. The other 7 uses (Appendix E's
six bootstrap citations, Appendix F's Holm) were read in r19, r20 and r23.

Sources: one arXiv API request for 29 IDs (`export.arxiv.org/api/query?id_list=...`, every returned title matched its
bib entry), the local Fail2Drive PDF, the TF++ paper (ar5iv 2306.07957), and the tags' recorded evidence where noted.

| Line | Key | Claim | Source text (read 2026-12-19 unless marked) | Verdict |
|---|---|---|---|---|
| 134-136 | `gerstenecker2026fail2drive` | "it matches each route with an unseen scenario to an in-distribution twin" | abstract: "Each shifted route is matched with an in-distribution counterpart" | supported |
| 186-187 | (field) | "Slice discovery finds groups of inputs on which a model performs poorly, so that a person can name each group" | Domino abstract: SDMs "mine input data for slices on which a model performs poorly. To be useful to a practitioner, these methods must identify slices that are both underperforming and coherent (i.e. united by a human-understandable concept)" | supported |
| 187 | `eyuboglu2022domino` | "uses cross-modal embeddings" | "Domino, an SDM that leverages cross-modal embeddings" | supported |
| 188 | `deon2022spotlight` | "is a general method for deep models" | title: "A General Method for Discovering Systematic Errors in Deep Learning Models"; abstract: "a wide variety of existing models" | supported |
| 189 | `sohoni2020george` | "targets hidden subclasses" | "a method to both measure and mitigate hidden stratification even when subclass labels are unknown" | supported |
| 190 | `sagadeeva2021sliceline` | "finds slices with linear algebra" | title: "Fast, Linear-Algebra-based Slice Finding" (no arXiv; record verified in earlier rounds) | supported |
| 191-193 | `yenamandra2023facts`, `wang2023infembed`, `plumb2023planespot` | "look for slices where a model underperforms" | FACTS: "discover underperforming data slices"; InfEmbed: "groups of test examples -- slices -- on which a model under-performs"; PlaneSpot: BDMs find "subsets of the data where an image classifier performs significantly worse", and PlaneSpot is "a new BDM" | supported |
| 193-194 | `kim2024b2t` | "takes keywords from captions of the images a model gets wrong" | "we extract common keywords from the captions of mispredicted images" | supported |
| 197-198 | `eyuboglu2022domino` | evaluated on "1,235 settings whose ground-truth slices were generated by a program" | abstract: "a quantitative comparison of SDMs across 1,235 slice discovery settings"; PDF p. 4 "programmatically generating" (r13) | supported |
| 201-205 | `gupta2025caption` | "infer failure explanations from the logs of failed trajectories with vision-language reasoning and then cluster them into failure modes" | "Our approach first infers structured failure explanations from multimodal inputs using vision language reasoning, then clusters them in the resulting semantic reasoning space, discovering recurring failure modes"; "raw failure logs ... perceptual trajectories" | supported |
| 207-208 | `swann2026sparse`, `jin2026eventsae` | SAE features "can be inspected and, in some cases, steered" | Swann: "features that are general across episodes and causally steerable"; Jin: "event-grounded ranking yields the strongest causal effects on OpenVLA ... SAE is a sparse but imperfect intervention basis" | supported ("in some cases" matches Jin's caveat) |
| 209 | `swann2026sparse` | Dr. VLA's per-feature statistics are the basis of B7 | Sec. 3.2 (r13, tag L218) | supported |
| 212 | `motzkus2026driving` | "interpretability work has examined end-to-end models" | "we integrate unsupervised dictionary learning as a post hoc interpretability module within state-of-the-art driving models" | supported |
| 214-215 | `babu2026depthwise` | "probed the planning token ... and pruned its decoder" | "we decode the planning token from every one of the 32 decoder layers"; "permits removal of 8 of 32 layers" | supported (r18's wording) |
| 215-216 | `panda2026whatdotheysee` | "interpreted road scenes through such models" | title "Interpreting Complex Road Scenarios Through the Eyes of Vision-Language-Action Models"; "Applied to the Alpamayo 1 trajectory predictor across 210 nuScenes driving scenes" | supported |
| 216-217 | `tas2025words` | "extracted control vectors from motion transformers" | "we use the directions between hidden states with opposing features to fit control vectors" | supported |
| 217-218 | (absence) | "We found none of these scoring the recovery of known failure groups" | r13 keyword scan, r14 full read (tags L218-219); today's abstracts add nothing that contradicts it | supported (a scan and a read, as tagged) |
| 222-224 | `roboart2025`, `hanselmann2022king`, `wang2021advsim`, `zhang2024chatscene`, `corso2021survey` | "look for new failures rather than group known ones" | RoboART: "discovering vulnerabilities of a policy"; KING: "generates safety-critical driving scenarios"; AdvSim: "generate safety-critical scenarios"; ChatScene: "generate safety-critical scenarios"; Corso: "finding disturbances in the environment that cause the system to fail (falsification), finding the most-likely failure, and estimating the probability that the system fails" | supported |
| 225 | `zhang2023cat` | "trains against adversarial scenarios in closed loop" | "training the agent on safety-critical scenarios that are dynamically generated over time" | supported |
| 226 | `safe2025` | "predict that a failure will happen" | "predict a single scalar indicating the likelihood of task failure" | supported |
| 244-246 | `gerstenecker2026fail2drive` | "a base twin on the same road, so that only one targeted change differs between them" | PDF Sec. 3.3: "pairing each generalization route with an in-distribution counterpart at the same location and with identical traffic configuration, we isolate the effect of a targeted structural change while keeping all other factors fixed" | supported. **Evidence comment added** (now L244) |
| 247 | (uncited, Fail2Drive) | "It has 100 pairs over 17 scenario types" | abstract: "200 routes and 17 new scenario classes"; PDF p. 3 "100 in-distribution/generalization pairs" (r18) | supported; in the new comment |
| 248-249 | `carla2017` | "All driving runs in the CARLA simulator" | "an open-source simulator for autonomous driving research" | supported |
| 263 | `Renz2025cvpr` | "a vision-language-action driving model" | SimLingo: "based on a vision language model (VLM)" handling "closed-loop driving" and "language-action alignment"; Fail2Drive PDF Sec. 4 lists "vision-language-action (VLA) systems" among the evaluated models (r14) | supported |
| 275-276 | `jaeger2023hidden`, `zimmerlin2024hidden` | "a camera and LiDAR model" | TF++ paper (ar5iv 2306.07957), Sec. 4: TransFuser "fuses perspective cameras with a BEV LiDAR"; App. A.3: "we add 1x1 convolution layers in the LiDAR branch ... to the one in the image branch"; Fail2Drive Sec. 4: "TransFuser++ [20] fuses LiDAR and camera data" | supported. **Evidence comment added** (now L276) |
| 285-286 | `hu2023uniad` | "joins perception, prediction and planning in one network" | "perception, prediction, and planning"; "incorporates full-stack driving tasks in one network" | supported |
| 331-332 | `ward1963hierarchical` | "a Ward hierarchical clustering" | r23 (Crossref record; the linkage) | supported |
| 425 | `swann2026sparse` | B7-pool: "Statistics of a sparse dictionary's latents ..., after Dr. VLA" | as L209 | supported |
| 438-439 | `jaccard1912distribution` | Jaccard overlap definition | earlier rounds (r9-r18) | supported |
| 445-447 | `efron1979bootstrap`, `field2007bootstrapping` | "Routes in one Fail2Drive pair share a road ... The pair bootstrap resamples pairs, not routes" | Fail2Drive Sec. 3.3 ("same location"); r23 (records); Field and Welsh: bootstrapping clustered data | supported |
| 753 | `gerstenecker2025plant2` | "Lane P retrains PlanT 2.0" | "We open-source our code and model" | supported |
| 767-768 | (uncited, PlanT 2.0) | "drives from a list of the objects around the car" | PlanT 2.0: "a lightweight, object-centric planning transformer"; Fail2Drive Sec. 4: "PlanT 2.0 [16] uses privileged simulator information and a sparse object representation" | supported |
| 788-789 | (uncited) | "replay data from PlanT's released training set" | r19 (README: "The dataset used in the paper is available on Hugging Face") | supported |
| 815-817, 831, 851 | `holm1979simple`; route-cluster bootstrap | "Holm-corrected"; "Holm's first step tests it at 0.025" | r18/r23 (Giacalone et al. 2018); `holm.json` | supported, **primary unreachable, keep hedged** |
| 894-897 | `jia2024bench2drive` | "Our runners keep CARLA Leaderboard 2.0's minimum-speed penalty, which Bench2Drive's own score drops" | r15 (tag L892): Bench2Drive README "we remove the penalty for minimum speed in calculating the Drive Score"; leaderboard-2.0 `statistics_manager.py:36` keeps "[0.7, 'decreases']" | supported |
| 903 | (uncited) | "Bench2Drive's scenario runner under Fail2Drive's leaderboard" | r15 (tag L902) | supported |

**Result: 0 overstatements, so no printed sentence changes.** Two notes, not overstatements: the "so that a person can
name each group" purpose is the one Domino and PlaneSpot state, while George's stated aim is robust training (it is
named only as targeting hidden subclasses, which is accurate). And Section 5's CARLA Leaderboard 2.0 attribution rests
on code that r15 read, not on a paper.

## Task 4: bib metadata

`git diff e9189e62 HEAD -- docs/mock-paper/neurips/refs.bib docs/paper/refs.bib` is empty, and this round edited no
entry. Nothing to check. The arXiv request in Task 3 also returned the expected title for every swept entry with an
arXiv ID (29 of 29).

## Task 5: build

`tectonic -X compile` exit 0, for the base (95773edd, from `git archive` of `docs/mock-paper`) and for the new tree.
Tectonic's bundle server was blocked by the sandbox, and both builds ran from the local cache. Lines are nonblank lines
of `pdftotext -layout` per page, as r23 counted them.

| Check | r23 (db1e9a6) | base (95773edd) | new |
|---|---|---|---|
| Pages | 24 | 24 | 24 |
| "undefined" in `main.log` | 0 | 0 | 0 |
| BibTeX warnings (`main.blg`) | 0 | 0 | 0 |
| `[?]` or `??` | 0 | 0 | 0 |
| Overfull / underfull | 0 / 4 | 0 / 4 | 0 / 4 |
| Body ends, References start | page 9 | page 9 | page 9 |
| Appendix A starts | — | page 12 | page 12 |
| Lines, pages 1-12 | 44 52 54 55 50 55 53 56 52 50 51 53 | identical | identical |
| Lines, pages 13-24 | 51 56 55 54 57 56 51 58 56 50 54 47 | 51 56 55 54 57 56 51 58 56 50 54 48 | identical to base |

The text of the new build, the base build and the committed `mock-paper-neurips.pdf` (from 225809e4) are
byte-identical (`cmp`), so this round changed no page. Against r23's table, line counts differ only on page 24 (47
to 48); r31's and r32's text changes on other pages were not compared page by page here. As the task asks, the new PDF was copied to
`docs/mock-paper/neurips/mock-paper-neurips.pdf` (2e5c1595). Only its metadata differs from the committed PDF, so at
merge either copy is correct.

## Proposed fixes (outside `docs/mock-paper/neurips/`, not applied)

1. **j188, attribution sentence wrong (owner of the j188 row).** `VARIANTS.md:2982` and `results/h21/j188/report.md:41-42`
   say that the Gaussian-kernel density "was called the original paper's density, whose main form is a cutoff count,
   while its authors later ran it with an exponential kernel at this width". The authors' released 2014 code uses
   exactly this Gaussian kernel at this width as its default (`cluster_dp.m`: "Computing Rho with gaussian kernel",
   `percent=2.0`, the cutoff count commented out). Proposed: "(the default of the authors' released 2014 code,
   `cluster_dp.m`, which uses exp(−(d/d_c)²) with d_c at the 2% point of the pairwise distances; whether the paper's
   main text uses it or a cutoff count is unread, `results/h21/cite-audit-neurips-20261219-r24.md`)". j188's
   `--density gaussian` has the same form (`src/discovery/j188_dpeaks.py:57`, `np.exp(-(distance / d_c) ** 2)`).
2. **j188, gamma (r23 fix 2, still open).** In `VARIANTS.md:2980`, after "the centres are the routes with the largest
   gamma = rho x delta", add: "(the authors' 2014 code computes gamma but picks centres with thresholds on rho and delta
   drawn on the decision graph; ranking by gamma is this row's rule, as in the authors' later comparison)". This
   matches `results/h21/j188/report.md:27-28` and the code.
3. **j168, j178, j183 reports and docstrings.** "Partly verified" can become "verified" for: Jégou et al. 2010's
   residual sum and final L2 (eq. 1); Arandjelović and Zisserman's intra-normalisation (Sec. 4); Perronnin et al.'s
   gradient formulas and power-then-L2 order (eqs. 7, 8, 15); and Gretton et al.'s mean-embedding form, V-statistic
   form and median width (Lemma 4, eq. 5, Sec. 8). In j168, add that the 2013 paper uses SSR and intra-normalisation
   as alternatives, so chaining them is j168's own choice.
4. **j193/j194.** fpc's default subset size is half the data; j194 used 80% (r22's 0.6-guide note stands).

`docs/paper/`: no new problem found. r18's 11-entry item for Chris is unchanged.

## Still open

- Rodriguez and Laio 2014's Science text (gamma, kernel and the 1-2% rule in the paper itself); the code answers them for
  the code only.
- Du, Ding and Jia 2016 (abstract elided by the publisher); Hennig 2007's body; Webber and Zbilut 1994 (APS 403);
  Bandt and Pompe 2002's example series; Fukumizu et al. 2008 (cited through Gretton).
- Holm 1979, Efron 1987 and Davison and Hinkley 1997 primaries: unreachable, keep hedged (not retried).
- Proposed fixes 1-4 above, for their owners.
- Carried unchanged: j194's Wall axis stability; j143's and j133's wording; `docs/paper/refs.bib` (Chris); the checklist
  licence sentence; Cochran; `freeze-rule/report.md:20`; the replay route list; r13 item 4.

## Commands

Clone `~/autoresearch-local/wt/20261219-024254-25452` at 95773edd. Scratch: `$TMPDIR/c24` (`/tmp/claude-501/c24`);
downloads each in their own folder under `$TMPDIR/c24/dl/`; PDFs read with `pdftotext`, HTML with `python3 -I`.

```bash
UA='cite-check/1.0 (generic)'
# Task 1
git log -p e9189e62..origin/main -- docs/mock-paper/neurips/main.tex docs/mock-paper/neurips/refs.bib
git diff -U0 e9189e62 HEAD -- docs/mock-paper/neurips/main.tex | grep -c '\\cite'            # 0
for rev in e9189e62 HEAD; do git show $rev:docs/mock-paper/neurips/main.tex | grep -v '^\s*%' | grep -o '\\cite[pt]\?{[^}]*}' ...; done   # 39/46/38 both
python3 -I -c "...results/h21/h27-three-seed-robust/results.json A.rows.m23.three_minus_h21b..."
# Task 2 (one request each)
curl -s -L -A "$UA" https://jmlr.org/papers/volume13/gretton12a/gretton12a.pdf
curl -s -L -A "$UA" https://openaccess.thecvf.com/content_cvpr_2013/papers/Arandjelovic_All_About_VLAD_2013_CVPR_paper.pdf
curl -s -L -A "$UA" https://rdrr.io/cran/fpc/man/clusterboot.html
curl -s -A "$UA" "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.knosys.2016.02.001?fields=title,year,venue,authors,abstract,openAccessPdf,externalIds"
curl -s -L -A "$UA" https://www.robots.ox.ac.uk/~vgg/rg/papers/peronnin_etal_ECCV10.pdf          # 401
curl -s -L -A "$UA" https://lear.inrialpes.fr/pubs/2010/JDSP10/jegou_compactimagerepresentation.pdf   # 404
curl -s -L -A "$UA" https://people.sissa.it/~laio/Research/Res_clustering.php
curl -s -L -A "$UA" https://people.sissa.it/~laio/Research/Clustering_source_code/cluster_dp.tgz; tar -xzf ...   # read cluster_dp.m only
curl -s -L -A "$UA" https://people.sissa.it/~laio/Publications/abstracts/81.php
curl -s -L -A "$UA" https://europe.naverlabs.com/research/publications/improving-the-fisher-kernel-for-large-scale-image-classification/
curl -s -L -A "$UA" https://europe.naverlabs.com/wp-content/uploads/2010/09/PSM10_0766.pdf
curl -s -L -A "$UA" https://hal-univ-tlse3.archives-ouvertes.fr/INRIA/inria-00548637/document      # redirect, 404
curl -s -L -A "$UA" https://inria.hal.science/inria-00548637/document
curl -s -L -A "$UA" https://journals.physiology.org/doi/pdf/10.1152/jappl.1994.76.2.965             # 403
WebSearch x6: Hennig 2007 pdf; Bandt Pompe series; Perronnin 2010 pdf; Jegou 2010 pdf; Rodriguez Laio gamma; Webber Zbilut 1994
# Task 3
curl -s -A "$UA" "https://export.arxiv.org/api/query?id_list=<29 IDs>&max_results=40"
pdftotext -layout docs/source/papers/fail2drive_2604.08535.pdf f2d.txt
curl -s -L -A "$UA" https://ar5iv.labs.arxiv.org/html/2306.07957
# edits: two comment lines in main.tex (above L244 and L275)
# Task 4
git diff --stat e9189e62 HEAD -- docs/mock-paper/neurips/refs.bib docs/paper/refs.bib      # empty
# Task 5
git archive 95773edd docs/mock-paper | tar -x -C $TMPDIR/c24/basesrc
tectonic -X compile $TMPDIR/c24/basesrc/docs/mock-paper/neurips/main.tex --outdir $TMPDIR/c24/base --keep-logs
tectonic -X compile docs/mock-paper/neurips/main.tex --outdir $TMPDIR/c24/new --keep-logs
bash $TMPDIR/c24/gate.sh <dir>     # pages, undefined, BibTeX warnings, ??, overfull/underfull, lines per page
pdftotext -layout docs/mock-paper/neurips/mock-paper-neurips.pdf committed.txt; cmp committed.txt base/main.txt; cmp base/main.txt new/main.txt
cp $TMPDIR/c24/new/main.pdf docs/mock-paper/neurips/mock-paper-neurips.pdf
PYTHONPATH=src /opt/miniconda3/bin/python scripts/check_sealed_imports.py
# no Python or test file touched
```
