/**
 * FeriaEstudiante — app.js v3
 * Webcam multi-càmera + selecció dinàmica
 * Fuente de imágenes: una cámara o un fichero de vídeo (MP4 H.264 o WebM), elegidos en el mismo selector
 */
"use strict";

const CONFIG = {
  WS_URL:              `ws://${location.hostname}:8000/ws`,
  API_URL:             `http://${location.hostname}:8000`,
  TARGET_FPS:          15,
  JPEG_QUALITY:        0.75,
  RECONNECT_MS:        2500,
  HEALTH_INTERVAL_MS:  5000,
};

const state = {
  ws:              null,
  currentOp:       2,
  isConnected:     false,
  isSending:       false,
  captureInterval: null,
  reconnectTimer:  null,
  healthTimer:     null,
  lastFps:         0,
  currentDeviceId: null,   // deviceId de la cámara activa
  currentStream:   null,   // MediaStream activo
  videoUrl:        null,   // URL local del fichero de vídeo, si la fuente es un fichero
  videoName:       null,   // su nombre, para enseñarlo en el selector
  mirror:          true,   // espejo solo con la cámara: un fichero se envía tal como es
  validOps:        [1, 2, 3, 4, 5, 6, 7],   // lo corrige /health (campo "operations")
};

const $ = id => document.getElementById(id);
const webcamVideo       = $("webcamVideo");
const captureCanvas     = $("captureCanvas");
const outputCanvas      = $("outputCanvas");
const videoOverlay      = $("videoOverlay");
const statusPill        = $("statusPill");
const statusDot         = $("statusDot");
const statusText        = $("statusText");
const fpsValue          = $("fpsValue");
const gpuBadge          = $("gpuBadge");
const infoOp            = $("infoOp");
const infoMode          = $("infoMode");
const infoUptime        = $("infoUptime");
const camSelectorWrap   = $("camSelectorWrap");
const camSelect         = $("camSelect");
const videoFileInput    = $("videoFile");
const FITXER            = "__fitxer__";   // valor de la opción «Fitxer de vídeo…» del selector
const opButtons         = document.querySelectorAll(".op-btn");
const captureCtx        = captureCanvas.getContext("2d");
const outputCtx         = outputCanvas.getContext("2d");

const OP_NAMES = {
  1: "Edad", 2: "Blur Cares", 3: "Objectes",
  4: "Face Swap H1", 5: "Face Swap H2", 6: "Face Swap M1", 7: "Face Swap M2",
  8: "Grisos", 9: "Stand",
};

// ── Helpers ────────────────────────────────────────────────────
function setStatus(type, text) {
  statusPill.className = `status-pill ${type}`;
  statusText.textContent = text;
}
function formatUptime(s) {
  const h = Math.floor(s/3600), m = Math.floor((s%3600)/60), ss = Math.floor(s%60);
  if (h > 0) return `${h}h ${m}m`;
  if (m > 0) return `${m}m ${ss}s`;
  return `${ss}s`;
}
function showOverlay(text) {
  videoOverlay.querySelector(".overlay-text").textContent = text;
  videoOverlay.classList.remove("hidden");
}
function syncOperationUI(opId) {
  if (!state.validOps.includes(opId)) return;
  state.currentOp = opId;
  opButtons.forEach(btn => btn.classList.toggle("active", parseInt(btn.dataset.op) === opId));
}

// ── Enumeración de cámaras ─────────────────────────────────────
async function enumerateWebcams() {
  try {
    const devices = await navigator.mediaDevices.enumerateDevices();
    return devices.filter(d => d.kind === "videoinput");
  } catch (e) {
    console.warn("[Cam] Error enumerando dispositivos:", e);
    return [];
  }
}

function buildCamLabel(device, index) {
  // Si el navegador da etiqueta, usarla; si no, generar una genérica
  if (device.label && device.label.trim()) {
    // Recortar etiquetas muy largas
    const label = device.label.length > 35 ? device.label.substring(0, 33) + "…" : device.label;
    return label;
  }
  return `Càmera ${index + 1}`;
}

