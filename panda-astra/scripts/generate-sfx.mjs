// Procedural sound-effect generator.
// Synthesizes every SFX used in the video as 44.1 kHz 16-bit stereo WAV files
// in public/sfx, so the project has no external audio dependencies.
// Run: node scripts/generate-sfx.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const SR = 44100;
const outDir = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "public", "sfx");
fs.mkdirSync(outDir, { recursive: true });

// Deterministic PRNG so the sounds are identical on every run.
let seed = 1337;
const rand = () => {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
};
const noise = () => rand() * 2 - 1;

const buf = (sec) => new Float32Array(Math.ceil(sec * SR));

// One-pole filters
const lowpass = (x, cutoff) => {
  const y = new Float32Array(x.length);
  let prev = 0;
  for (let i = 0; i < x.length; i++) {
    const fc = typeof cutoff === "function" ? cutoff(i / SR) : cutoff;
    const a = 1 - Math.exp((-2 * Math.PI * fc) / SR);
    prev += a * (x[i] - prev);
    y[i] = prev;
  }
  return y;
};
const highpass = (x, cutoff) => {
  const lp = lowpass(x, cutoff);
  return x.map((v, i) => v - lp[i]);
};
// RBJ biquad band-pass
const bandpass = (x, f0, q) => {
  const y = new Float32Array(x.length);
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let i = 0; i < x.length; i++) {
    const fc = typeof f0 === "function" ? f0(i / SR) : f0;
    const w0 = (2 * Math.PI * fc) / SR;
    const alpha = Math.sin(w0) / (2 * q);
    const b0 = alpha, b2 = -alpha, a0 = 1 + alpha, a1 = -2 * Math.cos(w0), a2 = 1 - alpha;
    const v = (b0 * x[i] + b2 * x2 - a1 * y1 - a2 * y2) / a0;
    x2 = x1; x1 = x[i]; y2 = y1; y1 = v;
    y[i] = v;
  }
  return y;
};

// Small Schroeder reverb -> returns [L, R]
const reverb = (x, wet = 0.3, size = 1) => {
  const combs = [1557, 1617, 1491, 1422, 1277, 1356].map((d) => Math.round(d * size));
  const process = (offset) => {
    const out = new Float32Array(x.length);
    for (const d0 of combs) {
      const d = d0 + offset;
      const line = new Float32Array(d);
      let idx = 0, filt = 0;
      for (let i = 0; i < x.length; i++) {
        const o = line[idx];
        filt = o * 0.75 + filt * 0.25;
        line[idx] = x[i] + filt * 0.8;
        idx = (idx + 1) % d;
        out[i] += o / combs.length;
      }
    }
    for (const d of [225, 556, 441]) {
      const line = new Float32Array(d + offset);
      let idx = 0;
      for (let i = 0; i < out.length; i++) {
        const b = line[idx];
        const v = -out[i] * 0.5 + b;
        line[idx] = out[i] + b * 0.5;
        idx = (idx + 1) % line.length;
        out[i] = v;
      }
    }
    return out.map((v, i) => x[i] * (1 - wet) + v * wet * 2.2);
  };
  return [process(0), process(23)];
};

const normalize = (chs, peak = 0.89) => {
  let m = 0;
  for (const c of chs) for (const v of c) m = Math.max(m, Math.abs(v));
  const g = m > 0 ? peak / m : 1;
  return chs.map((c) => c.map((v) => v * g));
};

