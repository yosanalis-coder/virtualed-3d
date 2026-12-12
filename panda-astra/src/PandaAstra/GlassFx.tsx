import React from "react";
import { random } from "remotion";
import {
  F_IMPACT,
  GLASS_BOTTOM_HW,
  GLASS_H,
  GLASS_TOP_HW,
  GlassState,
  IMPACT,
  shards,
  splashDrops,
  splashTime,
  streamDrops,
  TABLE_TOP,
} from "./timeline";

const H = GLASS_H / 2;
const glassPath = `M ${-GLASS_BOTTOM_HW} ${H} L ${GLASS_BOTTOM_HW} ${H} L ${GLASS_TOP_HW} ${-H} L ${-GLASS_TOP_HW} ${-H} Z`;
const innerPath = `M ${-GLASS_BOTTOM_HW + 6} ${H - 14} L ${GLASS_BOTTOM_HW - 6} ${H - 14} L ${GLASS_TOP_HW - 5} ${-H + 2} L ${-GLASS_TOP_HW + 5} ${-H + 2} Z`;

export const GlassDefs: React.FC = () => (
  <defs>
    <clipPath id="glassInner">
      <path d={innerPath} />
    </clipPath>
    <linearGradient id="glassBody" x1="0" x2="1">
      <stop offset="0%" stopColor="#ffffff" stopOpacity="0.35" />
      <stop offset="18%" stopColor="#ffffff" stopOpacity="0.06" />
      <stop offset="70%" stopColor="#ffe9c9" stopOpacity="0.08" />
      <stop offset="88%" stopColor="#ffffff" stopOpacity="0.3" />
      <stop offset="100%" stopColor="#ffffff" stopOpacity="0.12" />
    </linearGradient>
    <linearGradient id="waterG" x1="0" x2="1">
      <stop offset="0%" stopColor="#bfe6ff" stopOpacity="0.55" />
      <stop offset="50%" stopColor="#8fc9ec" stopOpacity="0.35" />
      <stop offset="100%" stopColor="#d6f0ff" stopOpacity="0.6" />
    </linearGradient>
    <radialGradient id="caustic" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#fff6d8" stopOpacity="0.95" />
      <stop offset="60%" stopColor="#ffd88c" stopOpacity="0.4" />
      <stop offset="100%" stopColor="#ffd88c" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="flash" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stopColor="#ffffff" stopOpacity="1" />
      <stop offset="100%" stopColor="#fff2d0" stopOpacity="0" />
    </radialGradient>
    <filter id="fxSoft" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="3" />
    </filter>
    <filter id="fxSoft8" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="8" />
    </filter>
  </defs>
);

