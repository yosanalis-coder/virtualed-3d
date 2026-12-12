import { Easing, interpolate, random } from "remotion";

// ---------------------------------------------------------------------------
// World constants (world space is 1920 x 2400, the camera frames 1920 x 1080)
// ---------------------------------------------------------------------------
export const FPS = 30;
export const DURATION = 360;
export const WORLD_W = 2600;
export const WORLD_H = 2400;

export const TABLE_TOP = 600; // y where things stand on the table
export const TABLE_LEFT = 230;
export const TABLE_EDGE = 1450; // right edge the glass tips over
export const GROUND_Y = 1560; // where the glass hits the floor (on the rug)

export const RUG_CX = 1250;
export const RUG_CY = 1745;
export const RUG_SQUASH = 0.55; // vertical foreshortening of the floor plane

export const GLASS_H = 170;
export const GLASS_BOTTOM_HW = 42;
export const GLASS_TOP_HW = 52;

export const PANDA_SCALE = 0.8;

// Physics: 1 m ~= 1400 px, real gravity, played back in slow motion.
const PX_PER_M = 1400;
export const G = 9.81 * PX_PER_M;
export const FALL_SLOW = 0.3; // fall plays at 30% speed
export const SPLASH_SLOW = 0.3;

const clampOpt = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const lerp = (f: number, input: number[], output: number[], easing?: (t: number) => number) =>
  interpolate(f, input, output, { ...clampOpt, easing });

const easeInOut = Easing.inOut(Easing.cubic);
const easeOut = Easing.out(Easing.cubic);

// ---------------------------------------------------------------------------
// Glass
// ---------------------------------------------------------------------------
const PUSH_START = 195;
const PUSH_END = 228;
const TIP_END = 240;
const GLASS_START_X = 1310;
const GLASS_PUSHED_X = 1430;
const CENTER_OFF = GLASS_H / 2;

const rot = (x: number, y: number, deg: number) => {
  const r = (deg * Math.PI) / 180;
  return { x: x * Math.cos(r) - y * Math.sin(r), y: x * Math.sin(r) + y * Math.cos(r) };
};

const TIP_ANGLE = 32;
const tipCenter = (deg: number) => {
  const v = rot(GLASS_PUSHED_X - TABLE_EDGE, -CENTER_OFF, deg);
  return { x: TABLE_EDGE + v.x, y: TABLE_TOP + v.y };
};
const FALL_START = tipCenter(TIP_ANGLE);
const FALL_VX = 250; // px/s horizontal push off the edge
const FALL_VY0 = 160;
const FALL_OMEGA = 300; // deg/s tumble
const IMPACT_CENTER_Y = GROUND_Y - 45;

// Solve 0.5 g t^2 + vy0 t - dy = 0
const dyFall = IMPACT_CENTER_Y - FALL_START.y;
export const TAU_IMPACT = (-FALL_VY0 + Math.sqrt(FALL_VY0 ** 2 + 2 * G * dyFall)) / G;
export const F_IMPACT = TIP_END + (TAU_IMPACT / FALL_SLOW) * FPS;
export const IMPACT = {
  x: FALL_START.x + FALL_VX * TAU_IMPACT,
  y: GROUND_Y,
};

export type GlassState = {
  x: number;
  y: number; // center
  angle: number;
  fill: number; // 0..1 water level
  broken: boolean;
};

export const glassState = (f: number): GlassState => {
  const fill = lerp(f, [228, 262], [0.72, 0.12], Easing.in(Easing.quad));
  if (f < PUSH_START) {
    return { x: GLASS_START_X, y: TABLE_TOP - CENTER_OFF, angle: 0, fill, broken: false };
  }
  if (f < PUSH_END) {
    const x = lerp(f, [PUSH_START, PUSH_END], [GLASS_START_X, GLASS_PUSHED_X], Easing.inOut(Easing.sin));
    // tiny rocking wobble while it scrapes along the wood
    const wob = Math.sin((f - PUSH_START) * 0.9) * 1.2 * lerp(f, [PUSH_START, PUSH_START + 6], [0, 1]);
    return { x, y: TABLE_TOP - CENTER_OFF, angle: wob, fill, broken: false };
  }
  if (f < TIP_END) {
    const a = lerp(f, [PUSH_END, TIP_END], [0, TIP_ANGLE], Easing.in(Easing.quad));
    const c = tipCenter(a);
    return { x: c.x, y: c.y, angle: a, fill, broken: false };
  }
  const tau = Math.min(((f - TIP_END) / FPS) * FALL_SLOW, TAU_IMPACT);
  return {
    x: FALL_START.x + FALL_VX * tau,
    y: FALL_START.y + FALL_VY0 * tau + 0.5 * G * tau * tau,
    angle: TIP_ANGLE + FALL_OMEGA * tau,
    fill,
    broken: f >= F_IMPACT,
  };
};

