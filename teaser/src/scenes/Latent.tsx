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

// Each kind of drive has its own two-colour sweep, so the colour still says which kind it is.
const tones = {
  safe: { from: new THREE.Color("#2F66E6"), to: new THREE.Color("#D9AFD0") },
  crash: { from: new THREE.Color("#D9606F"), to: new THREE.Color("#FFE9E4") },
  gold: { from: new THREE.Color("#F07F12"), to: new THREE.Color("#FFEFA8") },
};

// A sphere lit as a gradient that slowly turns, with a thin dark circumference so overlapping spheres stay separate.
const sweep = new THREE.ShaderMaterial({
  uniforms: { turn: { value: 0 }, ink: { value: new THREE.Color(color.deep) } },
  vertexShader: `
    attribute vec3 from;
    attribute vec3 to;
    varying vec3 vFrom;
    varying vec3 vTo;
    varying vec3 vNormal;
    varying vec3 vView;
    void main() {
      vFrom = from;
      vTo = to;
      vec4 seen = modelViewMatrix * instanceMatrix * vec4(position, 1.0);
      vNormal = normalize(normalMatrix * mat3(instanceMatrix) * normal);
      vView = normalize(-seen.xyz);
      gl_Position = projectionMatrix * seen;
    }`,
  fragmentShader: `
    uniform float turn;
    uniform vec3 ink;
    varying vec3 vFrom;
    varying vec3 vTo;
    varying vec3 vNormal;
    varying vec3 vView;
    void main() {
      vec3 n = normalize(vNormal);
      float across = sqrt(max(0.0, 1.0 - pow(dot(n, normalize(vView)), 2.0)));
      float along = dot(n.xy, vec2(cos(turn), sin(turn))) * 0.5 + 0.5;
      vec3 tone = mix(vFrom, vTo, smoothstep(0.08, 0.86, along));
      tone = mix(tone, ink, smoothstep(0.84, 0.92, across));
      gl_FragColor = vec4(tone, 1.0);
      #include <colorspace_fragment>
    }`,
});

const Orbit = ({ frame }: { frame: number }) => {
  const camera = useThree((s) => s.camera);
  const a = frame / 260;
  camera.position.set(Math.sin(a) * 3.4, 0.6, Math.cos(a) * 3.4);
  camera.lookAt(0, 0.07, 0);
  return null;
};

const Points = ({ frame }: { frame: number }) => {
  const mesh = useRef<THREE.InstancedMesh>(null);
  const helper = useMemo(() => new THREE.Object3D(), []);
  const from = useMemo(() => new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3), []);
  const to = useMemo(() => new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3), []);
  const tint = useMemo(() => new THREE.Color(), []);
  const morph = move(frame, cue("latent", "patterns") - 10, 60);
  const crashLit = rise(frame, cue("latent", "failures") - 4, 20);
  const goldLit = rise(frame, cue("latent", "27") - 2, 18);

  useLayoutEffect(() => {
    const m = mesh.current;
    if (!m) return;
    for (let i = 0; i < N; i++) {
      const g = GROUP[i];
      const p = PCA[i].map((v, k) => mix(v, TSNE[i][k], morph) * 0.97);
      helper.position.set(p[0], p[1], p[2]);
      const isCrash = g !== "safe";
      const isGold = g === "occluded";
      helper.scale.setScalar(0.03 * (isGold ? mix(1, 1.6, goldLit) : isCrash ? mix(1, 1.15, crashLit) : mix(1, 0.8, crashLit)));
      helper.updateMatrix();
      m.setMatrixAt(i, helper.matrix);
      for (const [end, attribute] of [["from", from], ["to", to]] as const) {
        tint.copy(tones.safe[end]);
        if (isCrash) tint.lerp(tones.crash[end], crashLit);
        if (isGold) tint.lerp(tones.gold[end], goldLit);
        attribute.setXYZ(i, tint.r, tint.g, tint.b);
      }
    }
    m.instanceMatrix.needsUpdate = true;
    from.needsUpdate = true;
    to.needsUpdate = true;
    sweep.uniforms.turn.value = Math.PI / 3 + frame / 45;
  });

  return (
    <instancedMesh ref={mesh} args={[undefined, sweep, N]}>
      <sphereGeometry args={[1, 32, 20]}>
        <primitive object={from} attach="attributes-from" />
        <primitive object={to} attach="attributes-to" />
      </sphereGeometry>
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
          <Label tone={color.gold} size={52}>of 43 blacked out</Label>
        </div>
      </div>
    </AbsoluteFill>
  );
};
