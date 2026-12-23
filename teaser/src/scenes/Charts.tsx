import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { color, fontFamily, type } from "../theme";
import { cue, mix, move, rise } from "../timeline";
import { Feed, Label } from "./Story";

const Big = ({ children, tone = color.white, size = type.hero }: { children: string; tone?: string; size?: number }) => (
  <div style={{ fontFamily, fontWeight: 800, fontSize: size, color: tone, lineHeight: 1, fontVariantNumeric: "tabular-nums" }}>{children}</div>
);

const SCALE = { x0: 160, x1: 1760, y: 560 };
const at = (v: number) => SCALE.x0 + (SCALE.x1 - SCALE.x0) * v;

// A full-width ruler from 0 to 1 (a perfect match), with each method dropped onto it as it is named.
const Ruler = ({ t, marks }: { t: number; marks: { v: number; label: string; tone: string; show: number; above: boolean; nudge?: number }[] }) => (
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
        <Label size={type.body}>{e.text}</Label>
      </div>
    ))}
    {marks.map((m) => (
      <div key={m.label} style={{ position: "absolute", left: at(m.v) - 240 + (m.nudge ?? 0), width: 480, top: m.above ? SCALE.y - 336 : SCALE.y + 140, textAlign: "center", opacity: m.show, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
        <Big tone={m.tone} size={110}>{m.v.toFixed(2)}</Big>
        <Label tone={m.tone} size={type.body}>{m.label}</Label>
      </div>
    ))}
  </AbsoluteFill>
);

// 435 new drives, 46 of them blacked-out failures. Jaccard: 1 is a perfect match with the hidden list.
export const Proof = () => {
  const frame = useCurrentFrame();
  const intro = rise(frame, 4, 18) * (1 - move(frame, cue("proof", "where") - 8, 14));
  const ruler = rise(frame, cue("proof", "where"), 22);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", gap: 16, paddingBottom: 90, opacity: intro }}>
        <Big size={360}>435</Big>
        <Label size={type.headline}>new drives</Label>
      </AbsoluteFill>
      <Ruler
        t={ruler}
        marks={[
          { v: 0.26, label: "Every failure", tone: color.pink, show: rise(frame, cue("proof", "0.26") - 4, 16), above: false },
          { v: 0.35, label: "Without neurons", tone: color.white, show: rise(frame, cue("proof", "0.35") - 4, 16), above: true, nudge: -90 },
          { v: 0.56, label: "Neurons", tone: color.gold, show: rise(frame, cue("proof", "0.56") - 4, 16), above: true },
        ]}
      />
    </AbsoluteFill>
  );
};

// What the describing model wrote about the 43 blacked-out failures: 42 texts mention the hidden view, 3 failure names do.
const Tally = ({ lit, named, t }: { lit: number; named: number; t: number }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: t }}>
    {Array.from({ length: 43 }, (_, i) => {
      const on = i < 42 ? Math.max(0, Math.min(1, lit * 1.6 - (i / 42) * 0.6)) : 0;
      const kept = i < 3 ? on : on * (1 - named);
      return <circle key={i} cx={124 + (i % 22) * 80} cy={i < 22 ? 700 : 790} r={27} fill={kept > 0.5 ? color.gold : color.pink} fillOpacity={mix(0.28, 1, kept)} />;
    })}
  </svg>
);

