// Print each scene's first frame and length, matching src/timeline.ts.
import { readFileSync } from "node:fs";
const v = JSON.parse(readFileSync("src/voice.json", "utf8"));
const EX = { recall: 10, montage: 30, grid: 40, latent: 20, close: 80 };
let c = 0;
for (const [k, o] of Object.entries(v)) {
  const L = 9 + Math.ceil(o.seconds * 30) + 12 + (EX[k] ?? 0);
  console.log(k, c, L);
  c += L;
}
console.log("total", c, (c / 30).toFixed(1) + " s");
