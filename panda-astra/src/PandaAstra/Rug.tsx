import React from "react";
import { Easing, interpolate, random } from "remotion";
import { F_IMPACT, GROUND_Y, IMPACT, RUG_CX, RUG_CY, RUG_SQUASH } from "./timeline";

const RW = 720; // half width (rug-local)
const RH = 460; // half height (rug-local, before foreshortening)

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// Impact point expressed in rug-local coordinates
const I = { x: IMPACT.x - RUG_CX, y: (GROUND_Y - RUG_CY) / RUG_SQUASH };

// Water blobs that flow from the impact point across the hidden lettering
const BLOBS = [
  { x: I.x, y: I.y, r: 230, d: 0 },
  { x: 250, y: -190, r: 210, d: 5 },
  { x: 120, y: -50, r: 250, d: 11 },
  { x: 360, y: 30, r: 220, d: 14 },
  { x: -110, y: -10, r: 260, d: 17 },
  { x: 10, y: 120, r: 230, d: 21 },
  { x: -350, y: 20, r: 240, d: 23 },
  { x: 560, y: 10, r: 170, d: 26 },
  { x: -290, y: -150, r: 170, d: 28 },
  { x: -560, y: 40, r: 200, d: 31 },
  { x: -300, y: 160, r: 170, d: 34 },
];

const PuddleBlobs: React.FC<{ frame: number; grow?: number; fill: string }> = ({ frame, grow = 0, fill }) => (
  <g>
    {BLOBS.map((b, i) => {
      const p = interpolate(frame, [F_IMPACT + b.d, F_IMPACT + b.d + 36], [0, 1], {
        ...clamp,
        easing: Easing.out(Easing.cubic),
      });
      if (p <= 0) return null;
      const cx = I.x + (b.x - I.x) * p;
      const cy = I.y + (b.y - I.y) * p;
      const wob = 1 + Math.sin(frame * 0.15 + i * 1.3) * 0.025;
      return <circle key={i} cx={cx} cy={cy} r={(b.r * p + grow) * wob} fill={fill} />;
    })}
  </g>
);