export const Blame = () => {
  const frame = useCurrentFrame();
  const saw = cue("blame", "mentioned");
  const blamed = cue("blame", "but") - 8;
  const random = cue("blame", "barely") - 4;
  const quote = rise(frame, cue("blame", "describes") - 4, 18) * (1 - move(frame, saw + 14, 12));
  const count = rise(frame, cue("blame", "42") - 4, 16) * (1 - move(frame, blamed - 10, 12));
  const verdict = rise(frame, blamed, 16) * (1 - move(frame, random - 10, 12));
  const score = rise(frame, random, 16);
  const veil = rise(frame, cue("blame", "describes") - 8, 20) * 0.8 + rise(frame, saw, 20) * 0.16;
  const center = { justifyContent: "center", alignItems: "center", textAlign: "center" as const };
  return (
    <AbsoluteFill>
      <Feed drive="occluded" count={40} />
      <AbsoluteFill style={{ background: color.deep, opacity: veil }} />
      <AbsoluteFill style={{ ...center, opacity: quote, paddingBottom: 100 }}>
        <div style={{ fontFamily, fontWeight: 600, fontSize: 124, lineHeight: 1.08, color: color.white, maxWidth: 1560 }}>“A black box covers the centre of every frame”</div>
      </AbsoluteFill>
      <AbsoluteFill style={{ ...center, opacity: count, paddingBottom: 420 }}>
        <Big tone={color.gold} size={260}>42 of 43</Big>
      </AbsoluteFill>
      <AbsoluteFill style={{ ...center, opacity: verdict, paddingBottom: 460 }}>
        <div style={{ fontFamily, fontWeight: 600, fontSize: 108, lineHeight: 1.08, color: color.pink, maxWidth: 1500 }}>“Sideswipe with adjacent car in left lane”</div>
      </AbsoluteFill>
      <Tally lit={rise(frame, cue("blame", "42") - 6, 34)} named={move(frame, blamed, 22)} t={rise(frame, saw, 14) * (1 - move(frame, random - 10, 12))} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "row", gap: 160, opacity: score, paddingBottom: 90 }}>
        {[
          { v: "0.15", label: "Descriptions", tone: color.white },
          { v: "0.12", label: "Random groups", tone: color.pink },
        ].map((x) => (
          <div key={x.v} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
            <Big tone={x.tone} size={280}>{x.v}</Big>
            <Label tone={x.tone} size={type.body}>{x.label}</Label>
          </div>
        ))}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const PANEL = { w: 600, x: (k: number) => 30 + k * 630 };
const spread = (n: number) => {
  const x = Math.sin(n * 91.7) * 10000;
  return x - Math.floor(x);
};
// Scored routes and failures per driving model. Dot positions carry no meaning, the counts do.
const MODELS = [
  { name: "SimLingo", routes: 1185, failed: 357 },
  { name: "TransFuser++", routes: 1071, failed: 230 },
  { name: "UniAD", routes: 1198, failed: 837 },
].map((m) => {
  const order = Array.from({ length: m.routes }, (_, i) => i).sort((a, b) => spread(a + m.routes) - spread(b + m.routes));
  return { ...m, bad: new Set(order.slice(0, m.failed)) };
});

export const Three = () => {
  const frame = useCurrentFrame();
  const start = cue("three", "three") - 8;
  const total = rise(frame, cue("three", "3,454") - 4, 18);
  const alone = rise(frame, 0, 18) * (1 - move(frame, start - 6, 14));
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: alone, paddingBottom: 90 }}>
        <Big size={260}>One model</Big>
      </AbsoluteFill>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {MODELS.map((m, k) =>
          Array.from({ length: m.routes }, (_, i) => {
            const t = rise(frame, start + k * 7 + Math.floor(i / 36) * 0.7, 12);
            const bad = m.bad.has(i);
            return <circle key={`${k}-${i}`} cx={PANEL.x(k) + 12 + (i % 36) * 16.5} cy={250 + Math.floor(i / 36) * 19} r={6.6} fill={bad ? color.pink : color.white} fillOpacity={t * (bad ? mix(0.25, 1, total) : 0.22)} />;
          }),
        )}
      </svg>
      {MODELS.map((m, k) => (
        <div key={m.name} style={{ position: "absolute", left: PANEL.x(k), top: 166, width: PANEL.w, opacity: rise(frame, start + k * 7, 16) }}>
          <Label tone={color.white} size={64}>{m.name}</Label>
        </div>
      ))}
      <div style={{ position: "absolute", left: 30, top: 14, display: "flex", alignItems: "baseline", gap: 24, opacity: total }}>
        <Big size={112}>3,454</Big>
        <Label size={type.body}>drives</Label>
      </div>
    </AbsoluteFill>
  );
};

// Gain over behaviour monitoring with its 95% interval, primary units, per model: [estimate, low, high].
type Interval = [number, number, number];
const GAINS: { kind: "words" | "neurons" | "log"; by: [Interval, Interval, Interval] }[] = [
  { kind: "words", by: [[0.038, 0.006, 0.077], [0.103, 0.033, 0.143], [0.048, 0.01, 0.114]] },
  { kind: "neurons", by: [[0.026, -0.023, 0.089], [-0.019, -0.052, -0.004], [0.049, -0.006, 0.138]] },
  { kind: "neurons", by: [[-0.01, -0.033, 0.03], [-0.002, -0.046, 0.038], [0.04, -0.019, 0.16]] },
  { kind: "neurons", by: [[0.019, -0.036, 0.089], [-0.003, -0.042, 0.032], [-0.009, -0.025, -0.002]] },
  { kind: "neurons", by: [[0.023, -0.049, 0.097], [-0.02, -0.055, -0.005], [-0.002, -0.012, 0.003]] },
  { kind: "neurons", by: [[-0.055, -0.106, 0.001], [-0.044, -0.086, -0.019], [-0.016, -0.045, 0.005]] },
  { kind: "log", by: [[0.016, -0.011, 0.051], [0.04, 0.013, 0.076], [0.015, 0.002, 0.042]] },
];

