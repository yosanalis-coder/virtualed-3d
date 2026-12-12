import React from "react";
import { Audio } from "@remotion/media";
import { interpolate, Sequence, staticFile } from "remotion";
import { BLINK_FRAMES, F_IMPACT, FOOTSTEP_FRAMES } from "./timeline";

const sfx = (name: string) => staticFile(`sfx/${name}.wav`);

export const Soundtrack: React.FC = () => {
  const impact = Math.round(F_IMPACT);
  return (
    <>
      {/* warm room tone under everything */}
      <Audio
        src={sfx("roomtone")}
        volume={(f) => interpolate(f, [0, 20, 330, 360], [0, 0.5, 0.5, 0.3], { extrapolateRight: "clamp" })}
      />

      {/* blinks + ear wiggle */}
      {BLINK_FRAMES.slice(0, 2).map((f) => (
        <Sequence key={`b${f}`} from={f - 2} durationInFrames={12} layout="none">
          <Audio src={sfx("blip")} volume={0.25} />
        </Sequence>
      ))}
      <Sequence from={24} durationInFrames={12} layout="none">
        <Audio src={sfx("blip")} volume={0.18} playbackRate={1.3} />
      </Sequence>

      {/* soft footsteps while walking + two shuffles during the push */}
      {[...FOOTSTEP_FRAMES, 203, 220].map((f, i) => (
        <Sequence key={`s${f}`} from={f - 1} durationInFrames={12} layout="none">
          <Audio src={sfx("footstep")} volume={i >= 6 ? 0.35 : i % 2 ? 0.55 : 0.7} />
        </Sequence>
      ))}

      {/* glass sliding across the table */}
      <Sequence from={194} durationInFrames={42} layout="none">
        <Audio
          src={sfx("slide")}
          volume={(f) => interpolate(f, [0, 6, 30, 42], [0, 0.85, 0.85, 0], { extrapolateRight: "clamp" })}
        />
      </Sequence>

      {/* slow-motion whoosh as it falls */}
      <Sequence from={236} durationInFrames={44} layout="none">
        <Audio src={sfx("whoosh")} volume={0.7} />
      </Sequence>

      {/* impact: glass breaking + water splash */}
      <Sequence from={impact - 1} durationInFrames={360 - impact + 1} layout="none">
        <Audio src={sfx("glass-break")} volume={0.7} />
      </Sequence>
      <Sequence from={impact} durationInFrames={360 - impact} layout="none">
        <Audio src={sfx("splash")} volume={0.6} />
      </Sequence>

      {/* aftermath drips + reveal shimmer */}
      <Sequence from={300} durationInFrames={60} layout="none">
        <Audio src={sfx("drips")} volume={0.55} />
      </Sequence>
      <Sequence from={318} durationInFrames={42} layout="none">
        <Audio src={sfx("shimmer")} volume={0.6} />
      </Sequence>
    </>
  );
};
