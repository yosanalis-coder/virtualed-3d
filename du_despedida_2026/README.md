# Dewey University · Despedida 2026 — «La luz que compartimos»
Christmas Heritage Collection 2026–2027

## Entregables (`output/`)
| Archivo | Especificación |
|---|---|
| `DU_Despedida_2026_1920x1080.mp4` | 1920×1080, 16:9, 30 fps, H.264 High, AAC 48 kHz 192 kbps, 28,0 s, −15 LUFS |
| `DU_Despedida_2026_1080x1920.mp4` | 1080×1920 para Stories/Reels; mensajes dentro de la zona segura |
| `DU_Despedida_2026_Mailchimp_Hero.jpg` | 1200×675, botón de reproducción, sin logo |
| `DU_Despedida_2026_Subtitulos.srt` | UTF-8, sincronizado con los textos en pantalla |

## Reproducir
```bash
pip install numpy scipy pillow     # + ffmpeg en el PATH
python3 render.py --v1 <video1.mp4> --v2 <video2.mp4> --out output
# controles: --only h|v|hero|srt     fotogramas de prueba: --stills 2,9,12.5
```

## Decisiones de edición
* **Clips originales**: sin regenerar ni modificar con IA. Solo escalado proporcional (1280×720 → ×1,5), cámara virtual, mezcla temporal 24→30 fps y fundidos.
* **Transición en el reloj (8,3–9,5 s)**: se siguió la posición del reloj del clip 1 (`assets/clock_track.json`) y la cámara se acerca hasta igualar su tamaño y posición con el reloj que abre el clip 2, en un fundido encadenado (match-dissolve). El tic-tac del clip 2 entra justo ahí.
* **Clip 2**: el libro iluminado (desde 7 s del original) va al 80 % para dar aire al último mensaje; luego la luz del libro se expande hasta convertirse en el fondo marfil #FCF9F3.
* **Mensajes**: cada uno en dos líneas, la primera en rojo #C40123 y la segunda en negro cálido #26211E (Cinzel).
* **Cierre**: «Gracias por ser parte de nuestro 2026» (Cinzel, «2026» en rojo #C40123), filete champagne #C6A15B, «Feliz despedida de año.» (Cormorant Garamond Italic). Luego el logo: PNG original, 1:1, sin reescalar ni recolorear, 3,0 s a plena opacidad (24,45–27,45 s), más los fundidos. Sin EST. 1992.
* **Vertical**: ventana de acuarela de 1080×1332 sobre papel marfil, bordes difuminados; mensajes sobre el espacio marfil superior, la zona más legible y segura.
* **Audio**: ambas pistas son compatibles (AAC 48 kHz, Re mayor / La mixolidio) → crossfade. Para el cierre se compuso una coda **original** (`music_coda.py`, síntesis propia en Re mayor: piano, cuerdas y cuatro por Karplus-Strong) que resuelve en Re al aparecer el logo. Sin narración. Loudness final −15 LUFS, pico −3,8 dBFS.

## Tipografías
Cinzel y Cormorant Garamond (Google Fonts, SIL Open Font License — `assets/fonts/OFL.txt`).
