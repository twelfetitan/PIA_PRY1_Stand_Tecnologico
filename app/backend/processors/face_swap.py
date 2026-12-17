"""
Procesador de intercambio de caras usando InsightFace.
Adaptado de la clase FaceSwapper de FeriaEstudianteApp.py.

GPU:
  · FaceAnalysis usa ctx_id=0 (GPU) o ctx_id=-1 (CPU)
  · inswapper_128.onnx usa providers=['CUDAExecutionProvider'] en GPU
    (necesita onnxruntime-gpu instalado — NO mezclar con onnxruntime CPU)

Compartir app:
  · self.app (FaceAnalysis con buffalo_l) se expone públicamente para que
    AgeDetectionProcessor la reutilice sin cargar los modelos una segunda vez.
"""
import os
import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis


ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")

# Mapeo operación → fichero de imagen
FACE_FILES = {
    4: "H1.png",
    5: "H2.png",
    6: "M1.png",
    7: "M2.png",
}


class FaceSwapProcessor:
    """Intercambia la cara de la webcam con una cara objetivo."""

    def __init__(self):
        use_gpu  = os.environ.get("USE_GPU", "false").lower() == "true"
        ctx_id   = 0 if use_gpu else -1
        providers = (
            ["CUDAExecutionProvider", "CPUExecutionProvider"]
            if use_gpu
            else ["CPUExecutionProvider"]
        )

        # ── FaceAnalysis (buffalo_l) ──────────────────────────────────
        # Se expone como self.app para que AgeDetectionProcessor lo reutilice
        self.app = FaceAnalysis(
            name="buffalo_l",
            root=ASSETS_DIR,
            providers=providers
        )
        self.app.prepare(ctx_id=ctx_id, det_size=(640, 640))

        # ── inswapper_128.onnx ────────────────────────────────────────
        # providers explícito → usa GPU si está disponible
        swapper_path = os.path.join(ASSETS_DIR, "models", "inswapper_128.onnx")
        self.swapper = insightface.model_zoo.get_model(
            swapper_path,
            download=False,
            download_zip=False,
            providers=providers      # ← GPU explícito
        )

        # Caché de caras objetivo pre-cargadas
        self._face_cache: dict = {}
        self._load_target_faces()

        mode = "GPU" if use_gpu else "CPU"
        print(f"[FaceSwap] Cargado en modo {mode} (ctx_id={ctx_id})")
        print(f"[FaceSwap] inswapper_128 providers: {providers[0]}")

    def _load_target_faces(self):
        """Pre-carga las 4 imágenes objetivo al arrancar."""
        for op_id, filename in FACE_FILES.items():
            path = os.path.join(ASSETS_DIR, filename)
            if not os.path.exists(path):
                print(f"[FaceSwap] ⚠️  Imagen no encontrada: {path}")
                self._face_cache[op_id] = (None, None)
                continue
            img = cv2.imread(path)
            try:
                face = self.app.get(img)[0]
                self._face_cache[op_id] = (img, face)
                print(f"[FaceSwap] ✅ Cargada cara {filename}")
            except (IndexError, Exception) as e:
                print(f"[FaceSwap] ❌ Error cargando {filename}: {e}")
                self._face_cache[op_id] = (None, None)

    def process(self, frame: np.ndarray, operation: int) -> np.ndarray:
        """
        Recibe frame BGR y número de operación (4-7).
        Devuelve frame con cara intercambiada, o el frame original si falla.
        """
        target_img, target_face = self._face_cache.get(operation, (None, None))
        if target_img is None or target_face is None:
            return frame

        try:
            faces_webcam = self.app.get(frame)
            if not faces_webcam:
                return frame

            # Seleccionar cara más grande
            face_webcam = max(
                faces_webcam,
                key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1])
            )

            result = target_img.copy()
            result = self.swapper.get(result, target_face, face_webcam, paste_back=True)
            return result

        except Exception as e:
            print(f"[FaceSwap] Error en swap: {e}")
            return frame
