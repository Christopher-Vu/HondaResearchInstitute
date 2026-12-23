import { Audio } from "@remotion/media";
import type { FC } from "react";
import { AbsoluteFill, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Blame, Both, Fix, Flip, Proof, Three } from "./scenes/Charts";
import { Grid } from "./scenes/Grid";
import { Latent } from "./scenes/Latent";
import { Layer, Sae } from "./scenes/Network";
import { Close, Edge, Montage, Recall } from "./scenes/News";
import { Plant, Question } from "./scenes/Story";
import type { SceneId } from "./script";
import { Subtitles } from "./Subtitles";
import { color } from "./theme";
import { SLOTS, VOICE_LEAD } from "./timeline";

const SCENE: Record<SceneId, FC> = {
  recall: Recall,
  montage: Montage,
  edge: Edge,
  question: Question,
  grid: Grid,
  plant: Plant,
  layer: Layer,
  sae: Sae,
  latent: Latent,
  proof: Proof,
  blame: Blame,
  three: Three,
  flip: Flip,
  both: Both,
  fix: Fix,
  close: Close,
};

const Fade = ({ length, last, children }: { length: number; last: boolean; children: React.ReactNode }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 10, length - 8, length], [0, 1, 1, last ? 1 : 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ opacity }}>{children}</AbsoluteFill>;
};

export const Main = () => (
  <AbsoluteFill style={{ backgroundColor: color.blue }}>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, transparent 55%, ${color.deep} 100%)` }} />
    {SLOTS.map((slot) => {
      const Scene = SCENE[slot.id];
      return (
        <Sequence key={slot.id} from={slot.from} durationInFrames={slot.length} name={slot.id}>
          <Fade length={slot.length} last={slot === SLOTS[SLOTS.length - 1]}>
            <Scene />
          </Fade>
          <Sequence from={VOICE_LEAD} layout="none">
            <Audio src={staticFile(`voice/${slot.id}.mp3`)} />
          </Sequence>
        </Sequence>
      );
    })}
    <Subtitles />
  </AbsoluteFill>
);
