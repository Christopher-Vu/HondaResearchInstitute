import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { color, fontFamily, type } from "../theme";
import { cue, mix, move, rise } from "../timeline";
import { Label } from "./Story";

const Big = ({ children, tone = color.white, size = type.hero }: { children: string; tone?: string; size?: number }) => (
  <div style={{ fontFamily, fontWeight: 800, fontSize: size, color: tone, lineHeight: 1, fontVariantNumeric: "tabular-nums" }}>{children}</div>
);

// Jaccard = drives in both lists / drives in either list. Found 31, truth 43, shared 27: 27 / 47 = 0.57.
const Venn = ({ t, formula }: { t: number; formula: number }) => {
  const r1 = 300;
  const r2 = r1 * Math.sqrt(43 / 31);
  const c1 = { x: 760, y: 450 };
  const c2 = { x: 1190, y: 450 };
  return (
    <AbsoluteFill style={{ opacity: t }}>
      <svg width={1920} height={1080}>
        <defs>
          <clipPath id="found">
            <circle cx={c1.x} cy={c1.y} r={r1} />
          </clipPath>
        </defs>
        <circle cx={c2.x} cy={c2.y} r={r2} fill={color.pinkFaint} stroke={color.pink} strokeWidth={4} />
        <circle cx={c1.x} cy={c1.y} r={r1} fill="none" stroke={color.white} strokeWidth={4} />
        <circle cx={c2.x} cy={c2.y} r={r2} clipPath="url(#found)" fill={color.gold} fillOpacity={0.9} />
      </svg>
      <div style={{ position: "absolute", left: c1.x - r1 + 40, top: c1.y - 40 }}>
        <Label tone={color.white} size={type.body}>Found 31</Label>
      </div>
      <div style={{ position: "absolute", left: c2.x + 140, top: c2.y - 40 }}>
        <Label size={type.body}>Truth 43</Label>
      </div>
      <div style={{ position: "absolute", left: 905, top: c1.y - 60, width: 140, textAlign: "center" }}>
        <Big tone={color.blue} size={110}>27</Big>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 800, display: "flex", justifyContent: "center", opacity: formula }}>
        <div style={{ fontFamily, fontWeight: 800, fontSize: 72, color: color.white }}>
          27 shared ÷ 47 in either = <span style={{ color: color.gold }}>0.57</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const SCALE = { x0: 160, x1: 1760, y: 560 };
const at = (v: number) => SCALE.x0 + (SCALE.x1 - SCALE.x0) * v;