async function updateCamSelector(selectedDeviceId) {
  const cameras = await enumerateWebcams();

  // Rellenar opciones: las cámaras que haya (puede no haber ninguna) y, siempre, el fichero de vídeo
  camSelect.innerHTML = "";
  cameras.forEach((cam, i) => {
    const opt = document.createElement("option");
    opt.value = cam.deviceId;
    opt.textContent = buildCamLabel(cam, i);
    camSelect.appendChild(opt);
  });
  const optFitxer = document.createElement("option");
  optFitxer.value = FITXER;
  optFitxer.textContent = state.videoUrl ? `Vídeo: ${state.videoName}` : "Fitxer de vídeo…";
  camSelect.appendChild(optFitxer);
  if (!selectedDeviceId) {   // sin fuente activa: una primera opción vacía, para que elegir el fichero sea un cambio
    const optCap = document.createElement("option");
    optCap.value = ""; optCap.textContent = "Sense càmera"; optCap.disabled = true;
    camSelect.prepend(optCap);
    camSelect.value = "";
  }

  // Seleccionar la cámara activa
  if (selectedDeviceId) {
    camSelect.value = selectedDeviceId;
  }

  camSelectorWrap.style.display = "flex";
  return cameras;
}

// ── Arrancar webcam con deviceId específico ────────────────────
// ── Parar la fuente actual (cámara o fichero) ──────────────────
function stopSource() {
  if (state.currentStream) {
    state.currentStream.getTracks().forEach(t => t.stop());
    state.currentStream = null;
  }
  if (state.videoUrl) {
    URL.revokeObjectURL(state.videoUrl);   // libera el fichero que tenía cargado el navegador
    state.videoUrl = null;
  }
  webcamVideo.srcObject = null;
  webcamVideo.removeAttribute("src");
  webcamVideo.loop = false;
}

async function startWebcam(deviceId = null) {
  stopSource();   // parar la cámara o el fichero anterior

  // Construir constraints
  const videoConstraints = {
    width:  { ideal: 640 },
    height: { ideal: 480 },
  };
  if (deviceId) {
    videoConstraints.deviceId = { exact: deviceId };
  } else {
    videoConstraints.facingMode = "environment"; // pista: cámara trasera/externa preferida
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: videoConstraints,
      audio: false,
    });

    state.currentStream   = stream;
    webcamVideo.srcObject = stream;

    await new Promise(resolve => {
      webcamVideo.onloadedmetadata = () => { webcamVideo.play(); resolve(); };
    });

    captureCanvas.width  = webcamVideo.videoWidth  || 640;
    captureCanvas.height = webcamVideo.videoHeight || 480;
    state.mirror = true;

    // Guardar deviceId activo (extraído del track)
    const track = stream.getVideoTracks()[0];
    state.currentDeviceId = track?.getSettings()?.deviceId || deviceId;

    console.log(`[Cam] Activa: ${track?.label || "desconeguda"} (${captureCanvas.width}×${captureCanvas.height})`);
    return true;

  } catch (err) {
    console.error("[Cam] Error:", err);
    showOverlay("No es pot accedir a la càmera. Comprova els permisos del navegador o tria «Fitxer de vídeo…» a dalt.");
    return false;
  }
}

// ── Fuente: fichero de vídeo, en lugar de la cámara ────────────
// Solo cambia DE DÓNDE salen los fotogramas. Desde el <video> todo sigue igual:
// canvas → JPEG → WebSocket → servidor → procesador. Por eso la latencia y los FPS se miden igual.
async function startVideoFile(file) {
  stopCapture();
  stopSource();
  state.videoUrl  = URL.createObjectURL(file);   // URL local: el fichero no sale del navegador
  webcamVideo.src  = state.videoUrl;
  webcamVideo.loop = true;                        // en bucle, como una cámara que no se acaba
  try {
    await new Promise((resolve, reject) => {
      webcamVideo.onloadedmetadata = resolve;
      webcamVideo.onerror = () => reject(webcamVideo.error);
    });
    await webcamVideo.play();
  } catch (err) {
    console.error(`[Vídeo] ${file.name}: error ${err?.code} · ${err?.message}`);
    showOverlay(`El navegador no pot reproduir «${file.name}». Usa MP4 (H.264) o WebM (VP8/VP9).`);
    return false;
  }
  captureCanvas.width  = webcamVideo.videoWidth;
  captureCanvas.height = webcamVideo.videoHeight;
  state.mirror = false;                           // un fichero se envía tal como es, sin espejo
  state.currentDeviceId = FITXER;
  state.videoName = file.name;
  await updateCamSelector(FITXER);                // el selector enseña el nombre del fichero
  console.log(`[Vídeo] ${file.name} (${captureCanvas.width}×${captureCanvas.height}), en bucle`);
  if (state.isConnected) startCapture();
  return true;
}