export const glassMouth = (g: GlassState) => {
  const v = rot(0, -CENTER_OFF + 6, g.angle);
  return { x: g.x + v.x, y: g.y + v.y, dir: rot(0, -1, g.angle) };
};

// ---------------------------------------------------------------------------
// Water stream pouring out while the glass tips and falls
// ---------------------------------------------------------------------------
export type Drop = { x: number; y: number; vx: number; vy: number; r: number; alive: boolean };

const STREAM_N = 70;
const STREAM_START = 231;
const STREAM_END = 270;
export const streamDrops = (f: number): Drop[] => {
  const out: Drop[] = [];
  for (let i = 0; i < STREAM_N; i++) {
    const fe = STREAM_START + (i / STREAM_N) * (STREAM_END - STREAM_START);
    if (f < fe) continue;
    const g0 = glassState(fe);
    const g1 = glassState(fe + 0.5);
    const dtSim = (0.5 / FPS) * FALL_SLOW;
    const gvx = (g1.x - g0.x) / dtSim;
    const gvy = (g1.y - g0.y) / dtSim;
    const m = glassMouth(g0);
    const spread = (random(`sd${i}`) - 0.5) * 120;
    const vx = gvx * 0.9 + m.dir.x * 160 + spread;
    const vy = Math.min(gvy, 900) * 0.9 + m.dir.y * 160 + (random(`sv${i}`) - 0.5) * 80;
    const t = ((f - fe) / FPS) * FALL_SLOW;
    const y = m.y + vy * t + 0.5 * G * t * t;
    const groundY = GROUND_Y + (random(`sg${i}`) - 0.3) * 40;
    out.push({
      x: m.x + vx * t,
      y,
      vx,
      vy: vy + G * t,
      r: 4 + random(`sr${i}`) * 9,
      alive: y < groundY,
    });
  }
  return out;
};

// ---------------------------------------------------------------------------
// Shards & splash droplets (ballistic with bounces on the floor plane)
// ---------------------------------------------------------------------------
export type Particle = {
  x: number;
  y: number;
  vx: number;
  vy: number;
  rot: number;
  landed: boolean;
  rest: number;
  seed: number;
};

const simulate = (
  seed: string,
  vx0: number,
  vy0: number,
  rest: number,
  bounce: number,
  t: number,
  ox: number,
  oy: number,
) => {
  let x = ox;
  let y = oy;
  let vx = vx0;
  let vy = vy0;
  let landed = false;
  const dt = 1 / 480;
  for (let s = 0; s < t; s += dt) {
    vy += G * dt;
    x += vx * dt;
    y += vy * dt;
    if (y > rest) {
      y = rest;
      if (Math.abs(vy) < 120 || bounce === 0) {
        vy = 0;
        vx *= 0.9;
        landed = true;
      } else {
        vy = -vy * bounce;
        vx *= 0.6;
      }
    }
  }
  void seed;
  return { x, y, vx, vy, landed };
};

export const splashTime = (f: number) => Math.max(0, ((f - F_IMPACT) / FPS) * SPLASH_SLOW);

export const SHARD_N = 30;
export const shards = (f: number): Particle[] => {
  const t = splashTime(f);
  const out: Particle[] = [];
  for (let i = 0; i < SHARD_N; i++) {
    const vx = (random(`hx${i}`) - 0.5) * 1300;
    const vy = -250 - random(`hy${i}`) * 750;
    const rest = GROUND_Y + (random(`hr${i}`) - 0.35) * 110;
    const s = simulate(`h${i}`, vx, vy, rest, 0.35, t, IMPACT.x + (random(`ho${i}`) - 0.5) * 60, GROUND_Y - 30);
    const spin = (random(`hs${i}`) - 0.5) * 1400;
    out.push({ ...s, rot: random(`h0${i}`) * 360 + spin * Math.min(t, s.landed ? t * 0.6 : t), rest, seed: i });
  }
  return out;
};