// A full-width ruler from 0 to 1 (a perfect match), with each method dropped onto it as it is named.
const Ruler = ({ t, marks }: { t: number; marks: { v: number; label: string; tone: string; show: number; above: boolean }[] }) => (
  <AbsoluteFill style={{ opacity: t }}>
    <svg width={1920} height={1080}>
      <line x1={SCALE.x0} x2={SCALE.x0 + (SCALE.x1 - SCALE.x0) * t} y1={SCALE.y} y2={SCALE.y} stroke={color.pink} strokeWidth={6} strokeLinecap="round" />
      {[0, 1].map((v) => (
        <line key={v} x1={at(v)} x2={at(v)} y1={SCALE.y - 22} y2={SCALE.y + 22} stroke={color.pink} strokeWidth={6} />
      ))}
      {marks.map((m) => (
        <g key={m.label} opacity={m.show}>
          <line x1={at(m.v)} x2={at(m.v)} y1={SCALE.y} y2={SCALE.y + (m.above ? -120 : 120) * m.show} stroke={m.tone} strokeWidth={5} />
          <circle cx={at(m.v)} cy={SCALE.y} r={18 + 6 * m.show} fill={m.tone} />
        </g>
      ))}
    </svg>
    {[
      { v: 1, text: "Perfect" },
    ].map((e) => (
      <div key={e.text} style={{ position: "absolute", left: at(e.v) - 150, width: 300, top: SCALE.y + 40, textAlign: "center" }}>
        <Label size={type.label}>{e.text}</Label>
      </div>
    ))}
    {marks.map((m) => (
      <div key={m.label} style={{ position: "absolute", left: at(m.v) - 240, width: 480, top: m.above ? SCALE.y - 320 : SCALE.y + 140, textAlign: "center", opacity: m.show, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
        <Big tone={m.tone} size={110}>{m.v.toFixed(2)}</Big>
        <Label tone={m.tone} size={type.label}>{m.label}</Label>
      </div>
    ))}
  </AbsoluteFill>
);

export const Jaccard = () => {
  const frame = useCurrentFrame();
  const venn = rise(frame, 0, 20) * (1 - move(frame, cue("jaccard", "calling") - 14, 16));
  const formula = rise(frame, cue("jaccard", "0.57") - 6, 18);
  const ruler = rise(frame, cue("jaccard", "calling") - 6, 22) * (1 - move(frame, cue("jaccard", "reading") - 6, 14));
  const times = rise(frame, cue("jaccard", "reading") - 2, 16);
  return (
    <AbsoluteFill>
      <Venn t={venn} formula={formula} />
      <Ruler
        t={ruler}
        marks={[
          { v: 0.57, label: "Reading neurons", tone: color.gold, show: ruler, above: true },
          { v: 0.15, label: "Every crash", tone: color.pink, show: rise(frame, cue("jaccard", "0.15") - 4, 16), above: false },
          { v: 0.22, label: "Ignoring neurons", tone: color.white, show: rise(frame, cue("jaccard", "0.22") - 4, 16), above: true },
        ]}
      />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", gap: 20, opacity: times, paddingBottom: 90 }}>
        <div style={{ scale: String(mix(1.3, 1, times)) }}>
          <Big tone={color.gold} size={320}>2.6×</Big>
        </div>
        <Label tone={color.white} size={type.body}>better than ignoring neurons</Label>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Bar = ({ label, value, tone, t }: { label: string; value: number; tone: string; t: number }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 32, opacity: Math.min(1, t * 3) }}>
    <div style={{ width: 460, textAlign: "right" }}>
      <Label tone={tone} size={type.body}>{label}</Label>
    </div>
    <div style={{ width: value * 1700 * t, height: 110, background: tone, borderRadius: 4 }} />
    <Big tone={tone} size={96}>{value.toFixed(2)}</Big>
  </div>
);

export const Fresh = () => {
  const frame = useCurrentFrame();
  const bars = (k: number) => rise(frame, cue("fresh", "held") - 4 + k * 20, 26);
  const intro = rise(frame, 0, 18);
  const swap = move(frame, cue("fresh", "frozen") - 10, 22);
  const same = rise(frame, cue("fresh", "repeated") - 4, 14);
  const found = rise(frame, cue("fresh", "48") - 3, 16);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", paddingLeft: 80, gap: 56, opacity: 1 - swap, paddingBottom: 110 }}>
        <div style={{ display: "flex", alignItems: "baseline", gap: 28, paddingLeft: 492, opacity: intro }}>
          <Big size={type.headline}>435</Big>
          <Label tone={color.white} size={type.body}>new routes, rules locked</Label>
        </div>
        <Bar label="Reading neurons" value={0.56} tone={color.gold} t={bars(0)} />
        <Bar label="Ignoring them" value={0.35} tone={color.pink} t={bars(1)} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: swap }}>
        <div style={{ position: "absolute", left: 0, top: 120, width: 1920, display: "flex" }}>
          {["002", "003"].map((f, k) => (
            <div key={f} style={{ width: 960, position: "relative" }}>
              <Img src={staticFile(`frames/frozen/${f}.jpg`)} style={{ width: "100%", display: "block" }} />
              <div style={{ position: "absolute", inset: 0, boxShadow: `inset 0 0 0 ${mix(0, 8, same)}px ${color.gold}` }} />
              <div style={{ position: "absolute", left: 28, top: 22 }}>
                <Label tone={color.white} size={type.label}>{`Second ${k + 2}`}</Label>
              </div>
            </div>
          ))}
        </div>
        <div style={{ position: "absolute", left: 960 - 70, top: 120 + 240 - 70, width: 140, height: 140, borderRadius: 70, background: color.blue, display: "flex", justifyContent: "center", alignItems: "center", opacity: same, scale: String(mix(0.6, 1, same)) }}>
          <Big tone={color.gold} size={120}>=</Big>
        </div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 650, display: "flex", justifyContent: "center", alignItems: "baseline", gap: 30, opacity: found }}>
          <Big tone={color.gold} size={200}>48</Big>
          <Label tone={color.white} size={type.headline}>found, 0 wrong</Label>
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
  const cols = 47;
  const cellX = 39;
  const cellY = 30;
  const x0 = (1920 - (cols - 1) * cellX) / 2;
  const show = (i: number) => rise(frame, 4 + (i % cols) * 0.5 + Math.floor(i / cols) * 0.8, 10);
  const fail = rise(frame, cue("blind", "837") - 4, 24);
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080}>
        {ROUTES.map((i) => (
          <circle key={i} cx={x0 + (i % cols) * cellX} cy={180 + Math.floor(i / cols) * cellY} r={11} fill={FAILED.has(i) ? color.pink : color.white} fillOpacity={(FAILED.has(i) ? mix(0.22, 1, fail) : 0.22) * show(i)} />
        ))}
      </svg>
      <div style={{ position: "absolute", left: x0 - 10, right: x0 - 10, top: 50, display: "flex", alignItems: "baseline", justifyContent: "space-between" }}>
        <div style={{ opacity: rise(frame, cue("blind", "uniad") - 4, 18) }}>
          <Label tone={color.white} size={type.body}>UniAD, never tuned on, scored once</Label>
        </div>
        <div style={{ opacity: fail, display: "flex", alignItems: "baseline", gap: 16 }}>
          <Big tone={color.pink} size={type.headline}>837</Big>
          <Label size={type.body}>of 1,198 failed</Label>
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
  const x = (v: number) => interpolate(v, [-0.05, 0.15], [620, 1780]);
  const axis = rise(frame, 0, 20);
  const row = (k: number) => rise(frame, k === 0 ? cue("words", "describing") : cue("words", "neurons") + (k - 1) * 12, 22);
  const gain = rise(frame, cue("words", "0.05") - 4, 16);
  const above = rise(frame, cue("words", "range") - 4, 18);
  const rowY = (k: number) => 330 + k * 200;
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080}>
        <rect x={x(0)} y={240} width={x(0.15) - x(0)} height={620} fill={color.gold} fillOpacity={0.08 * above} />
        <line x1={x(0)} x2={x(0)} y1={240} y2={860} stroke={color.white} strokeWidth={4} opacity={axis} />
        {ROWS.map((r, k) => {
          const t = row(k);
          return (
            <g key={r.label} opacity={t}>
              <line x1={x(r.est) + (x(r.lo) - x(r.est)) * t} x2={x(r.est) + (x(r.hi) - x(r.est)) * t} y1={rowY(k)} y2={rowY(k)} stroke={r.tone} strokeWidth={k === 0 ? mix(12, 18, above) : 12} strokeLinecap="round" />
              <circle cx={x(r.est)} cy={rowY(k)} r={26} fill={r.tone} />
            </g>
          );
        })}
      </svg>
      {ROWS.map((r, k) => (
        <div key={r.label} style={{ position: "absolute", left: 100, top: rowY(k) - 34, width: 460, textAlign: "right", opacity: row(k) }}>
          <Label tone={r.tone} size={type.headline * 0.75}>{r.label}</Label>
        </div>
      ))}
      <div style={{ position: "absolute", left: x(0.048) - 120, top: rowY(0) - 130, width: 240, textAlign: "center", opacity: gain }}>
        <Big tone={color.gold} size={84}>+0.05</Big>
      </div>
      <div style={{ position: "absolute", left: x(0) - 260, top: 150, width: 520, textAlign: "center", opacity: axis }}>
        <Label tone={color.white} size={type.label}>Watching behaviour</Label>
      </div>
      <div style={{ position: "absolute", left: x(0) + 24, top: 870, opacity: above }}>
        <Label tone={color.gold} size={type.label}>Clears zero</Label>
      </div>
    </AbsoluteFill>
  );
};

