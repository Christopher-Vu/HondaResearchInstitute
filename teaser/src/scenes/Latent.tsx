import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { useLayoutEffect, useMemo, useRef } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import latent from "../../public/data/latent.json";
import { color } from "../theme";
import { cue, mix, move, rise } from "../timeline";
import { Label } from "./Story";

// The 738 drives placed by their real layer-10 numbers: first a straight projection (PCA), then t-SNE,
// which keeps drives that look alike to the model close together.
const PCA = latent.pca as number[][];
const TSNE = latent.tsne as number[][];
const GROUP = latent.group as string[];
const N = GROUP.length;

const tones = {
  safe: new THREE.Color(color.pink).lerp(new THREE.Color(color.blue), 0.62),
  crash: new THREE.Color(color.pink),
  gold: new THREE.Color(color.gold),
};

const Orbit = ({ frame }: { frame: number }) => {
  const camera = useThree((s) => s.camera);
  const a = frame / 260;
  camera.position.set(Math.sin(a) * 3.4, 0.6, Math.cos(a) * 3.4);
  camera.lookAt(0, 0, 0);
  return null;
};

const Points = ({ frame }: { frame: number }) => {
  const mesh = useRef<THREE.InstancedMesh>(null);
  const helper = useMemo(() => new THREE.Object3D(), []);
  const tint = useMemo(() => new THREE.Color(), []);
  const morph = move(frame, cue("latent", "patterns") - 10, 60);
  const crashLit = rise(frame, cue("latent", "failures") - 4, 20);
  const goldLit = rise(frame, cue("latent", "27") - 2, 18);

  useLayoutEffect(() => {
    const m = mesh.current;
    if (!m) return;
    for (let i = 0; i < N; i++) {
      const g = GROUP[i];
      const p = PCA[i].map((v, k) => mix(v, TSNE[i][k], morph) * 1.05);
      helper.position.set(p[0], p[1], p[2]);
      const isCrash = g !== "safe";
      const isGold = g === "occluded";
      helper.scale.setScalar(0.026 * (isGold ? mix(1, 1.6, goldLit) : isCrash ? mix(1, 1.15, crashLit) : mix(1, 0.8, crashLit)));
      helper.updateMatrix();
      m.setMatrixAt(i, helper.matrix);
      tint.copy(tones.safe);
      if (isCrash) tint.lerp(tones.crash, crashLit);
      if (isGold) tint.lerp(tones.gold, goldLit);
      m.setColorAt(i, tint);
    }
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  });

  return (
    <instancedMesh ref={mesh} args={[undefined, undefined, N]}>
      <sphereGeometry args={[1, 16, 12]} />
      <meshBasicMaterial />
    </instancedMesh>
  );
};

export const Latent = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const found = rise(frame, cue("latent", "31") - 2, 16);
  const gold = rise(frame, cue("latent", "27") - 2, 16);
  return (
    <AbsoluteFill>
      <ThreeCanvas width={width} height={height} camera={{ fov: 40, position: [0, 0.6, 3.4] }} style={{ opacity: rise(frame, 0, 20), translate: "-200px 0" }}>
        <Orbit frame={frame} />
        <Points frame={frame} />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,26,82,0.9) 0%, rgba(0,26,82,0) 20%)" }} />
      <div style={{ position: "absolute", left: 110, top: 60, display: "flex", flexDirection: "column", gap: 14 }}>
        <div style={{ opacity: rise(frame, 4, 18) }}>
          <Label tone={color.white} size={52}>738 drives, placed by layer 10</Label>
        </div>
      </div>
      <div style={{ position: "absolute", right: 110, top: 360, display: "flex", flexDirection: "column", gap: 30, alignItems: "flex-end" }}>
        <div style={{ opacity: found, display: "flex", alignItems: "baseline", gap: 16 }}>
          <Label tone={color.white} size={150}>31</Label>
          <Label size={52}>pulled out</Label>
        </div>
        <div style={{ opacity: gold, display: "flex", alignItems: "baseline", gap: 16 }}>
          <Label tone={color.gold} size={150}>27</Label>
          <Label tone={color.gold} size={52}>blacked-out camera</Label>
        </div>
      </div>
    </AbsoluteFill>
  );
};