export const SPLASH_N = 110;
export const splashDrops = (f: number): Particle[] => {
  const t = splashTime(f);
  const out: Particle[] = [];
  for (let i = 0; i < SPLASH_N; i++) {
    const ang = random(`da${i}`) * Math.PI; // upper hemisphere
    const sp = 400 + random(`ds${i}`) * 1100;
    const vx = Math.cos(ang) * sp * 1.1;
    const vy = -Math.sin(ang) * sp - 150;
    const rest = GROUND_Y + (random(`dr${i}`) - 0.4) * 160;
    const s = simulate(`d${i}`, vx, vy, rest, 0, t, IMPACT.x + (random(`dx${i}`) - 0.5) * 50, GROUND_Y - 20);
    out.push({ ...s, rot: 0, rest, seed: i });
  }
  return out;
};

// ---------------------------------------------------------------------------
// Panda
// ---------------------------------------------------------------------------
export type Mouth = "smile" | "smirk" | "o" | "grin";
export type PandaState = {
  x: number;
  sit: number;
  walk: number; // radians of gait phase (0 = not walking)
  walking: number; // 0..1 blend
  lookX: number;
  lookY: number;
  blink: number;
  earL: number;
  earR: number;
  mouth: Mouth;
  lean: number;
  bob: number;
  armR: { x: number; y: number; w: number } | null; // world target for raised paw + blend weight
  pawsToCheeks: number;
  squash: number;
};

export const WALK_START = 75;
export const WALK_END = 150;
export const STEP = 12.5;
export const FOOTSTEP_FRAMES = [1, 2, 3, 4, 5, 6].map((k) => Math.round(WALK_START + k * STEP));
export const PANDA_START_X = 560;
export const PANDA_WALK_END_X = 1150;

const blinkAt = (f: number, at: number) => {
  const d = Math.abs(f - at);
  return d > 3 ? 0 : 1 - d / 3;
};

export const BLINK_FRAMES = [16, 42, 128, 166, 214];

export const pandaState = (f: number): PandaState => {
  const sit = lerp(f, [56, 74], [1, 0], easeInOut);

  let x = lerp(f, [WALK_START, WALK_END], [PANDA_START_X, PANDA_WALK_END_X], Easing.inOut(Easing.sin));
  x += lerp(f, [PUSH_START, PUSH_END], [0, 75], Easing.inOut(Easing.sin));

  const walking = lerp(f, [WALK_START - 3, WALK_START + 4, WALK_END - 4, WALK_END + 2], [0, 1, 1, 0]);
  const walk = f > WALK_START ? ((f - WALK_START) / STEP) * Math.PI : 0;
  // two small steps during the push
  const pushStep = f > PUSH_START && f < PUSH_END ? Math.sin(((f - PUSH_START) / (PUSH_END - PUSH_START)) * Math.PI * 2) : 0;

  let blink = 0;
  for (const b of BLINK_FRAMES) blink = Math.max(blink, blinkAt(f, b));

  // ear wiggle during the intro + perk when the glass falls
  const wigEnv = lerp(f, [22, 28, 40, 48], [0, 1, 1, 0]);
  const wig = Math.sin((f - 22) * 0.95) * 14 * wigEnv;
  const perk = lerp(f, [240, 252, 300, 330], [0, 1, 1, 0.4]);
  const earL = wig - perk * 14;
  const earR = -wig * 0.9 + perk * 14;

  // gaze
  const lookX = interpolate(
    f,
    [0, 56, 70, 150, 158, 170, 182, 192, 236, 250, 330],
    [0, 0, 0.75, 0.75, 0.2, 0, 0, 0.85, 0.85, 1, 1],
    { ...clampOpt, easing: easeInOut },
  );
  const lookY = interpolate(f, [0, 186, 196, 236, 252, 330], [0, 0, 0.35, 0.35, 1, 1], {
    ...clampOpt,
    easing: easeInOut,
  });

  let mouth: Mouth = "smile";
  if (f >= 162 && f < 192) mouth = "smirk";
  if (f >= 244) mouth = "o";
  if (f < 50 && f > 30) mouth = "grin";

  const lean = lerp(f, [186, 200, 228, 242, 258, 300], [0, 4, 9, 6, 12, 10], easeInOut);

  // raised paw follows the glass
  let armR: PandaState["armR"] = null;
  const raise = lerp(f, [176, 196], [0, 1], easeInOut);
  const release = lerp(f, [228, 242], [1, 0], easeInOut);
  if (raise > 0 && release > 0) {
    const g = glassState(Math.min(f, PUSH_END));
    armR = { x: g.x - GLASS_BOTTOM_HW - 14, y: TABLE_TOP - 92, w: raise * release };
  }

  const pawsToCheeks = lerp(f, [244, 256], [0, 1], Easing.out(Easing.back(1.6)));
  const squash = lerp(f, [240, 246, 254], [0, 1, 0], easeOut) * 0.06;

  const bob = walking * -Math.abs(Math.sin(walk)) * 9 + pushStep * -3;

  return {
    x,
    sit,
    walk: walk + (f > PUSH_START && f < PUSH_END ? ((f - PUSH_START) / 16.5) * Math.PI : 0),
    walking: Math.max(walking, f > PUSH_START + 2 && f < PUSH_END - 2 ? 0.6 : 0),
    lookX,
    lookY,
    blink,
    earL,
    earR,
    mouth,
    lean,
    bob,
    armR,
    pawsToCheeks,
    squash,
  };
};

