import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { color, fontFamily, type } from "../theme";
import { cue, mix, move, rise } from "../timeline";
import { Label } from "./Story";

const Bar = ({ label, value, max, tone, t, width = 1100 }: { label: string; value: number; max: number; tone: string; t: number; width?: number }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 28, opacity: Math.min(1, t * 3) }}>
    <div style={{ width: 380, textAlign: "right" }}>
      <Label tone={tone}>{label}</Label>
    </div>
    <div style={{ width: (value / max) * width * t, height: 64, background: tone, borderRadius: 4 }} />
    <div style={{ fontFamily, fontWeight: 800, fontSize: 64, color: tone, fontVariantNumeric: "tabular-nums", opacity: t }}>{value.toFixed(2)}</div>
  </div>
);

// Jaccard = drives in both lists / drives in either list. Found 31, truth 43, shared 27: 27 / 47 = 0.57.
export const Jaccard = () => {
  const frame = useCurrentFrame();
  const venn = rise(frame, 0, 20);
  const formula = rise(frame, cue("jaccard", "0.57") - 6, 18);
  const swap = move(frame, cue("jaccard", "methods") - 6, 26);
  const bars = (k: number) => rise(frame, cue("jaccard", "methods") + 10 + k * 14, 26);
  const r1 = 230;
  const r2 = r1 * Math.sqrt(43 / 31);
  const c1 = { x: 800, y: 430 };
  const c2 = { x: 1130, y: 430 };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: venn * (1 - swap) }}>
        <svg width={1920} height={1080}>
          <defs>
            <clipPath id="found">
              <circle cx={c1.x} cy={c1.y} r={r1} />
            </clipPath>
          </defs>
          <circle cx={c2.x} cy={c2.y} r={r2} fill={color.pinkFaint} stroke={color.pink} strokeWidth={3} />
          <circle cx={c1.x} cy={c1.y} r={r1} fill="none" stroke={color.white} strokeWidth={3} />
          <circle cx={c2.x} cy={c2.y} r={r2} clipPath="url(#found)" fill={color.gold} fillOpacity={0.85} />
        </svg>
        <div style={{ position: "absolute", left: c1.x - r1 - 40, top: c1.y - 30, width: 220, textAlign: "center" }}>
          <Label tone={color.white}>Found 31</Label>
        </div>
        <div style={{ position: "absolute", left: c2.x + 120, top: c2.y - 30, width: 220, textAlign: "center" }}>
          <Label>Truth 43</Label>
        </div>
        <div style={{ position: "absolute", left: 890, top: c1.y - 50, width: 120, textAlign: "center", fontFamily, fontWeight: 800, fontSize: 84, color: color.blue }}>27</div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 770, textAlign: "center", opacity: formula, fontFamily, fontWeight: 800, fontSize: 64, color: color.white }}>
          Jaccard = 27 ÷ 47 = <span style={{ color: color.gold }}>0.57</span>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", paddingLeft: 140, gap: 48, opacity: swap, paddingBottom: 100 }}>
        <Bar label="Reading neurons" value={0.57} max={0.6} tone={color.gold} t={bars(0)} />
        <Bar label="Ignoring them" value={0.22} max={0.6} tone={color.pink} t={bars(1)} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Fresh = () => {
  const frame = useCurrentFrame();
  const bars = (k: number) => rise(frame, 6 + k * 14, 26);
  const swap = move(frame, cue("fresh", "frozen") - 8, 24);
  const same = rise(frame, cue("fresh", "repeated") - 4, 16);
  const score = rise(frame, cue("fresh", "exactly") + 6, 18);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", paddingLeft: 140, gap: 48, opacity: 1 - swap, paddingBottom: 100 }}>
        <div style={{ paddingLeft: 408, opacity: rise(frame, 0, 18) }}>
          <Label tone={color.white} size={52}>435 fresh drives, method locked</Label>
        </div>
        <Bar label="Reading neurons" value={0.56} max={0.6} tone={color.gold} t={bars(0)} />
        <Bar label="Ignoring them" value={0.35} max={0.6} tone={color.pink} t={bars(1)} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: swap, justifyContent: "center", alignItems: "center", gap: 40, paddingBottom: 120 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
          {["002", "003"].map((f, k) => (
            <div key={f} style={{ width: 640, display: "flex", flexDirection: "column", gap: 14 }}>
              <Img src={staticFile(`frames/frozen/${f}.jpg`)} style={{ width: "100%", display: "block", outline: `${mix(0, 6, same)}px solid ${color.gold}` }} />
              <Label>{`Second ${k + 2}`}</Label>
            </div>
          ))}
        </div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 20, opacity: score }}>
          <span style={{ fontFamily, fontWeight: 800, fontSize: type.hero, color: color.gold }}>0.89</span>
          <Label>frozen camera, found</Label>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const order = (n: number) => {
  const x = Math.sin(n * 91.7) * 10000;
  return x - Math.floor(x);
};
const ROUTES = Array.from({ length: 1198 }, (_, i) => i);
const FAILED = new Set([...ROUTES].sort((a, b) => order(a) - order(b)).slice(0, 837));