// Closed loop, PlanT lane: 510 rollouts per arm, share that still failed.
export const Fix = () => {
  const frame = useCurrentFrame();
  const bars = (k: number) => rise(frame, 6 + k * 12, 26);
  return (
    <AbsoluteFill style={{ justifyContent: "center", paddingLeft: 80, gap: 48, paddingBottom: 110 }}>
      <div style={{ paddingLeft: 492, opacity: rise(frame, 0, 18) }}>
        <Label tone={color.white} size={type.headline * 0.8}>Still failing after retraining</Label>
      </div>
      {[
        { label: "No retraining", v: 449 / 510 },
        { label: "Generic data", v: 427 / 510 },
        { label: "Our finds", v: 444 / 510 },
      ].map((b, k) => (
        <div key={b.label} style={{ display: "flex", alignItems: "center", gap: 32, opacity: Math.min(1, bars(k) * 3) }}>
          <div style={{ width: 460, textAlign: "right" }}>
            <Label tone={k === 2 ? color.white : color.pink} size={type.body}>{b.label}</Label>
          </div>
          <div style={{ width: b.v * 1100 * bars(k), height: 100, background: k === 2 ? color.white : color.pink, borderRadius: 4 }} />
          <Big tone={k === 2 ? color.white : color.pink} size={84}>{`${Math.round(b.v * 100)}%`}</Big>
        </div>
      ))}
    </AbsoluteFill>
  );
};
