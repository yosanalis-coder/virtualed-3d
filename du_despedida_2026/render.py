#!/usr/bin/env python3
"""
Dewey University · Christmas Heritage Collection 2026–2027
«La luz que compartimos» — Video de despedida de año 2026

Edición reproducible (Python + FFmpeg). Usa los clips ORIGINALES sin
regenerarlos: solo escalado proporcional, cámara virtual (zoom/encuadre),
fundidos y tipografía. El logo es el PNG original, compuesto 1:1 sin
reescalar ni recolorear.

Uso:
    python3 render.py --v1 VIDEO1.mp4 --v2 VIDEO2.mp4 [--out output] [--only h|v|hero|srt]

Entregables en --out:
    DU_Despedida_2026_1920x1080.mp4
    DU_Despedida_2026_1080x1920.mp4
    DU_Despedida_2026_Mailchimp_Hero.jpg
    DU_Despedida_2026_Subtitulos.srt
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'assets')
LOGO = os.path.join(ASSETS, 'Logo-Dewey_University-transparente_gris_claro.png')
CINZEL = os.path.join(ASSETS, 'fonts', 'Cinzel-Variable.ttf')
CORMORANT_I = os.path.join(ASSETS, 'fonts', 'CormorantGaramond-Italic-Variable.ttf')

FPS = 30
SRC_FPS = 24
SRC_W, SRC_H = 1280, 720
DURATION = 28.0

IVORY = (0xFC, 0xF9, 0xF3)
RED = (0xC4, 0x01, 0x23)
GOLD = (0xC6, 0xA1, 0x5B)
GRAY = (0x44, 0x44, 0x44)
# Sobre la acuarela ámbar el gris neutro se percibe azulado (contraste simultáneo):
# en 16:9 los mensajes sobre video usan un negro cálido.
INK_ON_VIDEO = (0x26, 0x21, 0x1E)

# ------------------------------------------------------------------ timeline
# Video 1: árbol → taza/libros → farol → reloj → regalo (src t = out t)
# Transición motivada por el reloj dorado: la cámara virtual se acerca al
# reloj del clip 1 hasta igualar posición y tamaño del reloj con el que abre
# el clip 2, mientras ambos se funden (match-dissolve).
TR0, TR1 = 8.30, 9.50          # acercamiento al reloj (clip 1)
V2_START = 8.60                # out t en el que arranca el clip 2 (src 0)
V2_FADE0, V2_FADE1 = 8.70, 9.50
V2_SLOW_AT = 7.0               # desde src 7 s (libro) el clip 2 va al 80 %
V2_SLOW = 0.80
V2_END = V2_START + V2_SLOW_AT + (10.0 - V2_SLOW_AT) / V2_SLOW   # 19.35
BLOOM0, BLOOM1 = 18.30, 19.55  # la luz del libro se abre hacia el marfil

# Reloj: clip 1 (seguimiento por correlación, ver assets/clock_track.json)
CLOCK1_R = 155.0
CLOCK1_OFF = (5.0, 45.0)
CLOCK2_C = (652.0, 343.0)
CLOCK2_R = 272.0

MESSAGES = [
    # texto, entra, sale
    ('Celebremos lo vivido.', 0.50, 3.40),
    ('Agradezcamos lo aprendido.', 4.00, 6.50),
    ('Abracemos lo que está por venir.', 11.40, 14.10),
    ('Sigamos transformando vidas.', 16.20, 18.55),
]
FINAL_IN, FINAL_SUB_IN, FINAL_OUT = 19.55, 20.05, 23.20
LOGO_IN, LOGO_FULL, LOGO_OUT, LOGO_END = 23.75, 24.45, 27.45, 28.0
FADE_IN, FADE_OUT = 0.85, 0.70


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease(x):  # ease-in-out (seno)
    x = min(1.0, max(0.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ sources
def load_frames(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, SRC_H, SRC_W, 3)


class Clip:
    def __init__(self, frames):
        self.f = frames
        self.n = len(frames)

    def at(self, ts):
        """Fotograma en tiempo de origen ts, con mezcla temporal 24→30 fps."""
        x = max(0.0, ts * SRC_FPS)
        i0 = min(int(x), self.n - 1)
        i1 = min(i0 + 1, self.n - 1)
        w = x - int(x)
        if i0 == i1 or w < 0.02:
            return Image.fromarray(self.f[i0])
        if w > 0.98:
            return Image.fromarray(self.f[i1])
        a = self.f[i0].astype(np.float32)
        b = self.f[i1].astype(np.float32)
        return Image.fromarray((a + (b - a) * w + 0.5).astype(np.uint8))


def v2_src(t):
    s = t - V2_START
    if s <= V2_SLOW_AT:
        return s
    return V2_SLOW_AT + (s - V2_SLOW_AT) * V2_SLOW


track = {int(k): v for k, v in json.load(open(os.path.join(ASSETS, 'clock_track.json'))).items()}


def clock1(t):
    x = t * SRC_FPS
    ks = sorted(track)
    x = min(max(x, ks[0]), ks[-1])
    i0 = int(x)
    i1 = min(i0 + 1, ks[-1])
    w = x - i0
    a, b = track[i0], track[i1]
    return (lerp(a[0], b[0], w) + CLOCK1_OFF[0], lerp(a[1], b[1], w) + CLOCK1_OFF[1])


# ------------------------------------------------------------------ formats
class Fmt:
    def __init__(self, name, W, H, zoom, anchor, v1_cx, v2_cx, feather=None):
        self.name, self.W, self.H = name, W, H
        self.zoom = zoom            # px de salida por px de origen
        self.anchor = anchor        # dónde cae el centro de cámara en la salida
        self.v1_cx = v1_cx          # función t -> centro x de cámara (origen) clip 1
        self.v2_cx = v2_cx
        self.feather = feather      # máscara (H,W) float del área de video (vertical)


def keyframes(kf):
    def f(t):
        if t <= kf[0][0]:
            return kf[0][1]
        for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
            if t <= t1:
                return lerp(v0, v1, ease((t - t0) / (t1 - t0)))
        return kf[-1][1]
    return f


def make_formats():
    H = Fmt('h', 1920, 1080, 1.5, (960.0, 540.0),
            lambda t: 640.0, lambda t: 640.0)
    # Vertical: ventana de 675×720 px de origen → 1080×1152, flotando en papel
    # marfil con bordes de acuarela difuminados (look editorial).
    VW, VH = 1080, 1920
    zoom_v = 1.85
    cy_out = 1085.0
    top = cy_out - SRC_H * zoom_v / 2
    bot = cy_out + SRC_H * zoom_v / 2
    y = np.arange(VH, dtype=np.float32)
    m = np.clip((y - top) / 210.0, 0, 1) * np.clip((bot - y) / 210.0, 0, 1)
    m = m * m * (3 - 2 * m)
    feather = np.repeat(m[:, None], VW, 1)
    V = Fmt('v', VW, VH, zoom_v, (540.0, cy_out),
            keyframes([(0.0, 350.0), (2.4, 400.0), (4.6, 640.0), (8.3, 640.0)]),
            keyframes([(0.0, 652.0), (2.0, 652.0), (3.2, 600.0), (5.2, 640.0)]),
            feather)
    return {'h': H, 'v': V}


def warp(img, C, Z, O, size, resample=Image.BICUBIC):
    """Cámara: punto de origen C cae en O de la salida con zoom Z."""
    a = 1.0 / Z
    data = (a, 0, C[0] - O[0] * a, 0, a, C[1] - O[1] * a)
    return img.transform(size, Image.AFFINE, data, resample=resample)


# ------------------------------------------------------------------ type
def font(path, size, wght):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def spaced_width(text, f, track):
    return sum(f.getlength(c) for c in text) + track * (len(text) - 1)


def draw_spaced(d, xy, text, f, fill, track):
    x, y = xy
    for c in text:
        d.text((x, y), c, font=f, fill=fill)
        x += f.getlength(c) + track


def text_block(lines, rule=True, glow=0.55, pad=60):
    """lines: list of dicts {runs:[(text,color)], font, track, gap}.
    Devuelve RGBA con halo marfil suave para legibilidad sobre acuarela."""
    widths, heights = [], []
    for ln in lines:
        w = sum(spaced_width(t, ln['font'], ln['track']) for t, _ in ln['runs'])
        w += ln['track'] * (len(ln['runs']) - 1)
        asc, desc = ln['font'].getmetrics()
        widths.append(w)
        heights.append(asc + desc)
    W = int(max(widths)) + pad * 2
    rule_h = 34 if rule else 0
    Ht = sum(heights) + sum(ln.get('gap', 0) for ln in lines) + rule_h + pad * 2
    txt = Image.new('RGBA', (W, Ht), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    y = pad
    for i, ln in enumerate(lines):
        x = (W - widths[i]) / 2
        for t, col in ln['runs']:
            draw_spaced(d, (x, y), t, ln['font'], col + (255,), ln['track'])
            x += spaced_width(t, ln['font'], ln['track']) + ln['track']
        y += heights[i] + ln.get('gap', 0)
        if rule and i == ln.get('rule_after', 0) and ln.get('rule_after') is not None:
            pass
    if rule:
        ry = y + 14
        d.line([(W / 2 - 46, ry), (W / 2 + 46, ry)], fill=GOLD + (255,), width=2)
        # pequeño rombo central
        d.polygon([(W / 2, ry - 4), (W / 2 + 4, ry), (W / 2, ry + 4), (W / 2 - 4, ry)], fill=GOLD + (255,))
    # halo marfil
    a = txt.split()[3].filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(16))
    a = a.point(lambda v: int(min(255, v * 2.2) * glow))
    halo = Image.new('RGBA', txt.size, IVORY + (0,))
    halo.putalpha(a)
    return Image.alpha_composite(halo, txt)


# Cada mensaje en dos líneas: la primera en rojo institucional, la segunda en negro cálido.
SPLITS = {
    'Celebremos lo vivido.': ('Celebremos', 'lo vivido.'),
    'Agradezcamos lo aprendido.': ('Agradezcamos', 'lo aprendido.'),
    'Abracemos lo que está por venir.': ('Abracemos lo que', 'está por venir.'),
    'Sigamos transformando vidas.': ('Sigamos', 'transformando vidas.'),
}


def message_layer(text, fmt):
    big = 60 if fmt == 'h' else 58
    f = font(CINZEL, big, 500)
    first, second = SPLITS[text]
    lines = [{'runs': [(first, RED)], 'font': f, 'track': 3, 'gap': 8},
             {'runs': [(second, INK_ON_VIDEO)], 'font': f, 'track': 3, 'gap': 8}]
    return text_block(lines, rule=True)


def final_layers(fmt):
    f = font(CINZEL, 74 if fmt == 'h' else 70, 500)
    rows = [[('Gracias por ser parte', GRAY)], [('de nuestro ', GRAY), ('2026', RED)]]
    lines = [{'runs': r, 'font': f, 'track': 3, 'gap': 14} for r in rows]
    main = text_block(lines, rule=True, glow=0.0)
    fs = font(CORMORANT_I, 46 if fmt == 'h' else 46, 500)
    sub = text_block([{'runs': [('Feliz despedida de año.', GRAY)], 'font': fs, 'track': 1, 'gap': 0}],
                     rule=False, glow=0.0)
    return main, sub


# posiciones (centro del bloque, en px de salida) — espacio negativo de cada escena
POS = {
    'h': [(1395, 300), (360, 190), (1270, 215), (960, 175)],
    'v': [(540, 330), (540, 330), (540, 330), (540, 330)],
}
DRIFT = 7.0   # px de deriva vertical casi imperceptible durante toda la vida del texto


def paste_layer(canvas, layer, center, alpha, dy=0.0):
    """Compone layer (RGBA) centrado en center con desplazamiento sub-píxel."""
    if alpha <= 0.002:
        return
    cx, cy = center[0], center[1] + dy
    x0 = cx - layer.width / 2
    y0 = cy - layer.height / 2
    ix, iy = math.floor(x0), math.floor(y0)
    fx, fy = x0 - ix, y0 - iy
    if fx > 1e-3 or fy > 1e-3:
        layer = layer.transform(layer.size, Image.AFFINE, (1, 0, -fx, 0, 1, -fy), resample=Image.BICUBIC)
    if alpha < 0.999:
        a = layer.split()[3].point(lambda v: int(v * alpha + 0.5))
        layer = layer.copy()
        layer.putalpha(a)
    canvas.alpha_composite(layer, (ix, iy))


def life(t, t_in, t_out):
    """Opacidad y deriva de un texto: fundido suave, movimiento casi imperceptible."""
    if t < t_in or t > t_out:
        return 0.0, 0.0
    a = smooth((t - t_in) / FADE_IN) * (1 - smooth((t - (t_out - FADE_OUT)) / FADE_OUT))
    p = (t - t_in) / (t_out - t_in)
    return a, DRIFT * (0.5 - ease(p))


# ------------------------------------------------------------------ paper
def paper(W, H):
    rng = np.random.default_rng(7)
    base = np.ones((H, W, 3), np.float32) * np.array(IVORY, np.float32)
    g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = np.array(Image.fromarray(((g * 18) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                 .filter(ImageFilter.GaussianBlur(0.8)), np.float32) - 128
    base += g[..., None] * 0.08
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = np.clip((r - 0.55) / 0.9, 0, 1) ** 2
    warm = np.array([0xF3, 0xEA, 0xDA], np.float32)
    base = base * (1 - vig[..., None] * 0.35) + warm * vig[..., None] * 0.35
    return Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert('RGBA')


# ------------------------------------------------------------------ renderer
class Renderer:
    def __init__(self, v1, v2, fmt):
        self.v1, self.v2, self.F = v1, v2, fmt
        W, H = fmt.W, fmt.H
        self.size = (W, H)
        self.paper = paper(W, H)
        self.ones = Image.new('L', (SRC_W, SRC_H), 255)
        self.msgs = [message_layer(m[0], fmt.name) for m in MESSAGES]
        self.final_main, self.final_sub = final_layers(fmt.name)
        self.logo = Image.open(LOGO).convert('RGBA')        # original, sin reescalar
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.yy, self.xx = yy, xx
        self.feather = None if fmt.feather is None else Image.fromarray((fmt.feather * 255).astype(np.uint8))

    # cámara clip 1 (incluye acercamiento al reloj)
    def cam1(self, t):
        F = self.F
        Z0, O = F.zoom, F.anchor
        C0 = (F.v1_cx(min(t, TR0)), SRC_H / 2)
        if t <= TR0:
            return C0, Z0
        e = ease((t - TR0) / (TR1 - TR0))
        c1 = clock1(t)
        C2v = (F.v2_cx(0.0), SRC_H / 2)
        k = CLOCK2_R / CLOCK1_R
        Z = Z0 * (1 + (k - 1) * e)
        # donde caería el reloj sin zoom (cámara base) y donde cae en el clip 2
        P1 = (O[0] + (c1[0] - C0[0]) * Z0, O[1] + (c1[1] - C0[1]) * Z0)
        P2 = (O[0] + (CLOCK2_C[0] - C2v[0]) * Z0, O[1] + (CLOCK2_C[1] - C2v[1]) * Z0)
        P = (lerp(P1[0], P2[0], e), lerp(P1[1], P2[1], e))
        C = (c1[0] - (P[0] - O[0]) / Z, c1[1] - (P[1] - O[1]) / Z)
        return C, Z

    def cam2(self, t):
        F = self.F
        s = v2_src(t)
        C = (F.v2_cx(s), SRC_H / 2)
        Z = F.zoom
        # empuje muy lento sobre el libro iluminado
        p = (t - (V2_START + V2_SLOW_AT)) / (V2_END - (V2_START + V2_SLOW_AT))
        if p > 0:
            Z *= 1 + 0.045 * ease(p)
            C = (C[0], lerp(C[1], 370.0, ease(p)))
        return C, Z

    def clip_layer(self, img, C, Z, alpha, soft_edges=False):
        F = self.F
        rgb = warp(img, C, Z, F.anchor, self.size)
        cov = None
        if soft_edges or F.feather is not None:
            cov = warp(self.ones, C, Z, F.anchor, self.size, Image.BILINEAR)
            if soft_edges:
                cov = cov.filter(ImageFilter.GaussianBlur(40)).point(lambda v: 0 if v < 128 else min(255, (v - 128) * 2))
        if self.feather is not None:
            cov = self.feather if cov is None else Image.fromarray(
                (np.asarray(cov, np.float32) * np.asarray(self.feather, np.float32) / 255).astype(np.uint8))
        if alpha < 0.999:
            a = np.full(self.size[::-1], alpha * 255, np.float32) if cov is None else np.asarray(cov, np.float32) * alpha
            cov = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        layer = rgb.convert('RGBA')
        if cov is not None:
            layer.putalpha(cov)
        return layer

    def frame(self, t):
        F = self.F
        cv = self.paper.copy()
        # ---- clip 1
        if t < V2_FADE1:
            C, Z = self.cam1(t)
            a2 = smooth((t - V2_FADE0) / (V2_FADE1 - V2_FADE0))
            if t >= V2_START:
                C2, Z2 = self.cam2(t)
                cv.alpha_composite(self.clip_layer(self.v2.at(v2_src(t)), C2, Z2, 1.0))
                cv.alpha_composite(self.clip_layer(self.v1.at(t), C, Z, 1 - a2, soft_edges=t > TR0))
            else:
                cv.alpha_composite(self.clip_layer(self.v1.at(t), C, Z, 1.0))
        elif t < BLOOM1 + 0.05:
            C2, Z2 = self.cam2(t)
            cv.alpha_composite(self.clip_layer(self.v2.at(min(v2_src(t), 9.99)), C2, Z2, 1.0))
            if t > BLOOM0:
                # la luz del libro se expande hasta convertirse en el fondo marfil
                p = ease((t - BLOOM0) / (BLOOM1 - BLOOM0))
                ctr = (F.anchor[0] + (640 - C2[0]) * Z2, F.anchor[1] + (395 - C2[1]) * Z2)
                d = np.sqrt((self.xx - ctr[0]) ** 2 + ((self.yy - ctr[1]) * 1.15) ** 2)
                dmax = math.hypot(F.W, F.H)
                soft = 0.55 * dmax
                R = lerp(-soft, dmax + 0.1 * soft, p)
                m = np.clip((R - d) / soft + 0.5, 0, 1)
                m = m * m * (3 - 2 * m)
                m = np.maximum(m, smooth((t - BLOOM1 + 0.35) / 0.35))
                ov = self.paper.copy()
                ov.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
                cv.alpha_composite(ov)
        # ---- mensajes
        for i, (txt, t_in, t_out) in enumerate(MESSAGES):
            a, dy = life(t, t_in, t_out)
            if a > 0:
                paste_layer(cv, self.msgs[i], POS[F.name][i], a, dy)
        # ---- cierre
        cx, cy = F.W / 2, F.H / 2
        gap = 6 if F.name == 'h' else 10
        mh = self.final_main.height
        sh = self.final_sub.height
        top = cy - (mh + sh - 120 + gap) / 2
        a, dy = life(t, FINAL_IN, FINAL_OUT)
        if a > 0:
            paste_layer(cv, self.final_main, (cx, top + mh / 2), a, dy)
        a2, dy2 = life(t, FINAL_SUB_IN, FINAL_OUT)
        if a2 > 0:
            paste_layer(cv, self.final_sub, (cx, top + mh - 100 + gap + sh / 2), a2, dy)
        # logo original: 1:1, posición entera, solo opacidad
        if LOGO_IN <= t <= LOGO_END:
            la = smooth((t - LOGO_IN) / (LOGO_FULL - LOGO_IN)) * (1 - smooth((t - LOGO_OUT) / (LOGO_END - LOGO_OUT - 0.05)))
            if la > 0.002:
                lg = self.logo
                if la < 0.999:
                    lg = lg.copy()
                    lg.putalpha(lg.split()[3].point(lambda v: int(v * la + 0.5)))
                cv.alpha_composite(lg, (int(round(cx - lg.width / 2)), int(round(cy - lg.height / 2))))
        return cv.convert('RGB')


# ------------------------------------------------------------------ outputs
def encode(rend, out_path, audio_path):
    W, H = rend.size
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-i', audio_path,
           '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
           '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-level', '4.1',
           '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
           '-t', f'{DURATION:.3f}', '-movflags', '+faststart', out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(DURATION * FPS))
    for i in range(n):
        p.stdin.write(rend.frame(i / FPS).tobytes())
        if i % 60 == 0:
            print(f'  {rend.F.name} {i}/{n}', flush=True)
    p.stdin.close()
    if p.wait() != 0:
        sys.exit('ffmpeg failed')


def build_audio(v1, v2, out_wav, tmpdir):
    coda = os.path.join(tmpdir, 'coda.wav')
    subprocess.run([sys.executable, os.path.join(HERE, 'music_coda.py'), coda], check=True)
    d2 = int(V2_START * 1000)
    fc = (
        # pista 1: termina con fundido durante el acercamiento al reloj
        f'[0:a]aresample=48000,atrim=0:10.0,afade=t=out:st=8.8:d=1.2[a1];'
        # pista 2: tic-tac del reloj entra con la transición (+5 dB para igualar nivel)
        f"[1:a]aresample=48000,volume='1.78+0.95*(1-min(max((t-2.0)/1.2,0),1))':eval=frame,"
        f'afade=t=in:st=0:d=0.5,afade=t=out:st=8.8:d=1.2,'
        f'adelay={d2}|{d2}[a2];'
        f'[2:a]aresample=48000,volume=-1.5dB,adelay=17000|17000[a3];'
        f'[a1][a2][a3]amix=inputs=3:normalize=0:duration=longest,'
        f'atrim=0:{DURATION},afade=t=out:st={DURATION - 1.0}:d=1.0,'
        f'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[out]'
    )
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v1, '-i', v2, '-i', coda,
                    '-filter_complex', fc, '-map', '[out]', '-ar', '48000', '-ac', '2', out_wav], check=True)


def srt(path):
    def ts(x):
        ms = int(round(x * 1000))
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    items = [(a, b, txt) for txt, a, b in MESSAGES]
    items.append((FINAL_IN, FINAL_OUT, 'Gracias por ser parte de nuestro 2026.\nFeliz despedida de año.'))
    with open(path, 'w', encoding='utf-8') as f:
        for i, (a, b, txt) in enumerate(items, 1):
            f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n')


def hero(v2, path):
    """1200×675: libro iluminado + botón de reproducción elegante. Sin logo."""
    img = v2.at(8.9).resize((1200, 675), Image.LANCZOS).convert('RGBA')
    S = 4  # supermuestreo para bordes finos
    ov = Image.new('RGBA', (1200 * S, 675 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cx, cy, r = 600 * S, 300 * S, 50 * S
    # halo suave
    glow = Image.new('L', ov.size, 0)
    ImageDraw.Draw(glow).ellipse([cx - r * 1.5, cy - r * 1.5, cx + r * 1.5, cy + r * 1.5], fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(28 * S))
    halo = Image.new('RGBA', ov.size, IVORY + (0,))
    halo.putalpha(glow)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=IVORY + (236,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD + (255,), width=int(2.2 * S))
    ri = r + 9 * S
    d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], outline=GOLD + (140,), width=int(1.0 * S))
    tw = 30 * S
    d.polygon([(cx - tw * 0.38, cy - tw * 0.55), (cx - tw * 0.38, cy + tw * 0.55), (cx + tw * 0.58, cy)],
              fill=RED + (255,))
    ov = Image.alpha_composite(halo, ov).resize((1200, 675), Image.LANCZOS)
    out = Image.alpha_composite(img, ov).convert('RGB')
    out.save(path, quality=93, subsampling=0, optimize=True, progressive=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--v1', required=True)
    ap.add_argument('--v2', required=True)
    ap.add_argument('--out', default=os.path.join(HERE, 'output'))
    ap.add_argument('--only', default='all')
    ap.add_argument('--stills', default='', help='lista de segundos: renderiza PNG de control y sale')
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    print('cargando clips…', flush=True)
    v1, v2 = Clip(load_frames(args.v1)), Clip(load_frames(args.v2))
    fmts = make_formats()
    if args.stills:
        for k in (['h', 'v'] if args.only == 'all' else [args.only]):
            R = Renderer(v1, v2, fmts[k])
            for s in args.stills.split(','):
                R.frame(float(s)).save(os.path.join(args.out, f'still_{k}_{float(s):05.2f}.png'))
        return
    base = 'DU_Despedida_2026'
    tmp = os.path.join(args.out, '_tmp')
    os.makedirs(tmp, exist_ok=True)
    if args.only in ('all', 'srt'):
        srt(os.path.join(args.out, f'{base}_Subtitulos.srt'))
    if args.only in ('all', 'hero'):
        hero(v2, os.path.join(args.out, f'{base}_Mailchimp_Hero.jpg'))
    if args.only in ('all', 'h', 'v'):
        wav = os.path.join(tmp, 'mix.wav')
        build_audio(args.v1, args.v2, wav, tmp)
        if args.only in ('all', 'h'):
            encode(Renderer(v1, v2, fmts['h']), os.path.join(args.out, f'{base}_1920x1080.mp4'), wav)
        if args.only in ('all', 'v'):
            encode(Renderer(v1, v2, fmts['v']), os.path.join(args.out, f'{base}_1080x1920.mp4'), wav)
    print('listo ->', args.out)


if __name__ == '__main__':
    main()
