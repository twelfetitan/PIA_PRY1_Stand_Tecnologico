"""Pruebas del procesador de la operación 9 (sin entrenar ni arrancar la app)."""
import sys
import unittest
from collections import deque
from pathlib import Path
from unittest.mock import Mock, patch

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
# Igual que medir_tiempos.py: no importar las demás operaciones del backend.
sys.path.insert(0, str(ROOT / "app" / "backend" / "processors"))
import detector_stand as ds


class DetectorUnitTests(unittest.TestCase):
    def make_detector(self, rows):
        det = ds.DetectorStandProcessor.__new__(ds.DetectorStandProcessor)
        det.size = 80
        det.nombre_entrada = "images"
        det.clases = {0: "movil", 1: "raton", 2: "auriculares"}
        det.tiempos = deque(maxlen=30)
        det.sesion = Mock()
        # ONNX: [batch, 4 + clases, candidatas].
        det.sesion.run.return_value = [np.array(rows, dtype=np.float32).T[None]]
        return det

    def test_letterbox_preserves_aspect_and_padding(self):
        for shape, padding in [((20, 40, 3), (0, 20)), ((40, 20, 3), (20, 0))]:
            with self.subTest(shape=shape):
                frame = np.full(shape, 50, dtype=np.uint8)
                out, scale, left, top = ds.letterbox(frame, 80)
                self.assertEqual(out.shape, (80, 80, 3))
                self.assertEqual(scale, 2)
                self.assertEqual((left, top), padding)
                h, w = shape[:2]
                self.assertTrue(np.all(out[top:top + 2*h, left:left + 2*w] == 50))
                self.assertTrue(np.all(out[0, 0] == 114))

    def test_preprocessing_rgb_nchw_normalized(self):
        det = self.make_detector([[20, 40, 10, 10, 0.1, 0.1, 0.1]])
        frame = np.full((40, 80, 3), (10, 20, 30), dtype=np.uint8)
        det.detectar(frame)
        tensor = det.sesion.run.call_args.args[1]["images"]
        self.assertEqual(tensor.shape, (1, 3, 80, 80))
        self.assertEqual(tensor.dtype, np.float32)
        self.assertTrue(tensor.flags.c_contiguous)
        np.testing.assert_allclose(tensor[0, :, 40, 40], np.array([30, 20, 10])/255)
        np.testing.assert_allclose(tensor[0, :, 0, 0], np.full(3, 114)/255)

    def test_confidence_nms_and_original_coordinates(self):
        det = self.make_detector([
            [30, 40, 20, 20, 0.1, 0.9, 0.1],
            [31, 40, 20, 20, 0.1, 0.8, 0.1],  # caja solapada
            [60, 40, 10, 10, 0.39, 0.2, 0.1], # debajo del umbral
            [65, 30, 10, 10, 0.1, 0.1, 0.85],
        ])
        frame = np.zeros((40, 80, 3), dtype=np.uint8)
        with patch.object(ds, "CONF", 0.4), patch.object(ds, "IOU", 0.45):
            result = det.detectar(frame)
        self.assertEqual(len(result), 2)
        by_class = {r[4]: r for r in result}
        self.assertEqual(by_class[1][:4], (20, 10, 40, 30))
        self.assertAlmostEqual(by_class[1][5], 0.9, places=5)
        self.assertEqual(by_class[2][:4], (60, 5, 70, 15))
        self.assertAlmostEqual(by_class[2][5], 0.85, places=5)

    def test_no_detections_is_valid(self):
        det = self.make_detector([[20, 40, 10, 10, 0.1, 0.2, 0.3]])
        with patch.object(ds, "CONF", 0.4):
            self.assertEqual(det.detectar(np.zeros((40, 80, 3), dtype=np.uint8)), [])

    def test_process_keeps_size_and_input_unchanged(self):
        det = self.make_detector([[30, 40, 20, 20, 0.1, 0.9, 0.1]])
        frame = np.zeros((100, 160, 3), dtype=np.uint8)
        original = frame.copy()
        det.detectar = Mock(return_value=[(20, 10, 40, 30, 1, 0.9)])
        output = det.process(frame)
        self.assertEqual(output.shape, frame.shape)
        self.assertEqual(output.dtype, frame.dtype)
        np.testing.assert_array_equal(frame, original)
        np.testing.assert_array_equal(output[10, 20], ds.COLORES[1])

    def test_latency_median(self):
        det = self.make_detector([[20, 40, 10, 10, 0.1, 0.1, 0.1]])
        self.assertEqual(det.latencia_ms(), 0)
        det.tiempos.extend([10, 20, 100])
        self.assertEqual(det.latencia_ms(), 20)
        det.tiempos.extend(range(30))
        self.assertEqual(len(det.tiempos), 30)
        self.assertEqual(det.latencia_ms(), 14.5)


class DetectorIntegrationTests(unittest.TestCase):
    def test_real_onnx_inference_and_process(self):
        model = ROOT / "app" / "backend" / "assets" / "stand.onnx"
        self.assertTrue(model.is_file(), f"Falta {model}")
        det = ds.DetectorStandProcessor(str(model))
        self.assertEqual(det.size, 640)
        self.assertEqual(det.clases, {0: "movil", 1: "raton", 2: "auriculares"})
        self.assertIn("CPUExecutionProvider", det.sesion.get_providers())
        self.assertEqual(det.sesion.get_outputs()[0].shape, [1, 7, 8400])
        image = ROOT / "data" / "prueba" / "images" / "prueba1.jpeg"
        frame = cv2.imread(str(image))
        self.assertIsNotNone(frame, f"No se puede leer {image}")
        original = frame.copy()
        result = det.detectar(frame)
        self.assertIsInstance(result, list)
        for x0, y0, x1, y1, cls, score in result:
            self.assertLess(x0, x1)
            self.assertLess(y0, y1)
            self.assertIn(cls, det.clases)
            self.assertGreater(score, ds.CONF)
            self.assertLessEqual(score, 1)
        output = det.process(frame)
        self.assertEqual(output.shape, frame.shape)
        self.assertEqual(output.dtype, frame.dtype)
        np.testing.assert_array_equal(frame, original)
        self.assertTrue(np.isfinite(det.latencia_ms()))
        self.assertGreater(det.latencia_ms(), 0)


if __name__ == "__main__":
    unittest.main()
