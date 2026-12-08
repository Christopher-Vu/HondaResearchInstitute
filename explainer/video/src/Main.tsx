import { Audio } from "@remotion/media";
import type { FC } from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import { Chance, Overlap, Repair, Result } from "./overlays/Charts";
import { AnswerKey, Candidates, Close, Limits, Meaning, Next, Pile, Question, Sealed, Vanished } from "./overlays/TextScenes";
import type { SceneId } from "./script";
import { color } from "./theme";
import { Stage } from "./three/Stage";
import { SLOTS, voiceStart } from "./timeline";

const OVERLAYS: Record<SceneId, FC> = {
  pile: Pile,
  question: Question,
  candidates: Candidates,
  answerKey: AnswerKey,
  overlap: Overlap,
  sealed: Sealed,
  result: Result,
  vanished: Vanished,
  chance: Chance,
  repair: Repair,
  meaning: Meaning,
  limits: Limits,
  next: Next,
  close: Close,
};

// `clean` renders only the 3D scene, for the deck's background stills.
export const Main = ({ clean }: { clean: boolean }) => (
  <AbsoluteFill style={{ backgroundColor: color.background }}>
    <Stage />
    {!clean && SLOTS.map((slot) => {
      const Overlay = OVERLAYS[slot.id];
      return (
        <Sequence key={slot.id} from={slot.from} durationInFrames={slot.length} name={slot.id}>
          <Overlay />
          <Sequence from={voiceStart(slot)} layout="none">
            <Audio src={staticFile(`voiceover/${slot.id}.mp3`)} />
          </Sequence>
        </Sequence>
      );
    })}
  </AbsoluteFill>
);
