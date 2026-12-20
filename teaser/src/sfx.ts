// Sound-effect moments (a negative frame leads the next scene's cut, since scenes fade out 8 frames early), tied to the same words the picture is tied to. tools/cues.ts turns them into the
// real-sfx skill's event list; the skill picks real recordings for each kind and mixes them under the voice.
import type { SceneId } from "./script.ts";
import { cue, FPS, SLOTS } from "./timeline.ts";

type Kind = "whoosh" | "wipe" | "hit" | "thump" | "riser" | "glitch" | "camera" | "tick" | "click";
type Moment = { scene: SceneId; word?: string; frame?: number; shift?: number; type: Kind; g?: number; len?: number };

const MOMENTS: Moment[] = [
  { scene: "recall", frame: 2, type: "whoosh", len: 0.5 },
  { scene: "recall", word: "passed", shift: -2, type: "whoosh", len: 0.5 },
  { scene: "montage", frame: -6, type: "wipe" },
  { scene: "montage", word: "floods", shift: -3, type: "whoosh", len: 0.4 },
  { scene: "montage", word: "closed", shift: -3, type: "whoosh", len: 0.4, g: 0.9 },
  { scene: "montage", word: "robotaxis", shift: -3, type: "whoosh", len: 0.4 },
  { scene: "edge", frame: 0, type: "riser", len: 1.6 },
  { scene: "edge", word: "edge", type: "hit" },
  { scene: "question", frame: 2, type: "thump", g: 0.8 },
  { scene: "grid", frame: -6, type: "wipe" },
  { scene: "grid", word: "simlingo", shift: -6, type: "whoosh", len: 0.8 },
  { scene: "grid", word: "simulator", shift: -6, type: "whoosh", len: 0.8 },
  { scene: "grid", word: "738", shift: -6, type: "whoosh", len: 0.9 },
  { scene: "grid", word: "278", type: "hit", g: 0.9 },
  { scene: "plant", word: "middle", shift: -8, type: "glitch" },
  { scene: "layer", frame: -6, type: "whoosh", len: 0.9 },
  { scene: "layer", word: "896", shift: -30, type: "riser", len: 1.0, g: 0.8 },
  { scene: "layer", word: "896", type: "hit", g: 0.8 },
  { scene: "sae", word: "rewrites", shift: -4, type: "whoosh", len: 0.7 },
  { scene: "sae", word: "few", type: "tick", g: 0.7 },
  { scene: "sae", word: "few", shift: 12, type: "tick", g: 0.6 },
  { scene: "sae", word: "few", shift: 24, type: "tick", g: 0.6 },
  { scene: "latent", frame: -6, type: "wipe" },
  { scene: "latent", word: "31", shift: -36, type: "riser", len: 1.1 },
  { scene: "latent", word: "31", shift: -2, type: "hit" },
  { scene: "latent", word: "27", shift: -2, type: "hit", g: 1.1 },
  { scene: "jaccard", word: "0.57", shift: -6, type: "thump" },
  { scene: "jaccard", word: "calling", shift: -14, type: "whoosh", len: 0.6 },
  { scene: "jaccard", word: "0.15", shift: -4, type: "tick" },
  { scene: "jaccard", word: "0.22", shift: -4, type: "tick" },
  { scene: "jaccard", word: "reading", shift: -40, type: "riser", len: 1.2 },
  { scene: "jaccard", word: "reading", shift: -2, type: "hit", g: 1.2 },
  { scene: "fresh", frame: -6, type: "wipe" },
  { scene: "fresh", word: "435", shift: -2, type: "tick" },
  { scene: "fresh", word: "held", shift: -4, type: "thump" },
  { scene: "fresh", word: "frozen", shift: -10, type: "camera" },
  { scene: "fresh", word: "repeated", shift: -4, type: "camera", g: 0.8 },
  { scene: "fresh", word: "48", shift: -3, type: "hit" },
  { scene: "blind", frame: -6, type: "wipe" },
  { scene: "blind", word: "837", shift: -30, type: "riser", len: 1.0, g: 0.8 },
  { scene: "blind", word: "837", shift: -4, type: "hit" },
  { scene: "words", word: "describing", type: "thump" },
  { scene: "words", word: "0.05", shift: -4, type: "tick" },
  { scene: "words", word: "range", shift: -4, type: "hit", g: 0.8 },
  { scene: "fix", frame: -6, type: "wipe" },
  { scene: "fix", frame: 30, type: "thump", g: 0.7 },
  { scene: "close", frame: -6, type: "whoosh", len: 0.6 },
  { scene: "close", word: "road", shift: 24, type: "hit", g: 1.1 },
];

export const sfxEvents = () =>
  MOMENTS.map((m) => {
    const slot = SLOTS.find((s) => s.id === m.scene)!;
    const local = (m.word ? cue(m.scene, m.word) : m.frame ?? 0) + (m.shift ?? 0);
    return { t: +((slot.from + local) / FPS).toFixed(3), type: m.type, ...(m.g ? { g: m.g } : {}), ...(m.len ? { len: m.len } : {}) };
  });
