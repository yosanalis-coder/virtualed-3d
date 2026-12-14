# Dewey University · Nuestras localidades — Navidad 2026

Salida: `output/DU_Localidades_Navidad_2026_1920x1080.mp4` (1920×1080, 30 fps, H.264, AAC 48 kHz, 28 s).

```bash
pip install numpy scipy pillow   # + ffmpeg
python3 render.py                # video completo
python3 render.py --stills 3.4,18.5,24   # fotogramas de control
```

* Recintos: Carolina, Manatí y Juana Díaz usan las ilustraciones de referencia (`assets/campus/`) sin regenerarlas. Hato Rey se crea desde la foto real (`stylize_hato_rey.py`, procesamiento de imagen sin IA) para que la estructura sea fiel. Efecto: boceto a lápiz → acuarela, con viaje lateral continuo entre recintos.
* División Online: tarjeta con iconografía vectorial que conecta los cuatro recintos.
* Logo: vector oficial `assets/Logo_Dewey_University_Libretas.pdf`, rasterizado a 1200 ppi y reducido proporcionalmente.
* Música original: `music_localidades.py` (piano, cuerdas, cuatro; Re mayor).
