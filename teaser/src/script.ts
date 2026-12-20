// Narration, one entry per scene. Every figure is sourced in teaser/FACTS.md.
export const SCENES = [
  { id: "recall", say: "Late in 2025, Waymo recalled its self-driving software. Its cars had passed stopped school buses." },
  { id: "montage", say: "Then came floods. Closed streets. Robotaxis honking at 4 a.m." },
  { id: "edge", say: "These are edge cases: rare moments that no one can list in advance." },
  { id: "question", say: "So we asked: can a driving model's own neurons show where it fails, before anyone labels a crash?" },
  { id: "grid", say: "We drove an open model, SimLingo, in the CARLA simulator. 738 drives, 278 crashes." },
  { id: "plant", say: "But we had hidden an answer: on some drives, the camera's middle was blacked out. The tool was never told." },
  { id: "layer", say: "For each frame, the model's tenth layer holds 896 numbers: its picture of the road." },
  { id: "sae", say: "A sparse autoencoder, or SAE, rewrites them as a few active patterns, like words in a dictionary." },
  { id: "latent", say: "Then we asked which patterns light up only before crashes. One pulled out 31 drives. 27 had the blacked-out camera." },
  { id: "jaccard", say: "That overlap with the truth, called Jaccard, was 0.57. Methods ignoring the neurons reached 0.22." },
  { id: "fresh", say: "On 435 fresh drives, it held: 0.56 against 0.35. And a frozen camera gave itself away: its numbers repeated exactly." },
  { id: "blind", say: "Then the hard test: a new model, UniAD, scored once, blind. 837 of 1,198 routes failed." },
  { id: "words", say: "There, the neurons stopped winning. Only describing the last frames in words clearly beat watching behaviour." },
  { id: "fix", say: "And retraining on what we found did no better than generic data. Finding is not yet fixing." },
  { id: "close", say: "The school bus was one edge case. The next one is already on the road." },
] as const;

export type SceneId = (typeof SCENES)[number]["id"];
