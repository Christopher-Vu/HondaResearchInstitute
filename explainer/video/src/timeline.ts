import durations from "./durations.json";
import { SCENES, type SceneId } from "./script";
import { FPS } from "./theme";

const LEAD_IN = Math.round(0.8 * FPS);
const TAIL = Math.round(0.9 * FPS);

export type Slot = { id: SceneId; from: number; length: number; voiceFrames: number };

export const SLOTS: Slot[] = (() => {
  let cursor = 0;
  return SCENES.map(({ id }, i) => {
    const voiceFrames = Math.ceil((durations as Record<SceneId, number>)[id] * FPS);
    const lead = i === 0 ? LEAD_IN : 0;
    const slot = { id, from: cursor, length: lead + voiceFrames + TAIL, voiceFrames };
    cursor += slot.length;
    return slot;
  });
})();

export const TOTAL_FRAMES = SLOTS.reduce((sum, s) => sum + s.length, 0) + FPS;

export const voiceStart = (slot: Slot) => (slot.id === SCENES[0].id ? LEAD_IN : 0);

export const slotAt = (frame: number) => {
  const index = SLOTS.findIndex((s) => frame < s.from + s.length);
  const i = index === -1 ? SLOTS.length - 1 : index;
  const slot = SLOTS[i];
  return { index: i, slot, local: frame - slot.from, progress: Math.min(1, (frame - slot.from) / slot.length) };
};
