import { Easing, interpolate } from "remotion";
import { SCENES, type SceneId } from "./script.ts";
import voice from "./voice.json" with { type: "json" };

export const FPS = 30;

type Word = { text: string; start: number; end: number };
const VOICE = voice as Record<SceneId, { seconds: number; words: Word[] }>;

const LEAD = Math.round(0.3 * FPS);
const TAIL = Math.round(0.4 * FPS);
const EXTRA: Partial<Record<SceneId, number>> = { recall: 10, montage: 30, grid: 40, latent: 20, proof: 24, blame: 24, three: 16, flip: 30, both: 24, close: 80 };

export type Slot = { id: SceneId; from: number; length: number };

export const SLOTS: Slot[] = (() => {
  let cursor = 0;
  return SCENES.map(({ id }) => {
    const length = LEAD + Math.ceil(VOICE[id].seconds * FPS) + TAIL + (EXTRA[id] ?? 0);
    const slot = { id, from: cursor, length };
    cursor += length;
    return slot;
  });
})();

export const TOTAL_FRAMES = SLOTS.reduce((sum, s) => sum + s.length, 0);
export const VOICE_LEAD = LEAD;
export const words = (id: SceneId) => VOICE[id].words;

// Local frame (inside the scene) at which the n-th occurrence of a word starts being spoken.
export const cue = (id: SceneId, word: string, nth = 0) => {
  const hits = VOICE[id].words.filter((w) => w.text.replace(/[^\w.,']/g, "").replace(/[.,]$/, "").toLowerCase() === word.toLowerCase());
  const hit = hits[nth];
  if (!hit) throw new Error(`cue: "${word}" not in ${id}`);
  return LEAD + Math.round(hit.start * FPS);
};

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ease = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

export const rise = (frame: number, at: number, len = 18) => interpolate(frame, [at, at + len], [0, 1], { ...clamp, easing: ease });
export const move = (frame: number, at: number, len = 24) => interpolate(frame, [at, at + len], [0, 1], { ...clamp, easing: easeInOut });
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
