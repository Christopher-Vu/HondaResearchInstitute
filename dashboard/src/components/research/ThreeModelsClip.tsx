"use client";

import { Legend, MARK } from "@/components/Legend";
import { FINAL, formatInterval, LEAD_DOMAIN, LEAD_TICKS, methodName, tickLabel, toInterval, verdictOf, type Interval } from "@/lib/research";
import { Clip } from "./Clip";
import { VERDICT_MARK, VerdictLegend } from "./IntervalChart";
import { easeOut, stage, useWidth } from "./useClip";

type Shape = "circle" | "square" | "diamond";
type Model = { name: string; short: string; development: boolean; cells: Record<string, Interval> };

const SERIES: { id: string; shape: Shape; swatch: string }[] = [
  { id: "caption", shape: "circle", swatch: "rounded-full" },
  { id: "m23", shape: "square", swatch: "rounded-[1px]" },
  { id: "B7-pool", shape: "diamond", swatch: "rotate-45 scale-[0.8] rounded-[1px]" },
];

function finalCells(column: number): Record<string, Interval> {
  return Object.fromEntries(FINAL.finalTable.rows.map((row) => [row.id, toInterval(row.cells[column])]));
}

const MODELS: Model[] = [
  ...FINAL.devModels.columns.map((column, index) => ({
    name: column.model,
    short: column.model.replace("TransFuser", "TF"),
    development: true,
    cells: Object.fromEntries(FINAL.devModels.rows.map((row) => [row.id, toInterval(row.cells[index])])),
  })),
  { name: "UniAD", short: "UniAD", development: false, cells: finalCells(0) },
  { name: "Pooled", short: "Pooled", development: false, cells: finalCells(3) },
];

const HEIGHT = 300;
const TOP = 30;
const BOTTOM = 34;
const LEFT = 40;
const SIZE = 5;
const STEP_MS = 750;
// Below this group width "TransFuser++" runs into its neighbour, so the short name is used.
const NAME_FITS = 96;

function Mark({ shape, className }: { shape: Shape; className: string }) {
  if (shape === "circle") return <circle r={SIZE} className={className} />;
  if (shape === "square") return <rect x={-SIZE + 0.5} y={-SIZE + 0.5} width={2 * SIZE - 1} height={2 * SIZE - 1} rx={1} className={className} />;
  return <rect x={-SIZE + 1} y={-SIZE + 1} width={2 * SIZE - 2} height={2 * SIZE - 2} rx={1} transform="rotate(45)" className={className} />;
}

function Series({ interval, x, y, shape, reveal, label }: {
  interval: Interval;
  x: number;
  y: (value: number) => number;
  shape: Shape;
  reveal: number;
  label: string;
}) {
  const verdict = reveal < 1 ? "tie" : verdictOf(interval);
  const high = interval.lead + (interval.high - interval.lead) * reveal;
  const low = interval.lead + (interval.low - interval.lead) * reveal;
  return (
    <g opacity={reveal > 0 ? 1 : 0}>
      <title>{label}</title>
      <rect x={x - 1} y={y(high)} width={2} height={Math.max(0, y(low) - y(high))} className={VERDICT_MARK[verdict].line} />
      <g transform={`translate(${x} ${y(interval.lead)}) scale(${Math.min(1, reveal * 3)})`}>
        <circle r={SIZE + 2.5} className="fill-surface" />
        <Mark shape={shape} className={VERDICT_MARK[verdict].dot} />
      </g>
    </g>
  );
}

// Below this band width the long label runs into "Blind".
const DEVELOPMENT_LABEL_FITS = 170;

function Frame({ width, groupWidth, y }: { width: number; groupWidth: number; y: (value: number) => number }) {
  return (
    <g aria-hidden>
      <defs>
        <pattern id="development-hatch" width={6} height={6} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1={0} x2={0} y1={0} y2={6} className="stroke-hairline" strokeWidth={2} />
        </pattern>
      </defs>
      <rect x={LEFT} y={TOP - 4} width={2 * groupWidth} height={HEIGHT - TOP - BOTTOM + 8} fill="url(#development-hatch)" />
      <text x={LEFT + groupWidth} y={TOP - 12} textAnchor="middle" className="t-label fill-current">
        {2 * groupWidth < DEVELOPMENT_LABEL_FITS ? "Development" : "Used in development"}
      </text>
      <text x={LEFT + 2.5 * groupWidth} y={TOP - 12} textAnchor="middle" className="t-label fill-current">Blind</text>
      {LEAD_TICKS.map((tick) => (
        <g key={tick}>
          <line x1={LEFT} x2={width} y1={y(tick)} y2={y(tick)} className={tick === 0 ? "stroke-ink-3" : "stroke-hairline"} strokeDasharray={tick === 0 ? undefined : "2 4"} />
          <text x={LEFT - 6} y={y(tick) + 4} textAnchor="end" className="t-label t-data fill-current">
            {tickLabel(tick)}
          </text>
        </g>
      ))}
    </g>
  );
}

function Chart({ progress }: { progress: number }) {
  const { ref, width } = useWidth<HTMLDivElement>(360);
  const groupWidth = Math.max(0, width - LEFT) / MODELS.length;
  const [min, max] = LEAD_DOMAIN;
  const y = (value: number) => HEIGHT - BOTTOM - ((value - min) / (max - min)) * (HEIGHT - TOP - BOTTOM);
  return (
    <div ref={ref} className="w-full">
      <svg width={width} height={HEIGHT} role="group" aria-label="Lead over behaviour monitoring by model, primary units" className="block overflow-visible">
        <Frame width={width} groupWidth={groupWidth} y={y} />
        {MODELS.map((model, index) => {
          const center = LEFT + groupWidth * (index + 0.5);
          const reveal = easeOut(stage(progress, index, MODELS.length));
          return (
            <g key={model.name}>
              <text x={center} y={HEIGHT - 10} textAnchor="middle" className="t-label fill-current text-ink-2">{groupWidth < NAME_FITS ? model.short : model.name}</text>
              {SERIES.map((series, offset) => (
                <Series
                  key={series.id} interval={model.cells[series.id]} shape={series.shape} y={y} reveal={reveal}
                  x={center + (offset - 1) * Math.min(16, groupWidth * 0.24)}
                  label={`${methodName(series.id)} on ${model.name}: ${formatInterval(model.cells[series.id])}`}
                />
              ))}
            </g>
          );
        })}
      </svg>
    </div>
  );
}

export function ThreeModelsClip() {
  return (
    <Clip
      id="clip-models"
      title="Only the caption method ranks above behaviour on every model's test pool"
      duration={MODELS.length * STEP_MS}
      legend={
        <div className="space-y-2">
          <Legend items={SERIES.map((series) => ({ label: methodName(series.id), className: `${MARK.ring} ${series.swatch}` }))} />
          <VerdictLegend />
        </div>
      }
      caption={
        <>
          Lead over behaviour monitoring on primary units, with 95% intervals. SimLingo and TransFuser++ outcomes were read
          during development; UniAD is the blind read and Pooled combines all three.
        </>
      }
    >
      {(progress) => <Chart progress={progress} />}
    </Clip>
  );
}
