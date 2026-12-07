# Lane T freeze (tag `closed-loop-freeze-T`, 2026-12-06)

Frozen as soon as trained (prereg §5). TransFuser++ fine-tunes with Fail2Drive's `team_code/train.py`, full
fine-tune from `model_0030_0.pth`, lr 3e-5, 2 epochs, `--setting all`, every architecture flag from the released
`config.json`, trained 2026-12-06 on `cl-arms/T` (A40). Savio jobs: seed 1 A2 42554722, A3 42554726, A1 42554731;
seed 2 A1 42554751, A2 42635419, A3 42635420 (the first A2/A3 seed-2 jobs hung on a dead node and were rerun from
scratch, `docs/WHAT_BROKE.md` 2026-12-06). Train wall 6,187-6,396 s each (measured). Seed 1 is primary; seed 2
descriptive.

Evaluated folder per run: `$S/cl-ckpt/T/<run>/` holding only `config.json` and the final `model_0001.pth`
(`sensor_agent` ensembles every `model*.pth` in its folder).

| Run | sha256 of `model_0001.pth` | sha256 of `config.json` |
|---|---|---|
| T-A1-s1 | 7fdc416148de76390915ea8d22be259de3cdab01e3606ac7968d69d272da3446 | 8fae50cf17bde684cf497a4e515d70555a5f6116a551a5af5686e2458fddd456 |
| T-A2-s1 | 5fbf80f799171034061fc470e5b33566c3d2f8000355e7299beb33791a0af87e | de129b5c032993fcd42e04b82ac6da514882d8851b81aeeadbb83979c252c026 |
| T-A3-s1 | df710c17a7b78f3560af439db5558078721f1c75a9d44793f66dba9f604bbcf7 | f753644952dabe286051d81b4b8c946b02b821447a1c2b4c6516d28df15ac3ec |
| T-A1-s2 | 03e0acc236df92d0f2bef50389d03d231b6b6ef814f683a01100029ae92a766c | f0d05d2f6ebabc83cb0ce29dd77b2f19168007d39e67f986fb6105ef904a13b3 |
| T-A2-s2 | 87b63e98986edd281548b7013f787ece713a1a89b7e998a7d4f58a9445fe4997 | e9852a840c378fbe80a26d657446553aa4a60135af9b23b966b86b4d9368a611 |
| T-A3-s2 | 3f757513411869dd537c571545559ae80f6371c74afb00553bf63ec67f57714e | 811bfec8d28d914b4c8614adb882c9be8a2929e5bc2c1d1bd57c3478c46d774f |

A0 is the released checkpoint folder `.runtime/tfpp-ckpt` (`model_0030_0.pth`). The fine-tuned `config.json` files
differ from the released one only in training-side fields (data paths, `cpu_cores`, `bb_save_radius` 64 vs 40); the
last is read only by `data_agent.py`, not by `sensor_agent`, so inference is unchanged.

Arms audited before training (`audit/T.json`, passed). No fine-tuned Lane T model had been driven anywhere before this
tag.
