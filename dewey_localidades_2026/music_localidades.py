#!/usr/bin/env python3
"""
Dewey University · Nuestras localidades — música instrumental ORIGINAL (28 s).
Síntesis propia (sin muestras de terceros ni IA generativa), Re mayor:
piano cálido, cuerdas delicadas y cuatro puertorriqueño (Karplus-Strong,
órdenes dobles en octava) con un arpegio de aguinaldo suave.
Uso: python3 music_localidades.py salida.wav
"""
import sys, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
LENGTH = 28.6
rng = np.random.default_rng(2027)
buf = np.zeros((int(SR * LENGTH), 2))


def T(t):
    return t

def hz(note):
    names = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7,
             'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
    n, o = note[:-1], int(note[-1])
    midi = 12 * (o + 1) + names[n]
    return 440.0 * 2 ** ((midi - 69) / 12)


def T(t_montage):
    return t_montage - CODA_START


buf = np.zeros((int(SR * LENGTH), 2))


def add(sig, t0, pan=0.0, gain=1.0):
    i0 = int(max(0.0, t0) * SR)
    if i0 >= len(buf):
        return
    n = min(len(sig), len(buf) - i0)
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    buf[i0:i0 + n, 0] += sig[:n] * gain * l
    buf[i0:i0 + n, 1] += sig[:n] * gain * r


# ---------------------------------------------------------------- piano
def piano(note, dur=4.5, vel=0.5):
    f0 = hz(note)
    t = np.arange(int(SR * dur)) / SR
    B = 0.00012                       # inarmonicidad leve
    out = np.zeros_like(t)
    for k in range(1, 14):
        fk = f0 * k * np.sqrt(1 + B * k * k)
        if fk > SR / 2.2:
            break
        amp = (1.0 / k ** 1.25) * (0.6 + 0.4 * vel) ** (k * 0.35)
        decay = 1.6 + 0.9 * k * (f0 / 440) ** 0.5     # parciales altos mueren antes
        out += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * np.exp(-decay * t * 0.55)
    # cuerpo de dos etapas (ataque rápido + sustain largo)
    env = (1 - np.exp(-t * 180)) * (0.55 * np.exp(-t * 2.2) + 0.45 * np.exp(-t * 0.55))
    ham = rng.normal(0, 1, len(t)) * np.exp(-t * 90) * 0.04
    sig = (out * env + ham) * vel
    rel = np.ones_like(t)
    rl = int(0.35 * SR)
    rel[-rl:] = np.linspace(1, 0, rl) ** 2
    return sig * rel


# ---------------------------------------------------------------- strings pad
def strings(notes, dur, att=1.1, rel=1.6):
    t = np.arange(int(SR * (dur + rel))) / SR
    out = np.zeros_like(t)
    for note in notes:
        f0 = hz(note)
        for det in (-0.0035, 0.0, 0.0041):
            vib = 1 + 0.0018 * np.sin(2 * np.pi * (4.7 + det * 300) * t + rng.uniform(0, 6))
            ph = 2 * np.pi * np.cumsum(f0 * (1 + det) * vib) / SR
            for k in range(1, 12):
                if f0 * k > 9000:
                    break
                out += np.sin(k * ph) / k ** 1.7
    env = np.clip(t / att, 0, 1) ** 1.6
    env *= np.where(t > dur, np.exp(-(t - dur) * 3.2 / rel), 1.0)
    sos = butter(2, 3200, 'low', fs=SR, output='sos')
    return sosfilt(sos, out * env) / (len(notes) * 3)


# ---------------------------------------------------------------- cuatro
def ks(freq, dur, bright=0.55, decay=0.996):
    n = int(SR * dur)
    p = int(round(SR / freq))
    noise = rng.uniform(-1, 1, p)
    sos = butter(1, 2000 + 6000 * bright, 'low', fs=SR, output='sos')
    line = sosfilt(sos, noise)
    out = np.zeros(n)
    buf_ = line.copy()
    idx = 0
    for i in range(n):
        v = buf_[idx]
        out[i] = v
        nxt = buf_[(idx + 1) % p]
        buf_[idx] = decay * 0.5 * (v + nxt)
        idx = (idx + 1) % p
    return out


def cuatro(note, dur=2.8, vel=0.35):
    """Orden doble: cuerda + octava (afinación típica del cuatro)."""
    f = hz(note)
    a = ks(f, dur, 0.6)
    b = ks(f * 2.0015, dur, 0.7, 0.9945)
    sig = 0.6 * a + 0.4 * b
    t = np.arange(len(sig)) / SR
    sig *= np.minimum(1, t * 400)
    rl = int(0.25 * SR)
    sig[-rl:] *= np.linspace(1, 0, rl)
    return sig * vel



