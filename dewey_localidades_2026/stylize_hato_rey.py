#!/usr/bin/env python3
"""
Hato Rey: ilustración en acuarela creada a partir de la FOTO REAL del recinto
(assets/campus/hato_rey_foto.png) con procesamiento de imagen determinista
(OpenCV + NumPy), sin IA generativa, para que la estructura sea fiel:
fachada gris de dos niveles, franjas rojas, panel oscuro con el logo,
banda blanca inferior y entrada de cristal a la derecha.

Pasos: recorte y máscara del edificio (cielo, antenas y edificios vecinos
pasan a papel) → escalado → filtro de estilización (acuarela) → trazo de
lápiz → calidez navideña (ventanas y entrada iluminadas) → papel.
Salida: assets/campus/hato_rey_acuarela.png (RGBA)
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'assets', 'campus', 'hato_rey_foto.png')
OUT = os.path.join(HERE, 'assets', 'campus', 'hato_rey_acuarela.png')
IVORY = np.array([0xFC, 0xF9, 0xF3], np.float32)

X0, Y0, X1, Y1 = 0, 88, 722, 312          # recorte en la foto (820×400)
K = 2.4                                    # escalado

im = Image.open(SRC).convert('RGB').crop((X0, Y0, X1, Y1))
w, h = im.size
big = im.resize((round(w * K), round(h * K)), Image.LANCZOS)
W, H = big.size
P = lambda pts: [((x - X0) * K, (y - Y0) * K) for x, y in pts]

# ---------------------------------------------------------------- máscaras
bld = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(bld)
d.polygon(P([(0, 117), (8, 115), (95, 100), (300, 106), (590, 113), (714, 122),
             (714, 300), (0, 300)]), fill=255)
for vx, vy in [(46, 98), (92, 86), (289, 93), (454, 100)]:      # respiraderos del techo
    d.rectangle(P([(vx - 5, vy), (vx + 5, vy + 16)]), fill=255)

bld = bld.filter(ImageFilter.GaussianBlur(3 * K))
# el pavimento se desvanece hacia el papel
fade = np.ones((H, W), np.float32)
yy = np.arange(H, dtype=np.float32)[:, None]
fade *= np.clip(((304 - Y0) * K - yy) / (26 * K), 0, 1)   # base: se funde con el papel (sin autos)
xx = np.arange(W, dtype=np.float32)[None, :]
fade *= np.clip(((722 - X0) * K - xx) / (14 * K), 0, 1)
mask = np.asarray(bld, np.float32) / 255 * fade

# ---------------------------------------------------------------- acuarela
bgr = cv2.cvtColor(np.asarray(big), cv2.COLOR_RGB2BGR)
sty = cv2.pyrMeanShiftFiltering(bgr, 9, 22)                      # manchas planas de pigmento
sty = cv2.edgePreservingFilter(sty, flags=cv2.RECURS_FILTER, sigma_s=40, sigma_r=0.25)
rgb = cv2.cvtColor(sty, cv2.COLOR_BGR2RGB).astype(np.float32)

# grade cálido y luminoso, como las otras ilustraciones
rgb = rgb * 1.08 + 10
warm = np.array([1.05, 1.0, 0.9], np.float32)
rgb = rgb * warm
gray = rgb.mean(2, keepdims=True)
rgb = gray + (rgb - gray) * 1.12                     # rojos un poco más vivos
rgb = np.clip(rgb, 0, 255)

# trazo de lápiz de la foto (contornos arquitectónicos)
g = cv2.cvtColor(np.asarray(big), cv2.COLOR_RGB2GRAY).astype(np.float32)
inv = cv2.GaussianBlur(255 - g, (0, 0), 3)
dodge = np.clip(g * 255 / (256 - inv), 0, 255) / 255
line = 0.72 + 0.28 * dodge
logo = np.zeros((H, W), np.float32)                # el logo no se oscurece
logo[int((182 - Y0) * K):int((232 - Y0) * K), int((363 - X0) * K):int((540 - X0) * K)] = 1
logo = cv2.GaussianBlur(logo, (0, 0), 3)
line = line * (1 - logo) + logo
rgb *= line[..., None]
# acuarela: tonos aireados (mezcla con el papel) y sombras más suaves
rgb = rgb * 0.84 + IVORY * 0.16
rgb = 255 - (255 - rgb) * 0.92

# ventanas del segundo nivel y entrada: luz cálida navideña
glow = Image.new('L', (W, H), 0)
gd = ImageDraw.Draw(glow)
# banda de ventanas (solo los píxeles oscuros dentro de ella)
band = np.zeros((H, W), np.float32)
by0, by1 = int((140 - Y0) * K), int((181 - Y0) * K)
band[by0:by1, int(5 * K):int(712 * K)] = 1
dark = np.clip((95 - g) / 45, 0, 1)
win = cv2.GaussianBlur(band * dark, (0, 0), 1.5)
gold = np.array([0xF4, 0xC8, 0x72], np.float32)
struct = np.clip(g / 140, 0.55, 1.0)[..., None]      # conserva los marcos de las ventanas
rgb = rgb * (1 - win[..., None] * 0.6) + gold * struct * win[..., None] * 0.6
# reflejo dorado en el cristal de la entrada
gd.rectangle(P([(466, 254), (590, 298)]), fill=200)
ent = np.asarray(glow.filter(ImageFilter.GaussianBlur(4 * K)), np.float32) / 255
rgb = rgb * (1 - ent[..., None] * 0.45) + gold * ent[..., None] * 0.45
# halo suave sobre la fachada
halo = cv2.GaussianBlur(win, (0, 0), 18 * K / 2.4) * 0.35
rgb = rgb + (np.array([255, 220, 150], np.float32) - rgb) * halo[..., None]

# papel: grano + mezcla de bordes
rng = np.random.default_rng(3)
grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0) * 3
rgb = np.clip(rgb + grain[..., None], 0, 255)
# bordes de acuarela irregulares
noise = cv2.resize(rng.random((H // 40 + 2, W // 40 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
m = np.clip(mask * (0.85 + 0.3 * noise), 0, 1)
m = np.where(mask > 0.98, mask, m)
out = np.dstack([rgb, m * 255]).astype(np.uint8)
Image.fromarray(out, 'RGBA').save(OUT)
print('->', OUT, (W, H))
