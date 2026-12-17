"""
Procesador de desenfoque de caras usando MediaPipe.
Adaptado de la clase FaceDetector de FeriaEstudianteApp.py.
"""
import cv2
import numpy as np
import mediapipe as mp
import os


class FaceBlurProcessor:
    """Detecta caras con MediaPipe y las desenfoca."""

    def __init__(self):
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=0, min_detection_confidence=0.5
        )

        # Haarcascade para detección auxiliar (age_detection lo usa también)
        cascade_path = os.path.join(os.path.dirname(__file__), "..", "assets", "haarcascade_frontalface_default.xml")
        self.face_cascade = cv2.CascadeClassifier(cascade_path)

    def detect_faces_mediapipe(self, image: np.ndarray):
        """Devuelve lista de detecciones MediaPipe o None."""
        img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(img_rgb)
        return results.detections

    def detect_faces_haar(self, image: np.ndarray):
        """Devuelve lista de rectángulos (x,y,w,h) con Haar Cascade."""
        img_gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            img_gray, scaleFactor=1.2, minNeighbors=6, minSize=(100, 100)
        )
        return faces

    def process(self, image: np.ndarray) -> np.ndarray:
        """
        Recibe un frame BGR (numpy array) y devuelve el frame
        con las caras detectadas desenfocadas.
        """
        detections = self.detect_faces_mediapipe(image)
        h, w, _ = image.shape
        output = image.copy()

        if detections:
            for detection in detections:
                bbox = detection.location_data.relative_bounding_box
                x1 = int(bbox.xmin * w)
                y1 = int(bbox.ymin * h)
                x2 = int(x1 + bbox.width * w)
                y2 = int(y1 + bbox.height * h)

                # Clamp a límites del frame
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(w, x2), min(h, y2)

                try:
                    output[y1:y2, x1:x2] = cv2.blur(output[y1:y2, x1:x2], (50, 50))
                except Exception:
                    pass

        return output

    def release(self):
        self.face_detection.close()
