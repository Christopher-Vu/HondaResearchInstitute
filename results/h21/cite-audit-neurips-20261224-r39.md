# Citation audit round 39: web facts and related work, 2026-12-24

Scope: `docs/mock-paper/neurips/main.tex` at 79ba55a2 (after review r51; the repo is at 1b5607cf). Two carried items:
the web facts that cite audit r38 could not check again (its items 6, 8 and 26, and the date on Anthropic's page), and
open item 305 from review r47: "Related work has one paper on grouping failures of a deployed driver or robot". Line
numbers are at 79ba55a2. Branch `lw/20261224-150555-5230`.

**Nothing under `docs/mock-paper/`, `docs/paper/` or `research/findings.md` was edited.** Review r52 owns the paper this
round, so every change below is a proposal for review round 53. `gaps/sealed/` and UniAD files were not opened.

Status: in progress (Task 1 done; Task 2 and the proposals follow).

## Task 1: the web facts, read again

Every file was fetched with plain `curl` (its default user agent) from raw.githubusercontent.com at a pinned commit, or
from the Hugging Face API at a pinned revision. Commit hashes come from `git ls-remote`. No request was refused.

| # | Line | Claim in the paper | File, commit and line | What it says | V |
|---|---|---|---|---|---|
| 6a | L346 | "A route passes when it finishes with no infraction other than low speed, as in Bench2Drive" | Thinklab-SJTU/Bench2Drive @ 55831bf (default branch `0.0.4`), `tools/merge_route_json.py:20-24` | `if rd['status']=='Completed' or rd['status']=='Perfect':` then success unless some infraction list is non-empty `and k != 'min_speed_infractions'` | S |
| 6b | L346 | the same, as a claim about Bench2Drive's paper | arXiv 2406.03877v3 §3.3 (r38 record, not read again) | "without any rule infractions"; the exemption is not in the text | P (r38 R2 stands) |
| 8 | L2185 | "Fail2Drive's own results parser ignores it" (leaving the lane) | autonomousvision/fail2drive @ bceb18a, `tools/f2d_result_parser.py:15` and `:139-146` | `IGNORED_INFRACTIONS_FOR_SUCCESS = {"min_speed_infractions", "outside_route_lanes"}`; `is_success` skips those names and fails on any other non-empty list | S |
| 26a | L2638 | Bench2Drive: CC BY-NC-ND for code and assets | Bench2Drive @ 55831bf, `README.md:253`; `LICENSE:1` | "All assets and code are under the [CC-BY-NC-ND](./LICENSE) unless specified otherwise."; "Attribution-NonCommercial-NoDerivatives 4.0 International" | S |
| 26b | L2639 | CARLA: MIT for code, CC BY for assets | carla-simulator/carla @ 114e1f2 (`master`, the 0.9 line), `README.md:122`, `:124`, `LICENSE:1`; also @ 8bc8bde (default `ue58-dev`), `README.md:198`, `:200` | "CARLA specific code is distributed under MIT License."; "CARLA specific assets are distributed under CC-BY License." | S |
| 26c | L2640 | TF++: CC BY for its released weights | HF API `models/SimonGer/TFv5`, sha 3fd4f08, `cardData.license` = `cc-by-4.0`. This is the checkpoint the study drives (`adapters/simlingo/route_run.py:44`, `all_towns`). Also carla_garage @ 48e6a6d, `README.md:63`: "The models are licensed under CC BY 4.0" | S |
| 26d | L2640 | PlanT 2.0: MIT for code, Apache-2.0 for weights | autonomousvision/plant2 @ 6269e5a, `LICENSE:1` "MIT License"; HF API `models/SimonGer/PlanT2`, sha e81b261, `cardData.license` = `apache-2.0` | S |
| 26e | L2641-2642 | UniAD: Apache-2.0 for the weights we drive, CC BY-NC-ND for the code repository | HF API `models/rethinklab/Bench2DriveZoo`, sha 140aea5, `cardData.license` = `apache-2.0`, files include `uniad_base_b2d.pth`; Thinklab-SJTU/Bench2DriveZoo @ 498c1f7 (default `uniad/vad`), `LICENSE:1` "Attribution-NonCommercial-NoDerivatives 4.0 International" | S |
| 26f | L2635-2637 | Project records: Fail2Drive MIT, SimLingo code Apache-2.0, dataset under a Wayve non-commercial licence | fail2drive @ bceb18a `LICENSE:1` "MIT License"; RenzKa/simlingo @ 743b243 `LICENSE:1-2` "Apache License Version 2.0"; HF dataset `RenzKa/simlingo` @ 796abab, `cardData.license` = `other`, `LICENSE:1` "SimLingo Dataset Licence Agreement for Non-Commercial Use (January 2025)", `:3` "made available by Wayve Technologies Ltd" | S |
| A | L470, L2197, L2633 | `anthropic2026opus55`, "Introducing Claude Opus 5.5"; the model's release about five months after 2026-04-09 | www.anthropic.com/news/claude-opus-5-5 (307 to `/claude-opus-5-5`, then 200) | `<title>Introducing Claude Opus 5.5 \ Anthropic</title>`; `"publishedOn":"2026-09-22"`; `<time dateTime="2026-09-22">Sep 22, 2026</time>`. The page has no "cutoff" | S |

So all of r38's Unverified items 1 and 2 are now read. r38's R2 asked for both GitHub files to be read again before it
is applied; they now have been, and R2 can be applied as written.

**Two notes, no printed change.** The Hugging Face licence is the tag on the model card, not a licence file; the paper
says "the assets' own pages", which fits. Fail2Drive's `is_success` does not test the route's status at all, while
Bench2Drive's script and ours (`adapters/simlingo/sweep_local.py:145`, with the 11 kinds at `:29-31`) require "Completed" or "Perfect"; the paper's
sentence is about the lane only, and its "nothing was rescored under the parser's rule" already covers the rest.

## Task 2: item 305, candidate works (notes; the write-up follows)

Searched with the OpenAlex `works?search=` API, the arXiv API (`search_query`, `id_list`) and Crossref. Eight
candidates, each with its abstract read (arXiv API) and its method section read in the arXiv PDF (export.arxiv.org):
2002.00863v4 (HUDD), 2201.05077v4 (SAFE, Attaoui 2023), 2301.13506v3 (Attaoui 2024), 2204.00480v4 (SEDE),
2206.14754v2 (Jain et al.), 2306.15724v4 (REFLECT), 2410.00371v1 (AHA), 2408.00051v1 (Ward).