export { PUSH_START, PUSH_END, TIP_END };

// ---------------------------------------------------------------------------
// Camera: monotone cubic interpolation through keyframes (smooth, no overshoot)
// ---------------------------------------------------------------------------
type Key = { f: number; cx: number; cy: number; s: number };
const KEYS: Key[] = [
  { f: 0, cx: 940, cy: 560, s: 1.0 },
  { f: 60, cx: 900, cy: 540, s: 1.07 },
  { f: 150, cx: 1140, cy: 450, s: 1.32 },
  { f: 196, cx: 1270, cy: 470, s: 1.55 },
  { f: 232, cx: 1340, cy: 500, s: 1.5 },
  { f: 258, cx: 1420, cy: 900, s: 1.08 },
  { f: F_IMPACT, cx: 1500, cy: 1360, s: 1.22 },
  { f: 300, cx: 1460, cy: 1420, s: 1.18 },
  { f: 342, cx: 1250, cy: 1745, s: 1.26 },
  { f: 360, cx: 1250, cy: 1750, s: 1.3 },
];

const monotone = (xs: number[], ys: number[], x: number) => {
  const n = xs.length;
  if (x <= xs[0]) return ys[0];
  if (x >= xs[n - 1]) return ys[n - 1];
  const d: number[] = [];
  const m: number[] = [];
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m.push(0);
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) m.push(0);
    else {
      const w1 = 2 * (xs[i + 1] - xs[i]) + (xs[i] - xs[i - 1]);
      const w2 = (xs[i + 1] - xs[i]) + 2 * (xs[i] - xs[i - 1]);
      m.push((w1 + w2) / (w1 / d[i - 1] + w2 / d[i]));
    }
  }
  m.push(0);
  let i = 0;
  while (x > xs[i + 1]) i++;
  const h = xs[i + 1] - xs[i];
  const t = (x - xs[i]) / h;
  const t2 = t * t;
  const t3 = t2 * t;
  return (
    (2 * t3 - 3 * t2 + 1) * ys[i] +
    (t3 - 2 * t2 + t) * h * m[i] +
    (-2 * t3 + 3 * t2) * ys[i + 1] +
    (t3 - t2) * h * m[i + 1]
  );
};

export const camera = (f: number) => {
  const xs = KEYS.map((k) => k.f);
  let cx = monotone(xs, KEYS.map((k) => k.cx), f);
  let cy = monotone(xs, KEYS.map((k) => k.cy), f);
  const s = monotone(xs, KEYS.map((k) => k.s), f);
  // gentle handheld breathing
  cx += Math.sin(f * 0.031) * 3 + Math.sin(f * 0.073 + 1) * 1.5;
  cy += Math.sin(f * 0.027 + 2) * 2.5 + Math.sin(f * 0.061) * 1.2;
  // impact shake
  const k = f - F_IMPACT;
  if (k > 0 && k < 14) {
    const a = 9 * Math.exp(-k / 4);
    cx += Math.sin(k * 2.7) * a;
    cy += Math.cos(k * 3.3) * a;
  }
  return { cx, cy, s };
};

// Depth of field: blur per depth layer (px in screen space)
export const dof = (f: number) => {
  const end = lerp(f, [258, F_IMPACT, 340], [0, 0.55, 1], easeInOut);
  return {
    bg: 7 + end * 4,
    floor: lerp(f, [0, 250], [3.5, 3.5]) * (1 - end),
    mid: end * 3.2,
  };
};
