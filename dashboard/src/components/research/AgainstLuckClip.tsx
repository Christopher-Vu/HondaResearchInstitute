"use client";

import { useId } from "react";
import { Legend } from "@/components/Legend";
import { FINAL, methodName } from "@/lib/research";
import { Clip } from "./Clip";
import { easeOut, useWidth } from "./useClip";

const PER_THOUSAND = 1000;
const ROWS = 10;
const COLUMNS = PER_THOUSAND / ROWS;
const LABEL_HEIGHT = 22;
const GAP = 14;
const { bar, draws, rows: methods, captionPedestrians } = FINAL.chance;

function perThousand(share: number): string {
  const value = share * PER_THOUSAND;
  return value < 20 ? value.toFixed(2) : Math.round(value).toString();
}

// 1,000 dots filled column by column, top to bottom, so a fractional count fills part of a dot.
function Strip({ count, cell, top, ids }: { count: number; cell: number; top: number; ids: { empty: string; filled: string } }) {
  const whole = Math.floor(count / ROWS);
  const rest = count - whole * ROWS;
  return (
    <g transform={`translate(0 ${top})`}>
      <rect width={COLUMNS * cell} height={ROWS * cell} fill={`url(#${ids.empty})`} />
      <rect width={whole * cell} height={ROWS * cell} fill={`url(#${ids.filled})`} />
      <rect x={whole * cell} width={cell} height={rest * cell} fill={`url(#${ids.filled})`} />
      <rect
        x={-1.5} y={-1.5} width={cell + 3} height={bar * PER_THOUSAND * cell + 3} rx={2}
        className="fill-none stroke-accent" strokeWidth={1.5}
      />
    </g>
  );
}

function Arrays({ progress }: { progress: number }) {
  const { ref, width } = useWidth<HTMLDivElement>(360);
  const id = useId().replace(/[^\w-]/g, "");
  const ids = { empty: `${id}-empty`, filled: `${id}-filled` };
  const cell = width / COLUMNS;
  const block = LABEL_HEIGHT + ROWS * cell + GAP;
  const fill = easeOut(progress);
  return (
    <div ref={ref} className="w-full">
      <svg width={width} height={methods.length * block} role="group" aria-label="Random groupings out of 1,000 that reach each method's UniAD score" className="block overflow-visible">
        <defs>
          <pattern id={ids.empty} width={cell} height={cell} patternUnits="userSpaceOnUse">
            <circle cx={cell / 2} cy={cell / 2} r={cell * 0.34} className="fill-track" />
          </pattern>
          <pattern id={ids.filled} width={cell} height={cell} patternUnits="userSpaceOnUse">
            <circle cx={cell / 2} cy={cell / 2} r={cell * 0.38} className="fill-ink-2" />
          </pattern>
        </defs>
        {methods.map((method, index) => (
          <g key={method.id} transform={`translate(0 ${index * block})`}>
            <title>{`${methodName(method.id)} (${method.id}), UniAD score ${method.score}: ${perThousand(method.share)} of 1,000 random groupings reach it`}</title>
            <text x={0} y={15} className="t-label fill-current text-ink-2">{methodName(method.id)}</text>
            <text x={width} y={15} textAnchor="end" className="t-label t-data fill-current font-semibold text-ink">
              {perThousand(method.share * fill)}
            </text>
            <Strip count={method.share * PER_THOUSAND * fill} cell={cell} top={LABEL_HEIGHT} ids={ids} />
          </g>
        ))}
      </svg>
    </div>
  );
}

export function AgainstLuckClip() {
  return (
    <Clip
      id="clip-luck"
      title="No method clearly beats random groups on UniAD"
      duration={2600}
      legend={
        <Legend
          items={[
            { label: "Random grouping that reaches the score", className: "rounded-full bg-ink-2" },
            { label: `Bar: ${bar * PER_THOUSAND} in 1,000 (${(bar * 100).toFixed(2)}%)`, className: "rounded-[3px] shadow-[inset_0_0_0_1.5px_var(--accent)]" },
          ]}
        />
      }
      caption={
        <>
          Added after the results were in, so this check is post hoc. Each strip is 1,000 random groupings of UniAD&apos;s failing
          routes (the share is from {draws.toLocaleString("en-US")} draws). Two scores sit at the bar: the caption method and the
          query-token view. On the pedestrians-on-road gap alone, only rounding decides for the caption method: {perThousand(captionPedestrians.shareAtScore)} in
          1,000 reach its rounded score of {captionPedestrians.score.toFixed(2)}, and {perThousand(captionPedestrians.share)} reach {(captionPedestrians.score - captionPedestrians.rounding).toFixed(3)}, the lowest
          value that rounds to it.
          None is clearly past the bar. Behaviour monitoring scores no better than random groups.
        </>
      }
    >
      {(progress) => <Arrays progress={progress} />}
    </Clip>
  );
}
