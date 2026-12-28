"use client";

import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";

const REDUCED = "(prefers-reduced-motion: reduce)";
// A tab coming back from the background should not jump the clip to its end.
const LONGEST_FRAME_MS = 100;

function subscribeReduced(onChange: () => void) {
  const query = window.matchMedia(REDUCED);
  query.addEventListener("change", onChange);
  return () => query.removeEventListener("change", onChange);
}

export function useReducedMotion(): boolean {
  return useSyncExternalStore(subscribeReduced, () => window.matchMedia(REDUCED).matches, () => false);
}

function useOnScreen(ref: React.RefObject<Element | null>): boolean {
  const [onScreen, setOnScreen] = useState(false);
  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    const observer = new IntersectionObserver(([entry]) => setOnScreen(entry.isIntersecting), { threshold: 0.25 });
    observer.observe(element);
    return () => observer.disconnect();
  }, [ref]);
  return onScreen;
}

// Progress 0..1 over `duration` ms, held at 1 for `hold` ms, then looped. Runs only while the
// element is on screen; under reduced motion it is pinned to 1, the final frame.
export function useClip<T extends Element>(duration: number, hold: number) {
  const ref = useRef<T>(null);
  const reduced = useReducedMotion();
  const onScreen = useOnScreen(ref);
  const elapsed = useRef(0);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    if (!onScreen || reduced) return;
    let frame = 0;
    // The first frame's timestamp can lie before this effect ran, so time counts from that frame.
    let last: number | undefined;
    const tick = (now: number) => {
      elapsed.current += Math.min(now - (last ?? now), LONGEST_FRAME_MS);
      last = now;
      if (elapsed.current > duration + hold) elapsed.current = 0;
      setProgress(Math.min(1, elapsed.current / duration));
      frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [onScreen, reduced, duration, hold]);

  const replay = useCallback(() => {
    elapsed.current = 0;
    setProgress(0);
  }, []);

  return { ref, progress: reduced ? 1 : progress, replay, reduced };
}

export function useWidth<T extends Element>(fallback: number) {
  const ref = useRef<T>(null);
  const [width, setWidth] = useState(fallback);
  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    // A hidden or not-yet-laid-out element reports 0; keep the last real width so no chart draws negative sizes.
    const observer = new ResizeObserver(([entry]) => {
      const measured = Math.floor(entry.contentRect.width);
      if (measured > 0) setWidth(measured);
    });
    observer.observe(element);
    return () => observer.disconnect();
  }, []);
  return { ref, width };
}

export const easeOut = (t: number) => 1 - (1 - t) ** 3;

// Where a stage of `count` equal stages stands at overall progress t, from 0 to 1.
export function stage(t: number, index: number, count: number): number {
  return Math.min(1, Math.max(0, t * count - index));
}
