"use client";

import { motion } from "motion/react";
import { facts } from "./facts";

// Literal class names so Tailwind generates them.
const FILL = { accent: "fill-accent", ink: "fill-ink", muted: "fill-muted" } as const;
const STROKE = { accent: "stroke-accent", ink: "stroke-ink", muted: "stroke-muted" } as const;
type Tone = keyof typeof FILL;

const X0 = 760;
const XW = 960;
const xOf = (v: number) => X0 + ((v + 0.05) / 0.22) * XW;

export function IntervalChart({ show }: { show: boolean }) {
  const rows = facts.sealedResult.rows;
  return (
    <svg viewBox="0 0 1920 760" className="h-[620px] w-full" role="img" aria-label="Score minus behaviour on the sealed model, with 95% intervals">
      <line x1={xOf(0)} x2={xOf(0)} y1={40} y2={660} className="stroke-muted" strokeWidth={2} strokeDasharray="8 10" />
      <text x={xOf(0)} y={720} textAnchor="middle" className="fill-muted deck-source">Behaviour</text>
      <text x={xOf(0.1)} y={720} textAnchor="middle" className="fill-muted deck-source">+0.1</text>
      {rows.map((row, k) => {
        const lead = "lead" in row && row.lead;
        const tone: Tone = lead ? "accent" : "ink";
        return (
          <motion.g key={row.name} initial={false} animate={{ opacity: lead || show ? 1 : 0 }} transition={{ duration: 0.6, delay: k * 0.12 }}>
            <text x={X0 - 40} y={110 + k * 120} textAnchor="end" className={`${FILL[tone]} deck-body`}>{row.name}</text>
            <line x1={xOf(row.lo)} x2={xOf(row.hi)} y1={98 + k * 120} y2={98 + k * 120} className={STROKE[tone]} strokeWidth={7} strokeLinecap="round" />
            <circle cx={xOf(row.mid)} cy={98 + k * 120} r={14} className={FILL[tone]} />
          </motion.g>
        );
      })}
    </svg>
  );
}

const LX = 520;
const RX = 1260;
const yOf = (v: number) => 660 - (v / 3) * 600;

const labelPositions = (values: number[]) => {
  const order = values.map((v, i) => ({ y: yOf(v), i })).sort((a, b) => a.y - b.y);
  for (let k = 1; k < order.length; k++) order[k].y = Math.max(order[k].y, order[k - 1].y + 50);
  const out: number[] = [];
  order.forEach(({ y, i }) => (out[i] = y));
  return out;
};

export function SlopeChart({ across }: { across: boolean }) {
  const rows = facts.chance.rows;
  const labels = labelPositions(rows.map((r) => r.b));
  const t = across ? 1 : 0;
  return (
    <svg viewBox="0 0 1920 760" className="h-[540px] w-full" role="img" aria-label="Score divided by random groups, SimLingo to UniAD">
      <line x1={LX - 60} x2={RX + 60} y1={yOf(1)} y2={yOf(1)} className="stroke-muted" strokeWidth={2} strokeDasharray="8 10" />
      <text x={LX - 80} y={yOf(1) + 10} textAnchor="end" className="fill-muted deck-source">Random groups</text>
      <text x={LX} y={740} textAnchor="middle" className="fill-ink deck-body">SimLingo, searched</text>
      <text x={RX} y={740} textAnchor="middle" className="fill-accent deck-body" opacity={t}>UniAD, sealed</text>
      {rows.map((row, k) => {
        const tone: Tone = "finalist" in row && row.finalist ? "accent" : row.name === "Behaviour" ? "muted" : "ink";
        const end = { x: LX + (RX - LX) * t, y: yOf(row.a + (row.b - row.a) * t) };
        return (
          <g key={row.name}>
            <motion.line x1={LX} y1={yOf(row.a)} initial={false} animate={{ x2: end.x, y2: end.y }} transition={{ duration: 1.2 }} className={STROKE[tone]} strokeWidth={5} />
            <circle cx={LX} cy={yOf(row.a)} r={11} className={FILL[tone]} />
            <motion.circle r={11} initial={false} animate={{ cx: end.x, cy: end.y }} transition={{ duration: 1.2 }} className={FILL[tone]} />
            <motion.text x={RX + 40} y={labels[k] + 12} initial={false} animate={{ opacity: t }} transition={{ delay: 0.9 }} className={`${FILL[tone]} deck-source`} style={{ fontSize: 32 }}>
              {row.name} {row.b.toFixed(2)}×
            </motion.text>
          </g>
        );
      })}
    </svg>
  );
}

export function RepairBars() {
  const { original, retrained } = facts.repair;
  const bar = (x: number, value: number, name: string, tone: Tone) => (
    <g>
      <rect x={x} y={660 - value * 5.6} width={300} height={value * 5.6} className={FILL[tone]} />
      <text x={x + 150} y={630 - value * 5.6} textAnchor="middle" className={`${FILL[tone]} deck-body`}>{value.toFixed(1)}%</text>
      <text x={x + 150} y={720} textAnchor="middle" className="fill-ink deck-body">{name}</text>
    </g>
  );
  return (
    <svg viewBox="0 0 1920 760" className="h-[620px] w-full" role="img" aria-label={`Failure rate ${original}% before and ${retrained}% after retraining`}>
      {bar(480, original, "Original", "ink")}
      {bar(1140, retrained, "Retrained on caption groups", "accent")}
    </svg>
  );
}
