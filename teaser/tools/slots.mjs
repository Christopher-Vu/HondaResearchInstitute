// Print each scene's first frame and length, matching src/timeline.ts.
import { readFileSync } from "node:fs";
const v = JSON.parse(readFileSync("src/voice.json", "utf8"));
const order = [...readFileSync("src/script.ts", "utf8").matchAll(/id: "(\w+)"/g)].map((m) => m[1]);
const EX = { recall: 10, montage: 30, grid: 40, latent: 20, proof: 24, blame: 24, three: 16, flip: 30, both: 24, close: 80 };
let c = 0;
for (const k of order) {
  const o = v[k];
  const L = 9 + Math.ceil(o.seconds * 30) + 12 + (EX[k] ?? 0);
  console.log(k, c, L);
  c += L;
}
console.log("total", c, (c / 30).toFixed(1) + " s");