export const Glass: React.FC<{ g: GlassState; frame: number }> = ({ g, frame }) => {
  if (g.broken) return null;
  const level = H - 14 - g.fill * (GLASS_H - 30); // water surface (glass local, upright)
  const onTable = frame < 232;
  const slosh = Math.sin(frame * 0.5) * Math.min(3, Math.abs(g.angle) * 0.3);
  return (
    <g>
      {onTable ? (
        <g>
          {/* contact shadow and warm caustic thrown to the right */}
          <ellipse cx={g.x + 6} cy={TABLE_TOP + 2} rx={58} ry={9} fill="#2a1206" opacity={0.35} filter="url(#fxSoft)" />
          <ellipse
            cx={g.x + 95}
            cy={TABLE_TOP - 4}
            rx={70 + Math.sin(frame * 0.2) * 4}
            ry={14}
            fill="url(#caustic)"
            opacity={0.85}
          />
        </g>
      ) : null}
      <g transform={`translate(${g.x} ${g.y}) rotate(${g.angle})`}>
        {/* water: surface stays level with the world */}
        {g.fill > 0.1 ? (
          <g clipPath="url(#glassInner)">
            <g transform={`rotate(${-g.angle})`}>
              <rect
                x={-200}
                y={level * Math.cos((g.angle * Math.PI) / 180)}
                width={400}
                height={400}
                fill="url(#waterG)"
                transform={`rotate(${slosh})`}
              />
              <rect
                x={-200}
                y={level * Math.cos((g.angle * Math.PI) / 180) - 2}
                width={400}
                height={6}
                fill="#ffffff"
                opacity={0.6}
                transform={`rotate(${slosh})`}
              />
            </g>
          </g>
        ) : null}
        <path d={glassPath} fill="url(#glassBody)" stroke="#ffffff" strokeOpacity={0.55} strokeWidth={3} />
        {/* thick base */}
        <path
          d={`M ${-GLASS_BOTTOM_HW + 2} ${H - 2} L ${GLASS_BOTTOM_HW - 2} ${H - 2} L ${GLASS_BOTTOM_HW - 4} ${H - 14} L ${-GLASS_BOTTOM_HW + 4} ${H - 14} Z`}
          fill="#ffffff"
          opacity={0.28}
        />
        {/* rim */}
        <ellipse cx={0} cy={-H} rx={GLASS_TOP_HW} ry={7} fill="none" stroke="#ffffff" strokeOpacity={0.75} strokeWidth={3} />
        {/* specular streaks */}
        <path d={`M ${-GLASS_TOP_HW + 12} ${-H + 14} L ${-GLASS_BOTTOM_HW + 10} ${H - 22}`} stroke="#ffffff" strokeWidth={7} strokeLinecap="round" opacity={0.7} />
        <path d={`M ${GLASS_TOP_HW - 16} ${-H + 20} L ${GLASS_BOTTOM_HW - 14} ${H - 40}`} stroke="#ffffff" strokeWidth={3} strokeLinecap="round" opacity={0.45} />
        <path d={`M ${-GLASS_TOP_HW + 26} ${-H + 12} L ${-GLASS_TOP_HW + 24} ${-H + 50}`} stroke="#fff6dc" strokeWidth={3} strokeLinecap="round" opacity={0.5} />
      </g>
    </g>
  );
};

const dropShape = (x: number, y: number, vx: number, vy: number, r: number, key: string, op = 0.8) => {
  const v = Math.hypot(vx, vy);
  const stretch = 1 + Math.min(v / 1400, 1.6);
  const ang = (Math.atan2(vy, vx) * 180) / Math.PI;
  return (
    <g key={key} transform={`translate(${x} ${y}) rotate(${ang})`} opacity={op}>
      <ellipse cx={0} cy={0} rx={r * stretch} ry={r} fill="#cdeaff" fillOpacity={0.55} stroke="#ffffff" strokeOpacity={0.8} strokeWidth={1.5} />
      <ellipse cx={r * 0.3} cy={-r * 0.35} rx={r * 0.4} ry={r * 0.25} fill="#ffffff" opacity={0.9} />
    </g>
  );
};

export const WaterStream: React.FC<{ frame: number }> = ({ frame }) => {
  if (frame < 231 || frame > F_IMPACT + 6) return null;
  const drops = streamDrops(frame);
  return <g>{drops.filter((d) => d.alive).map((d, i) => dropShape(d.x, d.y, d.vx, d.vy, d.r, `s${i}`))}</g>;
};