# ------------------------------------------------------------- arreglo
# acordes alineados con el montaje (render.py): un recinto cada 3,9 s,
# División Online 15,6 s, cierre 20,3 s, «Feliz Navidad» 22,6 s (resuelve en Re)
CH = {
    'D': ['D3', 'A3', 'D4', 'F#4'], 'G': ['G2', 'D3', 'G3', 'B3'], 'Bm': ['B2', 'F#3', 'B3', 'D4'],
    'A': ['A2', 'E3', 'A3', 'C#4'], 'Em': ['E3', 'G3', 'B3', 'E4'], 'A/C#': ['C#3', 'E3', 'A3', 'E4'],
}
ARP = {
    'D': ['D5', 'F#5', 'A5', 'F#5'], 'G': ['D5', 'G5', 'B5', 'G5'], 'Bm': ['D5', 'F#5', 'B5', 'F#5'],
    'A': ['C#5', 'E5', 'A5', 'E5'], 'Em': ['B4', 'E5', 'G5', 'E5'], 'A/C#': ['C#5', 'E5', 'A5', 'E5'],
}
MEL = {'D': ['F#5', 'E5'], 'G': ['D5', 'B4'], 'Bm': ['D5', 'C#5'], 'A': ['E5', 'C#5'],
       'Em': ['G5', 'E5'], 'A/C#': ['E5', 'A4']}
prog = [(0.0, 'D'), (1.95, 'G'), (3.9, 'Bm'), (5.85, 'A'), (7.8, 'D'), (9.75, 'G'),
        (11.7, 'Em'), (13.65, 'A'), (15.6, 'G'), (17.55, 'A/C#'), (19.5, 'Bm'),
        (20.3, 'G'), (21.6, 'A'), (22.6, 'D')]
for i, (t0, c) in enumerate(prog):
    t1 = prog[i + 1][0] if i + 1 < len(prog) else 27.2
    d = t1 - t0
    add(strings(CH[c], d + 0.3, att=0.9 if i else 1.8), t0 - 0.15, gain=0.5)
    add(piano(CH[c][0].replace('3', '2') if CH[c][0][-1] == '3' else CH[c][0], 4.0, 0.42), t0, pan=-0.25, gain=0.5)
    for k, n in enumerate(CH[c][1:]):
        add(piano(n, 3.5, 0.28), t0 + 0.03 * k, pan=-0.05, gain=0.42)
    # melodía: dos notas por acorde (la última, sostenida)
    m = MEL[c]
    add(piano(m[0], 3.6, 0.46), t0 + 0.02, pan=0.15, gain=0.58)
    if d > 1.2:
        add(piano(m[1], 3.6, 0.38), t0 + d * 0.5, pan=0.15, gain=0.55)
    # cuatro: arpegio de aguinaldo en corcheas (suave), descansa en el cierre
    if t0 < 22.6:
        step = 0.325
        k = 0
        while t0 + k * step < t1 - 0.05:
            n = ARP[c][k % 4]
            add(cuatro(n, 1.6, 0.16 if k % 2 else 0.2), t0 + k * step, pan=0.35, gain=0.85)
            k += 1
# rasgueo final y nota alta
for i, n in enumerate(['D4', 'F#4', 'A4', 'D5', 'F#5']):
    add(cuatro(n, 4.0, 0.22), 22.62 + 0.045 * i, pan=0.3, gain=0.9)
add(piano('D5', 4.5, 0.5), 22.62, pan=0.15, gain=0.6)
add(piano('A5', 3.5, 0.25), 23.6, pan=0.2, gain=0.5)
add(piano('F#5', 3.5, 0.25), 24.5, pan=0.2, gain=0.5)

ir_len = int(SR * 2.6)
tt = np.arange(ir_len) / SR
ir = rng.normal(0, 1, (ir_len, 2)) * np.exp(-tt * 2.6)[:, None]
ir = sosfilt(butter(2, 5000, 'low', fs=SR, output='sos'), ir, axis=0)
ir[:int(0.012 * SR)] = 0
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(buf[:, c], ir[:, c])[:len(buf)] for c in range(2)], 1)
mix = buf * 0.78 + wet * 0.4
t = np.arange(len(mix)) / SR
mix *= np.clip(t / 0.6, 0, 1)[:, None]
mix *= np.where(t > 26.6, np.clip(1 - (t - 26.6) / 1.4, 0, 1) ** 1.5, 1)[:, None]
mix = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), mix, axis=0)
mix *= 0.5 / np.max(np.abs(mix))
out = sys.argv[1] if len(sys.argv) > 1 else 'music.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
print('music ->', out)
