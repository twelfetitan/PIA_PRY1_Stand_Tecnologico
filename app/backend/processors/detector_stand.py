"""
Detector del stand (operación 9): un YOLO propio exportado a ONNX (opset 17)
y ejecutado con onnxruntime. No usa torch ni ultralytics.

Contrato de la app («puerto»): process(frame BGR) -> frame BGR del mismo tamaño.
Esta clase es el «adaptador» que cumple ese contrato con un modelo ONNX.

Pasos de cada fotograma:
  1. letterbox: redimensionar sin deformar y rellenar hasta size x size
  2. BGR -> RGB, HWC -> NCHW, float32 en [0, 1]
  3. inferencia: salida [1, 4 + n_clases, N]  (cx, cy, w, h, puntuación de cada clase)
  4. filtro de confianza y NMS con cv2.dnn.NMSBoxes
  5. deshacer el letterbox (coordenadas del fotograma original) y dibujar
"""
import ast
import os
import time
from collections import deque

import cv2
import numpy as np
import onnxruntime as ort

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
MODELO = os.environ.get("STAND_MODELO", os.path.join(ASSETS_DIR, "stand.onnx"))

CONF = float(os.environ.get("STAND_CONF", "0.40"))   # umbral de confianza
IOU = float(os.environ.get("STAND_IOU", "0.45"))     # umbral de solape para NMS

# Un color fijo por clase (BGR), para que la misma clase se vea siempre igual
COLORES = [(0, 200, 0), (0, 140, 255), (255, 80, 0), (200, 0, 200)]


def letterbox(img, size):
    """Redimensiona manteniendo la proporción y rellena con gris hasta size x size."""
    h, w = img.shape[:2]
    r = min(size / h, size / w)                       # escala que cabe en los dos ejes
    nh, nw = round(h * r), round(w * r)
    top, left = (size - nh) // 2, (size - nw) // 2    # relleno centrado
    lienzo = np.full((size, size, 3), 114, np.uint8)  # 114: el gris que usa YOLO al entrenar
    lienzo[top:top + nh, left:left + nw] = cv2.resize(img, (nw, nh))
    return lienzo, r, left, top


class DetectorStandProcessor:
    """Detecta los objetos del stand con un modelo ONNX propio."""

    def __init__(self, ruta_modelo: str = MODELO):
        if not os.path.exists(ruta_modelo):
            raise FileNotFoundError(f"No existe el modelo {ruta_modelo}: cópialo a backend/assets/")
        opciones = ort.SessionOptions()
        opciones.intra_op_num_threads = 6

        self.sesion = ort.InferenceSession(
            ruta_modelo,
            sess_options=opciones,
            providers=["CPUExecutionProvider"]
        )
        entrada = self.sesion.get_inputs()[0]
        self.nombre_entrada = entrada.name

        # El tamaño de entrada va DENTRO del modelo (imgsz de la exportación): no se escribe a mano
        self.size = int(entrada.shape[2])

        # Las clases también: ultralytics guarda {0: 'clase', ...} en los metadatos del ONNX
        meta = self.sesion.get_modelmeta().custom_metadata_map
        self.clases = ast.literal_eval(meta["names"]) if "names" in meta else {}
        n_salida = self.sesion.get_outputs()[0].shape[1] - 4
        if len(self.clases) != n_salida:
            raise ValueError(f"El modelo tiene {n_salida} clases y los metadatos {len(self.clases)}")

        self.tiempos = deque(maxlen=30)               # últimas 30 latencias (ms) para la mediana
        print(f"[DetectorStand] {os.path.basename(ruta_modelo)} · entrada {entrada.shape} · "
              f"clases {self.clases} · conf {CONF} · iou {IOU}")

    def detectar(self, frame: np.ndarray):
        """Devuelve [(x0, y0, x1, y1, clase, puntuación)] en coordenadas del fotograma."""
        x, r, left, top = letterbox(frame, self.size)
        x = x[:, :, ::-1].transpose(2, 0, 1)[None]            # BGR->RGB, HWC->NCHW
        x = np.ascontiguousarray(x, dtype=np.float32) / 255.0  # [0, 255] -> [0, 1]

        t = time.perf_counter()
        y = self.sesion.run(None, {self.nombre_entrada: x})[0]  # [1, 4 + n, N]
        self.tiempos.append((time.perf_counter() - t) * 1000)

        pred = y[0].T                                  # [N, 4 + n]: una fila por candidata
        puntuaciones = pred[:, 4:].max(axis=1)         # la mejor clase de cada candidata
        clases = pred[:, 4:].argmax(axis=1)
        ok = puntuaciones > CONF
        cajas, puntuaciones, clases = pred[ok, :4].copy(), puntuaciones[ok], clases[ok]
        cajas[:, 0] -= cajas[:, 2] / 2                 # centro -> esquina superior izquierda
        cajas[:, 1] -= cajas[:, 3] / 2

        # NMS: de varias cajas que solapan sobre el mismo objeto, se queda la de más puntuación
        indices = cv2.dnn.NMSBoxes(cajas.tolist(), puntuaciones.tolist(), CONF, IOU)
        resultado = []
        for i in np.array(indices).flatten():
            cx0, cy0, w, h = cajas[i]
            x0, y0 = (cx0 - left) / r, (cy0 - top) / r    # deshacer el letterbox
            resultado.append((int(x0), int(y0), int(x0 + w / r), int(y0 + h / r),
                              int(clases[i]), float(puntuaciones[i])))
        return resultado

    def latencia_ms(self) -> float:
        """Mediana de las últimas 30 inferencias (solo el modelo, sin pre ni posprocesado)."""
        return float(np.median(self.tiempos)) if self.tiempos else 0.0

    def process(self, frame: np.ndarray) -> np.ndarray:
        salida = frame.copy()
        detecciones = self.detectar(frame)
        for x0, y0, x1, y1, c, p in detecciones:
            color = COLORES[c % len(COLORES)]
            cv2.rectangle(salida, (x0, y0), (x1, y1), color, 2)
            cv2.putText(salida, f"{self.clases[c]} {p:.2f}", (x0, max(y0 - 6, 14)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2, cv2.LINE_AA)
        # Latencia visible en el vídeo: es la medida que se anota en la evaluación (2.5).
        # Abajo, para no tapar etiquetas; solo ASCII: cv2.putText no dibuja tildes ni «·» (saldrían «??»)
        cv2.putText(salida, f"{len(detecciones)} obj | inferencia {self.latencia_ms():.0f} ms (mediana 30)",
                    (10, salida.shape[0] - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
        return salida
