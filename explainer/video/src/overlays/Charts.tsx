import figures from "../../../deck/slides/figures.json";
import { color, fontFamily, type } from "../theme";
import { Body, Frame, Headline, Label, Reveal, grow, useProgress } from "./parts";

const svgText = { fontFamily, fill: color.ink } as const;

export const Overlap = () => {
  const p = useProgress();
  const spread = 1 - grow(p, 0.12, 0.2) * 0.45;
  return (
    <Frame align="center">
      <svg width={1200} height={560} viewBox="0 0 1200 560">
        <circle cx={600 - 170 * spread} cy={260} r={210} fill={color.muted} fillOpacity={0.16} stroke={color.ink} strokeWidth={3} opacity={grow(p, 0.02)} />
        <circle cx={600 + 170 * spread} cy={260} r={210} fill={color.accent} fillOpacity={0.16} stroke={color.accent} strokeWidth={3} opacity={grow(p, 0.06)} />
        <text x={600 - 330} y={530} textAnchor="middle" fontSize={type.label} style={svgText} opacity={grow(p, 0.04)}>A method's group</text>
        <text x={600 + 330} y={530} textAnchor="middle" fontSize={type.label} style={{ ...svgText, fill: color.accent }} opacity={grow(p, 0.08)}>A known cause</text>
      </svg>
      <Reveal at={0.35}>
        <Headline>Overlap = shared ÷ in either</Headline>
      </Reveal>
      <Reveal at={0.7}>
        <Body tone={color.muted}>1 is a perfect match, 0 is none</Body>
      </Reveal>
    </Frame>
  );
};

type Row = { name: string; mid: number; lo: number; hi: number; lead?: boolean };
const RESULT: Row[] = figures.sealedResult.rows;

const X0 = 720;
const XW = 960;
const xOf = (v: number) => X0 + ((v + 0.05) / 0.22) * XW;

const IntervalRow = ({ row, y, show }: { row: Row; y: number; show: number }) => {
  const tone = row.lead ? color.accent : color.ink;
  return (
    <g opacity={show}>
      <text x={X0 - 40} y={y + 12} textAnchor="end" fontSize={type.label} style={{ ...svgText, fill: tone }}>{row.name}</text>
      <line x1={xOf(row.lo)} x2={xOf(row.lo) + (xOf(row.hi) - xOf(row.lo)) * show} y1={y} y2={y} stroke={tone} strokeWidth={6} strokeLinecap="round" />
      <circle cx={xOf(row.mid)} cy={y} r={13} fill={tone} />
    </g>
  );
};

export const Result = () => {
  const p = useProgress();
  return (
    <Frame>
      <Reveal at={0.02}>
        <Body>Score minus behaviour, on the sealed model</Body>
      </Reveal>
      <svg width={1700} height={720} viewBox="0 0 1700 720">
        <line x1={xOf(0)} x2={xOf(0)} y1={40} y2={640} stroke={color.muted} strokeWidth={2} strokeDasharray="8 10" />
        <text x={xOf(0)} y={690} textAnchor="middle" fontSize={type.small} style={{ ...svgText, fill: color.muted }}>Behaviour</text>
        {[0.1, 0.2].map((v) => (
          <text key={v} x={xOf(v)} y={690} textAnchor="middle" fontSize={type.small} style={{ ...svgText, fill: color.muted }}>+{v.toFixed(1)}</text>
        ))}
        {RESULT.map((row, k) => (
          <IntervalRow key={row.name} row={row} y={100 + k * 120} show={grow(p, k === 0 ? 0.1 : 0.62 + k * 0.05)} />
        ))}
      </svg>
    </Frame>
  );
};

type Slope = { name: string; a: number; b: number; finalist?: boolean };
const SLOPES: Slope[] = figures.chance.rows;

const LX = 420;
const RX = 1180;
const yOf = (v: number) => 640 - (v / 3) * 560;

