// Write the film's sound-effect event list for the real-sfx skill: node --experimental-strip-types tools/cues.ts > out/events.json
import { sfxEvents } from "../src/sfx.ts";

console.log(JSON.stringify(sfxEvents(), null, 1));
