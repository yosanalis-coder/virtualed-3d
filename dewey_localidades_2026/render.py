#!/usr/bin/env python3
"""
Dewey University · Nuestras localidades — Navidad 2026

Video reproducible (Python + FFmpeg) a partir de las ilustraciones de
referencia de cada recinto (assets/campus/*.webp), SIN regenerarlas:
  * efecto boceto a lápiz → acuarela (procesamiento de imagen de la propia
    ilustración: trazo por "color dodge" + revelado con máscara orgánica)
  * División Online: tarjeta de diseño (iconografía vectorial dibujada aquí)
    que conecta los cuatro recintos
  * cierre con el logo oficial (vector del PDF «Libretas», rasterizado a 1200 ppi
    y reducido de forma proporcional; sin recolorear)
  * música original (music_localidades.py)

Uso: python3 render.py [--out output] [--stills 2,10.5,...]
Salida: DU_Localidades_Navidad_2026_1920x1080.mp4
"""
import argparse, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
W, H, FPS = 1920, 1080, 30
DURATION = 28.0

IVORY = (0xFC, 0xF9, 0xF3)
RED = (0xC4, 0x01, 0x23)
GOLD = (0xC6, 0xA1, 0x5B)
INK = (0x26, 0x21, 0x1E)
GRAPHITE = (0x5A, 0x52, 0x4A)

CAMPUS = [  # archivo, nombre, línea de recorte (quita la placa con el nombre)
    ('carolina', 'Carolina', 400),
    ('hato_rey_acuarela', 'Hato Rey', None),   # desde la foto real (stylize_hato_rey.py)
    ('manati', 'Manatí', 495),
    ('juana_diaz', 'Juana Díaz', 520),
]
SEG, OVL = 5.1, 1.2                 # duración por recinto y encadenado (viaje lateral continuo)
TRAVEL = 420                        # px que recorre cada ilustración al entrar/salir
STEP = SEG - OVL                    # 3.9
ONLINE0, ONLINE1 = 4 * STEP, 4 * STEP + 5.4      # 15.6 – 21.0
FINAL0 = 20.3
LOGO_IN, TXT_IN, NAV_IN, END_FADE = 21.0, 21.8, 22.6, 27.3


