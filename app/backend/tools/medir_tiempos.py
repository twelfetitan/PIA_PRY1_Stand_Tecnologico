"""
Mide en qué se va el tiempo del detector, FUERA de la app (registros 1 y 2 de docs/decisiones.md).

Desde la carpeta app/backend, con el entorno de conda activado:
    python tools/medir_tiempos.py assets/stand.onnx CARPETA_IMAGENES            # solo el .onnx
    python tools/medir_tiempos.py assets/stand.onnx CARPETA_IMAGENES best.pt    # y además el .pt con ultralytics

Pasa todas las imágenes 3 veces y da la mediana de cada medida, en milisegundos:
  - session.run: solo el modelo (C++ dentro de onnxruntime)
  - detectar():  letterbox + NCHW + modelo + filtro + NMS + reescalado
  - process():   detectar() + dibujar las cajas
  - .pt:         ultralytics haciendo el mismo trabajo que detectar() (pre + modelo + NMS)
"""
import os
import statistics
import sys
import time

import cv2

# Se importa el fichero del detector y no el paquete processors/ (su __init__.py carga mediapipe y las demás operaciones)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "processors"))
from detector_stand import CONF, DetectorStandProcessor              # noqa: E402

PASADAS = 3


def ms(funcion, img):
    """Tiempo de una llamada, en milisegundos."""
    t = time.perf_counter()
    funcion(img)
    return (time.perf_counter() - t) * 1000


modelo, carpeta = sys.argv[1:3]
ruta_pt = sys.argv[3] if len(sys.argv) > 3 else None
det = DetectorStandProcessor(modelo)
nombres = sorted(f for f in os.listdir(carpeta) if f.lower().endswith((".jpg", ".jpeg", ".png")))
imagenes = [cv2.imread(os.path.join(carpeta, f)) for f in nombres]
det.detectar(imagenes[0])                                    # calentamiento: la primera llamada es más lenta

t_detectar, t_run, t_process = [], [], []
for _ in range(PASADAS):
    for img in imagenes:
        t_detectar.append(ms(det.detectar, img))
        t_run.append(det.tiempos[-1])                        # detectar() guarda lo que tardó session.run
        t_process.append(ms(det.process, img))

d, r = statistics.median(t_detectar), statistics.median(t_run)
print(f"{len(imagenes)} imágenes × {PASADAS} pasadas · medianas en ms")
print(f"session.run (solo el modelo)          {r:6.1f}")
print(f"detectar() (pre + modelo + post)      {d:6.1f}")
print(f"  parte en Python (detectar - run)    {d - r:6.1f}  ({(d - r) / d:.0%} de detectar)")
print(f"process() (detectar + dibujar)        {statistics.median(t_process):6.1f}")

if ruta_pt:
    from ultralytics import YOLO                             # solo aquí: el procesador de la app no lo importa
    m = YOLO(ruta_pt)
    m.predict(imagenes[0], imgsz=det.size, conf=CONF, device="cpu", verbose=False)   # calentamiento
    t_pt = [ms(lambda im: m.predict(im, imgsz=det.size, conf=CONF, device="cpu", verbose=False), img)
            for _ in range(PASADAS) for img in imagenes]
    print(f".pt con ultralytics (pre + modelo + NMS) {statistics.median(t_pt):6.1f}   ← compáralo con detectar()")
