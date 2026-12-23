// Narration, one entry per scene. Every figure is sourced in teaser/FACTS.md.
export const SCENES = [
  { id: "recall", say: "Late in 2025, Waymo recalled its self-driving software. Its cars had passed stopped school buses." },
  { id: "montage", say: "Then came floods. Closed streets. Robotaxis honking at 4 a.m." },
  { id: "edge", say: "These are edge cases: rare moments that no one can list in advance." },
  { id: "question", say: "So we asked: can a driving model's own neurons show why it fails?" },
  { id: "grid", say: "We drove an open model, SimLingo, in the CARLA simulator. 738 drives, 278 failures." },
  { id: "plant", say: "But we had hidden a cause: on some drives, the camera's middle was blacked out. The tool was never told." },
  { id: "layer", say: "For each frame, the model's tenth layer holds 896 numbers: its picture of the road." },
  { id: "sae", say: "A sparse autoencoder, or SAE, rewrites them as a few active patterns, like words in a dictionary." },
  { id: "latent", say: "Then we asked which patterns light up more before failures. It returned ten groups. One held 31 drives, and 27 had the blacked-out camera." },
  { id: "proof", say: "So we locked the rules and drove 435 new drives. Where 1 is a perfect match, guessing every failure scores 0.26. The best method without neurons, 0.35. Our best reading of the neurons, 0.56." },
  { id: "blame", say: "Then we gave the first failures to an AI that describes pictures. It mentioned the black box on 42 of 43 drives. But it blamed the traffic, and its groups barely beat random ones." },
  { id: "three", say: "So had the neurons won? We tried three driving models, on 3,454 drives, half of them with something strange on the road." },
  { id: "flip", say: "There, it flipped. No reading of the neurons clearly beat watching how the car behaves. The descriptions did, on all three models." },
  { id: "both", say: "Words found what was wrong on the road. Neurons found what was wrong inside the car. Neither found both, so a tool that listens to only one will miss the other." },
  { id: "fix", say: "And finding is not yet fixing. Retraining on what we found did no better than generic data." },
  { id: "close", say: "The school bus was one edge case. We want to find the next one before the road does." },
] as const;

export type SceneId = (typeof SCENES)[number]["id"];
