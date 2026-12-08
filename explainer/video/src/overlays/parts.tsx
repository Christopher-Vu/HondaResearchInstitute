import type { CSSProperties, ReactNode } from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { color, fontFamily, type } from "../theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.16, 1, 0.3, 1);

// Fades in at `at` (0..1 of the scene) and out at the scene's end.
export const useReveal = (at: number, until = 1) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const start = at * durationInFrames;
  const end = until * durationInFrames;
  const fadeIn = interpolate(frame, [start, start + 18], [0, 1], { ...clamp, easing: ease });
  const fadeOut = interpolate(frame, [end - 16, end], [1, 0], clamp);
  return { opacity: Math.min(fadeIn, fadeOut), lift: (1 - fadeIn) * 24 };
};

export const Reveal = ({ at = 0, until = 1, children, style }: { at?: number; until?: number; children: ReactNode; style?: CSSProperties }) => {
  const { opacity, lift } = useReveal(at, until);
  return <div style={{ opacity, translate: `0px ${lift}px`, ...style }}>{children}</div>;
};

export const Frame = ({ children, align = "flex-start", justify = "flex-start" }: { children: ReactNode; align?: CSSProperties["alignItems"]; justify?: CSSProperties["justifyContent"] }) => (
  <AbsoluteFill style={{ padding: "110px 140px", display: "flex", flexDirection: "column", alignItems: align, justifyContent: justify, gap: 28, fontFamily, color: color.ink }}>
    {children}
  </AbsoluteFill>
);

export const Headline = ({ children }: { children: ReactNode }) => (
  <div style={{ fontSize: type.headline, fontWeight: 700, lineHeight: 1.08, maxWidth: 1500 }}>{children}</div>
);

export const Body = ({ children, tone = color.ink }: { children: ReactNode; tone?: string }) => (
  <div style={{ fontSize: type.body, lineHeight: 1.25, color: tone, maxWidth: 1400 }}>{children}</div>
);

export const Label = ({ children, tone = color.muted }: { children: ReactNode; tone?: string }) => (
  <div style={{ fontSize: type.label, lineHeight: 1.2, color: tone }}>{children}</div>
);

export const useProgress = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return frame / durationInFrames;
};

export const grow = (progress: number, at: number, span = 0.08) =>
  interpolate(progress, [at, at + span], [0, 1], { ...clamp, easing: ease });
