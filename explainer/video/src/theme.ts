import { loadFont } from "@remotion/google-fonts/AtkinsonHyperlegibleNext";

// Atkinson Hyperlegible Next: drawn for legibility at a glance, with clear numerals, which a narrated video full of
// small decimals needs. One family for every word on screen.
export const { fontFamily } = loadFont("normal", { weights: ["400", "700"], subsets: ["latin"] });

export const color = {
  background: "#0e0f12",
  ink: "#ece9e1",
  muted: "#8a8f98",
  faint: "#3a3d44",
  accent: "#58c4dd",
};

export const type = {
  headline: 88,
  body: 52,
  label: 38,
  small: 30,
};

export const FPS = 30;
