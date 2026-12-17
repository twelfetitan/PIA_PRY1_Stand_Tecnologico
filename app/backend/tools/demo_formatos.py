"""
Taller, Parte 1 — .pt frente a .onnx y por qué existe el truco de safe_globals.

Uso dentro del contenedor lite:
    python /app/tools/demo_formatos.py /app/assets/yolo26n.pt /verif/yolo26n.onnx /verif/prueba.jpg
"""
import os
import sys
import time

import cv2
import numpy as np
import onnxruntime as ort
import torch

# OJO: ultralytics se importa MÁS ABAJO a propósito (ver el paso 3).

PT, ONNX, IMG = sys.argv[1:4]
N = 30


def titulo(t):
    print("\n" + "─" * 70 + f"\n{t}\n" + "─" * 70)


def mediana_ms(f):
    f()                                           # calentamiento
    ts = []
    for _ in range(N):
        t = time.perf_counter()
        f()
        ts.append((time.perf_counter() - t) * 1000)
    return float(np.median(ts))


def resumen(e):
    lineas = str(e).splitlines()
    global_ = [l.strip()[:150] for l in lineas if "Unsupported global" in l][:1]
    return f"{type(e).__name__}: {lineas[0][:110]}… {global_}"


class Sorpresa:
    """Un objeto cuyo pickle, al cargarse, ejecuta una orden del sistema."""
    def __reduce__(self):
        return (os.system, ("echo 'codigo ejecutado al cargar el modelo' > /tmp/sorpresa.txt",))


def probar_trampa(etiqueta, **kwargs):
    if os.path.exists("/tmp/sorpresa.txt"):
        os.remove("/tmp/sorpresa.txt")
    try:
        torch.load("/tmp/modelo_trampa.pt", **kwargs)
        resultado = "carga sin error"
    except Exception as e:
        resultado = f"rechazado ({type(e).__name__})"
    print(f"{etiqueta:<34} → {resultado} · ¿existe /tmp/sorpresa.txt? {os.path.exists('/tmp/sorpresa.txt')}")


titulo("0. Versiones")
print(f"torch {torch.__version__} · onnxruntime {ort.__version__}")
print(f"{os.path.basename(PT)}: {os.path.getsize(PT) / 1e6:.1f} MB · {os.path.basename(ONNX)}: {os.path.getsize(ONNX) / 1e6:.1f} MB")

titulo("1. Un .pt es un pickle. torch.load por defecto (weights_only=True desde torch 2.6)")
try:
    torch.load(PT)
    print("Se ha cargado")
except Exception as e:
    print(resumen(e))

titulo("2. Por qué existe weights_only: un «modelo» que ejecuta código al cargarse")
torch.save({"model": Sorpresa()}, "/tmp/modelo_trampa.pt")
probar_trampa("torch.load(f)  [por defecto]")
probar_trampa("torch.load(f, weights_only=False)", weights_only=False)

titulo("3. El truco de la app (safe_globals) y lo que hace ultralytics al importarse")
from torch.serialization import safe_globals
_load_original = torch.load
import ultralytics                                 # ← a partir de aquí cambia torch.load
from ultralytics import YOLO
from ultralytics.nn.tasks import DetectionModel
print(f"ultralytics {ultralytics.__version__} importado. torch.load ahora es: {torch.load.__module__}.{torch.load.__name__}")
try:
    with safe_globals([DetectionModel]):
        _load_original(PT)
    print("torch.load original + safe_globals([DetectionModel]): carga")
except Exception as e:
    print("torch.load original + safe_globals([DetectionModel]): NO basta →", resumen(e))
probar_trampa("torch.load(f) con ultralytics importado")
t = time.perf_counter()
YOLO(PT)
print(f"YOLO('{os.path.basename(PT)}') SIN safe_globals: carga en {(time.perf_counter() - t) * 1000:.0f} ms")

titulo("4. Un .onnx no es un pickle: es un grafo de operaciones con pesos")
sesion = ort.InferenceSession(ONNX, providers=["CPUExecutionProvider"])
entrada = sesion.get_inputs()[0]
print("Entrada:", entrada.name, entrada.shape, "· Salida:", sesion.get_outputs()[0].shape)
print("Metadatos:", {k: v[:60] for k, v in sesion.get_modelmeta().custom_metadata_map.items() if k in ("task", "imgsz", "stride", "names")})

titulo(f"5. Latencia en CPU (mediana de {N} repeticiones, misma imagen)")
img = cv2.imread(IMG)
m_pt = YOLO(PT)
size = entrada.shape[2]


def pre(im):
    """Letterbox + BGR→RGB + CHW + [0, 1]: lo que ultralytics hace por dentro."""
    h, w = im.shape[:2]
    r = min(size / h, size / w)
    nh, nw = round(h * r), round(w * r)
    top, left = (size - nh) // 2, (size - nw) // 2
    lienzo = np.full((size, size, 3), 114, np.uint8)
    lienzo[top:top + nh, left:left + nw] = cv2.resize(im, (nw, nh))
    return np.ascontiguousarray(lienzo[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255.0)


def post(y, conf=0.25, iou=0.45):
    """Mejor clase por ancla + umbral + supresión de no máximos (NMS)."""
    pred = y[0].T
    punt = pred[:, 4:].max(1)
    ok = punt > conf
    cajas = pred[ok, :4].copy()
    cajas[:, 0] -= cajas[:, 2] / 2
    cajas[:, 1] -= cajas[:, 3] / 2
    return cv2.dnn.NMSBoxes(cajas.tolist(), punt[ok].tolist(), conf, iou)


x = pre(img)
n_pt = len(m_pt.predict(img, device="cpu", verbose=False, conf=0.25)[0].boxes)
n_onnx = len(post(sesion.run(None, {entrada.name: x})[0]))
a = mediana_ms(lambda: m_pt.predict(img, device="cpu", verbose=False, conf=0.25))
b = mediana_ms(lambda: post(sesion.run(None, {entrada.name: pre(img)})[0]))
c = mediana_ms(lambda: sesion.run(None, {entrada.name: x}))
print(f"A) ultralytics + .pt        (pre + red + post): {a:6.1f} ms · {n_pt} detecciones")
print(f"B) onnxruntime + pre/post propios             : {b:6.1f} ms · {n_onnx} detecciones")
print(f"C) onnxruntime, solo la red                   : {c:6.1f} ms")
print("A y B hacen el mismo trabajo y son comparables. C no incluye preprocesado ni NMS.")