const writeWav = (name, chs) => {
  const [L, R] = chs.length === 1 ? [chs[0], chs[0]] : chs;
  const n = L.length;
  const data = Buffer.alloc(n * 4);
  for (let i = 0; i < n; i++) {
    data.writeInt16LE(Math.round(Math.max(-1, Math.min(1, L[i])) * 32767), i * 4);
    data.writeInt16LE(Math.round(Math.max(-1, Math.min(1, R[i])) * 32767), i * 4 + 2);
  }
  const h = Buffer.alloc(44);
  h.write("RIFF", 0); h.writeUInt32LE(36 + data.length, 4); h.write("WAVE", 8);
  h.write("fmt ", 12); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(2, 22);
  h.writeUInt32LE(SR, 24); h.writeUInt32LE(SR * 4, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(16, 34);
  h.write("data", 36); h.writeUInt32LE(data.length, 40);
  fs.writeFileSync(path.join(outDir, name), Buffer.concat([h, data]));
  console.log("wrote", name, (n / SR).toFixed(2) + "s");
};

const env = (t, a, d) => (t < a ? t / a : Math.exp(-(t - a) / d));

// 1. Soft padded footstep
{
  const x = buf(0.35);
  const n = lowpass(x.map(() => noise()), 900);
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    const thump = Math.sin(2 * Math.PI * (70 + 40 * Math.exp(-t * 30)) * t) * env(t, 0.006, 0.05);
    x[i] = thump * 0.9 + n[i] * env(t, 0.004, 0.035) * 2.5;
  }
  writeWav("footstep.wav", normalize(reverb(lowpass(x, 2500), 0.12, 0.6), 0.8));
}

// 2. Glass sliding across wood
{
  const dur = 1.6;
  const x = buf(dur);
  const raw = x.map(() => noise());
  const band = bandpass(raw, (t) => 2300 + 500 * Math.sin(t * 7), 3);
  const low = bandpass(raw, 420, 2);
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    const e = Math.min(1, t / 0.25) * Math.min(1, (dur - t) / 0.35);
    const grain = 0.6 + 0.4 * Math.sin(2 * Math.PI * 23 * t + Math.sin(t * 40));
    const squeak = Math.sin(2 * Math.PI * (1650 + 120 * Math.sin(t * 5)) * t) * 0.05 * (0.5 + 0.5 * Math.sin(t * 9));
    x[i] = (band[i] * 1.2 * grain + low[i] * 0.6 + squeak) * e;
  }
  writeWav("slide.wav", normalize(reverb(x, 0.15, 0.7), 0.7));
}

// 3. Slow-motion whoosh as the glass falls
{
  const dur = 1.4;
  const x = buf(dur);
  const raw = x.map(() => noise());
  const b = bandpass(raw, (t) => 300 + 1400 * Math.sin((Math.PI * t) / dur), 1.4);
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    x[i] = b[i] * Math.pow(Math.sin((Math.PI * t) / dur), 2);
  }
  writeWav("whoosh.wav", normalize(reverb(x, 0.25), 0.6));
}

// 4. Glass shattering (slowed, sparkly tail)
{
  const dur = 3.2;
  const x = buf(dur);
  const raw = x.map(() => noise());
  const crack = highpass(raw, 2500);
  const body = bandpass(raw, 1200, 1.2);
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    x[i] = crack[i] * env(t, 0.001, 0.08) * 1.6 + body[i] * env(t, 0.002, 0.15) * 1.2;
    // low impact thud
    x[i] += Math.sin(2 * Math.PI * 95 * t) * env(t, 0.002, 0.07) * 0.6;
  }
  // tinkling shards: hundreds of tiny decaying high partials
  for (let k = 0; k < 260; k++) {
    const start = Math.pow(rand(), 2.2) * 2.2;
    const f = 2800 + rand() * 7000;
    const amp = (0.05 + rand() * 0.18) * Math.exp(-start * 1.2);
    const dec = 0.015 + rand() * 0.08;
    const s0 = Math.floor(start * SR);
    for (let i = 0; i < SR * 0.5 && s0 + i < x.length; i++) {
      const t = i / SR;
      x[s0 + i] += Math.sin(2 * Math.PI * f * t) * amp * Math.exp(-t / dec) +
        Math.sin(2 * Math.PI * f * 1.51 * t) * amp * 0.4 * Math.exp(-t / (dec * 0.7));
    }
  }
  writeWav("glass-break.wav", normalize(reverb(x, 0.3, 1.1), 0.92));
}

