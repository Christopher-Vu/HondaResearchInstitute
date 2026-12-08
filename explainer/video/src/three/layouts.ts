// Where each dot sits in each layout. Counts are measured (facts.md); positions are a schematic drawing.
export const UNIAD = 837;
export const SIMLINGO = 357;
export const TFPP = 230;
export const N = UNIAD + SIMLINGO + TFPP;
export const PED = 16; // PedestriansOnRoad failures on UniAD, indices 0..15
export const CONSTRUCTION = 11; // RightConstruction failures, indices 16..26

export type Tone = "muted" | "ink" | "accent" | "faint";
export type Layout = "hidden" | "cloud" | "groups" | "behaviour" | "activations" | "captions" | "sealed" | "dim"
  | "cluster14" | "cluster16" | "close";

const rng = (seed: number) => () => {
  seed |= 0;
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const random = rng(20261207);
const gauss = () => Math.sqrt(-2 * Math.log(random() + 1e-9)) * Math.cos(2 * Math.PI * random());
const inBall = (): [number, number, number] => {
  for (;;) {
    const p: [number, number, number] = [random() * 2 - 1, random() * 2 - 1, random() * 2 - 1];
    if (p[0] ** 2 + p[1] ** 2 + p[2] ** 2 <= 1) return p;
  }
};

type Vec = [number, number, number];
const base = Array.from({ length: N }, () => ({ ball: inBall(), g: [gauss(), gauss(), gauss()] as Vec, u: random() }));

const isUniad = (i: number) => i < UNIAD;
const isPed = (i: number) => i < PED;
const isConstruction = (i: number) => i >= PED && i < PED + CONSTRUCTION;

const scaled = (v: Vec, s: number, c: Vec = [0, 0, 0]): Vec => [c[0] + v[0] * s, c[1] + v[1] * s, c[2] + v[2] * s];
const ring = (k: number, count: number, r: number, y = 0): Vec => {
  const a = (k / count) * Math.PI * 2;
  return [Math.cos(a) * r, y, Math.sin(a) * r];
};
const wheel = (k: number, count: number, r: number): Vec => {
  const a = (k / count) * Math.PI * 2 + Math.PI / 2;
  return [Math.cos(a) * r * 1.4, Math.sin(a) * r * 0.75, 0];
};

export type Dot = { p: Vec; tone: Tone; size: number };

const cloud = (i: number, tone: Tone = "muted"): Dot =>
  isUniad(i) ? { p: scaled(base[i].ball, 3.4), tone, size: 1 } : { p: scaled(base[i].ball, 3.4), tone, size: 0 };

const groups = (i: number): Dot => {
  if (!isUniad(i)) return cloud(i);
  const k = i % 5;
  return { p: scaled(base[i].g, 0.42, wheel(k, 5, 3)), tone: k === 0 ? "accent" : "ink", size: 1 };
};

const behaviour = (i: number): Dot => {
  if (!isUniad(i)) return cloud(i);
  const [a, b, c] = base[i].g;
  const p: Vec = [a * 1.3, (0.6 * a + 0.8 * b) * 0.9, c * 0.7];
  return { p, tone: isPed(i) ? "accent" : "muted", size: isPed(i) ? 1.5 : 1 };
};

const clumped = (i: number, centres: number, hold: (i: number) => boolean): Dot => {
  if (!isUniad(i)) return cloud(i);
  const k = hold(i) ? 0 : 1 + (i % (centres - 1));
  const centre = ring(k, centres, 3, k % 2 ? 0.9 : -0.9);
  return { p: scaled(base[i].g, 0.5, centre), tone: isPed(i) ? "accent" : "muted", size: isPed(i) ? 1.5 : 1 };
};

const sealed = (i: number): Dot => {
  if (isUniad(i)) return { p: scaled(base[i].ball, 2.1, [5.2, 0, 0]), tone: "muted", size: 0.8 };
  if (i < UNIAD + SIMLINGO) return { p: scaled(base[i].ball, 1.6, [-5.2, 0, 0]), tone: "ink", size: 0.8 };
  return { p: scaled(base[i].ball, 1.35, [0, 0, 0]), tone: "ink", size: 0.8 };
};

const cluster = (i: number, members: number): Dot => {
  if (i < members) return { p: scaled(base[i].g, 0.28, [2.4, 1.2, 0.6]), tone: "accent", size: 1.6 };
  if (isPed(i)) return { ...cloud(i), tone: "accent", size: 1.6 };
  return cloud(i, "muted");
};

const close = (i: number): Dot => {
  const sorted = i < 4 || (isConstruction(i) && i < PED + 2);
  if (sorted) return { p: scaled(base[i].g, 0.25, isPed(i) ? [-1.6, 1.8, 0.8] : [1.8, 1.6, -0.6]), tone: "accent", size: 2.2 };
  return cloud(i, "muted");
};

const LAYOUTS: Record<Layout, (i: number) => Dot> = {
  hidden: (i) => ({ ...cloud(i), size: 0 }),
  cloud: (i) => cloud(i),
  dim: (i) => cloud(i, "faint"),
  groups,
  behaviour,
  activations: (i) => clumped(i, 6, (j) => isPed(j) && j % 2 === 0),
  captions: (i) => clumped(i, 5, (j) => isPed(j) && j % 3 === 0),
  sealed,
  cluster14: (i) => cluster(i, 14),
  cluster16: (i) => cloud(i, isPed(i) ? "accent" : "muted"),
  close,
};

export const dotAt = (layout: Layout, i: number): Dot => LAYOUTS[layout](i);

export const appearOrder = (i: number) => base[i].u;
