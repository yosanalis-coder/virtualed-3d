import React from "react";
import { random } from "remotion";
import { TABLE_EDGE, TABLE_LEFT, TABLE_TOP } from "./timeline";

// ---------------------------------------------------------------------------
// Background: wall, window at golden hour, cabinets, counter, lamp
// ---------------------------------------------------------------------------
export const Background: React.FC<{ frame: number }> = ({ frame }) => {
  const sway = Math.sin(frame * 0.04) * 2;
  return (
    <g>
      <defs>
        <linearGradient id="wall" x1="0" x2="1" y1="0" y2="0">
          <stop offset="0%" stopColor="#f6cf98" />
          <stop offset="35%" stopColor="#f2c088" />
          <stop offset="100%" stopColor="#d99a68" />
        </linearGradient>
        <linearGradient id="wallV" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor="#7a3f1f" stopOpacity="0.25" />
          <stop offset="40%" stopColor="#7a3f1f" stopOpacity="0" />
          <stop offset="100%" stopColor="#7a3f1f" stopOpacity="0.15" />
        </linearGradient>
        <linearGradient id="sky" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor="#ffcf8a" />
          <stop offset="55%" stopColor="#ffa75a" />
          <stop offset="100%" stopColor="#ff8247" />
        </linearGradient>
        <radialGradient id="sun" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#fffbe8" />
          <stop offset="25%" stopColor="#fff1c0" stopOpacity="0.95" />
          <stop offset="60%" stopColor="#ffc46b" stopOpacity="0.4" />
          <stop offset="100%" stopColor="#ffb060" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="cab" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor="#5f8a86" />
          <stop offset="100%" stopColor="#3f6763" />
        </linearGradient>
        <linearGradient id="curtain" x1="0" x2="1">
          <stop offset="0%" stopColor="#e9765a" />
          <stop offset="20%" stopColor="#f49a74" />
          <stop offset="40%" stopColor="#d9604a" />
          <stop offset="60%" stopColor="#f49a74" />
          <stop offset="80%" stopColor="#d9604a" />
          <stop offset="100%" stopColor="#f08a68" />
        </linearGradient>
        <radialGradient id="lampGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#fff2c4" stopOpacity="0.9" />
          <stop offset="100%" stopColor="#ffc46b" stopOpacity="0" />
        </radialGradient>
      </defs>

      <rect x={0} y={0} width={2600} height={920} fill="url(#wall)" />
      {/* subtle tile backsplash */}
      {Array.from({ length: 33 }).map((_, i) => (
        <line key={`t${i}`} x1={i * 80} y1={560} x2={i * 80} y2={720} stroke="#e8b27c" strokeWidth={2} opacity={0.5} />
      ))}
      {[600, 640, 680].map((y) => (
        <line key={y} x1={0} y1={y} x2={2600} y2={y} stroke="#e8b27c" strokeWidth={2} opacity={0.5} />
      ))}
      <rect x={0} y={0} width={2600} height={920} fill="url(#wallV)" />

      {/* window */}
      <g>
        <rect x={210} y={90} width={620} height={470} rx={10} fill="#f8e6cc" />
        <rect x={232} y={112} width={576} height={426} fill="url(#sky)" />
        <circle cx={560} cy={430} r={260} fill="url(#sun)" />
        <circle cx={560} cy={430} r={52} fill="#fffaf0" />
        <path d="M232 470 Q 330 400 440 450 T 650 430 T 808 455 L 808 538 L 232 538 Z" fill="#e88a5a" opacity={0.85} />
        <path d="M232 500 Q 360 460 480 495 T 808 488 L 808 538 L 232 538 Z" fill="#c9684a" opacity={0.9} />
        {/* tree silhouettes */}
        {[300, 360, 720, 770].map((x, i) => (
          <ellipse key={x} cx={x} cy={490 - (i % 2) * 20} rx={34} ry={60} fill="#a9523c" opacity={0.8} />
        ))}
        <rect x={512} y={112} width={16} height={426} fill="#f8e6cc" />
        <rect x={232} y={318} width={576} height={14} fill="#f8e6cc" />
        <rect x={190} y={556} width={660} height={22} rx={6} fill="#f3dcbc" />
      </g>

      {/* curtains */}
      <path
        d={`M 150 70 L 300 70 Q ${290 + sway} 300 ${250 + sway} 600 L 140 610 Q 150 300 150 70 Z`}
        fill="url(#curtain)"
        opacity={0.95}
      />
      <path
        d={`M 740 70 L 890 70 Q 890 300 900 610 L ${790 - sway} 600 Q ${750 - sway} 300 740 70 Z`}
        fill="url(#curtain)"
        opacity={0.95}
      />
      <rect x={120} y={58} width={800} height={16} rx={8} fill="#8a5434" />

      {/* upper cabinets */}
      <g>
        <rect x={1240} y={40} width={680} height={300} rx={8} fill="url(#cab)" />
        {[0, 1, 2].map((i) => (
          <g key={i}>
            <rect x={1262 + i * 220} y={60} width={196} height={260} rx={8} fill="#4f7874" />
            <rect x={1282 + i * 220} y={80} width={156} height={220} rx={6} fill="none" stroke="#6f9c97" strokeWidth={4} />
            <circle cx={1262 + i * 220 + (i === 1 ? 20 : 176)} cy={300} r={7} fill="#e2b46a" />
          </g>
        ))}
      </g>

      {/* shelf with jars and a plant */}
      <g>
        <rect x={930} y={300} width={250} height={14} rx={4} fill="#8a5434" />
        <rect x={950} y={220} width={50} height={80} rx={12} fill="#f4e3c2" opacity={0.85} />
        <rect x={950} y={210} width={50} height={16} rx={6} fill="#b36a3c" />
        <rect x={1012} y={240} width={42} height={60} rx={10} fill="#d9c08f" opacity={0.85} />
        <rect x={1012} y={232} width={42} height={12} rx={5} fill="#b36a3c" />
        <path d="M1090 300 L 1100 250 L 1150 250 L 1160 300 Z" fill="#c8693a" />
        {Array.from({ length: 7 }).map((_, i) => (
          <ellipse
            key={i}
            cx={1125 + Math.cos(i) * 30}
            cy={230 - i * 6}
            rx={14}
            ry={34}
            fill={i % 2 ? "#6e9b4f" : "#86b35c"}
            transform={`rotate(${(i - 3) * 22 + Math.sin(frame * 0.05 + i) * 2} 1125 252)`}
          />
        ))}
      </g>

      {/* pendant lamp */}
      <g>
        <line x1={1150} y1={0} x2={1150} y2={150} stroke="#3a2a22" strokeWidth={4} />
        <circle cx={1150} cy={210} r={150} fill="url(#lampGlow)" opacity={0.6} />
        <path d="M1080 200 Q 1150 120 1220 200 Z" fill="#2f5d62" />
        <ellipse cx={1150} cy={202} rx={46} ry={10} fill="#fff4cf" />
      </g>

      {/* back counter */}
      <rect x={0} y={700} width={2600} height={24} fill="#e6d2b4" />
      <rect x={0} y={724} width={2600} height={196} fill="#6b8f8a" />
      {Array.from({ length: 13 }).map((_, i) => (
        <g key={i}>
          <rect x={14 + i * 214} y={740} width={196} height={164} rx={6} fill="#5d817c" />
          <rect x={90 + i * 214} y={752} width={44} height={8} rx={4} fill="#e2b46a" />
        </g>
      ))}
      {/* counter props */}
      <g>
        <path d="M1500 700 Q 1500 610 1570 610 Q 1640 610 1640 700 Z" fill="#c74e3a" />
        <rect x={1555} y={592} width={30} height={22} rx={8} fill="#2b2b2b" />
        <path d="M1640 640 Q 1690 620 1700 600" stroke="#c74e3a" strokeWidth={14} fill="none" strokeLinecap="round" />
        <rect x={1720} y={560} width={120} height={140} rx={14} fill="#d8b07a" />
        <path d="M60 700 L 70 620 L 160 620 L 170 700 Z" fill="#e0a25a" />
        {Array.from({ length: 6 }).map((_, i) => (
          <ellipse key={i} cx={115} cy={590} rx={12} ry={46} fill="#7ea957" transform={`rotate(${(i - 2.5) * 20} 115 625)`} />
        ))}
      </g>
      {/* fridge on the right */}
      <g>
        <rect x={2040} y={160} width={340} height={760} rx={30} fill="#f0e2cc" />
        <rect x={2040} y={160} width={340} height={760} rx={30} fill="url(#wallV)" />
        <line x1={2044} y1={440} x2={2376} y2={440} stroke="#cdb89a" strokeWidth={5} />
        <rect x={2070} y={250} width={14} height={150} rx={7} fill="#b9a382" />
        <rect x={2070} y={480} width={14} height={180} rx={7} fill="#b9a382" />
        <rect x={2200} y={300} width={60} height={70} rx={6} fill="#ff8f6b" transform="rotate(-6 2230 335)" />
        <circle cx={2300} cy={240} r={14} fill="#5ea0a0" />
      </g>
      {/* baseboard */}
      <rect x={0} y={906} width={2600} height={18} fill="#c99868" />
    </g>
  );
};

