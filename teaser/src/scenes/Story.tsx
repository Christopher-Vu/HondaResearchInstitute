import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { color, fontFamily, type } from "../theme";
import { cue, mix, move, rise } from "../timeline";

export const Label = ({ children, tone = color.pink, size = type.label }: { children: string; tone?: string; size?: number }) => (
  <div style={{ fontFamily, fontWeight: 600, fontSize: size, color: tone }}>{children}</div>
);

// A real camera feed: steps through the drive's saved frames, one per second of drive time.
export const Feed = ({ drive, count, every = 6, style }: { drive: string; count: number; every?: number; style?: React.CSSProperties }) => {
  const frame = useCurrentFrame();
  const i = Math.floor(frame / every) % count;
  return <Img src={staticFile(`frames/${drive}/${String(i).padStart(3, "0")}.jpg`)} style={{ display: "block", width: "100%", aspectRatio: "2 / 1", objectFit: "cover", ...style }} />;
};

export const Question = () => {
  const frame = useCurrentFrame();
  const a = rise(frame, 4, 22);
  const b = rise(frame, cue("question", "neurons") - 4, 22);
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", gap: 24, paddingBottom: 80 }}>
      <div style={{ fontFamily, fontWeight: 800, fontSize: type.hero, color: color.white, opacity: a, translate: `0 ${mix(30, 0, a)}px` }}>Ask the model.</div>
      <div style={{ fontFamily, fontWeight: 600, fontSize: type.body, color: color.pink, opacity: b, translate: `0 ${mix(20, 0, b)}px` }}>Not the crash report.</div>
    </AbsoluteFill>
  );
};

export const Plant = () => {
  const frame = useCurrentFrame();
  const left = rise(frame, 0, 20);
  const right = rise(frame, cue("plant", "middle") - 6, 20);
  const sealed = move(frame, cue("plant", "never"), 26);
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 90 }}>
      <div style={{ display: "flex", gap: 48, alignItems: "flex-start" }}>
        {[
          { drive: "clean", count: 30, label: "Normal camera", t: left },
          { drive: "occluded", count: 40, label: "Middle blacked out", t: right },
        ].map((p) => (
          <div key={p.drive} style={{ width: 800, display: "flex", flexDirection: "column", gap: 18, opacity: p.t * mix(1, 0.25, p.drive === "occluded" ? 0 : sealed), translate: `0 ${mix(40, 0, p.t)}px` }}>
            <div style={{ boxShadow: "0 30px 80px rgba(0,8,30,0.5)", outline: p.drive === "occluded" ? `${mix(0, 6, sealed)}px solid ${color.gold}` : "none" }}>
              <Feed drive={p.drive} count={p.count} />
            </div>
            <Label tone={p.drive === "occluded" ? color.gold : color.pink}>{p.label}</Label>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
