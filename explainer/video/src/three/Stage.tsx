import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { useLayoutEffect, useMemo, useRef } from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { color } from "../theme";
import { slotAt } from "../timeline";
import { appearOrder, dotAt, N, type Tone } from "./layouts";
import { shotPair } from "./shots";

const TONES: Record<Tone, THREE.Color> = {
  muted: new THREE.Color(color.muted),
  ink: new THREE.Color(color.ink),
  accent: new THREE.Color(color.accent),
  faint: new THREE.Color(color.faint),
};

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerpVec = (a: number[], b: number[], t: number) => a.map((v, k) => lerp(v, b[k], t)) as [number, number, number];
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const CameraRig = () => {
  const frame = useCurrentFrame();
  const camera = useThree((s) => s.camera);
  const { from, to, t } = shotPair(frame);
  const eye = lerpVec(from.eye, to.eye, t);
  const look = lerpVec(from.look, to.look, t);
  const sway = Math.sin(frame / 240) * 0.12;
  camera.position.set(eye[0] * Math.cos(sway) - eye[2] * Math.sin(sway), eye[1], eye[0] * Math.sin(sway) + eye[2] * Math.cos(sway));
  camera.lookAt(...look);
  return null;
};

const appearScale = (frame: number, i: number) => {
  const { slot, local } = slotAt(frame);
  if (slot.id !== "pile") return 1;
  return interpolate(local, [appearOrder(i) * 70, appearOrder(i) * 70 + 14], [0, 1], clamp);
};

const Dots = () => {
  const frame = useCurrentFrame();
  const mesh = useRef<THREE.InstancedMesh>(null);
  const helper = useMemo(() => new THREE.Object3D(), []);
  const tint = useMemo(() => new THREE.Color(), []);

  useLayoutEffect(() => {
    const m = mesh.current;
    if (!m) return;
    const { from, to, t } = shotPair(frame);
    for (let i = 0; i < N; i++) {
      const a = dotAt(from.layout, i);
      const b = dotAt(to.layout, i);
      helper.position.set(...lerpVec(a.p, b.p, t));
      helper.scale.setScalar(lerp(a.size, b.size, t) * appearScale(frame, i) + 1e-4);
      helper.updateMatrix();
      m.setMatrixAt(i, helper.matrix);
      m.setColorAt(i, tint.copy(TONES[a.tone]).lerp(TONES[b.tone], t));
    }
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  }, [frame, helper, tint]);

  return (
    <instancedMesh ref={mesh} args={[undefined, undefined, N]}>
      <sphereGeometry args={[0.065, 14, 14]} />
      <meshStandardMaterial roughness={0.55} metalness={0.05} />
    </instancedMesh>
  );
};

const sceneOpacity = (frame: number, id: string) => {
  const { slot, local } = slotAt(frame);
  if (slot.id !== id) return 0;
  return interpolate(local, [0, 20, slot.length - 20, slot.length], [0, 1, 1, 0], clamp);
};

const Road = ({ x, changed, opacity, carZ }: { x: number; changed: boolean; opacity: number; carZ: number }) => (
  <group position={[x, -1.8, 0]}>
    <mesh rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[2.4, 16]} />
      <meshStandardMaterial color={color.faint} transparent opacity={opacity} />
    </mesh>
    {Array.from({ length: 8 }, (_, k) => (
      <mesh key={k} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -7 + k * 2]}>
        <planeGeometry args={[0.08, 0.9]} />
        <meshBasicMaterial color={color.muted} transparent opacity={opacity} />
      </mesh>
    ))}
    <mesh position={[0.5, 0.3, carZ]}>
      <boxGeometry args={[0.8, 0.5, 1.4]} />
      <meshStandardMaterial color={changed && carZ > 0.4 ? color.accent : color.ink} transparent opacity={opacity} />
    </mesh>
    {changed &&
      [-0.2, 0.5, 1.0].map((px, k) => (
        <mesh key={k} position={[px, 0.45, 2.4 + k * 0.35]}>
          <cylinderGeometry args={[0.13, 0.13, 0.9, 16]} />
          <meshStandardMaterial color={color.ink} transparent opacity={opacity} />
        </mesh>
      ))}
  </group>
);

const TwinRoads = () => {
  const frame = useCurrentFrame();
  const opacity = sceneOpacity(frame, "answerKey");
  if (opacity === 0) return null;
  const { local, slot } = slotAt(frame);
  const drive = interpolate(local, [slot.length * 0.25, slot.length * 0.7], [-7, 7], clamp);
  return (
    <group position={[0, 0, 5]}>
      <Road x={-1.7} changed={false} opacity={opacity} carZ={drive} />
      <Road x={1.7} changed opacity={opacity} carZ={Math.min(drive, 1.2)} />
    </group>
  );
};

const SealBox = () => {
  const frame = useCurrentFrame();
  const opacity = sceneOpacity(frame, "sealed");
  const edges = useMemo(() => new THREE.EdgesGeometry(new THREE.BoxGeometry(5, 5, 5)), []);
  if (opacity === 0) return null;
  const { local, slot } = slotAt(frame);
  const closeIn = interpolate(local, [slot.length * 0.45, slot.length * 0.6], [1.6, 1], clamp);
  return (
    <lineSegments geometry={edges} position={[5.2, 0, 0]} scale={closeIn}>
      <lineBasicMaterial color={color.accent} transparent opacity={opacity} />
    </lineSegments>
  );
};

export const Stage = () => {
  const { width, height } = useVideoConfig();
  return (
    <ThreeCanvas width={width} height={height} camera={{ fov: 40, position: [0, 1, 13] }}>
      <color attach="background" args={[color.background]} />
      <ambientLight intensity={0.55} />
      <directionalLight position={[6, 8, 7]} intensity={1.6} />
      <directionalLight position={[-6, -2, -4]} intensity={0.35} />
      <CameraRig />
      <Dots />
      <TwinRoads />
      <SealBox />
    </ThreeCanvas>
  );
};
