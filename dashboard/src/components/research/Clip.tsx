"use client";

import { ArrowCounterClockwise } from "@phosphor-icons/react";
import type { ReactNode } from "react";
import { useClip } from "./useClip";

// One looping comparison: a title that states the finding, a replay control, the picture, and a
// caption. The picture is drawn from `progress`, so the final frame is simply progress 1.
export function Clip({ id, title, duration, hold = 4000, caption, legend, children }: {
  id: string;
  title: string;
  duration: number;
  hold?: number;
  caption: ReactNode;
  legend?: ReactNode;
  children: (progress: number) => ReactNode;
}) {
  const { ref, progress, replay, reduced } = useClip<HTMLElement>(duration, hold);
  return (
    <figure ref={ref} aria-labelledby={id} data-clip={id} data-done={progress === 1 || undefined} className="flex min-w-0 flex-col rounded-xl bg-surface p-4 shadow-[0_0_0_1px_var(--hairline)] sm:p-5">
      <div className="flex items-start justify-between gap-3">
        <h3 id={id} className="t-heading text-balance">{title}</h3>
        {!reduced && (
          <button
            type="button" onClick={replay}
            className="-mr-1.5 -mt-0.5 flex shrink-0 items-center gap-1.5 rounded-full px-2.5 py-1.5 text-sm font-medium text-ink-2 transition-colors duration-150 hover:bg-track hover:text-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
          >
            <ArrowCounterClockwise size={16} aria-hidden />
            Replay
          </button>
        )}
      </div>
      {legend && <div className="mt-3">{legend}</div>}
      <div className="mt-4">{children(progress)}</div>
      <figcaption className="t-label mt-auto pt-4">{caption}</figcaption>
    </figure>
  );
}
