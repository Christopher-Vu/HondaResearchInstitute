"use client";

import { useEffect, useState } from "react";
import { usePresenterChannel, type PresenterMessage } from "./channel";
import { PRESENTER_CHANNEL } from "./Deck";
import { plannedSecondsBefore } from "./timeline";
import type { DeckPosition, Slide } from "./types";

function formatSeconds(total: number) {
  const sign = total < 0 ? "-" : "";
  const value = Math.abs(Math.round(total));
  return `${sign}${Math.floor(value / 60)}:${String(value % 60).padStart(2, "0")}`;
}

function useNow(intervalMs = 500) {
  const [now, setNow] = useState(0);
  useEffect(() => {
    const tick = () => setNow(Date.now());
    const first = window.setTimeout(tick, 0);
    const timer = window.setInterval(tick, intervalMs);
    return () => {
      window.clearTimeout(first);
      window.clearInterval(timer);
    };
  }, [intervalMs]);
  return now;
}

function paceLabel(elapsed: number, planned: number) {
  const drift = elapsed - planned;
  if (Math.abs(drift) < 10) return "On pace";
  return drift > 0 ? `Behind by ${formatSeconds(drift)}` : `Ahead by ${formatSeconds(-drift)}`;
}

/** The speaker's window: the line to say now, the next line, the clock, and pace against each slide's planned seconds. */
export function PresenterView({ slides }: { slides: readonly Slide[] }) {
  const [position, setPosition] = useState<DeckPosition>({ index: 0, step: 0 });
  const [startedAt, setStartedAt] = useState<number | null>(null);
  const now = useNow();
  const send = usePresenterChannel(PRESENTER_CHANNEL, (message: PresenterMessage) => {
    if (message.type !== "position") return;
    setPosition(message.position);
    setStartedAt(message.startedAt);
  });

  useEffect(() => {
    send({ type: "hello" });
  }, [send]);

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (["ArrowRight", " ", "PageDown"].includes(event.key)) send({ type: "next" });
      if (["ArrowLeft", "PageUp"].includes(event.key)) send({ type: "previous" });
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [send]);

  const slide = slides[position.index];
  const nextLine = slide.notes[position.step + 1] ?? slides[position.index + 1]?.notes[0] ?? "End of deck";
  const elapsed = startedAt ? (now - startedAt) / 1000 : 0;
  const planned = plannedSecondsBefore(position.index, slides.map((item) => item.seconds));
  const total = plannedSecondsBefore(slides.length, slides.map((item) => item.seconds));

  return (
    <main className="grid min-h-dvh grid-rows-[auto_1fr_auto] gap-8 bg-ink p-10 text-paper">
      <header className="flex items-baseline justify-between text-2xl tabular-nums">
        <span>
          Slide {position.index + 1} of {slides.length}, beat {position.step + 1} of {slide.notes.length}
        </span>
        <span>
          {formatSeconds(elapsed)} of {formatSeconds(total)}, {startedAt ? paceLabel(elapsed, planned) : "Starts on first click"}
        </span>
      </header>
      <p className="max-w-[40ch] text-5xl leading-tight text-balance">{slide.notes[position.step]}</p>
      <footer className="text-2xl text-paper/60">Next: {nextLine}</footer>
    </main>
  );
}
