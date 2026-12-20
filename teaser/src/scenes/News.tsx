import { Video } from "@remotion/media";
import { AbsoluteFill, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { color, fontFamily, type } from "../theme";
import { cue, mix, move, rise } from "../timeline";

type Card = { clip: string; at: number; credit: string; x: number; y: number; tilt: number; width: number };

// One news clip as a print on the desk: it lands, then sinks back as the next one lands on top.
const ClipCard = ({ card, next }: { card: Card; next: number | null }) => {
  const frame = useCurrentFrame();
  const land = rise(frame, card.at, 16);
  const sink = next === null ? 0 : move(frame, next, 20);
  const push = interpolate(frame, [card.at, card.at + 150], [1, 1.04]);
  if (frame < card.at - 1) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: card.x,
        top: card.y,
        width: card.width,
        aspectRatio: "16 / 9",
        translate: `${mix(240, 0, land)}px ${mix(60, 0, land)}px`,
        rotate: `${mix(card.tilt + 6, card.tilt, land)}deg`,
        scale: String(mix(1, 0.9, sink)),
        opacity: land * mix(1, 0.45, sink),
        boxShadow: "0 30px 80px rgba(0, 8, 30, 0.55)",
        overflow: "hidden",
        background: "#000",
      }}
    >
      <Sequence from={card.at} layout="none">
        <Video src={staticFile(`news/${card.clip}.mp4`)} volume={0.12} style={{ width: "100%", height: "100%", objectFit: "cover", scale: String(push) }} />
      </Sequence>
      <div style={{ position: "absolute", left: 18, top: 16, fontFamily, fontWeight: 600, fontSize: 22, color: color.white, background: "rgba(0, 38, 118, 0.85)", padding: "4px 10px", borderRadius: 4 }}>
        {card.credit}
      </div>
    </div>
  );
};

const Desk = ({ cards }: { cards: Card[] }) => (
  <AbsoluteFill>
    {cards.map((card, i) => (
      <ClipCard key={card.clip} card={card} next={cards[i + 1]?.at ?? null} />
    ))}
  </AbsoluteFill>
);

export const Recall = () => (
  <Desk
    cards={[
      { clip: "bus1", at: 0, credit: "CBS News Chicago", x: 170, y: 70, tilt: -1.5, width: 1580 },
      { clip: "bus2", at: cue("recall", "passed"), credit: "CBS News Chicago", x: 420, y: 150, tilt: 2, width: 1180 },
    ]}
  />
);

export const Montage = () => (
  <Desk
    cards={[
      { clip: "bus3", at: 0, credit: "CBS News Chicago", x: 160, y: 90, tilt: -2, width: 1100 },
      { clip: "flood", at: cue("montage", "floods") - 4, credit: "CBS News Atlanta", x: 640, y: 60, tilt: 2.5, width: 1100 },
      { clip: "closure", at: cue("montage", "closed") - 4, credit: "9News", x: 260, y: 200, tilt: -1, width: 1100 },
      { clip: "honk", at: cue("montage", "robotaxis") - 4, credit: "USA Today", x: 560, y: 120, tilt: 1.5, width: 1180 },
    ]}
  />
);

// The clips multiply into a wall too large to read: the cases nobody can list.
export const Edge = () => {
  const frame = useCurrentFrame();
  const out = move(frame, 0, 90);
  const title = rise(frame, cue("edge", "edge"), 20);
  const cols = 9;
  const tiles = Array.from({ length: cols * 7 }, (_, i) => i);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, scale: String(mix(1.9, 0.82, out)), display: "grid", gridTemplateColumns: `repeat(${cols}, 1fr)`, gap: 10, padding: 10, alignContent: "center", opacity: mix(1, 0.32, title) }}>
        {tiles.map((i) => (
          <Img key={i} src={staticFile(`stills/${String((i * 5) % 21).padStart(2, "0")}.jpg`)} style={{ width: "100%", aspectRatio: "16 / 9", objectFit: "cover", opacity: interpolate(frame, [i % 17, (i % 17) + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }} />
        ))}
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ fontFamily, fontWeight: 800, fontSize: type.hero * 1.3, color: color.white, opacity: title, translate: `0 ${mix(30, 0, title)}px` }}>Edge cases</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Close = () => {
  const frame = useCurrentFrame();
  const end = cue("close", "road") + 24;
  const card = rise(frame, end, 30);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: 1 - card }}>
        <Desk cards={[{ clip: "bus1", at: 0, credit: "CBS News Chicago", x: 170, y: 70, tilt: -1.5, width: 1580 }]} />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", gap: 28, opacity: card }}>
        <div style={{ fontFamily, fontWeight: 800, fontSize: type.headline, color: color.white, textAlign: "center", lineHeight: 1.1 }}>
          Unsupervised failure-axis discovery
        </div>
        <div style={{ fontFamily, fontWeight: 600, fontSize: type.label, color: color.gold, translate: `0 ${mix(16, 0, rise(frame, end + 20, 24))}px`, opacity: rise(frame, end + 20, 24) }}>
          Read the study below
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