// ── Cambiar cámara en caliente ─────────────────────────────────
async function switchCamera(deviceId) {
  if (deviceId === FITXER) { videoFileInput.click(); return; }   // abre el diálogo; sigue en el "change" del input
  if (deviceId === state.currentDeviceId) return;

  console.log(`[Cam] Canviant a deviceId: ${deviceId}`);
  stopCapture();

  const ok = await startWebcam(deviceId);
  if (!ok) {
    console.error("[Cam] No s'ha pogut canviar la càmera");
    return;
  }

  // Actualizar selector con etiquetas actualizadas (ya tienen permiso)
  await updateCamSelector(state.currentDeviceId);

  if (state.isConnected) startCapture();
}

// ── Inicialización de cámaras ─────────────────────────────────
async function initWebcam() {
  // 1. Enumerar sin permiso para saber cuántas hay (sin etiquetas aún)
  const preDevices = await enumerateWebcams();

  // 2. Determinar cámara por defecto: la ÚLTIMA de la lista
  //    (la más nueva/externa suele ser la última)
  let defaultDeviceId = null;
  if (preDevices.length > 0) {
    const last = preDevices[preDevices.length - 1];
    defaultDeviceId = last.deviceId || null;
  }

  // 3. Arrancar con la cámara por defecto. Si no hay cámara, la app sigue: se puede elegir un fichero de vídeo
  await startWebcam(defaultDeviceId);

  // 4. Re-enumerar DESPUÉS de conceder permiso → etiquetas reales
  await updateCamSelector(state.currentDeviceId);

  // 5. Listener para cambio de cámara o de fichero
  camSelect.addEventListener("change", () => switchCamera(camSelect.value));
  videoFileInput.addEventListener("change", async () => {
    const file = videoFileInput.files[0];
    if (file) await startVideoFile(file);
    camSelect.value = state.currentDeviceId || FITXER;
    videoFileInput.value = "";                     // permite volver a elegir el mismo fichero
  });
  videoFileInput.addEventListener("cancel", () => { camSelect.value = state.currentDeviceId; });

  // 6. Listener para nuevos dispositivos conectados/desconectados
  navigator.mediaDevices.addEventListener("devicechange", async () => {
    console.log("[Cam] Dispositius canviats, actualitzant llista…");
    const cameras = await enumerateWebcams();
    if (cameras.length > 0) {
      await updateCamSelector(state.currentDeviceId);
    }
  });

  return true;
}

// ── Captura de frames ──────────────────────────────────────────
function captureFrame() {
  if (!state.isConnected || state.isSending) return;
  if (webcamVideo.readyState < webcamVideo.HAVE_ENOUGH_DATA) return;

  if (state.mirror) {   // cámara: en espejo, como verse en un espejo
    captureCtx.save();
    captureCtx.scale(-1, 1);
    captureCtx.drawImage(webcamVideo, -captureCanvas.width, 0, captureCanvas.width, captureCanvas.height);
    captureCtx.restore();
  } else {              // fichero: tal como es
    captureCtx.drawImage(webcamVideo, 0, 0, captureCanvas.width, captureCanvas.height);
  }

  const b64 = captureCanvas.toDataURL("image/jpeg", CONFIG.JPEG_QUALITY);
  try {
    state.ws.send(JSON.stringify({ frame: b64 }));
    state.isSending = true;
  } catch (e) { state.isSending = false; }
}

function startCapture() {
  stopCapture();
  state.captureInterval = setInterval(captureFrame, Math.round(1000 / CONFIG.TARGET_FPS));
}
function stopCapture() {
  if (state.captureInterval) { clearInterval(state.captureInterval); state.captureInterval = null; }
}

// ── Dibujar frame escalado al contenedor ──────────────────────
function drawFrameScaled(img) {
  const wrapper = outputCanvas.parentElement;
  const maxW    = wrapper.clientWidth  - 4;
  const maxH    = wrapper.clientHeight - 4;
  if (maxW <= 0 || maxH <= 0) return;

  const imgRatio = img.width / img.height;
  const boxRatio = maxW / maxH;
  let drawW, drawH;
  if (imgRatio > boxRatio) { drawW = maxW; drawH = Math.round(maxW / imgRatio); }
  else                     { drawH = maxH; drawW = Math.round(maxH * imgRatio); }

  if (outputCanvas.width !== drawW || outputCanvas.height !== drawH) {
    outputCanvas.width  = drawW;
    outputCanvas.height = drawH;
  }
  outputCtx.drawImage(img, 0, 0, drawW, drawH);
}

