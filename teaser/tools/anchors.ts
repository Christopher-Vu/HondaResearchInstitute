// Moments the music is cut to, and where each narration clip starts, in seconds. tools/music.py reads this.
import { cue, FPS, SLOTS, TOTAL_FRAMES, VOICE_LEAD } from "../src/timeline.ts";
import type { SceneId } from "../src/script.ts";

const at = (id: SceneId, word: string) => (SLOTS.find((s) => s.id === id)!.from + cue(id, word)) / FPS;

console.log(
  JSON.stringify({
    total: TOTAL_FRAMES / FPS,
    edge: at("edge", "edge"),
    reveal: at("proof", "0.56"),
    voice: SLOTS.map((s) => ({ id: s.id, at: (s.from + VOICE_LEAD) / FPS })),
  }),
);
