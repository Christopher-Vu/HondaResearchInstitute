"use client";

import { Legend, MARK } from "@/components/Legend";
import { formatInterval, LEAD_DOMAIN, LEAD_TICKS, signedLead, tickLabel, verdictOf, type IntervalRow, type Verdict } from "@/lib/research";
import { useWidth } from "./useClip";

// Verdict marks, shared by every lead chart: filled when the 95% interval clears zero (accent
// ahead, ink behind), hollow when it crosses zero.
export const VERDICT_MARK: Record<Verdict, { dot: string; line: string }> = {
  ahead: { dot: "fill-accent", line: "fill-accent" },
  behind: { dot: "fill-ink", line: "fill-ink" },
  tie: { dot: "fill-surface stroke-ink-3 [stroke-width:1.5]", line: "fill-ink-3" },
};

export function VerdictLegend() {
  return (
    <Legend
      items={[
        { label: "Ahead: interval above 0", className: `${MARK.accent} rounded-full` },
        { label: "Behind: interval below 0", className: `${MARK.ink} rounded-full` },
        { label: "Tie: interval crosses 0", className: `${MARK.ring} rounded-full` },
      ]}
    />
  );
}

const ROW_HEIGHT = 44;
const LABEL_BASELINE = 15;
const TRACK_Y = 30;
const AXIS_HEIGHT = 40;
const DOT_RADIUS = 5;

export function leadScale(width: number, pad = DOT_RADIUS + 2) {
  const [min, max] = LEAD_DOMAIN;
  return (value: number) => pad + ((value - min) / (max - min)) * (width - 2 * pad);
}

// Grows the interval out from the dot as `reveal` goes 0 -> 1.
function revealed(row: IntervalRow, reveal: number) {
  return {
    low: row.lead + (row.low - row.lead) * reveal,
    high: row.lead + (row.high - row.lead) * reveal,
  };
}

function Row({ row, index, x, reveal, active, animated, onActivate }: {
  row: IntervalRow;
  index: number;
  x: (value: number) => number;
  reveal: number;
  active: boolean;
  animated: boolean;
  onActivate?: (id: string) => void;
}) {
  const { low, high } = revealed(row, reveal);
  // A row's verdict shows only once its interval has finished drawing.
  const verdict: Verdict = reveal < 1 ? "tie" : verdictOf(row);
  const motion = animated ? "" : "transition-transform duration-500 ease-out-quint motion-reduce:transition-none";
  return (
    <g
      transform={`translate(0 ${index * ROW_HEIGHT})`}
      opacity={reveal > 0 ? 1 : 0}
      tabIndex={onActivate ? 0 : undefined}
      role={onActivate ? "button" : undefined}
      aria-label={`${row.name}: ${formatInterval(row)}`}
      onPointerEnter={() => onActivate?.(row.id)}
      onFocus={() => onActivate?.(row.id)}
      className="outline-none [&:focus-visible>rect:first-of-type]:fill-ink/6"
    >
      <title>{`${row.name} (${row.id}): ${formatInterval(row)}`}</title>
      <rect width="100%" height={ROW_HEIGHT} rx={6} className={active ? "fill-ink/6" : "fill-transparent"} />
      <text x={2} y={LABEL_BASELINE} className={`t-label svg-halo fill-current ${active ? "text-ink" : "text-ink-2"}`}>{row.name}</text>
      <text x="100%" dx={-2} y={LABEL_BASELINE} textAnchor="end" className="t-label t-data svg-halo fill-current font-semibold text-ink">
        {signedLead(row.lead)}
      </text>
      <rect
        y={TRACK_Y - 1} width={1} height={2} className={`${VERDICT_MARK[verdict].line} ${motion}`}
        style={{ transform: `translateX(${x(low)}px) scaleX(${Math.max(0, x(high) - x(low))})`, transformBox: "view-box", transformOrigin: "0 0" }}
      />
      <g className={motion} style={{ transform: `translate(${x(row.lead)}px, ${TRACK_Y}px)` }}>
        <circle r={DOT_RADIUS + 2} className="fill-surface" />
        <circle r={DOT_RADIUS * Math.min(1, reveal * 3)} className={VERDICT_MARK[verdict].dot} />
      </g>
    </g>
  );
}

function Axis({ x, top, height }: { x: (value: number) => number; top: number; height: number }) {
  return (
    <g aria-hidden>
      {LEAD_TICKS.map((tick) => (
        <line key={tick} x1={x(tick)} x2={x(tick)} y1={0} y2={top} className={tick === 0 ? "stroke-ink-3" : "stroke-hairline"} strokeDasharray={tick === 0 ? undefined : "2 4"} />
      ))}
      {LEAD_TICKS.map((tick) => (
        <text key={tick} x={x(tick)} y={top + 18} textAnchor="middle" className="t-label t-data fill-current">
          {tickLabel(tick)}
        </text>
      ))}
      <text x={x(0)} y={top + height - 1} textAnchor="middle" className="t-label fill-current">behaviour monitoring</text>
    </g>
  );
}

// Rows of dots with 95% intervals around a zero line, where zero is behaviour monitoring.
export function IntervalChart({ rows, reveal = () => 1, activeId, onActivate, animated = false, label }: {
  rows: IntervalRow[];
  reveal?: (index: number) => number;
  activeId?: string;
  onActivate?: (id: string) => void;
  animated?: boolean;
  label: string;
}) {
  const { ref, width } = useWidth<HTMLDivElement>(360);
  const x = leadScale(width);
  const plotHeight = rows.length * ROW_HEIGHT;
  return (
    <div ref={ref} className="w-full">
      <svg width={width} height={plotHeight + AXIS_HEIGHT + 14} role="group" aria-label={label} className="block overflow-visible">
        <Axis x={x} top={plotHeight} height={AXIS_HEIGHT + 14} />
        {rows.map((row, index) => (
          <Row
            key={row.id} row={row} index={index} x={x} reveal={reveal(index)}
            active={row.id === activeId} animated={animated} onActivate={onActivate}
          />
        ))}
      </svg>
    </div>
  );
}
