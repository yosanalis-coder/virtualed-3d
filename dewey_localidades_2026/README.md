# Dewey University · Nuestras localidades — Navidad 2026

Salida: `output/DU_Localidades_Navidad_2026_1920x1080.mp4` (1920×1080, 30 fps, H.264, AAC 48 kHz, 28 s).

```bash
pip install numpy scipy pillow   # + ffmpeg
python3 render.py                # video completo
python3 render.py --stills 3.4,18.5,24   # fotogramas de control
```

* Recintos: Carolina, Hato Rey, Manatí, Juana Díaz. Se usan las ilustraciones de referencia (`assets/campus/`) sin regenerarlas, sin la placa con el nombre (recortada) y con el nombre en tipografía nueva. Efecto: boceto a lápiz (generado de la propia ilustración) → acuarela.
* División Online: tarjeta con iconografía vectorial que conecta los cuatro recintos.
* Logo: vector oficial `assets/Logo_Dewey_University_Libretas.pdf`, rasterizado a 1200 ppi y reducido proporcionalmente.
* Música original: `music_localidades.py` (piano, cuerdas, cuatro; Re mayor).
