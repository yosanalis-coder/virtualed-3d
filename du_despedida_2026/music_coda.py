#!/usr/bin/env python3
"""
Dewey University · Despedida 2026 — coda instrumental ORIGINAL.

Los dos clips fuente traen pistas compatibles (ambas AAC 48 kHz, tonalidad
de Re mayor / La mixolidio), así que se enlazan con crossfade. Pero juntas
solo cubren ~18,6 s; el cierre institucional (fondo marfil, mensaje y logo)
necesita ~10 s más. Esta coda se sintetiza aquí desde cero (sin muestras de
terceros, sin IA generativa) en Re mayor para continuar la música original:

  * piano cálido (síntesis aditiva con parciales inarmónicos y martillo suave)
  * cuerdas delicadas (pad de sierras desafinadas con vibrato lento)
  * un toque sutil de cuatro puertorriqueño (Karplus-Strong con órdenes
    dobles afinados en octava, rasgueo final arpegiado)
  * reverberación de sala sintética

Salida: WAV estéreo 48 kHz. t = 0 de la coda corresponde a CODA_START del
montaje (ver render.py).
"""
import sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
import wave

SR = 48000
CODA_START = 17.0          # segundo del montaje en el que arranca la coda
LENGTH = 11.2              # cubre hasta 28.2 s del montaje
rng = np.random.default_rng(2026)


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
# Re mayor. Momentos clave del montaje:
#  17.0 libro iluminado / 19.4 llega el marfil / 19.6 mensaje final
#  23.9 aparece el logo (resolución en Re) / 28.0 fin
chords = [
    (17.0, 2.6, ['D3', 'A3', 'F#4', 'A4']),
    (19.4, 2.2, ['G3', 'B3', 'D4', 'G4']),
    (21.4, 1.4, ['E3', 'G3', 'B3', 'D4']),
    (22.6, 1.5, ['A2', 'E3', 'A3', 'C#4']),
    (23.9, 4.3, ['D3', 'A3', 'D4', 'F#4']),
]
for t0, d, ns in chords:
    add(strings(ns, d + 0.25), T(t0) - 0.25, pan=0.0, gain=0.55)

# bajos de piano
for t0, n in [(17.2, 'D2'), (19.4, 'G2'), (21.4, 'E2'), (22.6, 'A1'), (23.9, 'D2')]:
    add(piano(n, 4.5, 0.45), T(t0), pan=-0.25, gain=0.55)
# acordes de piano (suaves, ligeramente arpegiados)
for t0, ns in [(17.2, ['A3', 'D4', 'F#4']), (19.4, ['B3', 'D4', 'G4']),
               (21.4, ['G3', 'B3', 'E4']), (22.6, ['A3', 'D4', 'E4']),
               (23.2, ['A3', 'C#4', 'E4']), (23.9, ['A3', 'D4', 'F#4'])]:
    for i, n in enumerate(ns):
        add(piano(n, 4.0, 0.33), T(t0) + 0.035 * i, pan=-0.1 + 0.1 * i, gain=0.5)
# melodía
melody = [(17.25, 'F#5', 0.5), (18.05, 'E5', 0.42), (18.85, 'D5', 0.45),
          (19.45, 'B4', 0.5), (20.25, 'D5', 0.42), (21.0, 'B4', 0.38),
          (21.45, 'G4', 0.42), (22.05, 'A4', 0.4),
          (22.65, 'E5', 0.46), (23.3, 'C#5', 0.42),
          (23.95, 'D5', 0.55), (24.85, 'A5', 0.28), (25.65, 'F#5', 0.3)]
for t0, n, v in melody:
    add(piano(n, 4.2, v), T(t0), pan=0.15, gain=0.62)

# cuatro: arpegios discretos y rasgueo final
arps = [(17.6, ['A4', 'D5', 'F#5', 'D5']), (19.8, ['B4', 'D5', 'G5', 'D5']),
        (21.7, ['B4', 'E5', 'G5']), (22.9, ['A4', 'C#5', 'E5'])]
for t0, ns in arps:
    for i, n in enumerate(ns):
        add(cuatro(n, 2.4, 0.22), T(t0) + 0.28 * i, pan=0.35, gain=0.9)
for i, n in enumerate(['D4', 'F#4', 'A4', 'D5', 'F#5']):           # rasgueo
    add(cuatro(n, 3.8, 0.2), T(23.92) + 0.045 * i, pan=0.3, gain=0.9)

# ---------------------------------------------------------------- reverb
ir_len = int(SR * 2.6)
tt = np.arange(ir_len) / SR
ir = rng.normal(0, 1, (ir_len, 2)) * np.exp(-tt * 2.6)[:, None]
ir = sosfilt(butter(2, 5000, 'low', fs=SR, output='sos'), ir, axis=0)
ir[:int(0.012 * SR)] = 0
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(buf[:, c], ir[:, c])[:len(buf)] for c in range(2)], 1)
mix = buf * 0.78 + wet * 0.42

# fade in (entra bajo el final del clip 2) y fade out final
t = np.arange(len(mix)) / SR
mix *= np.clip(t / 1.2, 0, 1)[:, None]
fo0 = T(26.6)
mix *= np.where(t > fo0, np.clip(1 - (t - fo0) / (LENGTH - fo0), 0, 1) ** 1.5, 1)[:, None]
mix = sosfilt(butter(1, 40, 'high', fs=SR, output='sos'), mix, axis=0)
mix *= 0.5 / np.max(np.abs(mix))

out = sys.argv[1] if len(sys.argv) > 1 else 'coda.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
print('coda ->', out, f'{LENGTH:.1f}s')
