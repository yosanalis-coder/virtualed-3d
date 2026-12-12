import React from "react";
import { PANDA_SCALE, PandaState, TABLE_TOP } from "./timeline";

const INK = "#231d25";

const rotP = (x: number, y: number, deg: number, ox: number, oy: number) => {
  const r = (deg * Math.PI) / 180;
  const dx = x - ox;
  const dy = y - oy;
  return { x: ox + dx * Math.cos(r) - dy * Math.sin(r), y: oy + dx * Math.sin(r) + dy * Math.cos(r) };
};

const PandaDefs: React.FC = () => (
  <defs>
    <radialGradient id="pFur" cx="36%" cy="28%" r="80%">
      <stop offset="0%" stopColor="#fffdf6" />
      <stop offset="45%" stopColor="#f8efe4" />
      <stop offset="80%" stopColor="#dccfd3" />
      <stop offset="100%" stopColor="#b9a9bb" />
    </radialGradient>
    <radialGradient id="pHeadFur" cx="38%" cy="30%" r="78%">
      <stop offset="0%" stopColor="#ffffff" />
      <stop offset="50%" stopColor="#fbf3e9" />
      <stop offset="85%" stopColor="#e2d4d6" />
      <stop offset="100%" stopColor="#c2b2c2" />
    </radialGradient>
    <radialGradient id="pBlack" cx="35%" cy="30%" r="80%">
      <stop offset="0%" stopColor="#5a5060" />
      <stop offset="55%" stopColor="#2d2630" />
      <stop offset="100%" stopColor="#17131a" />
    </radialGradient>
    <radialGradient id="pIris" cx="45%" cy="40%" r="65%">
      <stop offset="0%" stopColor="#8a5a34" />
      <stop offset="55%" stopColor="#3b2314" />
      <stop offset="100%" stopColor="#0d0706" />
    </radialGradient>
    <linearGradient id="pRim" x1="0" x2="1" y1="0" y2="0">
      <stop offset="0%" stopColor="#ffc27a" stopOpacity="0.85" />
      <stop offset="22%" stopColor="#ffc27a" stopOpacity="0" />
      <stop offset="85%" stopColor="#7d6aa8" stopOpacity="0" />
      <stop offset="100%" stopColor="#7d6aa8" stopOpacity="0.25" />
    </linearGradient>
    <radialGradient id="pMuzzle" cx="50%" cy="35%" r="70%">
      <stop offset="0%" stopColor="#ffffff" />
      <stop offset="100%" stopColor="#efe4da" />
    </radialGradient>
    <filter id="pSoft" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="6" />
    </filter>
    <filter id="pShadow" x="-50%" y="-100%" width="200%" height="300%">
      <feGaussianBlur stdDeviation="10" />
    </filter>
  </defs>
);

const Eye: React.FC<{ cx: number; cy: number; side: 1 | -1; s: PandaState }> = ({ cx, cy, side, s }) => {
  const open = 1 - s.blink;
  const ix = s.lookX * 6;
  const iy = s.lookY * 6;
  return (
    <g>
      {/* droopy eye patch */}
      <ellipse cx={cx} cy={cy} rx={33} ry={42} fill="url(#pBlack)" transform={`rotate(${side * -28} ${cx} ${cy})`} />
      <g transform={`translate(0 ${cy}) scale(1 ${Math.max(open, 0.06)}) translate(0 ${-cy})`}>
        <ellipse cx={cx + ix * 0.4} cy={cy + 2} rx={21} ry={23} fill="#fbf7f2" />
        <circle cx={cx + ix} cy={cy + 3 + iy} r={16} fill="url(#pIris)" />
        <circle cx={cx + ix} cy={cy + 3 + iy} r={8} fill="#060304" />
        <circle cx={cx + ix - 6} cy={cy - 4 + iy} r={6.5} fill="#ffffff" />
        <circle cx={cx + ix + 6} cy={cy + 9 + iy} r={2.8} fill="#ffffff" opacity={0.85} />
      </g>
      {s.blink > 0.55 ? (
        <path
          d={`M ${cx - 18} ${cy + 2} Q ${cx} ${cy + 12} ${cx + 18} ${cy + 2}`}
          stroke="#f4ece4"
          strokeWidth={3.5}
          strokeLinecap="round"
          fill="none"
        />
      ) : null}
    </g>
  );
};

const Mouth: React.FC<{ x: number; y: number; s: PandaState }> = ({ x, y, s }) => {
  if (s.mouth === "o") {
    return (
      <g>
        <ellipse cx={x} cy={y + 10} rx={11} ry={14} fill="#4a1a22" />
        <ellipse cx={x} cy={y + 17} rx={7} ry={5} fill="#e0707d" />
      </g>
    );
  }
  if (s.mouth === "grin") {
    return (
      <g>
        <path d={`M ${x - 18} ${y} Q ${x} ${y + 24} ${x + 18} ${y} Z`} fill="#4a1a22" />
        <ellipse cx={x} cy={y + 11} rx={8} ry={4.5} fill="#e0707d" />
      </g>
    );
  }
  if (s.mouth === "smirk") {
    return (
      <path
        d={`M ${x - 14} ${y + 3} Q ${x + 2} ${y + 10} ${x + 18} ${y - 6}`}
        stroke={INK}
        strokeWidth={4}
        fill="none"
        strokeLinecap="round"
      />
    );
  }
  return (
    <path
      d={`M ${x - 15} ${y} Q ${x - 7} ${y + 10} ${x} ${y + 1} Q ${x + 7} ${y + 10} ${x + 15} ${y}`}
      stroke={INK}
      strokeWidth={4}
      fill="none"
      strokeLinecap="round"
    />
  );
};

