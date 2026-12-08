import type { DeckPosition } from "./types";

export function advancePosition(position: DeckPosition, stepCounts: readonly number[]): DeckPosition {
  const lastStep = stepCounts[position.index] - 1;
  if (position.step < lastStep) return { ...position, step: position.step + 1 };
  if (position.index < stepCounts.length - 1) return { index: position.index + 1, step: 0 };
  return position;
}

export function retreatPosition(position: DeckPosition, stepCounts: readonly number[]): DeckPosition {
  if (position.step > 0) return { ...position, step: position.step - 1 };
  if (position.index > 0) return { index: position.index - 1, step: stepCounts[position.index - 1] - 1 };
  return position;
}

export function clampPosition(position: DeckPosition, stepCounts: readonly number[]): DeckPosition {
  const index = Math.min(Math.max(position.index, 0), stepCounts.length - 1);
  const step = Math.min(Math.max(position.step, 0), stepCounts[index] - 1);
  return { index, step };
}

export function positionFromHash(hash: string, stepCounts: readonly number[]): DeckPosition {
  const [slide, step] = hash.replace(/^#\/?/, "").split("/").map(Number);
  if (!Number.isFinite(slide)) return { index: 0, step: 0 };
  return clampPosition({ index: slide - 1, step: Number.isFinite(step) ? step : 0 }, stepCounts);
}

export function hashFromPosition({ index, step }: DeckPosition): string {
  return `#/${index + 1}/${step}`;
}

export function plannedSecondsBefore(index: number, seconds: readonly number[]): number {
  return seconds.slice(0, index).reduce((total, value) => total + value, 0);
}