def out_cubic(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3


def in_cubic(x):
    x = min(1.0, max(0.0, x)); return x ** 3


def shift(m, dx):
    """Desplaza una máscara con la ilustración (el revelado viaja con ella)."""
    k = int(round(dx))
    if k == 0:
        return m
    out = np.zeros_like(m)
    if k > 0:
        out[:, k:] = m[:, :-k]
    else:
        out[:, :k] = m[:, -k:]
    return out


def smooth(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def ease(x):
    x = min(1.0, max(0.0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)


def font(name, size, wght):
    f = ImageFont.truetype(os.path.join(A, 'fonts', name), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


CINZEL = 'Cinzel-Variable.ttf'
CORM_I = 'CormorantGaramond-Italic-Variable.ttf'
CORM = 'CormorantGaramond-Variable.ttf'


# ------------------------------------------------------------------ paper
def paper():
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


def organic_field(seed, direction=True):
    """Campo 0..1 para revelados tipo acuarela (ruido multiescala + dirección)."""
    rng = np.random.default_rng(seed)
    f = np.zeros((H, W), np.float32)
    for s, wgt in [(8, 0.55), (24, 0.3), (80, 0.15)]:
        n = rng.random((s * H // W + 2, s + 2)).astype(np.float32)
        f += wgt * np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    f = (f - f.min()) / (f.max() - f.min())
    if direction:
        xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        f = 0.55 * xx + 0.45 * f
        f = (f - f.min()) / (f.max() - f.min())
    return f


def reveal(field, p, soft=0.07):
    """p 0→1: fracción revelada, borde suave."""
    thr = p * (1 + 2 * soft) - soft
    return np.clip((thr - field) / soft + 0.5, 0, 1)


# ------------------------------------------------------------------ campus layers
def pencil(img):
    """Boceto a lápiz de la propia ilustración (color dodge clásico).
    Devuelve SOLO el trazo (grafito con transparencia), para que al entrar
    se dibuje encima de la escena anterior sin taparla con papel."""
    g = ImageOps.grayscale(img)
    inv = ImageOps.invert(g).filter(ImageFilter.GaussianBlur(5))
    ga = np.asarray(g, np.float32)
    ia = np.asarray(inv, np.float32)
    dodge = np.clip(ga * 255 / (255 - ia + 1), 0, 255)
    dark = np.clip((255 - dodge) / 255 * 1.6, 0, 1)
    rgba = np.zeros(ga.shape + (4,), np.uint8)
    rgba[..., :3] = GRAPHITE
    rgba[..., 3] = (dark * 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def feather_mask(w, h, edge=70):
    m = np.ones((h, w), np.float32)
    ramp = lambda n: np.clip(np.arange(n, dtype=np.float32) / edge, 0, 1)
    rx, ry = ramp(w), ramp(h)
    m *= np.minimum(rx, rx[::-1])[None, :]
    m *= np.minimum(ry, ry[::-1])[:, None]
    m = m * m * (3 - 2 * m)
    return Image.fromarray((m * 255).astype(np.uint8))


BOX = (1660, 800)        # caja máxima de la ilustración en pantalla
ART_CY = 470


class CampusLayer:
    def __init__(self, key, name, crop, seed):
        path = os.path.join(A, 'campus', key + ('.webp' if crop else '.png'))
        src = Image.open(path)
        own_alpha = src.mode == 'RGBA'
        im = src.convert('RGB')
        if crop:
            im = im.crop((0, 0, im.width, crop))
        k = min(BOX[0] / im.width, BOX[1] / im.height)
        size = (round(im.width * k), round(im.height * k))
        big = im.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
        self.size = size
        self.color = big.convert('RGBA')
        self.sketch = pencil(big)
        fm = feather_mask(*size, edge=80)
        if own_alpha:
            oa = src.split()[3].resize(size, Image.LANCZOS)
            fm = Image.fromarray((np.asarray(fm, np.float32) * np.asarray(oa, np.float32) / 255).astype(np.uint8))
        self.color.putalpha(fm)
        self.sketch.putalpha(Image.fromarray((np.asarray(self.sketch.split()[3], np.float32)
                                              * np.asarray(fm, np.float32) / 255).astype(np.uint8)))
        self.name = name
        self.field_s = organic_field(seed)
        self.field_c = organic_field(seed + 100, direction=False) * 0.6 + organic_field(seed + 50) * 0.4
        self.label = name_label(name)

    def place(self, layer, push, dx=0.0):
        """Coloca la capa centrada con un empuje de cámara sub-píxel."""
        z = 1 + push
        cx, cy = W / 2 + dx, ART_CY
        a = 1 / z
        ox = cx - self.size[0] / 2 * z
        oy = cy - self.size[1] / 2 * z
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        t = layer.transform((W, H), Image.AFFINE, (a, 0, -ox * a, 0, a, -oy * a), resample=Image.BICUBIC)
        return t

    def frame(self, cv, tau, alpha):
        push = 0.05 * ease(tau / SEG)
        out_p = (tau - (SEG - OVL)) / OVL
        dx = (TRAVEL * (1 - out_cubic(tau / 1.5)) - 70 * tau / SEG
              - TRAVEL * in_cubic(out_p))
        ps = smooth(tau / 1.1)                        # el lápiz dibuja
        pc = ease((tau - 0.8) / 1.4)                 # la acuarela se asienta
        sk = self.place(self.sketch, push, dx)
        co = self.place(self.color, push, dx)
        ms = shift(reveal(self.field_s, ps), dx) * alpha
        mc = shift(reveal(self.field_c, pc, soft=0.12), dx)
        a_s = np.asarray(sk.split()[3], np.float32) / 255 * ms * (1 - mc * 0.98)
        a_c = np.asarray(co.split()[3], np.float32) / 255 * mc * alpha
        sk.putalpha(Image.fromarray((a_s * 255).astype(np.uint8)))
        co.putalpha(Image.fromarray((a_c * 255).astype(np.uint8)))
        cv.alpha_composite(sk)
        cv.alpha_composite(co)
        la = smooth((tau - 1.4) / 0.8) * alpha
        paste(cv, self.label, (W / 2 + dx * 0.55, 952), la, 5 * (0.5 - ease(tau / SEG)))


# ------------------------------------------------------------------ type
def name_label(name, size=84):
    f = font(CORM_I, size, 600)
    w = f.getlength(name)
    asc, desc = f.getmetrics()
    pad = 30
    rule = 150
    gap = 34
    Wd = int(w + 2 * (rule + gap) + pad * 2)
    Hd = asc + desc + pad * 2
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((pad + rule + gap, pad), name, font=f, fill=RED + (255,))
    y = pad + asc * 0.62
    for x0 in (pad, pad + rule + gap * 2 + w):
        # filete dorado que se adelgaza hacia los extremos
        for i in range(rule):
            tt = i / rule
            thick = 1 + 2.2 * math.sin(math.pi * tt)
            d.line([(x0 + i, y - thick / 2), (x0 + i, y + thick / 2)], fill=GOLD + (int(255 * math.sin(math.pi * tt) ** 0.5),))
    return im


def paste(cv, layer, center, alpha, dy=0.0):
    if alpha <= 0.002:
        return
    x0 = center[0] - layer.width / 2
    y0 = center[1] + dy - layer.height / 2
    ix, iy = math.floor(x0), math.floor(y0)
    fx, fy = x0 - ix, y0 - iy
    if fx > 1e-3 or fy > 1e-3:
        layer = layer.transform(layer.size, Image.AFFINE, (1, 0, -fx, 0, 1, -fy), resample=Image.BICUBIC)
    if alpha < 0.999:
        layer = layer.copy()
        layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha + 0.5)))
    cv.alpha_composite(layer, (ix, iy))


def text_img(runs, f, track=0):
    w = sum(f.getlength(t) for t, _ in runs) + track * (sum(len(t) for t, _ in runs) - 1)
    asc, desc = f.getmetrics()
    im = Image.new('RGBA', (int(w) + 20, asc + desc + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 10
    for t, col in runs:
        for ch in t:
            d.text((x, 10), ch, font=f, fill=col + (255,))
            x += f.getlength(ch) + track
    return im


# ------------------------------------------------------------------ División Online
class Online:
    """Los cuatro recintos, unidos por hilos de luz dorada a la División Online."""

    def __init__(self, campuses):
        self.R = 108
        self.center = (W / 2, 390)
        self.nodes = []
        xs = [280, 640, 1280, 1640]
        ys = [330, 600, 600, 330]
        S = 4
        for (c, x, y) in zip(campuses, xs, ys):
            im = c.color.copy()
            im.putalpha(255)
            side = min(im.size)
            # recorte cuadrado centrado en la fachada
            l = (im.width - side) // 2
            sq = im.crop((l, 0, l + side, side)).resize((2 * self.R * S, 2 * self.R * S), Image.LANCZOS)
            m = Image.new('L', sq.size, 0)
            ImageDraw.Draw(m).ellipse([0, 0, sq.width - 1, sq.height - 1], fill=255)
            ring = Image.new('RGBA', sq.size, (0, 0, 0, 0))
            dr = ImageDraw.Draw(ring)
            dr.ellipse([3 * S, 3 * S, sq.width - 3 * S, sq.height - 3 * S], outline=GOLD + (255,), width=3 * S)
            sq.putalpha(m)
            sq = Image.alpha_composite(sq, ring).resize((2 * self.R, 2 * self.R), Image.LANCZOS)
            lab = text_img([(c.name, INK)], font(CINZEL, 30, 500), track=2)
            self.nodes.append((sq, lab, (x, y)))
        self.icon = laptop_icon()
        self.title = name_label('División Online', 92)
        self.sub = text_img([('Estudia desde cualquier lugar', INK)], font(CORM_I, 40, 500), track=1)
        self.field = organic_field(77, direction=False)

    def frame(self, cv, t, alpha):
        tau = t - ONLINE0
        dxo = TRAVEL * 0.6 * (1 - out_cubic(tau / 1.5))      # entra desde la derecha, como los recintos
        cx, cy = self.center
        # hilos de luz: se dibujan desde cada recinto hacia el centro
        lines = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lines)
        for i, (sq, lab, (x, y)) in enumerate(self.nodes):
            p = smooth((tau - 0.6 - 0.15 * i) / 1.2)
            if p <= 0:
                continue
            # curva cuadrática suave
            x = x + dxo
            mx, my = (x + cx) / 2, min(y, cy) - 120 if y < cy else (y + cy) / 2 + 60
            pts = []
            n = 60
            for k in range(int(n * p) + 1):
                u = k / n
                px = (1 - u) ** 2 * x + 2 * (1 - u) * u * mx + u * u * cx
                py = (1 - u) ** 2 * y + 2 * (1 - u) * u * my + u * u * cy
                pts.append((px, py))
            for k in range(0, len(pts) - 1, 2):       # línea punteada
                d.line([pts[k], pts[k + 1]], fill=GOLD + (230,), width=3)
        if alpha < 0.999:
            lines.putalpha(lines.split()[3].point(lambda v: int(v * alpha)))
        cv.alpha_composite(lines)
        for i, (sq, lab, (x, y)) in enumerate(self.nodes):
            a = smooth((tau - 0.15 * i) / 0.7) * alpha
            drift = 4 * math.sin(tau * 0.9 + i)
            paste(cv, sq, (x + dxo, y + drift), a)
            paste(cv, lab, (x + dxo, y + self.R + 34 + drift), a)
        # icono central con halo cálido
        a = smooth((tau - 1.4) / 0.8) * alpha
        if a > 0:
            glow = Image.new('L', (W, H), 0)
            r = 210 + 18 * math.sin(tau * 1.3)
            ImageDraw.Draw(glow).ellipse([cx - r, cy - r, cx + r, cy + r], fill=int(150 * a))
            glow = glow.filter(ImageFilter.GaussianBlur(70))
            gl = Image.new('RGBA', (W, H), (0xFF, 0xF4, 0xDC, 0))
            gl.putalpha(glow)
            cv.alpha_composite(gl)
            paste(cv, self.icon, (cx, cy), a, 4 * (0.5 - ease(tau / 5.4)))
        paste(cv, self.title, (W / 2, 905), smooth((tau - 1.9) / 0.8) * alpha, 4 * (0.5 - ease(tau / 5.4)))
        paste(cv, self.sub, (W / 2, 985), smooth((tau - 2.4) / 0.8) * alpha, 4 * (0.5 - ease(tau / 5.4)))


def laptop_icon():
    S = 4
    w, h = 340 * S, 240 * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 5 * S
    # pantalla
    sx0, sy0, sx1, sy1 = 50 * S, 20 * S, 290 * S, 175 * S
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=14 * S, fill=IVORY + (255,), outline=INK + (255,), width=lw)
    d.rounded_rectangle([sx0 + 16 * S, sy0 + 16 * S, sx1 - 16 * S, sy1 - 16 * S], radius=6 * S, outline=GOLD + (255,), width=2 * S)
    # base
    d.polygon([(20 * S, 188 * S), (320 * S, 188 * S), (306 * S, 206 * S), (34 * S, 206 * S)], fill=INK + (255,))
    d.rounded_rectangle([140 * S, 180 * S, 200 * S, 192 * S], radius=4 * S, fill=GOLD + (255,))
    # globo en pantalla (rojo institucional)
    gx, gy, gr = 170 * S, 97 * S, 44 * S
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=RED + (255,), width=4 * S)
    d.ellipse([gx - gr * 0.45, gy - gr, gx + gr * 0.45, gy + gr], outline=RED + (255,), width=3 * S)
    d.line([(gx - gr, gy), (gx + gr, gy)], fill=RED + (255,), width=3 * S)
    for f in (-0.5, 0.5):
        yy = gy + gr * f
        half = gr * math.sqrt(1 - f * f)
        d.line([(gx - half, yy), (gx + half, yy)], fill=RED + (255,), width=3 * S)
    d.line([(gx, gy - gr), (gx, gy + gr)], fill=RED + (255,), width=3 * S)
    # estrella navideña sobre la pantalla
    st = (170 * S, 8 * S)
    return im.resize((w // S, h // S), Image.LANCZOS)


# ------------------------------------------------------------------ cierre
class Final:
    def __init__(self):
        logo = Image.open(os.path.join(A, 'logo_dewey_1200ppi.png')).convert('RGBA')
        logo = logo.crop(logo.getbbox())
        lw = 600
        self.logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)   # proporcional
        f = font(CORM, 58, 500)
        self.l1 = text_img([('Todos somos Dewey.', INK)], f, 1)
        self.l2 = text_img([('Todos merecemos lo mejor.', INK)], f, 1)
        self.nav = text_img([('Feliz Navidad', RED)], font(CORM_I, 92, 600), 1)

    def frame(self, cv, t):
        out = 1 - smooth((t - END_FADE) / (DURATION - END_FADE - 0.05))
        dy = lambda t0: 6 * (0.5 - ease((t - t0) / 6))
        paste(cv, self.logo, (W / 2, 330), smooth((t - LOGO_IN) / 0.9) * out)
        paste(cv, self.l1, (W / 2, 580), smooth((t - TXT_IN) / 0.8) * out, dy(TXT_IN))
        paste(cv, self.l2, (W / 2, 650), smooth((t - TXT_IN - 0.35) / 0.8) * out, dy(TXT_IN))
        paste(cv, self.nav, (W / 2, 790), smooth((t - NAV_IN) / 0.9) * out, dy(NAV_IN))


# ------------------------------------------------------------------ main render
class Renderer:
    def __init__(self):
        self.paper = paper()
        self.campus = [CampusLayer(k, n, c, 10 + i) for i, (k, n, c) in enumerate(CAMPUS)]
        self.online = Online(self.campus)
        self.final = Final()

    def frame(self, t):
        cv = self.paper.copy()
        for i, c in enumerate(self.campus):
            t0 = i * STEP
            tau = t - t0
            if 0 <= tau <= SEG:
                alpha = 1 - smooth((tau - (SEG - OVL)) / OVL)
                c.frame(cv, tau, alpha)
        if ONLINE0 - 0.3 <= t <= ONLINE1:
            a = 1 - smooth((t - (ONLINE1 - 0.7)) / 0.7)
            self.online.frame(cv, t, a)
        if t >= FINAL0:
            self.final.frame(cv, t)
        return cv.convert('RGB')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(HERE, 'output'))
    ap.add_argument('--stills', default='')
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    R = Renderer()
    if args.stills:
        for s in args.stills.split(','):
            R.frame(float(s)).save(os.path.join(args.out, f'still_{float(s):05.2f}.png'))
        return
    wav = os.path.join(args.out, '_music.wav')
    subprocess.run([sys.executable, os.path.join(HERE, 'music_localidades.py'), wav], check=True)
    out = os.path.join(args.out, 'DU_Localidades_Navidad_2026_1920x1080.mp4')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a',
           '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
           '-t', f'{DURATION}', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DURATION * FPS)
    for i in range(n):
        p.stdin.write(R.frame(i / FPS).tobytes())
        if i % 90 == 0:
            print(f'  {i}/{n}', flush=True)
    p.stdin.close()
    if p.wait():
        sys.exit('ffmpeg failed')
    os.remove(wav)
    print('listo ->', out)


if __name__ == '__main__':
    main()
