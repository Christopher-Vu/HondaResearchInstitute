"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { advancePosition, hashFromPosition, positionFromHash, retreatPosition } from "./timeline";
import type { DeckPosition } from "./types";

const FORWARD_KEYS = new Set(["ArrowRight", "ArrowDown", "PageDown", " ", "Enter"]);
const BACK_KEYS = new Set(["ArrowLeft", "ArrowUp", "PageUp", "Backspace"]);

type Navigation = { position: DeckPosition; direction: 1 | -1; startedAt: number | null };

export function useDeckNavigation(stepCounts: readonly number[]) {
  const [navigation, setNavigation] = useState<Navigation>({ position: { index: 0, step: 0 }, direction: 1, startedAt: null });
  const countsRef = useRef(stepCounts);
  useEffect(() => {
    countsRef.current = stepCounts;
  }, [stepCounts]);

  useEffect(() => {
    const followHash = () => {
      const target = positionFromHash(window.location.hash, countsRef.current);
      setNavigation((current) => (hashFromPosition(current.position) === hashFromPosition(target) ? current : { ...current, position: target }));
    };
    followHash();
    window.addEventListener("hashchange", followHash);
    return () => window.removeEventListener("hashchange", followHash);
  }, []);

  useEffect(() => {
    window.history.replaceState(null, "", hashFromPosition(navigation.position));
  }, [navigation.position]);

  const advance = useCallback(() => {
    setNavigation((current) => ({
      position: advancePosition(current.position, countsRef.current),
      direction: 1,
      startedAt: current.startedAt ?? Date.now(),
    }));
  }, []);

  const retreat = useCallback(() => {
    setNavigation((current) => ({ ...current, position: retreatPosition(current.position, countsRef.current), direction: -1 }));
  }, []);

  const goTo = useCallback((position: DeckPosition) => {
    setNavigation((current) => ({ ...current, position, direction: position.index >= current.position.index ? 1 : -1 }));
  }, []);

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      if (FORWARD_KEYS.has(event.key)) advance();
      else if (BACK_KEYS.has(event.key)) retreat();
      else if (event.key === "Home") goTo({ index: 0, step: 0 });
      else return;
      event.preventDefault();
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [advance, retreat, goTo]);

  return { ...navigation, advance, retreat, goTo };
}

export function useIdleCursor(delayMs = 1800) {
  const [idle, setIdle] = useState(false);
  useEffect(() => {
    let timer = window.setTimeout(() => setIdle(true), delayMs);
    function wake() {
      setIdle(false);
      window.clearTimeout(timer);
      timer = window.setTimeout(() => setIdle(true), delayMs);
    }
    window.addEventListener("pointermove", wake);
    return () => {
      window.clearTimeout(timer);
      window.removeEventListener("pointermove", wake);
    };
  }, [delayMs]);
  return idle;
}

export function useShortcut(key: string, action: () => void) {
  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key.toLowerCase() !== key || event.metaKey || event.ctrlKey) return;
      event.preventDefault();
      action();
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [key, action]);
}