export const Panda: React.FC<{ s: PandaState }> = ({ s }) => {
  const drop = s.sit * 42;
  const leanO = { x: 0, y: -40 };
  const lean = s.lean;
  const lx = s.lookX;
  const ly = s.lookY;

  // feet
  const liftL = s.walking * Math.max(0, Math.sin(s.walk)) * 18;
  const liftR = s.walking * Math.max(0, -Math.sin(s.walk)) * 18;
  const fwdL = s.walking * Math.cos(s.walk) * 10;
  const footSpreadX = 40 + s.sit * 26;
  const footY = -22 + s.sit * 6;

  // body transform
  const bodyT = `translate(0 ${s.bob}) rotate(${lean} ${leanO.x} ${leanO.y}) translate(0 ${-40}) scale(${1 + s.squash} ${1 - s.squash}) translate(0 40)`;

  // arms: shoulder positions after lean
  const shoulderY = -188 + drop;
  const shL = rotP(-80, shoulderY + s.bob, lean, leanO.x, leanO.y);
  const shR = rotP(80, shoulderY + s.bob, lean, leanO.x, leanO.y);
  const swing = s.walking * Math.sin(s.walk) * 12;
  let pawL = rotP(-98 - swing * 0.3, -100 + drop * 0.75 + s.bob + Math.abs(swing) * 0.2, lean, leanO.x, leanO.y);
  pawL = { x: pawL.x + swing, y: pawL.y };
  let pawR = rotP(98, -100 + drop * 0.75 + s.bob, lean, leanO.x, leanO.y);
  pawR = { x: pawR.x - swing, y: pawR.y };

  // paws to cheeks ("oops!")
  const ck = s.pawsToCheeks;
  if (ck > 0) {
    const cL = rotP(-92 + lx * 10, -246 + drop + s.bob, lean, leanO.x, leanO.y);
    const cR = rotP(92 + lx * 10, -246 + drop + s.bob, lean, leanO.x, leanO.y);
    pawL = { x: pawL.x + (cL.x - pawL.x) * ck, y: pawL.y + (cL.y - pawL.y) * ck };
    pawR = { x: pawR.x + (cR.x - pawR.x) * ck, y: pawR.y + (cR.y - pawR.y) * ck };
  }

  // raised paw pushing the glass (world -> local)
  let padShow = 0;
  if (s.armR) {
    const t = { x: (s.armR.x - s.x) / PANDA_SCALE, y: (s.armR.y - TABLE_TOP) / PANDA_SCALE };
    // arc the paw upward on its way to the glass
    const w = s.armR.w;
    const arc = Math.sin(w * Math.PI) * -45;
    pawR = { x: pawR.x + (t.x - pawR.x) * w, y: pawR.y + (t.y - pawR.y) * w + arc };
    padShow = w;
  }

  const Arm = ({ a, b, pad }: { a: { x: number; y: number }; b: { x: number; y: number }; pad: number }) => (
    <g>
      <path d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke={INK} strokeWidth={56} strokeLinecap="round" />
      <path
        d={`M ${a.x - 6} ${a.y - 6} L ${b.x - 6} ${b.y - 6}`}
        stroke="#4b4250"
        strokeWidth={14}
        strokeLinecap="round"
        opacity={0.45}
      />
      <circle cx={b.x} cy={b.y} r={31} fill="url(#pBlack)" />
      {pad > 0 ? (
        <g opacity={pad}>
          <ellipse cx={b.x + 6} cy={b.y + 4} rx={13} ry={11} fill="#c78f97" />
          <circle cx={b.x + 18} cy={b.y - 12} r={5} fill="#c78f97" />
          <circle cx={b.x + 6} cy={b.y - 18} r={5} fill="#c78f97" />
          <circle cx={b.x - 7} cy={b.y - 14} r={5} fill="#c78f97" />
        </g>
      ) : null}
    </g>
  );

  const headCx = 0;
  const headCy = -292 + drop;

  return (
    <g transform={`translate(${s.x} ${TABLE_TOP}) scale(${PANDA_SCALE})`}>
      <PandaDefs />
      {/* contact + cast shadow (light from the window on the left) */}
      <ellipse cx={60} cy={4} rx={150} ry={18} fill="#3a1c0c" opacity={0.28} filter="url(#pShadow)" />
      <ellipse cx={0} cy={2} rx={95} ry={12} fill="#2a1408" opacity={0.45} filter="url(#pSoft)" />

      {/* feet */}
      {[
        { x: -footSpreadX + fwdL, lift: liftL },
        { x: footSpreadX - fwdL, lift: liftR },
      ].map((ft, i) => (
        <g key={i}>
          <ellipse cx={ft.x} cy={footY - ft.lift} rx={38} ry={30 + s.sit * 4} fill="url(#pBlack)" />
          <g opacity={s.sit}>
            <ellipse cx={ft.x} cy={footY - ft.lift + 6} rx={17} ry={13} fill="#c78f97" />
            {[-16, 0, 16].map((dx) => (
              <circle key={dx} cx={ft.x + dx} cy={footY - ft.lift - 15 + Math.abs(dx) * 0.25} r={6} fill="#c78f97" />
            ))}
          </g>
        </g>
      ))}

      {/* body */}
      <g transform={bodyT}>
        <ellipse cx={0} cy={-125 + drop} rx={102} ry={112 - s.sit * 8} fill="url(#pFur)" />
        <ellipse cx={0} cy={-125 + drop} rx={102} ry={112 - s.sit * 8} fill="url(#pRim)" />
        {/* tummy highlight */}
        <ellipse cx={-14} cy={-118 + drop} rx={52} ry={58} fill="#ffffff" opacity={0.35} filter="url(#pSoft)" />
        {/* shoulder band */}
        <path
          d={`M -102 ${-142 + drop} Q 0 ${-230 + drop} 102 ${-142 + drop} L 96 ${-198 + drop} Q 0 ${-268 + drop} -96 ${-198 + drop} Z`}
          fill="url(#pBlack)"
        />
      </g>

      {/* arms */}
      <Arm a={shL} b={pawL} pad={0} />
      <Arm a={shR} b={pawR} pad={padShow} />

      {/* head */}
      <g transform={bodyT}>
        <g transform={`rotate(${lx * 4 + Math.sin(s.walk) * s.walking * 2} ${headCx} ${headCy + 80})`}>
          {/* ears */}
          {[
            { x: -84 - lx * 6, r: s.earL, side: -1 },
            { x: 84 - lx * 6, r: s.earR, side: 1 },
          ].map((e) => (
            <g key={e.side} transform={`rotate(${e.r} ${e.x} ${headCy - 40})`}>
              <circle cx={e.x} cy={headCy - 80} r={40} fill="url(#pBlack)" />
              <circle cx={e.x + e.side * -3} cy={headCy - 78} r={20} fill="#3e3442" />
            </g>
          ))}
          <ellipse cx={headCx} cy={headCy} rx={124} ry={106} fill="url(#pHeadFur)" />
          <ellipse cx={headCx} cy={headCy} rx={124} ry={106} fill="url(#pRim)" />
          {/* fluffy cheek bulges */}
          <ellipse cx={-92} cy={headCy + 38} rx={46} ry={40} fill="url(#pHeadFur)" />
          <ellipse cx={92} cy={headCy + 38} rx={46} ry={40} fill="url(#pHeadFur)" />
          <ellipse cx={-30} cy={headCy - 58} rx={48} ry={26} fill="#ffffff" opacity={0.55} filter="url(#pSoft)" />

          <Eye cx={-48 + lx * 16} cy={headCy - 4 + ly * 5} side={-1} s={s} />
          <Eye cx={48 + lx * 16} cy={headCy - 4 + ly * 5} side={1} s={s} />

          {/* blush */}
          <ellipse cx={-80 + lx * 12} cy={headCy + 36} rx={22} ry={13} fill="#ff8f9c" opacity={0.5} filter="url(#pSoft)" />
          <ellipse cx={80 + lx * 12} cy={headCy + 36} rx={22} ry={13} fill="#ff8f9c" opacity={0.5} filter="url(#pSoft)" />

          {/* muzzle */}
          <ellipse cx={lx * 20} cy={headCy + 44 + ly * 4} rx={50} ry={36} fill="url(#pMuzzle)" />
          <path
            d={`M ${lx * 22 - 17} ${headCy + 28 + ly * 4} Q ${lx * 22} ${headCy + 22 + ly * 4} ${lx * 22 + 17} ${headCy + 28 + ly * 4} Q ${lx * 22 + 6} ${headCy + 46 + ly * 4} ${lx * 22} ${headCy + 46 + ly * 4} Q ${lx * 22 - 6} ${headCy + 46 + ly * 4} ${lx * 22 - 17} ${headCy + 28 + ly * 4} Z`}
            fill={INK}
          />
          <ellipse cx={lx * 22 - 5} cy={headCy + 29 + ly * 4} rx={6} ry={3} fill="#ffffff" opacity={0.6} />
          <Mouth x={lx * 22} y={headCy + 52 + ly * 4} s={s} />
        </g>
      </g>

      {/* paws over the cheeks ("oops!") sit in front of the head */}
      {ck > 0.02
        ? [pawL, pawR].map((p, i) => (
            <g key={i} opacity={Math.min(1, ck * 1.5)}>
              <circle cx={p.x} cy={p.y} r={33} fill="url(#pBlack)" />
              <ellipse cx={p.x + (i === 0 ? 6 : -6)} cy={p.y + 6} rx={12} ry={10} fill="#c78f97" opacity={0.0} />
            </g>
          ))
        : null}
    </g>
  );
};
