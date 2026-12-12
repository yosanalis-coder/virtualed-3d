import { Composition } from "remotion";
import { PandaAstra } from "./PandaAstra/PandaAstra";
import { DURATION, FPS } from "./PandaAstra/timeline";

export const MyComposition = () => {
  return (
    <Composition
      id="PandaAstra"
      component={PandaAstra}
      durationInFrames={DURATION}
      fps={FPS}
      width={1920}
      height={1080}
    />
  );
};
