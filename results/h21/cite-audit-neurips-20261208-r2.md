# Citation audit round 2: NeurIPS mock paper, 2026-12-08

Round 1 (`results/h21/cite-audit-neurips-20261208.md`) had no web access and left four items open. This round read primary sources: the full PDFs from arXiv, the publisher and proceedings pages, and the route files in this repo. Line numbers refer to `docs/mock-paper/neurips/main.tex` after this round's edit.

## Summary

| Item | Verdict | Change |
|---|---|---|
| 1. Fail2Drive twin routes are on "the same road" (L193-195, L314) | confirmed | Added `\citep{gerstenecker2026fail2drive}` to the sentence at L193-195 |
| 2. TF++ is "a camera and LiDAR model" (L214-215) | confirmed by the cited paper | none |
| 3. "We found none of these scoring the recovery of known failure groups" (L178-179) | confirmed for Babu, Panda and Tas from the full text | none |
| 4a. Zimmerlin venue | **wrong in the bib**: this is not a CVPRW proceedings paper | Changed the entry to an arXiv preprint with a technical-report note |
| 4b. Jin venue | confirmed NeurIPS 2026 | Changed the entry from a preprint to NeurIPS 2026, with no pages |
| 4c. Babu venue | confirmed DriveX workshop at ECCV 2026 | Added a venue note and kept the entry as a preprint |
| 4d. Swann venue | confirmed CoRL 2026 | Changed the note from "per the authors' repository" to "To appear" |
| 4e. CAT venue and pages | confirmed PMLR 229:2357-2372 | Added only a source comment |

## 1. "Same road" for Fail2Drive twin routes