export const Flip = () => {
  const frame = useCurrentFrame();
  const x = (k: number, v: number) => 330 + k * 530 + interpolate(v, [-0.11, 0.165], [0, 500]);
  const y = (r: number) => (r === 0 ? 270 : 400 + (r - 1) * 84);
  const axis = rise(frame, 4, 20);
  const neurons = cue("flip", "neurons") - 14;
  const words = cue("flip", "descriptions") - 4;
  const lift = rise(frame, words, 20);
  const shown = (r: number) => (GAINS[r].kind === "words" ? lift : rise(frame, neurons + r * 5, 18) * mix(1, 0.4, lift));
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080}>
        {MODELS.map((m, k) => (
          <g key={m.name}>
            <rect x={x(k, 0)} y={190} width={x(k, 0.165) - x(k, 0)} height={690} fill={color.gold} fillOpacity={0.07 * lift} />
            <line x1={x(k, 0)} x2={x(k, 0)} y1={190} y2={880} stroke={color.white} strokeWidth={4} opacity={axis} />
            {GAINS.map((g, r) => {
              const [est, lo, hi] = g.by[k];
              const tone = g.kind === "words" ? color.gold : g.kind === "neurons" ? color.pink : color.white;
              const t = shown(r);
              return (
                <g key={r} opacity={t}>
                  <line x1={mix(x(k, est), x(k, lo), Math.min(1, t * 2.5))} x2={mix(x(k, est), x(k, hi), Math.min(1, t * 2.5))} y1={y(r)} y2={y(r)} stroke={tone} strokeWidth={r === 0 ? 18 : 9} strokeLinecap="round" />
                  <circle cx={x(k, est)} cy={y(r)} r={r === 0 ? 27 : 15} fill={tone} />
                </g>
              );
            })}
          </g>
        ))}
      </svg>
      {MODELS.map((m, k) => (
        <div key={m.name} style={{ position: "absolute", left: x(k, 0) - 250, width: 500, top: 108, textAlign: "center", opacity: axis }}>
          <Label tone={color.white} size={type.body}>{m.name}</Label>
        </div>
      ))}
      {[
        { text: "Words", top: y(0) - 32, tone: color.gold, t: lift, size: 60 },
        { text: "Neurons", top: y(3) - 28, tone: color.pink, t: shown(3), size: type.body },
        { text: "Infraction log", top: y(6) - 24, tone: color.white, t: shown(6), size: 44 },
      ].map((l) => (
        <div key={l.text} style={{ position: "absolute", left: 50, top: l.top, opacity: l.t }}>
          <Label tone={l.tone} size={l.size}>{l.text}</Label>
        </div>
      ))}
    </AbsoluteFill>
  );
};

// The conclusion: a road failure on the left, a camera failure on the right. Listen to one, lose the other.
export const Both = () => {
  const frame = useCurrentFrame();
  const left = rise(frame, 0, 18);
  const right = rise(frame, cue("both", "neurons") - 8, 18);
  const lost = move(frame, cue("both", "only") - 6, 26);
  const half = { position: "absolute" as const, top: 0, bottom: 0, width: 960, overflow: "hidden" as const };
  return (
    <AbsoluteFill>
      <div style={{ ...half, left: 0, opacity: left }}>
        <Feed drive="road" count={34} />
      </div>
      <div style={{ ...half, left: 960, opacity: right }}>
        <Feed drive="occluded" count={40} />
        <AbsoluteFill style={{ background: color.deep, opacity: 0.94 * lost }} />
      </div>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,26,82,0.88) 0%, rgba(0,26,82,0) 34%)" }} />
      <div style={{ position: "absolute", left: 958, top: 0, bottom: 0, width: 4, background: color.white, opacity: right }} />
      <div style={{ position: "absolute", left: 70, top: 56, opacity: left }}>
        <Big tone={color.gold} size={130}>Words</Big>
      </div>
      <div style={{ position: "absolute", left: 1030, top: 56, opacity: right * mix(1, 0.25, lost) }}>
        <Big tone={color.gold} size={130}>Neurons</Big>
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
