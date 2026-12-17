"""
Procesador de detección de edad usando InsightFace buffalo_l/genderage.onnx.

Ventajas sobre el CNN anterior:
  · buffalo_l ya está cargado por FaceSwapProcessor → cero coste de memoria extra
  · genderage.onnx usa GPU automáticamente via ONNX Runtime (mismo ctx_id)
  · Devuelve edad exacta (int) + sexo en lugar de rangos aproximados
  · Sin dependencias de Keras ni problemas de compatibilidad .h5

El FaceAnalysis app se recibe desde main.py (instancia compartida con FaceSwapper).
Si no se recibe (uso standalone), crea su propia instancia.
"""
import os
import cv2
import numpy as np
from insightface.app import FaceAnalysis


ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")


class AgeDetectionProcessor:
    """Detecta caras y estima edad+sexo usando InsightFace buffalo_l."""

    def __init__(self, shared_app: FaceAnalysis = None):
        """
        Args:
            shared_app: instancia de FaceAnalysis ya cargada por FaceSwapProcessor.
                        Si es None, crea una propia (modo standalone).
        """
        use_gpu = os.environ.get("USE_GPU", "false").lower() == "true"

        if shared_app is not None:
            self.app        = shared_app
            self._owns_app  = False
            print("[AgeDetection] Usando FaceAnalysis compartida (buffalo_l ya cargado)")
        else:
            ctx_id    = 0 if use_gpu else -1
            providers = ["CUDAExecutionProvider"] if use_gpu else ["CPUExecutionProvider"]
            self.app  = FaceAnalysis(
                name="buffalo_l",
                root=ASSETS_DIR,
                providers=providers
            )
            self.app.prepare(ctx_id=ctx_id, det_size=(640, 640))
            self._owns_app = True
            print(f"[AgeDetection] FaceAnalysis propia cargada (ctx_id={ctx_id})")

    # ------------------------------------------------------------------
    # Dibujar etiqueta de edad
    # ------------------------------------------------------------------

    def _draw_age_label(self, img, age: int, sex: str, x1: int, y1: int, x2: int, y2: int):
        """
        Dibuja bounding box y etiqueta de edad+sexo bajo la cara.
        Mantiene el mismo estilo visual que la versión original.
        """
        w = x2 - x1
        h = y2 - y1

        # Bounding box
        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 100, 0), 2)

        font   = cv2.FONT_HERSHEY_SIMPLEX
        s_age  = 1.2
        s_sub  = 0.65

        sex_str    = "Home" if sex == "M" else "Dona"
        age_str    = str(age)
        sub_str    = f"{sex_str}"

        (tw, th), _ = cv2.getTextSize(age_str, font, s_age, 2)
        (sw, sh), _ = cv2.getTextSize(sub_str, font, s_sub, 1)

        cx     = x1 + w // 2
        base_y = y2

        # Fondo del recuadro de texto (mismo estilo que el original)
        cv2.rectangle(img, (x1 - 1, base_y), (x1 + w + 1, base_y + 80),
                      (0, 100, 0), cv2.FILLED)

        # Edad
        cv2.putText(img, age_str,
                    (int(cx - tw / 2), int(base_y + 20 + th / 2)),
                    font, s_age, (255, 255, 255), 2, cv2.LINE_AA)
        # "anys"
        (yw, yh), _ = cv2.getTextSize("anys", font, 0.7, 1)
        cv2.putText(img, "anys",
                    (int(cx - yw / 2), int(base_y + 48 + yh / 2)),
                    font, 0.7, (255, 255, 255), 1, cv2.LINE_AA)
        # Sexo
        cv2.putText(img, sub_str,
                    (int(cx - sw / 2), int(base_y + 70 + sh / 2)),
                    font, s_sub, (200, 255, 200), 1, cv2.LINE_AA)

        return img

    # ------------------------------------------------------------------
    # Método público
    # ------------------------------------------------------------------

    def process(self, frame: np.ndarray) -> np.ndarray:
        """
        Recibe frame BGR. Detecta caras y dibuja edad+sexo sobre cada una.
        Devuelve el frame procesado, o el original si no hay caras.
        """
        output = frame.copy()

        try:
            faces = self.app.get(output)
        except Exception as e:
            print(f"[AgeDetection] Error en detección: {e}")
            return output

        if not faces:
            return output

        for face in faces:
            x1, y1, x2, y2 = map(int, face.bbox)
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(output.shape[1], x2), min(output.shape[0], y2)

            age = int(getattr(face, "age", 0))
            sex = getattr(face, "sex", "M")

            output = self._draw_age_label(output, age, sex, x1, y1, x2, y2)

        return output
