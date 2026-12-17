"""
Backend principal — FeriaEstudiante WebApp
FastAPI + WebSocket para procesamiento de video en tiempo real.

Endpoints REST:
  GET  /health              → estado del servidor y modo CPU/GPU
  GET  /gpu-info            → información detallada de la GPU
  POST /operation/{op_id}  → cambia la operación activa (1-7)

WebSocket:
  WS /ws
    · Cliente envía : JSON { "frame": "<base64 JPEG>" }
    · Servidor resp : JSON { "frame": "<base64 JPEG>", "operation": int, "fps": float }
"""

import asyncio
import base64
import json
import os
import time
import traceback
from contextlib import asynccontextmanager
from typing import Optional

import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from gpu_check import get_gpu_info, USE_GPU
from processors.face_blur import FaceBlurProcessor
from processors.object_detection import ObjectDetectionProcessor
from processors.grayscale import GrayscaleProcessor                # ① importar
from processors.detector_stand import DetectorStandProcessor       # ① importar (operación 9)

# ── Perfil de ejecución ─────────────────────────────────────────────────────
# FERIA_PROFILE=lite → solo Blur (2) y YOLO (3): no se importan ni se cargan
# InsightFace, el intercambio de caras ni la detección de edad.
PROFILE = os.environ.get("FERIA_PROFILE", "full").lower()
LITE    = PROFILE == "lite"
if not LITE:
    from processors.face_swap import FaceSwapProcessor
    from processors.age_detection import AgeDetectionProcessor

# Operaciones que acepta el servidor en este perfil
VALID_OPS = (2, 3, 8, 9) if LITE else tuple(range(1, 10))         # ④ operaciones válidas

# ---------------------------------------------------------------------------
# Estado global de la aplicación
# ---------------------------------------------------------------------------

class AppState:
    face_blur:   Optional[FaceBlurProcessor]       = None
    object_det:  Optional[ObjectDetectionProcessor] = None
    grayscale:   Optional[GrayscaleProcessor]       = None   # ① atributo de AppState
    detector_stand: Optional[DetectorStandProcessor] = None  # ① atributo de AppState (op. 9)
    face_swap:   Optional["FaceSwapProcessor"]      = None   # no se carga en el perfil lite
    age_detect:  Optional["AgeDetectionProcessor"]  = None   # no se carga en el perfil lite
    current_operation: int = 2          # Operación por defecto: Blur caras
    start_time: float = time.time()

    # Cache de último frame con cara detectada (fallback igual que el original)
    last_face_frame:    Optional[np.ndarray] = None
    last_fallback_frame: Optional[np.ndarray] = None
    cached_frames: dict = {}

state = AppState()


# ---------------------------------------------------------------------------
# Ciclo de vida: carga de modelos al arrancar
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=" * 60)
    print("[Startup] Iniciando FeriaEstudiante Backend...")
    print(f"[Startup] USE_GPU = {USE_GPU}")

    # Cargamos los modelos en un thread para no bloquear el event loop
    loop = asyncio.get_event_loop()

    print("[Startup] Cargando FaceBlurProcessor...")
    state.face_blur = await loop.run_in_executor(None, FaceBlurProcessor)

    print("[Startup] Cargando ObjectDetectionProcessor...")
    state.object_det = await loop.run_in_executor(None, ObjectDetectionProcessor)

    print("[Startup] Cargando GrayscaleProcessor...")                 # ② carga en lifespan
    state.grayscale = await loop.run_in_executor(None, GrayscaleProcessor)

    print("[Startup] Cargando DetectorStandProcessor (ONNX)...")          # ② carga en lifespan
    state.detector_stand = await loop.run_in_executor(None, DetectorStandProcessor)

    if not LITE:
        # FaceSwap se carga PRIMERO porque expone state.face_swap.app (FaceAnalysis buffalo_l)
        # que AgeDetection reutiliza — buffalo_l solo se carga UNA vez en memoria
        print("[Startup] Cargando FaceSwapProcessor (buffalo_l + inswapper_128)...")
        state.face_swap = await loop.run_in_executor(None, FaceSwapProcessor)

        print("[Startup] Cargando AgeDetectionProcessor (reutiliza FaceAnalysis de FaceSwap)...")
        state.age_detect = await loop.run_in_executor(
            None, lambda: AgeDetectionProcessor(shared_app=state.face_swap.app)
        )

    print(f"[Startup] ✅ Modelos cargados (perfil {PROFILE}, operaciones {list(VALID_OPS)}). Servidor listo.")
    print("=" * 60)

    yield

    # Cleanup
    if state.face_blur:
        state.face_blur.release()
    print("[Shutdown] Backend detenido.")


