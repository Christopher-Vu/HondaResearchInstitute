import { useCurrentFrame } from "remotion";
import { SCENES } from "./script";
import { color, fontFamily } from "./theme";
import { FPS, SLOTS, VOICE_LEAD, words } from "./timeline";

type Line = { text: string; from: number; to: number; high: boolean };

const MAX_WORDS = 6;
// News footage carries its own caption bar at the bottom, so our line sits above it there.
const OVER_FOOTAGE = new Set(["recall", "montage", "close"]);

// Short lines that break at punctuation, so a muted viewer reads one thought at a time.
const lines: Line[] = SLOTS.flatMap((slot) => {
  const ws = words(slot.id);
  const out: Line[] = [];
  let chunk: typeof ws = [];
  const flush = () => {
    if (!chunk.length) return;
    out.push({
      text: chunk.map((w) => w.text).join(" "),
      from: slot.from + VOICE_LEAD + Math.round(chunk[0].start * FPS),
      to: slot.from + VOICE_LEAD + Math.round(chunk[chunk.length - 1].end * FPS) + 8,
      high: OVER_FOOTAGE.has(slot.id),
    });
    chunk = [];
  };
  // Split at sentence and clause marks, then cut long clauses into even lines of at most MAX_WORDS.
  const clauses: (typeof ws)[] = [[]];
  ws.forEach((w, i) => {
    clauses[clauses.length - 1].push(w);
    if (/[.:?]$/.test(w.text) && i < ws.length - 1) clauses.push([]);
  });
  clauses.forEach((c) => {
    const parts = Math.ceil(c.length / MAX_WORDS);
    const size = Math.ceil(c.length / parts);
    for (let k = 0; k < c.length; k += size) {
      chunk = c.slice(k, k + size);
      flush();
    }
  });
  return out;
});

if (lines.length === 0 || SCENES.length !== SLOTS.length) throw new Error("subtitles: no lines");

export const Subtitles = () => {
  const frame = useCurrentFrame();
  const line = lines.find((l) => frame >= l.from && frame < l.to);
  if (!line) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: line.high ? 220 : 64,
        display: "flex",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          fontFamily,
          fontWeight: 600,
          fontSize: 44,
          lineHeight: 1.2,
          color: color.white,
          background: "rgba(0, 20, 64, 0.72)",
          padding: "10px 22px",
          borderRadius: 8,
          maxWidth: 1400,
          textAlign: "center",
        }}
      >
        {line.text}
      </div>
    </div>
  );
};
