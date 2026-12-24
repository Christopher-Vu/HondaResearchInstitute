# Facts in the teaser, and where each comes from

## Said or shown

| Said or shown | Value | Source |
| --- | --- | --- |
| Waymo recalled software after its cars passed stopped school buses | late 2025 | CBS News Chicago clip `KOhcQymee7I` (caption bar and dashcam stamps) |
| Floods, closed streets, honking at 4 a.m. | news footage | CBS News Atlanta `r0NdoRW7XMs`, 9News `2Ml644p_Hcs`, USA Today `qslcdlWiWIY` |
| First pool: drives, failures, blacked-out-camera failures | 738, 278, 43 | `docs/research/data/h1b_layer10.json` corpus |
| Layer, numbers per frame, SAE patterns on | layer 10, 896, 32 | same file; SAE `L10_k32_s4` |
| Group found | 1 of 10 groups, 31 drives, 27 of the 43 blacked-out failures (all 43 are drawn gold; which 27 was not saved) | same file, axis `contrastive-a9` |
| Fresh drives: every failure, best method without neurons, best reading of the neurons | 0.26 (46 of 180), 0.35, 0.56 | `docs/research/data/h3_layer10_plain.json` |
| Describing AI mentioned the hidden view | 42 of 43 texts; 3 of 43 failure names | recounted 2026-12-23 from `docs/research/data/h25_groups.json`, pool `b` |
| The two quotes | route 2640632, scene and mode | same file, id `17aa46595bce` |
| Descriptions against random groups, blacked-out camera | 0.15 (best of 6 runs), 0.12 | `docs/research/data/h25_h1_report.json` |
| Three models | 1,185 + 1,071 + 1,198 = 3,454 scored drives; 357, 230, 837 failures | `docs/research/comparison-table.md` |
| Gain over behaviour monitoring, 95% intervals | all seven rows, primary units | same file: SimLingo and TF++ columns, final UniAD read |
| Retraining, PlanT lane, failures of 510 | none 449, generic 427, ours 444 | `results/closed-loop/score-P.json` via the project page |

## The conclusion, and how far it goes

"Words found what was wrong on the road, neurons found what was wrong inside the car, neither found both" joins two
experiments after the fact. It is a hypothesis this project supports, not a pre-registered result.

- No single experiment scored both methods on both kinds of failure under one rule. The two halves use different pools,
  scorers and activation methods.
- "Inside the car" rests on one planted fault, the blacked-out camera, in one model. For the frozen camera, neither
  descriptions (0.23) nor the SAE groups recover it; a separate repeated-numbers signal does (0.89). The delayed camera
  was not recovered.
- 0.56 is the best of 18 SAEs, picked with the answer key; the median is 0.40, still above 0.35. A later pool gave 0.49.
- The describing AI was asked for the most likely reason, so another prompt might sort on the black box.
- Fail2Drive's failure types are visible objects, which favours descriptions. Only UniAD was blind, and there the gain
  comes mostly from one failure type. On UniAD alone, descriptions tie two activation rows.
- "No reading of the neurons beat behaviour" is on the primary units. With Wall added, m23 and m40 rank above it pooled.
- The infraction log also beats behaviour on TransFuser++ and UniAD, not on SimLingo; the film shows it.

## Pictures

Stand-ins: the network columns and links, which 32 SAE slots light up, and which dots in the three-model scene are pink
(their number is real). Real: the 896 brightness values, the 3D positions (PCA, then t-SNE), the grid of 738 drives, the
camera frames. The road half of the conclusion is route 28330, a SimLingo drive that hit vehicles in a left turn; it is
not one of the 3,454.

Font: Source Serif, UC Berkeley's brand serif (brand.berkeley.edu, Typography), Open Font License.
Sound: 50 real recordings from Mixkit (Sound Effects Free License), placed by the real-sfx skill from `src/sfx.ts`; the
cue sheet, level fixes and critique are in `sfx/`.

Music: "Masking the Masters" (opening, to "Edge cases") and "Daniel & Me" (the rest), both by Eugenio Mininni, Mixkit Stock
Music Free License: free for web and social use, not for TV, radio, discs or games. Sources in `~/sfx-library/music/SOURCES.json`;
`tools/music.py` cuts them to the film and ducks them under the voice.
