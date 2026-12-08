import { interpolate } from "remotion";
import { color, type } from "../theme";
import { Body, Frame, Headline, Label, Reveal, useProgress } from "./parts";

export const Pile = () => {
  const p = useProgress();
  const count = Math.round(interpolate(p, [0.04, 0.3], [0, 837], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <Frame justify="flex-end">
      <Reveal at={0.04}>
        <Headline>
          <span style={{ fontVariantNumeric: "tabular-nums" }}>{count}</span> failed drives
        </Headline>
        <Label>One model, UniAD, on 1,198 simulated routes</Label>
      </Reveal>
    </Frame>
  );
};

export const Question = () => (
  <Frame>
    <Reveal at={0.05}>
      <Headline>Can they be sorted by cause without labels?</Headline>
    </Reveal>
  </Frame>
);

const Candidate = ({ at, until, name, what }: { at: number; until: number; name: string; what: string }) => (
  <Reveal at={at} until={until} style={{ position: "absolute", left: 140, bottom: 110 }}>
    <Headline>{name}</Headline>
    <Body tone={color.muted}>{what}</Body>
  </Reveal>
);

export const Candidates = () => (
  <Frame>
    <Candidate at={0.02} until={0.36} name="Behaviour" what="Speed, braking, distance to things" />
    <Candidate at={0.37} until={0.74} name="Activations" what="The network's internal numbers" />
    <Candidate at={0.75} until={1} name="Captions" what="A sentence describing the last camera frames" />
    <Reveal at={0.04} until={0.95} style={{ position: "absolute", right: 140, bottom: 118 }}>
      <Label tone={color.accent}>People in the road</Label>
    </Reveal>
  </Frame>
);

export const AnswerKey = () => (
  <Frame>
    <Reveal at={0.1}>
      <Headline>Fail2Drive drives one road twice</Headline>
    </Reveal>
    <Reveal at={0.3} style={{ position: "absolute", left: 560, top: 300 }}>
      <Label>As it is</Label>
    </Reveal>
    <Reveal at={0.3} style={{ position: "absolute", right: 520, top: 300 }}>
      <Label>One thing changed</Label>
    </Reveal>
    <Reveal at={0.72} style={{ position: "absolute", left: 140, bottom: 110 }}>
      <Body tone={color.accent}>Far more failures when changed means a known cause</Body>
    </Reveal>
  </Frame>
);

export const Sealed = () => (
  <Frame>
    <Reveal at={0.05}>
      <Body>About 200 versions tried, mostly on SimLingo</Body>
    </Reveal>
    <Reveal at={0.62}>
      <Body tone={color.accent}>Rules tagged before UniAD was opened</Body>
    </Reveal>
    <Reveal at={0.15} style={{ position: "absolute", left: 120, bottom: 150, width: 420, textAlign: "center" }}>
      <Label tone={color.ink}>SimLingo</Label>
    </Reveal>
    <Reveal at={0.2} style={{ position: "absolute", left: 750, bottom: 150, width: 420, textAlign: "center" }}>
      <Label tone={color.ink}>TransFuser++</Label>
    </Reveal>
    <Reveal at={0.25} style={{ position: "absolute", right: 120, bottom: 150, width: 420, textAlign: "center" }}>
      <Label tone={color.accent}>UniAD, sealed</Label>
    </Reveal>
  </Frame>
);

export const Vanished = () => {
  const p = useProgress();
  const late = p > 0.6;
  return (
    <Frame align="flex-end">
      <Reveal at={0.04}>
        <Label>People in the road, one activation view</Label>
        <div style={{ fontSize: 180, fontWeight: 700, color: late ? color.ink : color.accent, fontVariantNumeric: "tabular-nums", lineHeight: 1 }}>
          {late ? "0.07" : "0.42"}
        </div>
        <Body tone={color.muted}>{late ? "Final read, 16 failures" : "Interim read, 14 failures"}</Body>
      </Reveal>
    </Frame>
  );
};

export const Meaning = () => (
  <Frame justify="center">
    <Reveal at={0.42}>
      <div style={{ fontSize: 72, fontWeight: 700 }}>Test on a model nobody has looked at.</div>
    </Reveal>
    <Reveal at={0.66}>
      <div style={{ fontSize: 72, fontWeight: 700 }}>Draw the chance line beside the baseline.</div>
    </Reveal>
  </Frame>
);

const Lines = ({ items }: { items: { at: number; text: string }[] }) => (
  <Frame justify="center">
    {items.map(({ at, text }) => (
      <Reveal key={text} at={at}>
        <div style={{ fontSize: type.headline * 0.72, lineHeight: 1.2 }}>{text}</div>
      </Reveal>
    ))}
  </Frame>
);

export const Limits = () => (
  <Lines
    items={[
      { at: 0.08, text: "27 failing routes in two causes" },
      { at: 0.4, text: "42 intervals with no correction" },
      { at: 0.66, text: "One commercial language model" },
      { at: 0.86, text: "Simulation only" },
    ]}
  />
);

export const Next = () => (
  <Lines
    items={[
      { at: 0.06, text: "Fresh traffic seeds on SimLingo, starting" },
      { at: 0.55, text: "Retraining TransFuser++, partly driven" },
      { at: 0.75, text: "A check on normal driving" },
    ]}
  />
);

export const Close = () => (
  <Frame justify="flex-end">
    <Reveal at={0.8}>
      <Label>Every figure and its source: explainer/facts.md</Label>
    </Reveal>
  </Frame>
);
