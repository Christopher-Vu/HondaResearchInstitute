import { Video } from "@remotion/media";
import { AbsoluteFill, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { color, fontFamily, type } from "../theme";
import { cue, mix, move, rise } from "../timeline";

type Shot = { clip: string; at: number; credit: string; from: "left" | "right" };

// One news clip filling the frame. It slams in over the last one, which falls back into the dark.
const NewsShot = ({ shot, next }: { shot: Shot; next: number | null }) => {
  const frame = useCurrentFrame();
  const land = rise(frame, shot.at, 12);
  const sink = next === null ? 0 : move(frame, next, 14);
  const drift = interpolate(frame, [shot.at, shot.at + 180], [1.06, 1.0], { extrapolateRight: "clamp" });
  const side = shot.from === "left" ? -1 : 1;
  if (frame < shot.at - 1 || sink >= 1) return null;
  return (
    <AbsoluteFill
      style={{
        translate: `${mix(side * 420, 0, land)}px 0`,
        rotate: `${mix(side * 4, 0, land)}deg`,
        scale: String(mix(1, 0.9, sink)),
        opacity: Math.min(1, land * 1.6) * mix(1, 0.35, sink),
        boxShadow: "0 40px 120px rgba(0, 8, 30, 0.6)",
        overflow: "hidden",
        background: "#000",
      }}
    >
      <Sequence from={shot.at} layout="none">
        <Video src={staticFile(`news/${shot.clip}.mp4`)} volume={0.12} objectFit="cover" style={{ width: "100%", height: "100%", scale: String(drift) }} />
      </Sequence>
      <div style={{ position: "absolute", left: 40, top: 36, fontFamily, fontWeight: 600, fontSize: 26, color: color.white, background: "rgba(0, 38, 118, 0.88)", padding: "6px 14px", borderRadius: 4 }}>
        {shot.credit}
      </div>
    </AbsoluteFill>
  );
};

const Reel = ({ shots }: { shots: Shot[] }) => (
  <AbsoluteFill>
    {shots.map((shot, i) => (
      <NewsShot key={`${shot.clip}-${shot.at}`} shot={shot} next={shots[i + 1]?.at ?? null} />
    ))}
  </AbsoluteFill>
);

export const Recall = () => (
  <Reel
    shots={[
      { clip: "bus1", at: 0, credit: "CBS News Chicago", from: "right" },
      { clip: "bus2", at: cue("recall", "passed"), credit: "CBS News Chicago", from: "left" },
    ]}
  />
);

export const Montage = () => (
  <Reel
    shots={[
      { clip: "bus3", at: 0, credit: "CBS News Chicago", from: "right" },
      { clip: "flood", at: cue("montage", "floods") - 3, credit: "CBS News Atlanta", from: "left" },
      { clip: "closure", at: cue("montage", "closed") - 3, credit: "9News", from: "right" },
      { clip: "honk", at: cue("montage", "robotaxis") - 3, credit: "USA Today", from: "left" },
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
      <div style={{ position: "absolute", inset: 0, scale: String(mix(2.4, 1.02, out)), display: "grid", gridTemplateColumns: `repeat(${cols}, 1fr)`, gap: 8, alignContent: "center", opacity: mix(1, 0.3, title) }}>
        {tiles.map((i) => (
          <Img key={i} src={staticFile(`stills/${String((i * 5) % 21).padStart(2, "0")}.jpg`)} style={{ width: "100%", aspectRatio: "16 / 9", objectFit: "cover", opacity: interpolate(frame, [i % 17, (i % 17) + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }} />
        ))}
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ fontFamily, fontWeight: 800, fontSize: type.hero * 1.5, color: color.white, opacity: title, translate: `0 ${mix(30, 0, title)}px` }}>Edge cases</div>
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
        <Reel shots={[{ clip: "bus1", at: 0, credit: "CBS News Chicago", from: "right" }]} />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", gap: 32, opacity: card }}>
        <div style={{ fontFamily, fontWeight: 800, fontSize: type.hero, color: color.white, textAlign: "center", lineHeight: 1.05, maxWidth: 1500 }}>
          Unsupervised failure-axis discovery
        </div>
        <div style={{ fontFamily, fontWeight: 600, fontSize: type.body, color: color.gold, translate: `0 ${mix(16, 0, rise(frame, end + 20, 24))}px`, opacity: rise(frame, end + 20, 24) }}>
          Read the study below
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
