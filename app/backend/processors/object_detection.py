"""
Procesador de detección de objetos con YOLO (YOLO26n).
Adaptado de la clase ObjectDetector de FeriaEstudianteApp.py.
Usa device='cuda' si USE_GPU=true, 'cpu' en caso contrario.
"""
import os
import random
import numpy as np
import cv2

from ultralytics import YOLO
from torch.serialization import safe_globals
from torch.nn import Sequential
from ultralytics.nn.modules import Conv, C2f, Bottleneck, SPPF, Detect, Concat, DFL
from torch.nn.modules.conv import Conv2d
from torch.nn.modules.batchnorm import BatchNorm2d
from torch.nn.modules.activation import ReLU, SiLU
from torch.nn.modules.pooling import MaxPool2d
from torch.nn.modules.linear import Linear
from torch.nn.modules.dropout import Dropout
from torch.nn.modules.upsampling import Upsample
from torch.nn.modules.container import ModuleList
from ultralytics.nn.tasks import DetectionModel


ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")


class ObjectDetectionProcessor:
    """Detecta objetos en frames usando YOLO26n."""

    def __init__(self):
        use_gpu = os.environ.get("USE_GPU", "false").lower() == "true"
        # RTX 5070 Ti = Blackwell sm_120. PyTorch cu124 (hasta 2.6.x) no incluye
        # kernels compilados para sm_120. Se necesita cu128 (CUDA 12.8+).
        # YOLO corre en CPU: yolo26n (nano) cabe en CPU → suficiente para 15fps.
        # InsightFace/onnxruntime-gpu sí usa GPU (no depende de PyTorch kernels).
        self.device = "cpu"
        if use_gpu:
            print("[ObjectDetection] YOLO forzado a CPU — Blackwell sm_120 requiere PyTorch+cu128")

        coco_es_path = os.path.join(ASSETS_DIR, "cocoES.txt")
        coco_path    = os.path.join(ASSETS_DIR, "coco.txt")
        names_path   = coco_es_path if os.path.exists(coco_es_path) else coco_path

        with open(names_path, "r") as f:
            # Igual que el original: split("\n") para mantener compatibilidad de índices
            self.class_list = f.read().split("\n")

        self.detection_colors = [
            (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
            for _ in range(len(self.class_list))
        ]

        model_path = os.path.join(ASSETS_DIR, "yolo26n.pt")
        with safe_globals([
            DetectionModel, Sequential, Conv, C2f, Bottleneck, SPPF, Detect, Concat, DFL,
            Conv2d, BatchNorm2d, ReLU, SiLU, MaxPool2d, Linear, Dropout, Upsample, ModuleList
        ]):
            self.model = YOLO(model_path)

        print(f"[ObjectDetection] Usando device: {self.device}")
        print(f"[ObjectDetection] Clases cargadas: {len(self.class_list)}")

    def process(self, frame: np.ndarray) -> np.ndarray:
        """
        Recibe frame BGR y devuelve frame con bounding boxes dibujados.
        Igual que process_and_draw_objects() del original.
        """
        resized = cv2.resize(frame, (640, 480))
        output  = resized.copy()

        try:
            detect_params = self.model.predict(
                resized, conf=0.45, save=False, device=self.device, verbose=False
            )

            # ── Mismo patrón que el original ───────────────────────────────
            # El original comprobaba self.model.device.type == 'cuda'
            # Nosotros usamos la variable de entorno que ya conocemos
            result = detect_params[0]
            # En ultralytics 8.x, .boxes ya devuelve tensores en CPU cuando
            # se accede a .numpy(). NO llamar a result.cpu() — puede fallar
            # dependiendo de la versión. Accedemos directo a .boxes.
            boxes = result.boxes

            if boxes is None or len(boxes) == 0:
                # Sin detecciones: dibujamos un indicador para confirmar que YOLO corre
                cv2.putText(output, "YOLO activo — sin objetos detectados",
                            (10, 20), cv2.FONT_HERSHEY_COMPLEX, 0.5,
                            (0, 200, 0), 1, cv2.LINE_AA)
                return output

            n_detected = 0
            for obj in boxes:
                try:
                    # .numpy() en cpu siempre funciona en ultralytics 8.x
                    cls_id = int(obj.cls.cpu().numpy()[0])
                    conf   = float(obj.conf.cpu().numpy()[0])
                    x1, y1, x2, y2 = map(int, obj.xyxy.cpu().numpy()[0])

                    # Protección índice fuera de rango
                    if cls_id >= len(self.class_list) or cls_id < 0:
                        print(f"[ObjectDetection] cls_id {cls_id} fuera de rango ({len(self.class_list)} clases)")
                        continue

                    color = self.detection_colors[cls_id]
                    cv2.rectangle(output, (x1, y1), (x2, y2), color, 3)

                    label = f"{self.class_list[cls_id]} {conf:.2f}"
                    cv2.putText(
                        output, label,
                        (x1, max(y1 - 10, 15)),
                        cv2.FONT_HERSHEY_COMPLEX, 1,
                        (255, 255, 255), 2, cv2.LINE_AA
                    )
                    n_detected += 1

                except Exception as e:
                    print(f"[ObjectDetection] Error dibujando box: {e}")
                    continue

            print(f"[ObjectDetection] {n_detected} objetos dibujados")

        except Exception as e:
            print(f"[ObjectDetection] Error en predict: {e}")
            import traceback
            traceback.print_exc()
            # Devolver frame con texto de error para que se vea que hay problema
            cv2.putText(output, f"Error YOLO: {str(e)[:50]}",
                        (10, 30), cv2.FONT_HERSHEY_COMPLEX, 0.5,
                        (0, 0, 255), 1, cv2.LINE_AA)

        return output