- **Paper.** Fail2Drive (arXiv 2604.08535, local copy `docs/source/papers/fail2drive_2604.08535.pdf`). Page 3 says: "the generalization route introduces only the targeted shift while preserving road geometry, spawn points, and traffic goals". Page 4 says: "By pairing each generalization route with an in-distribution counterpart at the same location and with identical traffic configuration". Source: https://arxiv.org/pdf/2604.08535
- **Route files.** `configs/rollout/f2d*.xml` (10 files, copied unchanged from Fail2Drive's `fail2drive_split/` by `adapters/simlingo/fail2drive_pairs.py`). Base route N was paired with generalisation route N+1000 within each file, and the two waypoint lists and towns were compared. Measured: 100 distinct pairs, and all 100 have identical waypoint lists and town.
- **Verdict.** Confirmed. "Same road" at L193-195 and "share a road" at L314 both stand. The L193 sentence now cites Fail2Drive. The intro sentence at L110-112, softened in round 1, was left as it is because it reads correctly without the detail.

## 2. TF++ as "a camera and LiDAR model"

- **Source.** Jaeger, Chitta and Geiger, "Hidden Biases of End-to-End Driving Models" (the `jaeger2023hidden` entry, ICCV 2023). Source: https://arxiv.org/pdf/2306.07957 (the arXiv version; the ICCV PDF was not opened).
  - Page 6, Figure 7 ("TransFuser++ architecture") shows two inputs: "RGB Image" and "LiDAR BEV".
  - Page 7: "TransFuser [12] fuses perspective cameras with a BEV LiDAR". Page 8: "Table 8 compares the runtime of TF++ and TransFuser which have the same sensor setup."
- **Second source.** Fail2Drive page 5: "TransFuser++, the only camera+LiDAR model". The Zimmerlin report (arXiv 2412.09602, p. 2) collects "RGB images ... LiDAR point clouds" for TF++ training.
- **Bib and audit.** The key `jaeger2023hidden` is in `docs/paper/refs.bib` and in `upstream-99p/docs/CITATION_AUDIT.md` as `tfpp-carla-garage` [confirmed].
- **Verdict.** Confirmed by the source the sentence already cites. No change.

## 3. The absence claim for Babu, Panda and Tas

All three PDFs were read past the abstract: introduction, contributions, method, results and limitations. The words "failure" and "fail" do not occur in any of their full texts. The only match is the author name "Rafailov" in Babu's references.

- **Babu et al.** (arXiv 2608.07361, https://arxiv.org/pdf/2608.07361). The paper decodes ORION's planning token at each decoder layer and scores the trajectory against ground truth by displacement error. It probes navigation intent and prunes layers. It breaks the error down by the five Bench2Drive ability categories (pp. 2-3). These categories are known scenario groups, but the paper uses them to report error per category. It does not ask whether any method recovers them, and it does not group failures.
- **Panda et al.** (arXiv 2607.16938, https://arxiv.org/pdf/2607.16938). The paper removes objects from nuScenes images by inpainting and measures how the Alpamayo 1 trajectory shifts. It then traces those shifts through the layers (contributions C1-C4, p. 2). Its metrics deliberately avoid ground truth. It has no failure labels or failure groups.
- **Tas and Wagner** (arXiv 2406.11624, ICLR 2025, https://arxiv.org/pdf/2406.11624). The paper fits control vectors between hidden states with opposing motion features (for example speed or direction), using linear probes, neural-collapse measures and sparse autoencoders on the Waymo and Argoverse motion transformers. The clusters it studies are feature classes, not failures.
- **Verdict.** Confirmed. The sentence "We found none of these scoring the recovery of known failure groups" is accurate for all six cited works. Round 1 covered Motzkus, Jin and Swann from `docs/step0-trackA-findings.md`. No change.

## 4. Venues and pages

| Key | Bib before | Primary source | Verdict |
|---|---|---|---|
| `zimmerlin2024hidden` | `@inproceedings`, CVPRW 2024 | The arXiv API comment for 2412.09602 reads "Technical report for the CVPR 2024 Workshop on Foundation Models for Autonomous Systems. Runner-up of the track 'CARLA Autonomous Driving Challenge'". The 78 CVPR 2024 workshop proceedings on https://openaccess.thecvf.com/CVPR2024_workshops/menu were all fetched and searched for "Hidden Biases" and "Zimmerlin": no hit. | **Wrong.** This is a challenge technical report, not a proceedings paper. Now `@article`, "arXiv preprint arXiv:2412.09602", with the note "Technical report, CVPR 2024 Workshop on Foundation Models for Autonomous Systems". |
| `jin2026eventsae` | arXiv preprint | https://neurips.cc/virtual/2026/poster/151283 shows a NeurIPS 2026 poster (Fri 11 Dec 2026, Hall C1 #A1108) by the same four authors. The arXiv comment reads "NeurIPS 2026 camera-ready version". | Confirmed NeurIPS 2026. Now `@inproceedings` in Advances in Neural Information Processing Systems (NeurIPS), 2026. The proceedings are not yet published, so the entry has no pages. |
| `babu2026depthwise` | arXiv preprint | https://drivex-workshop.github.io/eccv2026/ lists the exact title among 40 accepted papers. The arXiv comment reads "Accepted at the 6th DriveX Workshop (Foundation Models for Autonomous Driving), ECCV 2026". | Confirmed. No proceedings or pages were found, so the entry stays a preprint and gains the note "6th DriveX Workshop, ECCV 2026". |
| `swann2026sparse` | CoRL 2026, "venue per the authors' repository" | https://www.corl.org/program/accepted-papers lists the exact title as paper 38 (OpenReview `LfugZN8AN2`). The README at https://github.com/swannaiden/drvla also says CoRL 2026. The lab's own bib (https://arm.stanford.edu/papers/bibs/drvla.bib) still gives the arXiv preprint. | Confirmed CoRL 2026. The note is now "To appear". No PMLR volume or pages were found. |
| `zhang2023cat` | CoRL 2023, PMLR 229, pp. 2357-2372 | https://proceedings.mlr.press/v229/zhang23g.html: "Proceedings of The 7th Conference on Robot Learning, PMLR 229:2357-2372". | Confirmed. Only a source comment was added. |

## Still unverified

- The ICCV version of Jaeger et al. was not opened. The arXiv v1 was used, and the sentence it backs (TF++ inputs) is unlikely to differ.
- Pages for Jin (NeurIPS 2026) and Swann (CoRL 2026): their proceedings were not yet available on 2026-12-08.
- Whether the DriveX ECCV 2026 workshop publishes archival proceedings. If it does, `babu2026depthwise` should become `@inproceedings`.
- `docs/paper/refs.bib` still carries the old Zimmerlin (CVPRW), Jin (preprint) and Swann entries. It was not edited, as instructed. The orchestrator should decide whether to carry the fixes across.

## Changes

- `docs/mock-paper/neurips/refs.bib`: the Zimmerlin, Jin, Babu and Swann entries as above, plus source comments on the Babu, Swann and CAT entries.
- `docs/mock-paper/neurips/main.tex` L193-195: added `\citep{gerstenecker2026fail2drive}`.
- `docs/mock-paper/neurips/mock-paper-neurips.pdf`: rebuilt. tectonic reported no errors, the PDF has 14 pages, and `pdftotext` shows no `?` citation marks and the new reference lines.

## Commands

```bash
pdftotext -layout docs/source/papers/fail2drive_2604.08535.pdf $TMPDIR/f2d.txt; grep -n -i "same location\|road geometry\|camera+LiDAR" $TMPDIR/f2d.txt
python - # pair Base N with Generalization N+1000 in configs/rollout/f2d*.xml, compare waypoints and town (inline)
for id in 2306.07957 2608.07361 2607.16938 2406.11624 2412.09602 2605.17204 2603.19183; do curl -sL -o dl-$id/p.pdf https://arxiv.org/pdf/$id; pdftotext -layout dl-$id/p.pdf dl-$id/p.txt; done
grep -n -i "fail" dl-2608.07361/p.txt dl-2607.16938/p.txt dl-2406.11624/p.txt
curl -sL "https://export.arxiv.org/api/query?id_list=<id>"   # comments for 2412.09602 2605.17204 2608.07361 2603.19183 2310.12432
curl -sL https://proceedings.mlr.press/v229/ | grep -A6 "Closed-loop Adversarial Training"
curl -sL https://openaccess.thecvf.com/CVPR2024_workshops/menu   # then each of 78 workshop pages, grep "Hidden Biases\|Zimmerlin"
curl -sL https://neurips.cc/virtual/2026/poster/151283
curl -sL https://drivex-workshop.github.io/eccv2026/
curl -sL https://www.corl.org/program/accepted-papers
curl -sL https://raw.githubusercontent.com/swannaiden/drvla/main/README.md
(cd docs/mock-paper/neurips && tectonic -X compile main.tex --outdir "$TMPDIR/np"); cp "$TMPDIR/np/main.pdf" docs/mock-paper/neurips/mock-paper-neurips.pdf
python scripts/check_sealed_imports.py; python -m pytest -q
```
