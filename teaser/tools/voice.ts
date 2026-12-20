// Draft narration: ElevenLabs voice with character timings, so subtitles follow the voice.
// The final cut replaces these files with a human recording, re-timed by tools/align.sh.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { SCENES } from "../src/script.ts";

const VOICE_ID = "JBFqnCBsd6RMkjVDRZzb";
const TIMINGS = "src/voice.json";
const only = process.argv[2];

type Word = { text: string; start: number; end: number };
type Alignment = { characters: string[]; character_start_times_seconds: number[]; character_end_times_seconds: number[] };

const toWords = (a: Alignment): Word[] => {
  const words: Word[] = [];
  let current: Word | null = null;
  a.characters.forEach((ch, i) => {
    if (/\s/.test(ch)) {
      if (current) words.push(current);
      current = null;
      return;
    }
    if (!current) current = { text: "", start: a.character_start_times_seconds[i], end: 0 };
    current.text += ch;
    current.end = a.character_end_times_seconds[i];
  });
  if (current) words.push(current);
  return words;
};

const timings: Record<string, { seconds: number; words: Word[] }> = existsSync(TIMINGS)
  ? JSON.parse(readFileSync(TIMINGS, "utf8"))
  : {};

for (const scene of SCENES) {
  if (only ? scene.id !== only : timings[scene.id]) continue;
  const response = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOICE_ID}/with-timestamps`, {
    method: "POST",
    headers: { "xi-api-key": process.env.ELEVENLABS_API_KEY!, "Content-Type": "application/json" },
    body: JSON.stringify({
      text: scene.say,
      model_id: "eleven_multilingual_v2",
      voice_settings: { stability: 0.5, similarity_boost: 0.75, style: 0.2, speed: 1.15 },
    }),
  });
  if (!response.ok) throw new Error(`${scene.id}: ${response.status} ${await response.text()}`);
  const body = (await response.json()) as { audio_base64: string; alignment: Alignment };
  writeFileSync(`public/voice/${scene.id}.mp3`, Buffer.from(body.audio_base64, "base64"));
  const words = toWords(body.alignment);
  timings[scene.id] = { seconds: words[words.length - 1].end, words };
  writeFileSync(TIMINGS, JSON.stringify(timings, null, 1));
  console.log(`${scene.id}: ${timings[scene.id].seconds.toFixed(2)} s`);
}
