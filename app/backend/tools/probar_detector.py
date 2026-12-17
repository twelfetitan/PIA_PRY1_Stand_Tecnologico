"""
Prueba del detector del stand FUERA de la app (sin navegador ni WebSocket).

Desde la carpeta app/backend, con el entorno de conda activado:
    python tools/probar_detector.py assets/stand.onnx CARPETA_IMAGENES CARPETA_SALIDA
Dibuja las cajas en cada imagen y escribe la latencia mediana del modelo.
"""
import os
import sys

import cv2

# Se importa el fichero del detector y no el paquete processors/ (su __init__.py carga mediapipe y las demás operaciones)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "processors"))
from detector_stand import DetectorStandProcessor                      # noqa: E402

modelo, carpeta, salida = sys.argv[1:4]
os.makedirs(salida, exist_ok=True)
det = DetectorStandProcessor(modelo)

imagenes = sorted(f for f in os.listdir(carpeta) if f.lower().endswith((".jpg", ".jpeg", ".png")))
for nombre in imagenes:
    img = cv2.imread(os.path.join(carpeta, nombre))
    cajas = det.detectar(img)
    cv2.imwrite(os.path.join(salida, nombre), det.process(img))
    print(f"{nombre}: {len(cajas)} detecciones · {[det.clases[c] for *_, c, _ in cajas]}")
print(f"{len(imagenes)} imágenes · latencia mediana del modelo {det.latencia_ms():.1f} ms")