// ---------------------------------------------------------------------------
// Floor: warm wooden planks converging to a vanishing point
// ---------------------------------------------------------------------------
export const Floor: React.FC = () => {
  const vpX = 960;
  const vpY = 120;
  const y0 = 920;
  const y1 = 2400;
  return (
    <g>
      <defs>
        <linearGradient id="floorG" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor="#8a5232" />
          <stop offset="35%" stopColor="#a8683f" />
          <stop offset="100%" stopColor="#7d4628" />
        </linearGradient>
        <radialGradient id="sunPatch" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#ffd28a" stopOpacity="0.55" />
          <stop offset="100%" stopColor="#ffd28a" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect x={0} y={y0} width={2600} height={y1 - y0} fill="url(#floorG)" />
      {Array.from({ length: 44 }).map((_, i) => {
        const xb = -1400 + i * 140;
        const t0 = (y0 - vpY) / (y1 - vpY);
        const xTop = vpX + (xb - vpX) * t0;
        return <line key={i} x1={xTop} y1={y0} x2={xb} y2={y1} stroke="#5e331d" strokeWidth={3} opacity={0.45} />;
      })}
      {Array.from({ length: 26 }).map((_, k) => {
        const y = y0 + 20 + Math.pow(k / 26, 1.4) * (y1 - y0);
        const t = (y - vpY) / (y1 - vpY);
        return (
          <g key={k}>
            {Array.from({ length: 43 }).map((__, j) => {
              if (random(`pj${k}-${j}`) > 0.28) return null;
              const xa = vpX + (-1400 + j * 140 - vpX) * t;
              const xb = vpX + (-1400 + (j + 1) * 140 - vpX) * t;
              return <line key={j} x1={xa} y1={y} x2={xb} y2={y} stroke="#5e331d" strokeWidth={2.5} opacity={0.4} />;
            })}
          </g>
        );
      })}
      {/* golden sunlight patch from the window */}
      <ellipse cx={720} cy={1260} rx={720} ry={260} fill="url(#sunPatch)" />
      {/* ambient occlusion at the wall */}
      <rect x={0} y={920} width={2600} height={40} fill="#3a1d0e" opacity={0.25} />
    </g>
  );
};

