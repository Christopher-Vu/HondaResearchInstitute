# Lane P freeze (tag `closed-loop-freeze-P`, 2026-12-04)

Frozen as soon as trained (prereg §5, decided 2026-12-04). PlanT 2.0 fine-tunes, lr 1e-5, 2 epochs, from released
checkpoint 1, trained 2026-12-02 on `cl-arms/P` (Savio jobs 42511988-90 seed 1, and seed 2). Evaluated checkpoint:
`last.ckpt` of each run under `hri-tfpp/results/savio/closed-loop-train/P/`. Seed 1 is primary; seed 2 descriptive.

| Run | sha256 of `checkpoints/last.ckpt` |
|---|---|
| P-A1-s1 | a9d3e6873cee032e3227ef018f68bf9785811c1066e669a1577f49578a86a351 |
| P-A2-s1 | c1870fc903385a4bdf29abc0f4cf496e0b660da2b4ee16802ae6bbb0969455f8 |
| P-A3-s1 | 125ae9ace35e38f0512b12c21463c62d6dce7021ac100215394879de05d5c210 |
| P-A1-s2 | 4ff11be9a90ae2cff94241d9405224c7b2282c0c272177bb1f090c405f48ae5c |
| P-A2-s2 | 3cac8e28157de6c1ef4172a9315f43987a8f4bc5f818db2062e940d3ee9f185b |
| P-A3-s2 | b8898a320dc9b88d9149fd4d99d0048d6ded40668e31b0f0371aef2d3c9c1dfb |

A0 is the released checkpoint (`epoch=029_final_1.ckpt`, sha256 `2f896d8d…99f4`).

**Rule audit ran late.** `audit/P.json` (`closed-loop-s4/audit.py`, 2026-12-04) passed with no violations over the
arms these runs trained on (manifest sha256 `dfff033b…8542`), two days after training: the script did not exist
when Lane P was fine-tuned. Lane T's arms were audited before its fine-tunes (`audit/T.json`, passed).

No fine-tuned Lane P model had been driven anywhere before this tag.