const spaced = (values: number[], gap: number) => {
  const order = values.map((v, i) => ({ v: yOf(v), i })).sort((a, b) => a.v - b.v);
  for (let k = 1; k < order.length; k++) order[k].v = Math.max(order[k].v, order[k - 1].v + gap);
  const out = new Array<number>(values.length);
  order.forEach(({ v, i }) => (out[i] = v));
  return out;
};

const toneOf = (s: Slope) => (s.finalist ? color.accent : s.name === "Behaviour" ? color.muted : color.ink);

export const Chance = () => {
  const p = useProgress();
  const across = grow(p, 0.42, 0.25);
  const labels = spaced(SLOPES.map((s) => s.b), 44);
  return (
    <Frame>
      <Reveal at={0.02}>
        <Body>Score ÷ score of random groups</Body>
        <Label>Added after the sealed read, so a description, not a test</Label>
      </Reveal>
      <svg width={1700} height={700} viewBox="0 0 1700 700">
        <line x1={LX - 60} x2={RX + 60} y1={yOf(1)} y2={yOf(1)} stroke={color.muted} strokeWidth={2} strokeDasharray="8 10" opacity={grow(p, 0.25)} />
        <text x={LX - 80} y={yOf(1) + 10} textAnchor="end" fontSize={type.small} style={{ ...svgText, fill: color.muted }} opacity={grow(p, 0.25)}>Random groups</text>
        <text x={LX} y={690} textAnchor="middle" fontSize={type.label} style={svgText}>SimLingo, searched</text>
        <text x={RX} y={690} textAnchor="middle" fontSize={type.label} style={{ ...svgText, fill: color.accent }} opacity={across}>UniAD, sealed</text>
        {SLOPES.map((s, k) => (
          <g key={s.name} opacity={grow(p, 0.1 + k * 0.03)}>
            <line x1={LX} y1={yOf(s.a)} x2={LX + (RX - LX) * across} y2={yOf(s.a + (s.b - s.a) * across)} stroke={toneOf(s)} strokeWidth={s.finalist ? 6 : 4} />
            <circle cx={LX} cy={yOf(s.a)} r={10} fill={toneOf(s)} />
            <circle cx={LX + (RX - LX) * across} cy={yOf(s.a + (s.b - s.a) * across)} r={10} fill={toneOf(s)} />
            <text x={RX + 36} y={labels[k] + 12} fontSize={type.small} style={{ ...svgText, fill: toneOf(s) }} opacity={across}>{s.name} {s.b.toFixed(2)}×</text>
          </g>
        ))}
      </svg>
      <Reveal at={0.52} style={{ position: "absolute", left: 140, bottom: 90 }}>
        <Label tone={color.ink}>None clears chance after correcting for 16 comparisons</Label>
      </Reveal>
    </Frame>
  );
};

const Bar = ({ x, value, name, show, tone }: { x: number; value: number; name: string; show: number; tone: string }) => {
  const h = (value / 100) * 520 * show;
  return (
    <g>
      <rect x={x} y={600 - h} width={260} height={h} fill={tone} />
      <text x={x + 130} y={580 - h} textAnchor="middle" fontSize={type.body} style={{ ...svgText, fill: tone }} opacity={show}>{value.toFixed(1)}%</text>
      <text x={x + 130} y={650} textAnchor="middle" fontSize={type.label} style={svgText}>{name}</text>
    </g>
  );
};

export const Repair = () => {
  const p = useProgress();
  return (
    <Frame>
      <Reveal at={0.02}>
        <Body>PlanT failure rate, 34 routes under 15 traffic seeds</Body>
      </Reveal>
      <svg width={1700} height={700} viewBox="0 0 1700 700">
        <Bar x={420} value={figures.repair.original} name="Original" show={grow(p, 0.41, 0.1)} tone={color.ink} />
        <Bar x={1020} value={figures.repair.retrained} name="Retrained on caption groups" show={grow(p, 0.34, 0.1)} tone={color.accent} />
      </svg>
      <Reveal at={0.62}>
        <Label>Difference 1.0 point, uncertainty range −4.1 to 8.0</Label>
      </Reveal>
    </Frame>
  );
};
