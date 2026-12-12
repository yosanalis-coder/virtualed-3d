import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";
import { Background, Floor, Table } from "./Kitchen";
import { Glass, GlassDefs, Splash, WaterStream } from "./GlassFx";
import { Panda } from "./Panda";
import { Rug } from "./Rug";
import { Bokeh, GodRays, Grade } from "./Light";
import { Soundtrack } from "./Sound";
import { camera, dof, glassState, pandaState, WORLD_H, WORLD_W } from "./timeline";

// Fredoka (SIL OFL) bundled locally so rendering works offline
const fontFamily = "Fredoka";
loadFont({ family: fontFamily, url: staticFile("fonts/Fredoka-Bold.woff2"), weight: "700" });

const Layer: React.FC<{ blur: number; children: React.ReactNode }> = ({ blur, children }) => (
  <svg
    width={WORLD_W}
    height={WORLD_H}
    viewBox={`0 0 ${WORLD_W} ${WORLD_H}`}
    style={{
      position: "absolute",
      left: 0,
      top: 0,
      overflow: "visible",
      filter: blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : undefined,
    }}
  >
    {children}
  </svg>
);

export const PandaAstra: React.FC = () => {
  const frame = useCurrentFrame();
  const cam = camera(frame);
  const d = dof(frame);
  const g = glassState(frame);
  const p = pandaState(frame);

  const fadeIn = interpolate(frame, [0, 14], [1, 0], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ backgroundColor: "#1a0d06", overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          width: WORLD_W,
          height: WORLD_H,
          transformOrigin: "0 0",
          transform: `translate(${960 - cam.cx * cam.s}px, ${540 - cam.cy * cam.s}px) scale(${cam.s})`,
        }}
      >
        <Layer blur={d.bg}>
          <Background frame={frame} />
        </Layer>
        <Layer blur={d.floor}>
          <Floor />
          <Rug frame={frame} fontFamily={fontFamily} />
        </Layer>
        <Layer blur={d.mid}>
          <Table />
        </Layer>
        <Layer blur={d.mid}>
          <GlassDefs />
          {frame < 228 ? <Glass g={g} frame={frame} /> : null}
          <Panda s={p} />
        </Layer>
        <Layer blur={0}>
          {frame >= 228 ? <Glass g={g} frame={frame} /> : null}
          <WaterStream frame={frame} />
          <Splash frame={frame} />
        </Layer>
        <Layer blur={0}>
          <GodRays frame={frame} />
        </Layer>
      </div>

      <Bokeh frame={frame} camX={cam.cx} camY={cam.cy} />
      <Grade frame={frame} />
      <AbsoluteFill style={{ backgroundColor: "#000", opacity: fadeIn }} />
      <Soundtrack />
    </AbsoluteFill>
  );
};
