import type { SceneId } from "../script";
import { SLOTS } from "../timeline";
import type { Layout } from "./layouts";

type Vec = [number, number, number];
export type Shot = { scene: SceneId; at: number; layout: Layout; eye: Vec; look: Vec };

const FAR: Vec = [0, 1.2, 13];
const NEAR: Vec = [0, 0.8, 11];
const WIDE: Vec = [0, 2.5, 17];
const BACK: Vec = [3, 1, 18];
const O: Vec = [0, 0, 0];
const SIDE: Vec = [-2.2, -0.5, 0];
const LOW: Vec = [-1.8, -1.6, 0];

// "at" is the point in the scene's length, from 0 to 1, where the dots start moving to this shot.
const raw: Shot[] = [
  { scene: "pile", at: 0, layout: "cloud", eye: FAR, look: SIDE },
  { scene: "question", at: 0.35, layout: "groups", eye: [0, 0.5, 13], look: [0, 0.9, 0] },
  { scene: "candidates", at: 0, layout: "behaviour", eye: [7, 3, 12], look: LOW },
  { scene: "candidates", at: 0.36, layout: "activations", eye: [-4, 2.5, 11], look: LOW },
  { scene: "candidates", at: 0.74, layout: "captions", eye: [0, 5, 11], look: LOW },
  { scene: "answerKey", at: 0, layout: "dim", eye: BACK, look: [0, -1, 0] },
  { scene: "overlap", at: 0, layout: "dim", eye: BACK, look: O },
  { scene: "sealed", at: 0, layout: "sealed", eye: WIDE, look: O },
  { scene: "result", at: 0, layout: "dim", eye: BACK, look: O },
  { scene: "vanished", at: 0, layout: "cluster14", eye: [5, 2, 11], look: [3.2, 0.4, 0.3] },
  { scene: "vanished", at: 0.55, layout: "cluster16", eye: FAR, look: [2.6, 0, 0] },
  { scene: "chance", at: 0, layout: "dim", eye: BACK, look: O },
  { scene: "meaning", at: 0, layout: "dim", eye: FAR, look: SIDE },
  { scene: "limits", at: 0, layout: "dim", eye: BACK, look: O },
  { scene: "close", at: 0, layout: "cloud", eye: FAR, look: O },
  { scene: "close", at: 0.3, layout: "close", eye: NEAR, look: [-0.6, -0.4, 0] },
];

export const SHOTS = raw.map((shot) => {
  const slot = SLOTS.find((s) => s.id === shot.scene)!;
  return { ...shot, frame: slot.from + Math.round(shot.at * slot.length) };
});

export const BLEND_FRAMES = 50;

export const shotPair = (frame: number) => {
  let k = 0;
  while (k + 1 < SHOTS.length && SHOTS[k + 1].frame <= frame) k++;
  const to = SHOTS[k];
  const from = SHOTS[Math.max(0, k - 1)];
  const raw = k === 0 ? 1 : Math.min(1, (frame - to.frame) / BLEND_FRAMES);
  const t = raw * raw * (3 - 2 * raw);
  return { from, to, t };
};
