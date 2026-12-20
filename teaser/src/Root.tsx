import { Composition } from "remotion";
import { Main } from "./Main";
import { FPS } from "./theme";
import { TOTAL_FRAMES } from "./timeline";

export const RemotionRoot = () => (
  <Composition id="Teaser" component={Main} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1920} height={1080} />
);
