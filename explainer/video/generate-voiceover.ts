import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import { SCENES } from "./src/script.ts";

const VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"; // ElevenLabs stock voice "George"
const OUT_DIR = "public/voiceover";
const only = process.argv[2];

mkdirSync(OUT_DIR, { recursive: true });

for (const scene of SCENES) {
  const path = `${OUT_DIR}/${scene.id}.mp3`;
  if (only ? scene.id !== only : existsSync(path)) continue;
  const response = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOICE_ID}`, {
    method: "POST",
    headers: {
      "xi-api-key": process.env.ELEVENLABS_API_KEY!,
      "Content-Type": "application/json",
      Accept: "audio/mpeg",
    },
    body: JSON.stringify({
      text: scene.say,
      model_id: "eleven_multilingual_v2",
      voice_settings: { stability: 0.55, similarity_boost: 0.75, style: 0.15 },
    }),
  });
  if (!response.ok) throw new Error(`${scene.id}: ${response.status} ${await response.text()}`);
  writeFileSync(path, Buffer.from(await response.arrayBuffer()));
  console.log(`wrote ${path}`);
}
