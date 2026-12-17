import os

from .face_blur import FaceBlurProcessor
from .object_detection import ObjectDetectionProcessor

__all__ = ["FaceBlurProcessor", "ObjectDetectionProcessor"]

# En el perfil lite no se importa InsightFace (no está instalado en la imagen)
if os.environ.get("FERIA_PROFILE", "full").lower() != "lite":
    from .face_swap import FaceSwapProcessor
    from .age_detection import AgeDetectionProcessor

    __all__ += ["FaceSwapProcessor", "AgeDetectionProcessor"]
