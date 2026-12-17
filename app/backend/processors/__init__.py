"""Procesadores de la aplicación (perfil ligero: operaciones 2, 3, 8 y 9)."""

from .face_blur import FaceBlurProcessor
from .object_detection import ObjectDetectionProcessor
from .grayscale import GrayscaleProcessor
from .detector_stand import DetectorStandProcessor

__all__ = ["FaceBlurProcessor", "ObjectDetectionProcessor", "GrayscaleProcessor", "DetectorStandProcessor"]