// 5. Water splash (slow motion)
{
  const dur = 2.6;
  const x = buf(dur);
  const raw = x.map(() => noise());
  const splash = bandpass(raw, (t) => 900 - 400 * Math.min(1, t), 0.8);
  const hiss = highpass(raw, 3000);
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    x[i] = splash[i] * env(t, 0.01, 0.35) * 1.8 + hiss[i] * env(t, 0.02, 0.25) * 0.35;
    x[i] += Math.sin(2 * Math.PI * (60 + 30 * Math.exp(-t * 10)) * t) * env(t, 0.004, 0.12) * 0.7;
  }
  // droplets: little rising "bloop" chirps
  for (let k = 0; k < 70; k++) {
    const start = 0.05 + Math.pow(rand(), 1.6) * 2.0;
    const f0 = 500 + rand() * 900;
    const amp = (0.04 + rand() * 0.12) * Math.exp(-start * 0.9);
    const s0 = Math.floor(start * SR);
    let ph = 0;
    for (let i = 0; i < SR * 0.06 && s0 + i < x.length; i++) {
      const t = i / SR;
      ph += (2 * Math.PI * f0 * (1 + t * 25)) / SR;
      x[s0 + i] += Math.sin(ph) * amp * Math.exp(-t / 0.015);
    }
  }
  writeWav("splash.wav", normalize(reverb(lowpass(x, 9000), 0.28, 1), 0.9));
}

// 6. Gentle drips & trickle for the aftermath
{
  const dur = 3;
  const x = buf(dur);
  const raw = x.map(() => noise());
  const trickle = bandpass(raw, 1600, 4);
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    x[i] = trickle[i] * 0.12 * (0.5 + 0.5 * Math.sin(t * 13 + Math.sin(t * 31))) * Math.exp(-t / 1.4);
  }
  for (const start of [0.35, 0.9, 1.55, 2.3]) {
    const s0 = Math.floor(start * SR);
    let ph = 0;
    for (let i = 0; i < SR * 0.1 && s0 + i < x.length; i++) {
      const t = i / SR;
      ph += (2 * Math.PI * 700 * (1 + t * 30)) / SR;
      x[s0 + i] += Math.sin(ph) * 0.5 * Math.exp(-t / 0.02);
    }
  }
  writeWav("drips.wav", normalize(reverb(x, 0.35, 1), 0.6));
}

// 7. Magical shimmer for the title reveal
{
  const dur = 3.2;
  const x = buf(dur);
  const notes = [1046.5, 1318.5, 1568, 2093, 2637];
  notes.forEach((f, k) => {
    const s0 = Math.floor(k * 0.09 * SR);
    for (let i = 0; s0 + i < x.length; i++) {
      const t = i / SR;
      const e = env(t, 0.005, 0.9);
      x[s0 + i] += (Math.sin(2 * Math.PI * f * t) + 0.3 * Math.sin(2 * Math.PI * f * 2.76 * t) * Math.exp(-t * 4)) * e * 0.2;
    }
  });
  const sh = highpass(x.map(() => noise()), 6000);
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    x[i] += sh[i] * 0.04 * Math.sin((Math.PI * Math.min(t, 1.5)) / 1.5);
  }
  writeWav("shimmer.wav", normalize(reverb(x, 0.45, 1.3), 0.55));
}

// 8. Cute "blip" for blinks / ear wiggles
{
  const x = buf(0.25);
  let ph = 0;
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    ph += (2 * Math.PI * (500 + 900 * t * 4)) / SR;
    x[i] = Math.sin(ph) * env(t, 0.004, 0.04);
  }
  writeWav("blip.wav", normalize(reverb(x, 0.2, 0.5), 0.5));
}

// 9. Warm kitchen room tone (12 s): soft air + distant low hum
{
  const dur = 12.5;
  const x = buf(dur);
  const air = lowpass(lowpass(x.map(() => noise()), 600), 900);
  for (let i = 0; i < x.length; i++) {
    const t = i / SR;
    x[i] = air[i] * 3 + Math.sin(2 * Math.PI * 55 * t) * 0.01;
  }
  writeWav("roomtone.wav", normalize(reverb(x, 0.2), 0.25));
}