export const Splash: React.FC<{ frame: number }> = ({ frame }) => {
  if (frame < F_IMPACT) return null;
  const s = splashTime(frame);
  const k = Math.min(1, s / 0.42);
  const crownH = Math.sin(Math.PI * k) * 150;
  const rx = 50 + 260 * Math.pow(k, 0.7);
  const ry = rx * 0.27;
  const crownOp = k < 1 ? 1 - Math.pow(k, 3) : 0;
  const spikes = 22;

  const crownSpike = (i: number, front: boolean) => {
    const a = (i / spikes) * Math.PI * 2 + 0.2;
    const isFront = Math.sin(a) > 0;
    if (isFront !== front) return null;
    const bx = IMPACT.x + Math.cos(a) * rx;
    const by = IMPACT.y + Math.sin(a) * ry;
    const h = crownH * (0.55 + random(`cs${i}`) * 0.45);
    const w = 11 * (1 - k * 0.5);
    const lean = Math.cos(a) * 40 * k;
    const tx = bx + lean;
    const ty = by - h;
    return (
      <g key={`c${i}`}>
        <path
          d={`M ${bx - w} ${by} Q ${bx - w * 0.3 + lean * 0.5} ${by - h * 0.6} ${tx} ${ty} Q ${bx + w * 0.3 + lean * 0.5} ${by - h * 0.6} ${bx + w} ${by} Z`}
          fill="#d4efff"
          fillOpacity={0.35}
          stroke="#ffffff"
          strokeOpacity={0.6}
          strokeWidth={1.5}
        />
        {h > 30 ? <circle cx={tx} cy={ty - 4} r={4 + random(`cr${i}`) * 4} fill="#e4f5ff" fillOpacity={0.8} stroke="#fff" strokeWidth={1.5} /> : null}
      </g>
    );
  };

  // Worthington jet in the middle of the crown
  const jk = Math.max(0, Math.min(1, (s - 0.12) / 0.45));
  const jetH = Math.sin(Math.PI * jk) * 120;

  const flash = Math.max(0, 1 - (frame - F_IMPACT) / 5);

  const sh = shards(frame);
  const dr = splashDrops(frame);
  const fadeDrops = Math.max(0, 1 - (frame - F_IMPACT - 40) / 30);

  return (
    <g>
      {/* back half of crown */}
      <g opacity={crownOp}>
        {Array.from({ length: spikes }).map((_, i) => crownSpike(i, false))}
        <ellipse cx={IMPACT.x} cy={IMPACT.y} rx={rx} ry={ry} fill="#cfeaff" fillOpacity={0.25} stroke="#ffffff" strokeOpacity={0.6} strokeWidth={3} />
      </g>
      {jetH > 4 ? (
        <g>
          <path
            d={`M ${IMPACT.x - 16} ${IMPACT.y} Q ${IMPACT.x - 6} ${IMPACT.y - jetH * 0.6} ${IMPACT.x} ${IMPACT.y - jetH} Q ${IMPACT.x + 6} ${IMPACT.y - jetH * 0.6} ${IMPACT.x + 16} ${IMPACT.y} Z`}
            fill="#d4efff"
            fillOpacity={0.6}
            stroke="#fff"
            strokeOpacity={0.8}
            strokeWidth={2}
          />
          <circle cx={IMPACT.x} cy={IMPACT.y - jetH - 12} r={11} fill="#e4f5ff" fillOpacity={0.85} stroke="#fff" strokeWidth={1.5} />
        </g>
      ) : null}

      {/* shards */}
      {sh.map((p) => {
        const size = 8 + random(`hz${p.seed}`) * 22;
        const pts = [0, 1, 2]
          .map((j) => {
            const a = (j / 3) * Math.PI * 2 + random(`hp${p.seed}${j}`) * 1.4;
            const r = size * (0.6 + random(`hq${p.seed}${j}`) * 0.6);
            return `${Math.cos(a) * r},${Math.sin(a) * r * (p.landed ? 0.45 : 1)}`;
          })
          .join(" ");
        const glint = 0.5 + 0.5 * Math.sin(frame * 0.6 + p.seed * 1.7);
        return (
          <g key={`h${p.seed}`} transform={`translate(${p.x} ${p.y}) rotate(${p.landed ? p.rot * 0.2 : p.rot})`}>
            <polygon points={pts} fill="#eaf6ff" fillOpacity={0.4} stroke="#ffffff" strokeOpacity={0.9} strokeWidth={1.6} />
            {p.landed ? <circle cx={0} cy={0} r={2 + glint * 3} fill="#fffbe8" opacity={glint * 0.9} /> : null}
          </g>
        );
      })}

      {/* splash droplets */}
      {dr.map((p) => {
        const r = 3 + random(`dz${p.seed}`) * 9;
        if (p.landed) {
          return fadeDrops > 0 ? (
            <ellipse
              key={`d${p.seed}`}
              cx={p.x}
              cy={p.y}
              rx={r * 1.8}
              ry={r * 0.55}
              fill="#cfeaff"
              fillOpacity={0.45 * fadeDrops}
              stroke="#fff"
              strokeOpacity={0.5 * fadeDrops}
            />
          ) : null;
        }
        return dropShape(p.x, p.y, p.vx, p.vy, r, `d${p.seed}`, 0.9);
      })}

      {/* front half of crown */}
      <g opacity={crownOp}>{Array.from({ length: spikes }).map((_, i) => crownSpike(i, true))}</g>

      {flash > 0 ? <circle cx={IMPACT.x} cy={IMPACT.y - 20} r={120} fill="url(#flash)" opacity={flash * 0.8} /> : null}
    </g>
  );
};
