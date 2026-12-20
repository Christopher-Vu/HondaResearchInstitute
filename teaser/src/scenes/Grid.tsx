import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import manifest from "../../public/grid/manifest.json";
import { color, fontFamily, type } from "../theme";
import { cue, ease, rise } from "../timeline";

// The 738 real drives of the pool, as 26 x 29 tiles. Each atlas is one moment of every drive at once.
const { cols, rows, tile, gap, steps, failed } = manifest as unknown as {
  cols: number;
  rows: number;
  tile: [number, number];
  gap: number;
  steps: number;
  failed: boolean[];
};
const pitch = [tile[0] + gap, tile[1] + gap];
const atlas = [cols * pitch[0] - gap, rows * pitch[1] - gap];

const STAGES = [
  { n: 16, c: 4, r: 4 },
  { n: 128, c: 11, r: 12 },
  { n: 512, c: 21, r: 24 },
  { n: 738, c: cols, r: rows },
];

const VIEW = { w: 1920, h: 1080, cx: 960, cy: 540 };

const framing = (c: number, r: number) => {
  const w = c * pitch[0] - gap;
  const h = r * pitch[1] - gap;
  return { s: Math.max(VIEW.w / w, VIEW.h / h), x: w / 2, y: h / 2 };
};

export const Grid = () => {
  const frame = useCurrentFrame();
  // 16 drives, then 128, 512 and all 738, each step at least a beat after the last.
  const times = [0, cue("grid", "simlingo"), cue("grid", "simulator"), cue("grid", "738")].reduce<number[]>(
    (acc, t, i) => [...acc, i === 0 ? t : Math.max(t - 6, acc[i - 1] + 34)],
    [],
  );
  const fr = STAGES.map((st) => framing(st.c, st.r));
  const ext = { easing: ease, extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const keys = [0, ...times.slice(1).flatMap((t) => [t, t + 30])];
  const along = (pick: (f: (typeof fr)[number]) => number) =>
    interpolate(frame, keys, [pick(fr[0]), ...fr.slice(1).flatMap((f, i) => [pick(fr[i]), pick(f)])], ext);
  const logS = along((f) => Math.log(f.s));
  const x = along((f) => f.x);
  const y = along((f) => f.y);
  const s = Math.exp(logS);
  const stage = times.filter((t) => frame >= t).length - 1;
  const step = Math.floor(frame / 5) % steps;
  const crashes = rise(frame, cue("grid", "278"), 20);
  const count = Math.round(interpolate(frame, [times[stage], times[stage] + 20], [stage ? STAGES[stage - 1].n : 1, STAGES[stage].n], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div style={{ position: "absolute", left: VIEW.cx - x * s, top: VIEW.cy - y * s, width: atlas[0], height: atlas[1], scale: String(s), transformOrigin: "0 0" }}>
        <Img src={staticFile(`grid/atlas-${String(step).padStart(2, "0")}.jpg`)} style={{ width: atlas[0], height: atlas[1], display: "block" }} />
        <svg width={atlas[0]} height={atlas[1]} style={{ position: "absolute", inset: 0, opacity: crashes }}>
          {failed.map((f, i) =>
            f ? <rect key={i} x={(i % cols) * pitch[0]} y={Math.floor(i / cols) * pitch[1]} width={tile[0]} height={tile[1]} fill="rgba(242,184,181,0.42)" stroke={color.pink} strokeWidth={10} /> : null,
          )}
          {failed.map((f, i) => (!f ? <rect key={`s${i}`} x={(i % cols) * pitch[0]} y={Math.floor(i / cols) * pitch[1]} width={tile[0]} height={tile[1]} fill="rgba(0,26,82,0.55)" /> : null))}
        </svg>
      </div>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,26,82,0.85) 0%, rgba(0,26,82,0) 22%)" }} />
      <div style={{ position: "absolute", left: 96, top: 60, fontFamily, color: color.white, display: "flex", alignItems: "baseline", gap: 18 }}>
        <span style={{ fontWeight: 800, fontSize: type.hero, fontVariantNumeric: "tabular-nums" }}>{count}</span>
        <span style={{ fontWeight: 600, fontSize: type.label, color: color.pink }}>drives</span>
      </div>
      <div style={{ position: "absolute", right: 96, top: 60, fontFamily, display: "flex", alignItems: "baseline", gap: 18, opacity: crashes }}>
        <span style={{ fontWeight: 800, fontSize: type.hero, color: color.pink }}>278</span>
        <span style={{ fontWeight: 600, fontSize: type.label, color: color.pink }}>crashed</span>
      </div>
    </AbsoluteFill>
  );
};
