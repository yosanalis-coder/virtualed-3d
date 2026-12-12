import React from "react";
import { AbsoluteFill, random } from "remotion";

// God rays + floating dust in world space
export const GodRays: React.FC<{ frame: number }> = ({ frame }) => {
  const flicker = 0.9 + 0.1 * Math.sin(frame * 0.05);
  return (
    <g style={{ mixBlendMode: "screen" }}>
      <defs>
        <linearGradient id="ray" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#ffd998" stopOpacity="0.55" />
          <stop offset="100%" stopColor="#ffb866" stopOpacity="0" />
        </linearGradient>
        <filter id="rayBlur" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="18" />
        </filter>
        <filter id="dustBlur">
          <feGaussianBlur stdDeviation="1.6" />
        </filter>
      </defs>
      <g filter="url(#rayBlur)" opacity={0.55 * flicker}>
        <polygon points="250,120 520,120 1500,1300 700,1500" fill="url(#ray)" />
        <polygon points="540,120 800,120 1900,1100 1400,1350" fill="url(#ray)" opacity={0.7} />
        <polygon points="240,330 500,340 1000,1500 400,1600" fill="url(#ray)" opacity={0.5} />
      </g>
      <g filter="url(#dustBlur)">
        {Array.from({ length: 70 }).map((_, i) => {
          const bx = 300 + random(`mx${i}`) * 1400;
          const by = 150 + random(`my${i}`) * 1100;
          const x = bx + Math.sin(frame * 0.02 + i) * 30 + frame * 0.25;
          const y = by + Math.cos(frame * 0.017 + i * 2) * 24 - frame * 0.12;
          const tw = 0.4 + 0.6 * Math.abs(Math.sin(frame * 0.06 + i));
          return <circle key={i} cx={x} cy={y} r={1.5 + random(`mr${i}`) * 3} fill="#fff1cc" opacity={0.55 * tw} />;
        })}
      </g>
    </g>
  );
};

// Screen-space bokeh orbs (out-of-focus foreground lights)
export const Bokeh: React.FC<{ frame: number; camX: number; camY: number }> = ({ frame, camX, camY }) => (
  <AbsoluteFill style={{ mixBlendMode: "screen", pointerEvents: "none" }}>
    {Array.from({ length: 14 }).map((_, i) => {
      const size = 60 + random(`bs${i}`) * 140;
      const par = 0.35 + random(`bp${i}`) * 0.4;
      const x = ((random(`bx${i}`) * 2600 - camX * par + frame * 0.4) % 2400 + 2400) % 2400 - 240;
      const y = ((random(`by${i}`) * 1500 - camY * par * 0.4) % 1500 + 1500) % 1500 - 200;
      const hue = random(`bh${i}`) > 0.5 ? "255,196,120" : "255,230,180";
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: x,
            top: y,
            width: size,
            height: size,
            borderRadius: "50%",
            background: `radial-gradient(circle, rgba(${hue},0.0) 35%, rgba(${hue},0.22) 62%, rgba(${hue},0.05) 72%, rgba(${hue},0) 75%)`,
            filter: "blur(3px)",
            opacity: 0.55 + 0.45 * Math.sin(frame * 0.03 + i),
          }}
        />
      );
    })}
  </AbsoluteFill>
);

// Film grade: warm tint, vignette, grain, letterbox-free cinematic finish
export const Grade: React.FC<{ frame: number }> = ({ frame }) => (
  <>
    <AbsoluteFill
      style={{
        background: "linear-gradient(120deg, rgba(255,170,80,0.10), rgba(120,60,140,0.08))",
        mixBlendMode: "soft-light",
      }}
    />
    <AbsoluteFill
      style={{
        background: "radial-gradient(ellipse at 45% 45%, rgba(0,0,0,0) 50%, rgba(40,14,0,0.55) 100%)",
      }}
    />
    <AbsoluteFill style={{ opacity: 0.07, mixBlendMode: "overlay" }}>
      <svg width="1920" height="1080">
        <filter id="grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={frame % 24} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="1920" height="1080" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  </>
);