// ── WebSocket ─────────────────────────────────────────────────
function connectWS() {
  if (state.ws && state.ws.readyState === WebSocket.OPEN) return;
  setStatus("reconnecting", "Connectant…");
  const ws = new WebSocket(CONFIG.WS_URL);
  state.ws = ws;

  ws.onopen = () => {
    state.isConnected = true; state.isSending = false;
    setStatus("connected", "Connectat");
    startCapture();
    if (state.reconnectTimer) { clearTimeout(state.reconnectTimer); state.reconnectTimer = null; }
  };

  ws.onmessage = (event) => {
    state.isSending = false;
    try {
      const data = JSON.parse(event.data);
      if (data.type === "ping") return;
      if (data.fps !== undefined) fpsValue.textContent = data.fps.toFixed(1);
      if (data.frame) {
        const img = new Image();
        img.onload = () => {
          drawFrameScaled(img);
          outputCanvas.classList.add("active");
          videoOverlay.classList.add("hidden");
        };
        img.src = "data:image/jpeg;base64," + data.frame;
      }
    } catch (e) { /* silencioso */ }
  };

  ws.onerror  = () => {};
  ws.onclose  = () => {
    state.isConnected = false; state.isSending = false;
    stopCapture();
    setStatus("error", "Desconnectat");
    fpsValue.textContent = "—";
    scheduleReconnect();
  };
}

function scheduleReconnect() {
  if (state.reconnectTimer) return;
  setStatus("reconnecting", "Reconnectant…");
  state.reconnectTimer = setTimeout(() => { state.reconnectTimer = null; connectWS(); }, CONFIG.RECONNECT_MS);
}

// ── Perfil: mostrar solo las operaciones que anuncia el servidor ─
function applyProfile(operations) {
  if (!Array.isArray(operations)) return;
  if (operations.join() === state.validOps.join()) return;
  state.validOps = operations;
  opButtons.forEach(btn => {
    btn.style.display = operations.includes(parseInt(btn.dataset.op)) ? "" : "none";
  });
  const swapSection = $("swapSection");
  if (swapSection) swapSection.style.display = operations.some(op => op >= 4 && op <= 7) ? "" : "none";
  const keyHint = $("keyHint");
  if (keyHint) keyHint.textContent = `(tecles ${operations.join(", ")})`;
}

// ── Operaciones ───────────────────────────────────────────────
async function setOperation(opId) {
  if (!state.validOps.includes(opId)) return;
  if (opId === state.currentOp) return;
  syncOperationUI(opId);
  try { await fetch(`${CONFIG.API_URL}/operation/${opId}`, { method: "POST" }); }
  catch (e) { console.warn("[API] Error:", e); }
}

async function fetchHealth() {
  try {
    const res  = await fetch(`${CONFIG.API_URL}/health`);
    const data = await res.json();
    applyProfile(data.operations);
    const isGpu = data.use_gpu === true;
    gpuBadge.textContent = isGpu ? "GPU" : "CPU";
    gpuBadge.classList.toggle("gpu", isGpu);
    gpuBadge.title = data.gpu_name || (isGpu ? "GPU activa" : "Mode CPU");

    if (data.operation && data.operation !== state.currentOp) syncOperationUI(data.operation);

    infoOp.textContent     = `${data.operation} — ${OP_NAMES[data.operation] || "—"}`;
    infoMode.textContent   = isGpu ? "GPU" : "CPU";
    infoUptime.textContent = formatUptime(data.uptime_s || 0);
  } catch (e) { /* silencioso */ }
}

function loadFaceImages() {
  // Las imágenes están en backend/assets/ montado como volumen nginx bajo /faces/
  // Se sirven directamente por nginx sin pasar por FastAPI ni por el puerto 8000
  const faces = { 4: "H1.png", 5: "H2.png", 6: "M1.png", 7: "M2.png" };
  Object.entries(faces).forEach(([op, file]) => {
    const imgEl = $(`swapImg${op}`);
    if (!imgEl) return;
    if (!state.validOps.includes(parseInt(op))) return;   // perfil lite: no se piden las caras
    imgEl.src = `/faces/${file}`;
    imgEl.onerror = () => { imgEl.src = ""; };
  });
}

// ── Eventos ───────────────────────────────────────────────────
document.addEventListener("keydown", (e) => {
  const key = parseInt(e.key);
  if (state.validOps.includes(key)) setOperation(key);
});
opButtons.forEach(btn => btn.addEventListener("click", () => setOperation(parseInt(btn.dataset.op))));

// ── Arranque ───────────────────────────────────────────────────
(async function init() {
  await fetchHealth();     // primero el perfil: oculta lo que el servidor no ofrece
  loadFaceImages();

  // Iniciar la fuente: la última cámara; el selector ofrece las demás y un fichero de vídeo
  await initWebcam();

  connectWS();

  await fetchHealth();
  state.healthTimer = setInterval(fetchHealth, CONFIG.HEALTH_INTERVAL_MS);
})();
