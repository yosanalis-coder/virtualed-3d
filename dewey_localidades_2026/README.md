# Dewey University · Nuestras localidades — Navidad 2026

Salida: `output/DU_Localidades_Navidad_2026_1920x1080.mp4` y `output/DU_Localidades_Navidad_2026_1080x1920.mp4` (30 fps, H.264, AAC 48 kHz, 28 s).

```bash
pip install numpy scipy pillow   # + ffmpeg
python3 render.py                       # ambos formatos (16:9 y 9:16)
python3 render.py --fmt v               # solo vertical
python3 render.py --stills 3.4,18.5,24   # fotogramas de control
python3 draw_cloud_campus.py            # redibuja el campus en la nube
```

* Recintos: las cuatro ilustraciones finales 16:9 entregadas por Dewey (`assets/campus/*_v2.png`), sin regenerarlas. Efecto: boceto a lápiz → acuarela, con viaje lateral continuo entre recintos. (`stylize_hato_rey.py` queda como versión anterior de Hato Rey.)
* División Online: campus en la nube (`draw_cloud_campus.py` → `assets/campus/online_nube.png`), dibujado con el ADN de los edificios (estuco claro, parapeto rojo, marquesina gris carbón, columnas rojas, guirnalda con lazo, jardineras con flores de pascua) y una pantalla con el aula virtual en Canvas LMS (interfaz genérica, sin logotipos de terceros). Hilos de luz dorada lo unen a los cuatro recintos: presencial y online.
* Logo: vector oficial `assets/Logo_Dewey_University_Libretas.pdf`, rasterizado a 1200 ppi y reducido proporcionalmente.
* Música original: `music_localidades.py` (piano, cuerdas, cuatro; Re mayor).
