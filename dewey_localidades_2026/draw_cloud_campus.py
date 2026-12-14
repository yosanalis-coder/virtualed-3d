#!/usr/bin/env python3
"""
Campus Online «en la nube» — ilustración vectorial dibujada aquí (sin IA generativa)
con el ADN de los recintos de Dewey: muro de estuco claro, parapeto rojo con el
nombre, marquesina gris carbón con luces cálidas, columnas rojas, guirnalda con
lazo, jardineras rojas con flores de pascua y ventanas en cinta iluminadas.
En la fachada, una gran pantalla muestra el aula virtual (panel de cursos estilo
Canvas LMS, dibujado de forma genérica: sin logotipos de terceros).

Salida: assets/campus/online_nube.png (RGBA, 1600×1220)
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
S = 2                                   # supermuestreo
BW, BH = 800, 610                       # unidades base
RED = (0xC4, 0x01, 0x23)
RED_W = (0xCE, 0x2A, 0x33)              # rojo acuarela de las fachadas
GOLD = (0xC6, 0xA1, 0x5B)
STUCCO = (0xF1, 0xEC, 0xE3)
STUCCO_SH = (0xD9, 0xD2, 0xC6)
CHAR = (0x4A, 0x48, 0x4A)
CHAR_D = (0x34, 0x33, 0x36)
GLOW = (0xF0, 0xCE, 0x86)
LEAF = (0x5E, 0x7A, 0x34)
LEAF_D = (0x3F, 0x57, 0x22)
GRAPH = (0x5A, 0x52, 0x4A)


def P(*v):
    return [x * S for x in v]


def font(name, size, wght):
    f = ImageFont.truetype(os.path.join(A, 'fonts', name), size * S)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def layer():
    return Image.new('RGBA', (BW * S, BH * S), (0, 0, 0, 0))


def wash(img, seed, amt=0.10, scale=9):
    """Textura de acuarela: variación de pigmento multiescala sobre lo pintado."""
    rng = np.random.default_rng(seed)
    h, w = img.height, img.width
    f = np.zeros((h, w), np.float32)
    for s, wg in [(scale, 0.6), (scale * 4, 0.3), (scale * 14, 0.1)]:
        n = rng.random((max(2, h * s // w), s)).astype(np.float32)
        f += wg * np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    f = (f - f.mean()) / (f.std() + 1e-6)
    a = np.asarray(img, np.float32)
    a[..., :3] *= (1 + amt * f[..., None] * 0.5)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')


def edge_darken(img, k=0.22, r=3):
    """Borde de pigmento acumulado típico de la acuarela."""
    a = np.asarray(img, np.float32)
    al = a[..., 3] / 255
    bl = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * S)), np.float32) / 255
    edge = np.clip(al - bl, 0, 1) * 2
    a[..., :3] *= (1 - k * edge[..., None])
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')


CLOUD_BACK = [(130, 492, 70, 40), (205, 470, 80, 52), (300, 458, 96, 58), (400, 452, 110, 60),
              (500, 458, 96, 58), (595, 470, 80, 52), (670, 492, 70, 40), (400, 505, 300, 44)]
CLOUD_FRONT = [(95, 512, 52, 30), (170, 502, 66, 34), (262, 508, 74, 36), (400, 522, 96, 36),
               (538, 508, 74, 36), (630, 502, 66, 34), (705, 512, 52, 30), (400, 545, 260, 32)]


def puff_layer(puffs, seed):
    L = layer()
    d = ImageDraw.Draw(L)
    for x, y, rx, ry in puffs:
        d.ellipse(P(x - rx, y - ry, x + rx, y + ry), fill=(255, 255, 255, 255))
    L = L.filter(ImageFilter.GaussianBlur(1.0 * S))
    # volumen: cada bocanada se sombrea por debajo (tono cálido gris-lila)
    a = np.asarray(L, np.float32)
    shade = np.zeros(a.shape[:2], np.float32)
    yy, xx = np.mgrid[0:L.height, 0:L.width].astype(np.float32) / S
    for x, y, rx, ry in puffs:
        inside = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2
        lower = np.clip((yy - (y - ry * 0.1)) / (ry * 1.1), 0, 1)
        shade = np.maximum(shade, np.where(inside < 1, lower * np.clip(inside * 1.2, 0, 1), 0))
    shade = np.asarray(Image.fromarray((shade * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 * S)), np.float32) / 255
    tone = np.array([0xDC, 0xD5, 0xD2], np.float32)
    a[..., :3] = a[..., :3] * (1 - shade[..., None] * 0.75) + tone * shade[..., None] * 0.75
    L = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    return edge_darken(wash(L, seed, 0.04), 0.08, 5)


def cloud_back(base):
    sh = layer()
    ImageDraw.Draw(sh).ellipse(P(170, 560, 630, 592), fill=(0xC9, 0xBE, 0xB0, 100))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * S)))
    base.alpha_composite(puff_layer(CLOUD_BACK, 3))


def cloud_front(base):
    base.alpha_composite(puff_layer(CLOUD_FRONT, 5))


def poinsettia(d, x, y, r):
    for k in range(6):
        ang = k * math.pi / 3 + 0.3
        px, py = x + r * math.cos(ang), y + r * 0.8 * math.sin(ang)
        d.polygon([tuple(P(x, y)[0:2]), tuple(P(px + 3 * math.cos(ang + 1.6), py + 3 * math.sin(ang + 1.6))),
                   tuple(P(px, py)), tuple(P(px + 3 * math.cos(ang - 1.6), py + 3 * math.sin(ang - 1.6)))],
                  fill=RED_W + (255,))
    d.ellipse(P(x - 2, y - 2, x + 2, y + 2), fill=GOLD + (255,))


def lms_screen(x0, y0, x1, y1):
    """Panel del aula virtual (diseño genérico de LMS: barra global, tablero de cursos)."""
    w, h = (x1 - x0) * S, (y1 - y0) * S
    im = Image.new('RGBA', (w, h), (0xFA, 0xF8, 0xF4, 255))
    d = ImageDraw.Draw(im)
    s = lambda v: int(v * S)
    nav = s(26)
    d.rectangle([0, 0, nav, h], fill=(0x39, 0x3D, 0x44, 255))
    # icono de cuenta y elementos de navegación
    d.ellipse([s(6), s(6), nav - s(6), s(6) + nav - s(12)], fill=RED + (255,))
    for i in range(5):
        yy = s(34 + i * 18)
        d.rounded_rectangle([s(8), yy, nav - s(8), yy + s(9)], radius=s(2), fill=(0xC9, 0xC4, 0xBC, 255))
    # cabecera
    f = font('Cinzel-Variable.ttf', 9, 600)
    d.text((nav + s(9), s(6)), 'Aula virtual', font=f, fill=(0x26, 0x21, 0x1E, 255))
    d.line([nav + s(8), s(22), w - s(8), s(22)], fill=(0xDD, 0xD6, 0xCC, 255), width=s(1))
    # tarjetas de cursos (3 × 2)
    cols = [RED, GOLD, (0x44, 0x44, 0x44), (0x7C, 0x93, 0x5E), (0xB0, 0x4A, 0x52), (0x8A, 0x7B, 0x66)]
    cw = (w - nav - s(8) * 4) / 3
    ch = (h - s(30) - s(8) * 3) / 2
    for i in range(6):
        cx = nav + s(8) + (i % 3) * (cw + s(8))
        cy = s(30) + (i // 3) * (ch + s(8))
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=s(3), fill=(255, 255, 255, 255),
                            outline=(0xE0, 0xDA, 0xD0, 255), width=s(1))
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch * 0.48], radius=s(3), fill=cols[i] + (255,))
        d.rectangle([cx, cy + ch * 0.3, cx + cw, cy + ch * 0.48], fill=cols[i] + (255,))
        d.rounded_rectangle([cx + s(5), cy + ch * 0.58, cx + cw * 0.78, cy + ch * 0.58 + s(4)], radius=s(2),
                            fill=(0x55, 0x50, 0x4A, 255))
        d.rounded_rectangle([cx + s(5), cy + ch * 0.75, cx + cw * 0.5, cy + ch * 0.75 + s(3)], radius=s(2),
                            fill=(0xB8, 0xB1, 0xA6, 255))
    # reflejo de cristal
    gl = Image.new('L', (w, h), 0)
    ImageDraw.Draw(gl).polygon([(w * 0.55, 0), (w * 0.75, 0), (w * 0.45, h), (w * 0.25, h)], fill=38)
    white = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    white.putalpha(gl.filter(ImageFilter.GaussianBlur(4 * S)))
    im.alpha_composite(white)
    return im


def building(base):
    B = layer()
    d = ImageDraw.Draw(B)
    # alas laterales
    for xa, xb in [(112, 262), (538, 688)]:
        d.rectangle(P(xa, 300, xb, 470), fill=STUCCO + (255,))
        d.rectangle(P(xa - 4, 288, xb + 4, 304), fill=CHAR + (255,))           # parapeto gris carbón
        # ventanas en cinta iluminadas
        d.rectangle(P(xa + 12, 322, xb - 12, 360), fill=CHAR_D + (255,))
        d.rectangle(P(xa + 15, 325, xb - 15, 357), fill=GLOW + (255,))
        n = 5
        for k in range(1, n):
            xx = xa + 15 + k * (xb - xa - 30) / n
            d.line(P(xx, 325, xx, 357), fill=CHAR_D + (255,), width=2 * S)
        d.line(P(xa + 15, 337, xb - 15, 337), fill=CHAR_D + (255,), width=1 * S)
        d.rectangle(P(xa, 372, xb, 376), fill=STUCCO_SH + (255,))             # línea de losa
    # bloque central
    d.rectangle(P(262, 200, 538, 470), fill=STUCCO + (255,))
    d.rectangle(P(262, 200, 274, 470), fill=STUCCO_SH + (255,))
    # parapeto rojo con el nombre
    d.rectangle(P(248, 136, 552, 214), fill=RED_W + (255,))
    d.rectangle(P(248, 132, 552, 138), fill=(0xA8, 0x12, 0x22, 255))
    # pantalla (aula virtual)
    d.rectangle(P(290, 228, 510, 372), fill=CHAR_D + (255,))
    B.alpha_composite(lms_screen(296, 234, 504, 366), (296 * S, 234 * S))
    d = ImageDraw.Draw(B)
    # marquesina gris carbón + luces
    d.rectangle(P(244, 386, 556, 402), fill=CHAR + (255,))
    d.rectangle(P(244, 402, 556, 406), fill=CHAR_D + (255,))
    # columnas rojas
    for xx in (256, 532):
        d.rectangle(P(xx, 406, xx + 12, 470), fill=RED_W + (255,))
    # puertas de cristal con luz cálida
    d.rectangle(P(352, 414, 448, 470), fill=CHAR_D + (255,))
    d.rectangle(P(356, 418, 398, 470), fill=GLOW + (255,))
    d.rectangle(P(402, 418, 444, 470), fill=GLOW + (255,))
    for xx in (392, 408):
        d.line(P(xx, 436, xx, 452), fill=(0xB8, 0xB8, 0xB8, 255), width=2 * S)
    # escalones
    for k in range(3):
        d.rectangle(P(338 - k * 8, 470 + k * 5, 462 + k * 8, 475 + k * 5), fill=(0xE4, 0xDE, 0xD4, 255),
                    outline=(0xC8, 0xC0, 0xB4, 255), width=1)
    # jardineras rojas con flores de pascua y arbustos
    for xa, xb in [(150, 246), (554, 650)]:
        d.ellipse(P(xa - 6, 430, xb + 6, 458), fill=LEAF_D + (255,))
        for k in range(7):
            xx = xa + 6 + k * (xb - xa - 12) / 6
            d.ellipse(P(xx - 11, 428 + (k % 2) * 4, xx + 11, 450), fill=LEAF + (255,))
        d.rectangle(P(xa, 446, xb, 474), fill=RED_W + (255,))
        d.rectangle(P(xa, 446, xb, 450), fill=(0xA8, 0x12, 0x22, 255))
        for k in range(3):
            poinsettia(d, xa + 20 + k * (xb - xa - 40) / 2, 434 + (k % 2) * 3, 9)
    B = edge_darken(wash(B, 11, 0.07), 0.16, 3)
    # rótulo
    d = ImageDraw.Draw(B)
    f1 = font('Cinzel-Variable.ttf', 44, 600)
    f2 = font('Cinzel-Variable.ttf', 15, 600)
    tx = 'DEWEY'
    tw = f1.getlength(tx)
    d.text((400 * S - tw / 2, 140 * S), tx, font=f1, fill=(0xFB, 0xF4, 0xEA, 255))
    t2 = 'O N L I N E'
    d.text((400 * S - f2.getlength(t2) / 2, 191 * S), t2, font=f2, fill=(0xFB, 0xF4, 0xEA, 255))
    # sombra de marquesina sobre el muro
    sh = layer()
    ImageDraw.Draw(sh).rectangle(P(262, 406, 538, 420), fill=(0x50, 0x46, 0x3C, 70))
    B.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3 * S)))
    base.alpha_composite(B)
    # luces cálidas de la marquesina
    gl = layer()
    g = ImageDraw.Draw(gl)
    for xx in (300, 360, 440, 500):
        g.ellipse(P(xx - 16, 398, xx + 16, 430), fill=(0xFF, 0xE2, 0xA0, 120))
    base.alpha_composite(gl.filter(ImageFilter.GaussianBlur(6 * S)))
    g = ImageDraw.Draw(base)
    for xx in (300, 360, 440, 500):
        g.ellipse(P(xx - 3, 403, xx + 3, 407), fill=(0xFF, 0xF0, 0xC8, 255))
    garland(base)


def garland(base):
    G = layer()
    d = ImageDraw.Draw(G)
    pts = []
    for seg in ((246, 400), (400, 554)):
        for k in range(41):
            u = k / 40
            x = seg[0] + u * (seg[1] - seg[0])
            y = 392 + 14 * math.sin(math.pi * u)
            pts.append((x, y))
    for (x, y) in pts:
        d.ellipse(P(x - 4.5, y - 4, x + 4.5, y + 4), fill=LEAF_D + (255,))
    for i, (x, y) in enumerate(pts):
        if i % 3 == 0:
            d.ellipse(P(x - 3, y - 3.5, x + 3, y + 2.5), fill=LEAF + (255,))
    rng = np.random.default_rng(4)
    for (x, y) in pts[::4]:
        jx, jy = rng.uniform(-2, 2, 2)
        d.ellipse(P(x + jx - 1.6, y + jy - 1.6, x + jx + 1.6, y + jy + 1.6), fill=(0xFF, 0xE6, 0xA8, 255))
    # lazo rojo central
    bx, by = 400, 392
    d.polygon([tuple(P(bx, by)), tuple(P(bx - 16, by - 9)), tuple(P(bx - 16, by + 9))], fill=RED_W + (255,))
    d.polygon([tuple(P(bx, by)), tuple(P(bx + 16, by - 9)), tuple(P(bx + 16, by + 9))], fill=RED_W + (255,))
    d.polygon([tuple(P(bx - 2, by)), tuple(P(bx - 9, by + 22)), tuple(P(bx - 3, by + 20))], fill=(0xA8, 0x12, 0x22, 255))
    d.polygon([tuple(P(bx + 2, by)), tuple(P(bx + 9, by + 22)), tuple(P(bx + 3, by + 20))], fill=(0xA8, 0x12, 0x22, 255))
    d.ellipse(P(bx - 4, by - 4, bx + 4, by + 4), fill=(0xA8, 0x12, 0x22, 255))
    base.alpha_composite(edge_darken(G, 0.15, 2))


def signal(base):
    """Arcos de conexión dorados sobre el parapeto: el campus vive en la nube."""
    L = layer()
    d = ImageDraw.Draw(L)
    cx, cy = 400, 118
    for i, r in enumerate((16, 30, 44)):
        d.arc(P(cx - r, cy - r, cx + r, cy + r), 225, 315, fill=GOLD + (255,), width=4 * S)
    d.ellipse(P(cx - 5, cy - 5, cx + 5, cy + 5), fill=GOLD + (255,))
    base.alpha_composite(L)


def outline(base):
    """Trazo de lápiz suave sobre los contornos (como en las ilustraciones de referencia)."""
    a = np.asarray(base, np.float32)
    g = a[..., :3].mean(-1) * (a[..., 3] / 255) + 255 * (1 - a[..., 3] / 255)
    gi = Image.fromarray(g.clip(0, 255).astype(np.uint8))
    e = np.asarray(gi.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(0.6 * S)), np.float32) / 255
    e = np.clip(e * 3.0, 0, 1) * 0.45
    ink = np.zeros_like(a)
    ink[..., :3] = GRAPH
    ink[..., 3] = e * 255 * (a[..., 3] > 10)
    base.alpha_composite(Image.fromarray(ink.astype(np.uint8), 'RGBA'))


def main():
    base = layer()
    cloud_back(base)
    building(base)
    cloud_front(base)
    signal(base)
    outline(base)
    out = os.path.join(A, 'campus', 'online_nube.png')
    base.save(out)
    print('->', out, base.size)


if __name__ == '__main__':
    main()
