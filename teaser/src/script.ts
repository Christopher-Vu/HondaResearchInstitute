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
  { id: "latent", say: "Then we asked which patterns light up only before crashes. One pattern pulled out 31 drives. 27 had the blacked-out camera, and nobody told it what to look for." },
  { id: "jaccard", say: "On a score called Jaccard, where 1 is a perfect match, that is 0.57. Calling every crash a match scores 0.15. The best method that ignored the neurons reached 0.22. Reading the neurons did more than two and a half times better." },
  { id: "fresh", say: "Then we locked every rule and drove 435 new routes. It held, 0.56 against 0.35, so it was not luck. A frozen camera gave itself away too: its numbers repeated exactly, and that one clue found 48 frozen drives with zero mistakes." },
  { id: "blind", say: "Then the hard test: a model we had never tuned on, UniAD, scored once and blind. 837 of its 1,198 routes failed." },
  { id: "words", say: "There, the neurons stopped winning. Only describing the last camera frames in words beat watching behaviour. The gain is small, 0.05, but its whole 95 percent range stays above zero." },
  { id: "fix", say: "And retraining on what we found did no better than generic data. Finding is not yet fixing." },
  { id: "close", say: "The school bus was one edge case. The next one is already on the road." },
] as const;

export type SceneId = (typeof SCENES)[number]["id"];
