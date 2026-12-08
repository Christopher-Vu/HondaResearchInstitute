import type { ComponentType } from "react";

export type BeatProps = {
  step: number;
  direction: 1 | -1;
  printing: boolean;
};

export type Slide = {
  id: string;
  /** One spoken line per beat. The slide has exactly this many clicker presses. */
  notes: readonly string[];
  /** Planned seconds on this slide, used by the presenter pace clock. */
  seconds: number;
  Content: ComponentType<BeatProps>;
};

export type DeckPosition = { index: number; step: number };
