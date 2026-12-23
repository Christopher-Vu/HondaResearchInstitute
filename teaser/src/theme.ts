import { loadFont } from "@remotion/google-fonts/SourceSerif4";

// Source Serif is UC Berkeley's official brand serif (brand.berkeley.edu, Typography). One family for every word on screen.
export const { fontFamily } = loadFont("normal", { weights: ["400", "600", "800"], subsets: ["latin"] });

// 60-30-10: Berkeley Blue ground, faded pink for ink and diagrams, Berkeley Gold only for what the method finds.
export const color = {
  blue: "#002676",
  deep: "#001A52",
  pink: "#F2B8B5",
  pinkSoft: "rgba(242, 184, 181, 0.35)",
  pinkFaint: "rgba(242, 184, 181, 0.12)",
  white: "#FFF6F4",
  gold: "#FDB515",
};

export const type = { hero: 112, headline: 84, body: 52, label: 38, small: 30 };