# ---------------------------------------------------------------------------
# Aplicación FastAPI
# ---------------------------------------------------------------------------

app = FastAPI(
    title="FeriaEstudiante API",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # En producción limitar a http://localhost
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Endpoints REST
# ---------------------------------------------------------------------------

@app.get("/health")
async def health():
    gpu = get_gpu_info()
    return {
        "status":    "ok",
        "use_gpu":   USE_GPU,
        "gpu_name":  gpu.get("name"),
        "operation": state.current_operation,
        "profile":    PROFILE,
        "operations": list(VALID_OPS),
        "uptime_s":  round(time.time() - state.start_time, 1),
    }


@app.get("/gpu-info")
async def gpu_info():
    return get_gpu_info()


@app.post("/operation/{op_id}")
async def set_operation(op_id: int):
    if op_id not in VALID_OPS:
        raise HTTPException(status_code=400, detail=f"Operación inválida. Válidas: {list(VALID_OPS)}")
    state.current_operation = op_id
    # Limpiar caché al cambiar de operación
    state.cached_frames = {}
    state.last_fallback_frame = None
    return {"operation": op_id, "status": "ok"}


@app.get("/faces/{filename}")
async def get_face_image(filename: str):
    """Sirve las imágenes de face swap (H1.png, H2.png, M1.png, M2.png) al frontend."""
    safe_name = os.path.basename(filename)   # evitar path traversal
    path = os.path.join("/app/assets", safe_name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"Imagen no encontrada: {safe_name}")
    return FileResponse(path)


# ---------------------------------------------------------------------------
# Utilidades de frame
# ---------------------------------------------------------------------------

def decode_frame(b64_data: str) -> Optional[np.ndarray]:
    """Decodifica base64 JPEG → numpy array BGR."""
    try:
        # Eliminar prefijo data URI si existe
        if "," in b64_data:
            b64_data = b64_data.split(",", 1)[1]
        img_bytes = base64.b64decode(b64_data)
        nparr     = np.frombuffer(img_bytes, np.uint8)
        frame     = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return frame
    except Exception as e:
        print(f"[decode_frame] Error: {e}")
        return None


def encode_frame(frame: np.ndarray, quality: int = 80) -> str:
    """Codifica numpy array BGR → base64 JPEG."""
    encode_params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    _, buffer = cv2.imencode(".jpg", frame, encode_params)
    return base64.b64encode(buffer).decode("utf-8")


def process_frame(frame: np.ndarray, operation: int) -> np.ndarray:
    """
    Aplica el procesador correspondiente a la operación.
    Implementa la lógica de fallback del original:
      - Si la operación no devuelve resultado (sin cara), usa el último frame
        con cara detectada como fuente.
    """
    op = operation

    # ── Operación 1: Detección de Edad ─────────────────────────────────────
    if op == 1:
        result = state.age_detect.process(frame)
        if result is not None:
            state.last_face_frame = frame.copy()
            return result

        # Fallback
        if state.last_face_frame is not None:
            if (state.last_fallback_frame is not None and
                    np.array_equal(state.last_face_frame, state.last_fallback_frame) and
                    state.cached_frames.get(op) is not None):
                return state.cached_frames[op]
            fallback = state.age_detect.process(state.last_face_frame.copy())
            if fallback is not None:
                state.last_fallback_frame = state.last_face_frame.copy()
                state.cached_frames[op]   = fallback.copy()
                return fallback
        return frame

    # ── Operación 2: Blur de caras ──────────────────────────────────────────
    elif op == 2:
        detections = state.face_blur.detect_faces_mediapipe(frame)
        if detections:
            result = state.face_blur.process(frame)
            state.last_face_frame = frame.copy()
            return result

        if state.last_face_frame is not None:
            if (state.last_fallback_frame is not None and
                    np.array_equal(state.last_face_frame, state.last_fallback_frame) and
                    state.cached_frames.get(op) is not None):
                return state.cached_frames[op]
            result = state.face_blur.process(state.last_face_frame.copy())
            state.last_fallback_frame = state.last_face_frame.copy()
            state.cached_frames[op]   = result.copy()
            return result
        return frame

    # ── Operación 3: Detección de objetos ───────────────────────────────────
    elif op == 3:
        result = state.object_det.process(frame)
        # Actualizar last_face_frame si hay persona o cara detectada
        detections_mp = state.face_blur.detect_faces_mediapipe(frame)
        if detections_mp:
            state.last_face_frame = frame.copy()
        return result

    # ── Operación 8: Escala de grises ───────────────────────────────────────
    elif op == 8:                                                     # ③ rama en process_frame
        return state.grayscale.process(frame)

    # ── Operación 9: Detector del stand (ONNX propio) ───────────────────────
    elif op == 9:                                                     # ③ rama en process_frame
        return state.detector_stand.process(frame)

    # ── Operaciones 4-7: Face Swap ──────────────────────────────────────────
    elif op in (4, 5, 6, 7):
        result = state.face_swap.process(frame, op)
        if result is not frame:          # swap tuvo éxito
            state.last_face_frame = frame.copy()
            return result

        if state.last_face_frame is not None:
            if (state.last_fallback_frame is not None and
                    np.array_equal(state.last_face_frame, state.last_fallback_frame) and
                    state.cached_frames.get(op) is not None):
                return state.cached_frames[op]
            fallback = state.face_swap.process(state.last_face_frame.copy(), op)
            if fallback is not state.last_face_frame:
                state.last_fallback_frame = state.last_face_frame.copy()
                state.cached_frames[op]   = fallback.copy()
                return fallback
        return frame

    return frame


# ---------------------------------------------------------------------------
# WebSocket principal
# ---------------------------------------------------------------------------

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("[WS] Cliente conectado")

    fps_counter = 0
    fps_start   = time.time()
    current_fps = 0.0

    try:
        while True:
            # Recibir mensaje del cliente
            try:
                raw = await asyncio.wait_for(websocket.receive_text(), timeout=10.0)
            except asyncio.TimeoutError:
                # Enviar ping para mantener conexión viva
                await websocket.send_text(json.dumps({"type": "ping"}))
                continue

            # Parsear JSON
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue

            frame_b64 = data.get("frame")
            if not frame_b64:
                continue

            # Decodificar frame
            frame = decode_frame(frame_b64)
            if frame is None:
                continue

            # Procesar en thread para no bloquear el event loop
            loop = asyncio.get_event_loop()
            op   = state.current_operation
            try:
                processed = await loop.run_in_executor(
                    None, process_frame, frame, op
                )
            except Exception as e:
                print(f"[WS] Error procesando frame: {e}")
                traceback.print_exc()
                processed = frame   # devolver frame original si hay error

            # Calcular FPS
            fps_counter += 1
            elapsed = time.time() - fps_start
            if elapsed >= 1.0:
                current_fps = round(fps_counter / elapsed, 1)
                fps_counter = 0
                fps_start   = time.time()

            # Codificar y enviar respuesta
            result_b64 = encode_frame(processed, quality=80)
            response   = json.dumps({
                "frame":     result_b64,
                "operation": op,
                "fps":       current_fps,
            })
            await websocket.send_text(response)

    except WebSocketDisconnect:
        print("[WS] Cliente desconectado")
    except Exception as e:
        print(f"[WS] Error inesperado: {e}")
        traceback.print_exc()
