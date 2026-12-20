import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { color, fontFamily, type } from "../theme";
import { cue, mix, move, rise } from "../timeline";

export const Label = ({ children, tone = color.pink, size = type.label }: { children: string; tone?: string; size?: number }) => (
  <div style={{ fontFamily, fontWeight: 600, fontSize: size, color: tone, lineHeight: 1.1 }}>{children}</div>
);

// A real camera feed: steps through the drive's saved frames, one per second of drive time.
export const Feed = ({ drive, count, every = 6, style }: { drive: string; count: number; every?: number; style?: React.CSSProperties }) => {
  const frame = useCurrentFrame();
  const i = Math.floor(frame / every) % count;
  return <Img src={staticFile(`frames/${drive}/${String(i).padStart(3, "0")}.jpg`)} style={{ display: "block", width: "100%", height: "100%", objectFit: "cover", ...style }} />;
};

export const Question = () => {
  const frame = useCurrentFrame();
  const a = rise(frame, 4, 22);
  const b = rise(frame, cue("question", "neurons") - 4, 22);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ scale: String(interpolate(frame, [0, 200], [1.12, 1.0])), opacity: 0.55 }}>
        <Feed drive="clean" count={30} every={8} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(0, 38, 118, 0.62)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", gap: 28, paddingBottom: 80 }}>
        <div style={{ fontFamily, fontWeight: 800, fontSize: type.hero * 1.25, color: color.white, opacity: a, translate: `0 ${mix(30, 0, a)}px` }}>Ask the model.</div>
        <div style={{ fontFamily, fontWeight: 600, fontSize: type.headline * 0.8, color: color.pink, opacity: b, translate: `0 ${mix(20, 0, b)}px` }}>Not the crash report.</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// The same road twice, full frame: a wipe swaps the normal camera for the one with its middle blacked out.
export const Plant = () => {
  const frame = useCurrentFrame();
  const wipe = move(frame, cue("plant", "middle") - 8, 20);
  return (
    <AbsoluteFill>
      <Feed drive="clean" count={30} />
      <AbsoluteFill style={{ clipPath: `inset(0 ${(1 - wipe) * 100}% 0 0)` }}>
        <Feed drive="occluded" count={40} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: `${wipe * 100}%`, top: 0, bottom: 0, width: 6, background: color.gold, opacity: wipe > 0 && wipe < 1 ? 1 : 0 }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,26,82,0.75) 0%, rgba(0,26,82,0) 26%)" }} />
      <div style={{ position: "absolute", left: 80, top: 64 }}>
        <Label tone={wipe > 0.5 ? color.gold : color.white} size={type.body}>{wipe > 0.5 ? "Middle blacked out" : "Normal camera"}</Label>
      </div>
    </AbsoluteFill>
  );
};
