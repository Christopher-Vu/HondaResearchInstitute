# Citation audit round 14: NeurIPS mock paper, 2026-12-11 (PARTIAL, stopped at the usage limit)

This round stopped at the usage limit after the metadata fetches. Only the part below is done. No edit was made to
`refs.bib`, `ledger.md`, `main.tex` or `docs/JOURNAL.md`. A resumed run should start from "Not done".

## Done

**Coverage (measured).** `refs.bib` has 38 entries, and all 38 are cited in `main.tex`. No entry is uncited, and no
cited key is missing. There are 46 key uses. The 15 keys outside r13's 23-key set are `Renz2025cvpr`,
`jaeger2023hidden`, `zimmerlin2024hidden`, `hu2023uniad`, `carla2017`, `jia2024bench2drive`,
`gerstenecker2025plant2`, `ward1963hierarchical`, `efron1979bootstrap`, `holm1979simple`, `efron1987better`,
`efron1993introduction`, `davison1997bootstrap`, `field2007bootstrapping` and `jaccard1912distribution`. Their 21
uses are at main.tex L222, 225, 238, 250 (2 keys), 260, 305, 388, 398, 407 (2), 661, 664 (2), 736, 786, 862, 1226,
1233, 1234 and 1408.

**Metadata against primary records (fetched 2026-12-11).** Every field compared so far matches the bib.

| Key | Record | Result |
|---|---|---|
| `Renz2025cvpr` | arXiv 2503.09594v1 (comment "CVPR 2025") | title and 4 authors match |
| `zimmerlin2024hidden` | arXiv 2412.09602v2 (comment "Technical report for the CVPR 2024 Workshop ...") | match; the preprint type stays |
| `hu2023uniad` | arXiv 2212.10156v2; Crossref 10.1109/cvpr52729.2023.01712 (pp. 17853-17862, 16 authors) | match |
| `carla2017` | arXiv 1711.03938v1 (comment "1st Conference on Robot Learning") | match (PMLR v78 pp. 1-16 from r10, not refetched) |
| `gerstenecker2025plant2` | arXiv 2511.07292v1: no comment and no journal_ref | match; still a preprint |
| `jaeger2023hidden` | Crossref 10.1109/iccv51070.2023.00757 (ICCV 2023, pp. 8206-8215) | match |
| `ward1963hierarchical` | Crossref (JASA 58(301):236-244) | match |
| `efron1979bootstrap` | Crossref (Ann. Statist. 7(1):1-26) | match |
| `field2007bootstrapping` | Crossref (JRSS B 69(3):369-390) | match |
| `jaccard1912distribution` | Crossref (New Phytologist 11(2):37-50, 1912) | match |
| `efron1993introduction` | Crossref 10.1007/978-1-4899-4541-9 (1993); 10.1201/9780429246593 (CRC, 1994) | match |
| `jia2024bench2drive` | arXiv 2406.03877v3 ("Accepted by NeurIPS 2024 Datasets and Benchmarks Track"); Crossref search: Advances in Neural Information Processing Systems 37, pp. 819-844, DOI 10.52202/079017-0025 | title, 5 authors and year match. **The bib lacks the volume, pages and DOI.** This is a completion candidate and was not applied |

The 4 closed-access items were not refetched, as instructed.

**For the absence claim (task 3).** The arXiv HTML of Babu (2608.07361v1), Panda (2607.16938v1) and Tas
(2406.11624v5) was fetched but not yet read. One lead comes from Babu's abstract: "At the evaluated sample size, no
family-specific degradation is statistically resolved." Round 2 said that Babu reports error per Bench2Drive ability
category. The resumed run should check whether this counts as scoring known groups. As far as is known now, it is a
per-group error and not recovery of the groups.

## Not done

1. Verify the 21 citation uses in Sections 3-6 and the appendices against their sources.
2. Audit the r17 and r18 changes (`git diff 4e259e1..1e4fede -- docs/mock-paper/neurips/main.tex`, about 20
   internal claims). Write any fixes as "Proposed main.tex fixes for review r20".
3. Read the evaluation sections of Babu, Panda and Tas in full, with section numbers.
4. Decide whether the Bench2Drive volume, pages and DOI go into `refs.bib`, and add the evidence comments.
5. Do the tectonic build in `$TMPDIR/np-cite`, then run `scripts/check_sealed_imports.py`. Update `ledger.md` and
   `docs/JOURNAL.md`.

## Commands

```bash
curl -A 'cite-check/1.0 (generic)' 'https://export.arxiv.org/api/query?id_list=2503.09594,2412.09602,2212.10156,1711.03938,2406.03877,2511.07292,2608.07361,2607.16938,2406.11624'
curl -A 'cite-check/1.0 (generic)' https://api.crossref.org/works/<doi>   # 8 DOIs above, plus a query.bibliographic search for Bench2Drive
curl -L -A 'cite-check/1.0 (generic)' https://arxiv.org/html/{2608.07361v1,2607.16938v1,2406.11624v5}
python -I <key/use map of main.tex against refs.bib>
```
