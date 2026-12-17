"""
Procesador trivial de escala de grises (operación 8; taller, Parte 1).
No carga ningún modelo: sirve para aprender dónde se engancha un procesador.
"""
import cv2
import numpy as np


class GrayscaleProcessor:
    """Convierte el frame a escala de grises."""

    def process(self, frame: np.ndarray) -> np.ndarray:
        """
        Recibe un frame BGR y devuelve un frame BGR de 3 canales en grises.

        Se devuelven 3 canales porque `encode_frame` y el navegador esperan
        la misma forma que en el resto de operaciones.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