export const Blind = () => {
  const frame = useCurrentFrame();
  const show = (i: number) => rise(frame, 4 + (i % 50) * 0.5 + Math.floor(i / 50) * 0.8, 10);
  const fail = rise(frame, cue("blind", "837") - 4, 24);
  const cols = 50;
  const cell = 26;
  const x0 = (1920 - cols * cell) / 2;
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080}>
        {ROUTES.map((i) => (
          <circle key={i} cx={x0 + (i % cols) * cell} cy={230 + Math.floor(i / cols) * cell} r={8} fill={FAILED.has(i) ? color.pink : color.white} fillOpacity={(FAILED.has(i) ? mix(0.25, 1, fail) : 0.25) * show(i)} />
        ))}
      </svg>
      <div style={{ position: "absolute", left: x0, top: 110, display: "flex", gap: 40, alignItems: "baseline", width: cols * cell, justifyContent: "space-between" }}>
        <div style={{ opacity: rise(frame, cue("blind", "uniad") - 4, 18) }}>
          <Label tone={color.white} size={52}>UniAD, scored once, blind</Label>
        </div>
        <div style={{ opacity: fail }}>
          <Label size={52}>837 of 1,198 failed</Label>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// Final UniAD read, primary units: gain over behaviour monitoring with its 95% interval.
const ROWS = [
  { label: "Words", est: 0.048, lo: 0.01, hi: 0.114, tone: color.gold },
  { label: "Neurons", est: 0.049, lo: -0.006, hi: 0.138, tone: color.pink },
  { label: "Tuned search", est: -0.009, lo: -0.025, hi: -0.002, tone: color.pink },
];

export const Words = () => {
  const frame = useCurrentFrame();
  const x = (v: number) => interpolate(v, [-0.05, 0.15], [620, 1700]);
  const axis = rise(frame, 0, 20);
  const row = (k: number) => rise(frame, cue("words", k === 0 ? "describing" : "neurons") + (k === 0 ? 0 : k * 10), 22);
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080}>
        <line x1={x(0)} x2={x(0)} y1={250} y2={760} stroke={color.white} strokeWidth={3} opacity={axis} />
        {ROWS.map((r, k) => {
          const y = 330 + k * 170;
          const t = row(k);
          return (
            <g key={r.label} opacity={t}>
              <line x1={x(r.est) + (x(r.lo) - x(r.est)) * t} x2={x(r.est) + (x(r.hi) - x(r.est)) * t} y1={y} y2={y} stroke={r.tone} strokeWidth={8} strokeLinecap="round" />
              <circle cx={x(r.est)} cy={y} r={18} fill={r.tone} />
            </g>
          );
        })}
      </svg>
      {ROWS.map((r, k) => (
        <div key={r.label} style={{ position: "absolute", left: 160, top: 330 + k * 170 - 26, width: 400, textAlign: "right", opacity: row(k) }}>
          <Label tone={r.tone} size={48}>{r.label}</Label>
        </div>
      ))}
      <div style={{ position: "absolute", left: x(0) - 200, top: 175, width: 400, textAlign: "center", opacity: axis }}>
        <Label tone={color.white}>Watching behaviour</Label>
      </div>
    </AbsoluteFill>
  );
};

// Closed loop, PlanT lane: 510 rollouts per arm, share that still failed.
export const Fix = () => {
  const frame = useCurrentFrame();
  const bars = (k: number) => rise(frame, 6 + k * 12, 26);
  return (
    <AbsoluteFill style={{ justifyContent: "center", paddingLeft: 140, gap: 40, paddingBottom: 110 }}>
      <div style={{ paddingLeft: 408, opacity: rise(frame, 0, 18) }}>
        <Label tone={color.white} size={52}>Still failing after retraining</Label>
      </div>
      {[
        { label: "No retraining", v: 449 / 510 },
        { label: "Generic data", v: 427 / 510 },
        { label: "Our finds", v: 444 / 510 },
      ].map((b, k) => (
        <div key={b.label} style={{ display: "flex", alignItems: "center", gap: 28, opacity: Math.min(1, bars(k) * 3) }}>
          <div style={{ width: 380, textAlign: "right" }}>
            <Label tone={k === 2 ? color.white : color.pink}>{b.label}</Label>
          </div>
          <div style={{ width: b.v * 1000 * bars(k), height: 60, background: k === 2 ? color.white : color.pink, borderRadius: 4 }} />
          <div style={{ fontFamily, fontWeight: 800, fontSize: 56, color: k === 2 ? color.white : color.pink, opacity: bars(k) }}>{`${Math.round(b.v * 100)}%`}</div>
        </div>
      ))}
    </AbsoluteFill>
  );
};
