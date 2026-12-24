// Render chosen frames of the film as JPEGs for checking: node tools/stills.mjs <outdir> <frame> [frame...]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";

const [out, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), webpackOverride: (c) => c });
const browserExecutable = process.env.REMOTION_BROWSER ?? null;
const composition = await selectComposition({ serveUrl, id: "Teaser", browserExecutable });
for (const f of frames) {
  await renderStill({ composition, serveUrl, frame: Number(f), output: `${out}/f${f.padStart(4, "0")}.jpg`, imageFormat: "jpeg", scale: Number(process.env.SCALE ?? 0.4), browserExecutable, chromiumOptions: { gl: "angle" } });
}
console.log("done", frames.length);