export const Rug: React.FC<{ frame: number; fontFamily: string }> = ({ frame, fontFamily }) => {
  const textOp = interpolate(frame, [F_IMPACT + 10, F_IMPACT + 50], [0, 1], clamp);
  const glint = interpolate(frame, [326, 356], [-900, 900], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const pulse = 0.85 + 0.15 * Math.sin(frame * 0.18);

  return (
    <g transform={`translate(${RUG_CX} ${RUG_CY}) scale(1 ${RUG_SQUASH})`}>
      <defs>
        <filter id="goo" x="-30%" y="-60%" width="160%" height="220%">
          <feGaussianBlur in="SourceGraphic" stdDeviation="22" result="b" />
          <feColorMatrix in="b" type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 28 -11" />
        </filter>
        <mask id="puddleMask" maskUnits="userSpaceOnUse" x={-2000} y={-2000} width={4000} height={4000}>
          <g filter="url(#goo)">
            <PuddleBlobs frame={frame} fill="#fff" />
          </g>
        </mask>
        <radialGradient id="rugG" cx="40%" cy="40%" r="75%">
          <stop offset="0%" stopColor="#2f6a75" />
          <stop offset="100%" stopColor="#17404b" />
        </radialGradient>
        <linearGradient id="textGold" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor="#fff6d6" />
          <stop offset="45%" stopColor="#ffd27a" />
          <stop offset="100%" stopColor="#ff9a3d" />
        </linearGradient>
        <linearGradient id="glintG" x1="0" x2="1" gradientUnits="userSpaceOnUse" gradientTransform={`translate(${glint} 0)`}>
          <stop offset="0" stopColor="#ffffff" stopOpacity="0" />
          <stop offset="0.45" stopColor="#ffffff" stopOpacity="0" />
          <stop offset="0.5" stopColor="#ffffff" stopOpacity="0.95" />
          <stop offset="0.55" stopColor="#ffffff" stopOpacity="0" />
          <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
        </linearGradient>
        <filter id="textGlow" x="-20%" y="-80%" width="140%" height="260%">
          <feGaussianBlur stdDeviation="16" />
        </filter>
        <filter id="rugSoft" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="14" />
        </filter>
      </defs>

      {/* rug shadow */}
      <rect x={-RW + 10} y={-RH + 30} width={RW * 2} height={RH * 2} rx={30} fill="#2a1206" opacity={0.45} filter="url(#rugSoft)" />
      {/* fringe */}
      {Array.from({ length: 46 }).map((_, i) => {
        const y = -RH + 20 + i * ((RH * 2 - 40) / 45);
        return (
          <g key={i}>
            <line x1={-RW - 34} y1={y} x2={-RW} y2={y} stroke="#f1dcb4" strokeWidth={4} />
            <line x1={RW} y1={y} x2={RW + 34} y2={y} stroke="#f1dcb4" strokeWidth={4} />
          </g>
        );
      })}
      <rect x={-RW} y={-RH} width={RW * 2} height={RH * 2} rx={26} fill="url(#rugG)" />
      {/* woven border */}
      <rect x={-RW + 44} y={-RH + 44} width={RW * 2 - 88} height={RH * 2 - 88} rx={16} fill="none" stroke="#cf7444" strokeWidth={36} />
      <rect x={-RW + 92} y={-RH + 92} width={RW * 2 - 184} height={RH * 2 - 184} rx={10} fill="none" stroke="#f1d6a8" strokeWidth={6} />
      {Array.from({ length: 22 }).map((_, i) => {
        const x = -RW + 70 + i * ((RW * 2 - 140) / 21);
        return (
          <g key={`d${i}`} fill="#f1d6a8" opacity={0.8}>
            <rect x={x - 8} y={-RH + 36} width={16} height={16} transform={`rotate(45 ${x} ${-RH + 44})`} />
            <rect x={x - 8} y={RH - 52} width={16} height={16} transform={`rotate(45 ${x} ${RH - 44})`} />
          </g>
        );
      })}
      {/* field pattern */}
      {Array.from({ length: 13 }).map((_, i) => (
        <path
          key={`f${i}`}
          d={`M ${-RW + 120 + i * 100} ${-RH + 120} l 50 ${RH - 120} l -50 ${RH - 120}`}
          stroke="#4f8f96"
          strokeWidth={3}
          fill="none"
          opacity={0.35}
        />
      ))}
      <ellipse cx={0} cy={0} rx={230} ry={150} fill="none" stroke="#4f8f96" strokeWidth={5} opacity={0.4} />
      {/* fabric speckle */}
      {Array.from({ length: 140 }).map((_, i) => (
        <circle
          key={`n${i}`}
          cx={(random(`rx${i}`) - 0.5) * RW * 1.9}
          cy={(random(`ry${i}`) - 0.5) * RH * 1.9}
          r={2 + random(`rr${i}`) * 3}
          fill={random(`rc${i}`) > 0.5 ? "#0f2f37" : "#3c7d85"}
          opacity={0.5}
        />
      ))}

      {/* ----- the water reveal ----- */}
      {frame >= F_IMPACT ? (
        <g>
          {/* meniscus rim */}
          <g filter="url(#goo)" opacity={0.28}>
            <PuddleBlobs frame={frame} grow={7} fill="#fff2dc" />
          </g>
          <g mask="url(#puddleMask)">
            {/* wet, darker fabric + cool water tint */}
            <rect x={-1600} y={-1600} width={3200} height={3200} fill="#04121a" opacity={0.5} />
            <ellipse cx={-120} cy={-140} rx={700} ry={260} fill="#bfe4ff" opacity={0.08} filter="url(#textGlow)" />

            {/* lettering revealed by the water */}
            <g opacity={textOp}>
              <text
                x={0}
                y={8}
                textAnchor="middle"
                dominantBaseline="central"
                fontFamily={fontFamily}
                fontWeight={700}
                fontSize={176}
                letterSpacing={3}
                fill="#ff9a3d"
                filter="url(#textGlow)"
                opacity={0.9 * pulse}
              >
                GPT-6.3 Astra
              </text>
              <text
                x={0}
                y={8}
                textAnchor="middle"
                dominantBaseline="central"
                fontFamily={fontFamily}
                fontWeight={700}
                fontSize={176}
                letterSpacing={3}
                fill="url(#textGold)"
                stroke="#fff3d6"
                strokeWidth={2}
              >
                GPT-6.3 Astra
              </text>
              <text
                x={0}
                y={8}
                textAnchor="middle"
                dominantBaseline="central"
                fontFamily={fontFamily}
                fontWeight={700}
                fontSize={176}
                letterSpacing={3}
                fill="url(#glintG)"
              >
                GPT-6.3 Astra
              </text>
            </g>

            {/* reflections of the window on the water surface */}
            {[
              { x: -420, y: -230, w: 260, h: 40 },
              { x: 160, y: -260, w: 180, h: 30 },
              { x: 300, y: 200, w: 220, h: 34 },
              { x: -260, y: 230, w: 160, h: 26 },
            ].map((r, i) => (
              <rect
                key={i}
                x={r.x + Math.sin(frame * 0.07 + i) * 14}
                y={r.y}
                width={r.w}
                height={r.h}
                rx={r.h / 2}
                fill="#fff4dc"
                opacity={0.22 + 0.1 * Math.sin(frame * 0.2 + i * 2)}
                filter="url(#textGlow)"
              />
            ))}
          </g>
        </g>
      ) : null}
    </g>
  );
};