// ---------------------------------------------------------------------------
// Table (with legs, apron, grain and a small fruit bowl)
// ---------------------------------------------------------------------------
export const Table: React.FC = () => {
  const L = TABLE_LEFT;
  const R = TABLE_EDGE;
  const backY = TABLE_TOP - 50;
  const frontY = TABLE_TOP + 25;
  return (
    <g>
      <defs>
        <linearGradient id="tTop" x1="0" x2="1">
          <stop offset="0%" stopColor="#e3a36a" />
          <stop offset="40%" stopColor="#cf8c55" />
          <stop offset="100%" stopColor="#b06d3c" />
        </linearGradient>
        <linearGradient id="tApron" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stopColor="#9a5a30" />
          <stop offset="100%" stopColor="#6e3b1d" />
        </linearGradient>
        <linearGradient id="tLeg" x1="0" x2="1">
          <stop offset="0%" stopColor="#a8663a" />
          <stop offset="50%" stopColor="#8a4f2a" />
          <stop offset="100%" stopColor="#5e331a" />
        </linearGradient>
        <radialGradient id="tSheen" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#fff0c8" stopOpacity="0.55" />
          <stop offset="100%" stopColor="#fff0c8" stopOpacity="0" />
        </radialGradient>
        <filter id="tBlur" x="-20%" y="-50%" width="140%" height="200%">
          <feGaussianBlur stdDeviation="22" />
        </filter>
        <radialGradient id="orange" cx="35%" cy="30%" r="70%">
          <stop offset="0%" stopColor="#ffc26b" />
          <stop offset="100%" stopColor="#e0661e" />
        </radialGradient>
      </defs>
      {/* shadow on the floor */}
      <ellipse cx={(L + R) / 2 + 80} cy={1170} rx={720} ry={70} fill="#2a1206" opacity={0.45} filter="url(#tBlur)" />
      {/* back legs */}
      <rect x={L + 60} y={frontY} width={44} height={420} fill="#5e331a" />
      <rect x={R - 104} y={frontY} width={44} height={420} fill="#5e331a" />
      {/* front legs */}
      <path d={`M ${L + 10} 670 L ${L + 70} 670 L ${L + 62} 1180 L ${L + 18} 1180 Z`} fill="url(#tLeg)" />
      <path d={`M ${R - 70} 670 L ${R - 10} 670 L ${R - 18} 1180 L ${R - 62} 1180 Z`} fill="url(#tLeg)" />
      {/* apron */}
      <rect x={L - 10} y={frontY} width={R - L + 20} height={52} fill="url(#tApron)" />
      <rect x={L - 10} y={frontY} width={R - L + 20} height={5} fill="#c98550" opacity={0.7} />
      {/* top surface */}
      <path d={`M ${L + 20} ${backY} L ${R - 20} ${backY} L ${R + 10} ${frontY} L ${L - 10} ${frontY} Z`} fill="url(#tTop)" />
      {Array.from({ length: 7 }).map((_, i) => (
        <path
          key={i}
          d={`M ${L + 30} ${backY + 8 + i * 9} Q ${L + 400} ${backY + 3 + i * 9 + (i % 2) * 6} ${L + 700} ${backY + 10 + i * 9} T ${R - 20} ${backY + 6 + i * 9}`}
          stroke="#9a5a30"
          strokeWidth={1.6}
          fill="none"
          opacity={0.35}
        />
      ))}
      <ellipse cx={560} cy={TABLE_TOP - 10} rx={420} ry={32} fill="url(#tSheen)" />
      {/* fruit bowl */}
      <g>
        <ellipse cx={330} cy={TABLE_TOP + 4} rx={86} ry={12} fill="#3a1c0c" opacity={0.3} />
        <circle cx={300} cy={TABLE_TOP - 52} r={30} fill="url(#orange)" />
        <circle cx={350} cy={TABLE_TOP - 56} r={32} fill="url(#orange)" />
        <circle cx={326} cy={TABLE_TOP - 82} r={28} fill="#b8cf5a" />
        <path d={`M 250 ${TABLE_TOP - 50} Q 330 ${TABLE_TOP + 30} 410 ${TABLE_TOP - 50} Z`} fill="#f3ead8" />
        <path d={`M 262 ${TABLE_TOP - 44} Q 300 ${TABLE_TOP - 14} 320 ${TABLE_TOP - 12}`} stroke="#ffffff" strokeWidth={5} fill="none" opacity={0.6} />
      </g>
    </g>
  );
};
