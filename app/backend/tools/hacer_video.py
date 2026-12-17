"""
Crea un vídeo WebM (VP8) con las imágenes de una carpeta, para probar la app sin cámara.

Desde la carpeta app/backend, con el entorno de conda activado:
    python tools/hacer_video.py CARPETA_IMAGENES SALIDA.webm [segundos_por_imagen]
En la app se elige en el selector de la cabecera, «Fitxer de vídeo…». Se reproduce en bucle.
"""
import os
import sys

import cv2
import numpy as np

ANCHO, ALTO, FPS = 640, 480, 15          # lo que la app pide a la cámara (640 × 480) y su ritmo de envío (15 FPS)

carpeta, salida = sys.argv[1:3]
segundos = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
imagenes = sorted(f for f in os.listdir(carpeta) if f.lower().endswith((".jpg", ".jpeg", ".png")))

# VP8 en WebM: lo abren Chrome, Edge y Firefox, y lo escribe el OpenCV que ya trae el entorno (no hay que instalar nada).
# El «mp4v» que OpenCV usa por defecto en .mp4 NO lo reproduce el navegador.
video = cv2.VideoWriter(salida, cv2.VideoWriter_fourcc(*"VP80"), FPS, (ANCHO, ALTO))
if not video.isOpened():
    sys.exit(f"No se ha podido crear {salida}: el nombre tiene que acabar en .webm")

for nombre in imagenes:
    img = cv2.imread(os.path.join(carpeta, nombre))
    h, w = img.shape[:2]
    r = min(ANCHO / w, ALTO / h)                            # cabe entera, sin deformarla
    nw, nh = round(w * r), round(h * r)
    lienzo = np.zeros((ALTO, ANCHO, 3), np.uint8)           # bandas negras en lo que sobra
    top, left = (ALTO - nh) // 2, (ANCHO - nw) // 2
    lienzo[top:top + nh, left:left + nw] = cv2.resize(img, (nw, nh))
    for _ in range(round(segundos * FPS)):                  # la misma imagen durante «segundos»
        video.write(lienzo)
video.release()
print(f"{len(imagenes)} imágenes · {len(imagenes) * segundos:.0f} s · {os.path.getsize(salida) / 1e6:.1f} MB · {salida}")
