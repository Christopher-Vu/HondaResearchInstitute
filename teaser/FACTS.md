# Facts in the teaser, and where each comes from

| Said or shown | Value | Source |
| --- | --- | --- |
| Waymo recalled software after its cars passed stopped school buses | late 2025 | CBS News Chicago clip `KOhcQymee7I` (chyron "Waymo issues voluntary recall after cars drive past school buses", dashcam stamped 12/01/2025) |
| Floods, closed streets, honking at 4 a.m. | news footage | CBS News Atlanta `r0NdoRW7XMs`, 9News `2Ml644p_Hcs`, USA Today `qslcdlWiWIY` ("honking at one another at 4 A.M.") |
| Pool of drives, crashes | 738, 278 | `docs/research/data/h1b_layer10.json` corpus |
| Blacked-out camera crashes in the pool | 43 | same file, key `P4_camera_occlusion` |
| Layer, numbers per frame | layer 10, 896 | same file `layer`; `h1-features.npz` `act` is 738 x 896 |
| SAE patterns on per frame | 32 of 896 | SAE `L10_k32_s4` (top-k, k = 32, expansion 1) |
| Pattern group found, blacked-out among them | 31, 27, none from clean twins | `h1b_layer10.json`, method `M1_capped@L10_k32_s4`, axis `contrastive-a9` |
| Jaccard, best method that ignores activations | 0.574, 0.219 (ratio 2.6) | `docs/research/findings.md` (H1b) |
| Jaccard of answering "every crash" for the blacked-out camera | 0.155 (43 of 278) | `findings.md` lessons: catch-all 0.155 to 0.209 in H1 |
| Fresh drives, locked pipeline | 435 drives; 0.557 vs 0.354 | `findings.md` (H3) |
| Frozen camera via repeated numbers | 0.889; 48 drives picked, all frozen-camera failures | `findings.md` (H3, Claim A') |
| Frozen frames repeat exactly | seconds 2 and 3 byte-identical | `video/assets/frames/route-2640638`, frames 000040 and 000060 |
| Blind model, routes, failures | UniAD, 1,198, 837; outcomes unseen during the method search | project page abstract and Limits |
| Gain over behaviour monitoring, UniAD primary units | words +0.048 [0.010, 0.114]; neurons (query-mean) +0.049 [-0.006, 0.138]; tuned search (m23) -0.009 [-0.025, -0.002] | `docs/research/comparison-table.md`, final UniAD read |
| Retraining, PlanT lane, failures of 510 | none 449, generic 427, ours 444 | `results/closed-loop/score-P.json` via the project page |

Visual stand-ins, not data: the network columns and their link weights in the layer scene, and which 32 of the 896
SAE slots light up. The 896 brightness values, the 3D point positions (PCA then t-SNE of the real activations) and
the grid of drives are real.

Sound effects: 48 real recordings from Mixkit (Sound Effects Free License, sources in `~/sfx-library/mixkit/SOURCES.json`),
placed by the real-sfx skill from `src/sfx.ts`; the cue sheet, level fixes and the skill's critique are in `sfx/`.
