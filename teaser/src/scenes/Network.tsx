import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import neurons from "../../public/data/neurons.json";
import { color, type } from "../theme";
import { cue, mix, move, rise } from "../timeline";
import { Label } from "./Story";

// One real drive's 896 layer-10 numbers (the pool's first blacked-out crash), shown by rank so the spread is visible.
const VALUES = neurons.values as number[];
const RANK = (() => {
  const order = VALUES.map((v, i) => [Math.abs(v), i]).sort((a, b) => a[0] - b[0]);
  const r = new Array<number>(VALUES.length);
  order.forEach(([, i], k) => (r[i] = k / (VALUES.length - 1)));
  return r.map((x) => x ** 2.2);
})();

const COLS = 12;
const PER = 11;
const HIGHLIGHT = 9;
const colX = (c: number) => 600 + c * 112;
const rowY = (r: number) => 90 + r * 72;
const hash = (n: number) => {
  const x = Math.sin(n * 127.1) * 43758.5453;
  return x - Math.floor(x);
};

const GRID_C = 32;

// The same turning two-colour sweep the spheres carry in the latent space.
const Sweep = ({ frame }: { frame: number }) => (
  <defs>
    <linearGradient id="sweep" gradientTransform={`rotate(${(frame * 180) / (Math.PI * 45)} 0.5 0.5)`}>
      <stop offset="0.1" stopColor="#D9606F" />
      <stop offset="0.75" stopColor={color.white} />
    </linearGradient>
  </defs>
);

// The 896 numbers as a 32 x 28 field of neurons, brightness = how strongly each one fires.
export const NeuronField = ({ x, y, cell, appear, frame }: { x: number; y: number; cell: number; appear: number; frame: number }) => (
  <g>
    {VALUES.map((_, i) => {
      const cx = x + (i % GRID_C) * cell;
      const cy = y + Math.floor(i / GRID_C) * cell;
      const shown = interpolate(appear * 1.4 - (i % GRID_C) / GRID_C * 0.4, [0, 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      const flicker = 0.9 + 0.1 * Math.sin(frame / 9 + i);
      return <circle key={i} cx={cx} cy={cy} r={cell * 0.38} fill="url(#sweep)" fillOpacity={RANK[i] * shown * flicker} stroke={color.pink} strokeOpacity={0.6 * shown} strokeWidth={1.2} />;
    })}
  </g>
);

export const Layer = () => {
  const frame = useCurrentFrame();
  const shrink = move(frame, 0, 30);
  const enter = rise(frame, 14, 24);
  const zoom = move(frame, cue("layer", "896") - 8, 34);
  const wave = (c: number) => Math.max(0, 1 - Math.abs(frame / 4 - c * 2.2 - 3) / 4);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: mix(0, 60, shrink), top: mix(-60, 380, shrink), width: mix(2400, 460, shrink), opacity: 1 - zoom, boxShadow: "0 24px 60px rgba(0,8,30,0.5)" }}>
        <Img src={staticFile("frames/occluded/012.jpg")} style={{ width: "100%", display: "block" }} />
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <Sweep frame={frame} />
        <g opacity={enter * (1 - zoom)}>
          {Array.from({ length: COLS - 1 }, (_, c) =>
            Array.from({ length: PER * PER }, (_, k) => {
              const a = Math.floor(k / PER);
              const b = k % PER;
              const w = hash(c * 1000 + k);
              return w > 0.55 ? <line key={`${c}-${k}`} x1={colX(c)} y1={rowY(a)} x2={colX(c + 1)} y2={rowY(b)} stroke={color.pink} strokeOpacity={(w - 0.55) * 0.5 + wave(c) * 0.25} strokeWidth={1.2} /> : null;
            }),
          )}
          {Array.from({ length: COLS }, (_, c) =>
            Array.from({ length: PER }, (_, r) => (
              <circle key={`${c}-${r}`} cx={colX(c)} cy={rowY(r)} r={23} fill="url(#sweep)" fillOpacity={hash(c * 31 + r) * 0.5 + wave(c) * 0.5} stroke={c === HIGHLIGHT ? color.white : color.pink} strokeWidth={c === HIGHLIGHT ? 4 : 2} />
            )),
          )}
        </g>
        <NeuronField x={mix(colX(HIGHLIGHT) - 400, 790, zoom)} y={mix(rowY(5) - 360, 60, zoom)} cell={mix(8, 31, zoom)} appear={zoom} frame={frame} />
      </svg>
      <div style={{ position: "absolute", left: colX(HIGHLIGHT) - 80, top: rowY(PER - 1) + 46, width: 160, textAlign: "center", opacity: enter * (1 - zoom) }}>
        <Label tone={color.white}>Layer 10</Label>
      </div>
      <div style={{ position: "absolute", left: 110, top: 330, opacity: zoom, display: "flex", flexDirection: "column", gap: 14 }}>
        <Label tone={color.white} size={200}>896</Label>
        <Label size={type.body}>numbers, layer 10</Label>
      </div>
    </AbsoluteFill>
  );
};

// Top-k sparse autoencoder: 32 of its 896 dictionary patterns switch on for a frame (k = 32 in the run that found the fault).
const LIT = (() => {
  const picked = new Set<number>();
  for (let n = 1; picked.size < 32; n++) picked.add(Math.floor(hash(n * 7.7) * 896));
  return [...picked];
})();

export const Sae = () => {
  const frame = useCurrentFrame();
  const enter = rise(frame, 0, 24);
  const encode = move(frame, cue("sae", "rewrites") - 4, 30);
  const lit = (k: number) => rise(frame, cue("sae", "few") + k * 1.5, 10);
  const field = { x: 90, y: 240, cell: 23 };
  const dict = { x: 1010, y: 240, cell: 24 };
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <Sweep frame={frame} />
        <g opacity={enter}>
          <NeuronField x={field.x} y={field.y} cell={field.cell} appear={1} frame={frame} />
        </g>
        <g opacity={encode}>
          {Array.from({ length: 28 }, (_, r) => (
            <line key={r} x1={field.x + 31 * field.cell + 10} y1={field.y + r * field.cell} x2={mix(field.x + 31 * field.cell + 10, dict.x - 14, encode)} y2={dict.y + r * dict.cell} stroke={color.pink} strokeOpacity={0.22} strokeWidth={1.5} />
          ))}
          {Array.from({ length: 896 }, (_, i) => {
            const k = LIT.indexOf(i);
            const on = k >= 0 ? lit(k) : 0;
            const x = dict.x + (i % 32) * dict.cell * 1.08;
            const y = dict.y + Math.floor(i / 32) * dict.cell;
            return <rect key={i} x={x - on * 4} y={y - 8 - on * 4} width={dict.cell * 0.72 + on * 8} height={16 + on * 8} rx={2} fill={on ? color.white : color.pinkSoft} fillOpacity={on ? 0.35 + on * 0.65 : 0.5} />;
          })}
        </g>
      </svg>
      <div style={{ position: "absolute", left: field.x, top: 150, opacity: enter }}>
        <Label size={type.body}>896 numbers</Label>
      </div>
      <div style={{ position: "absolute", left: dict.x, top: 150, opacity: encode }}>
        <Label tone={color.white} size={type.body}>32 patterns on</Label>
      </div>
      <div style={{ position: "absolute", left: 90, top: 40, opacity: rise(frame, cue("sae", "sae") - 2, 18) }}>
        <Label tone={color.white} size={type.headline}>Sparse autoencoder (SAE)</Label>
      </div>
    </AbsoluteFill>
  );
};
