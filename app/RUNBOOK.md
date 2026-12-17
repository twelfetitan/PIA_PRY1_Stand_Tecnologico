# Runbook de Instalación — FeriaEstudiante WebApp
**IES Simarro · Versión 2.0 · Aplicación de IA en tiempo real**

> Compatible con: **Debian 11/12 · Ubuntu 20.04/22.04/24.04 · Lliure Linux 1.x/2.x**

---

## Índice

1. [Requisitos del sistema](#1-requisitos-del-sistema)
2. [Instalación de Docker](#2-instalación-de-docker)
3. [Instalación de nvidia-container-toolkit (solo GPU)](#3-instalación-de-nvidia-container-toolkit-solo-si-tienes-gpu-nvidia)
4. [Estructura de carpetas y ficheros](#4-estructura-de-carpetas-y-ficheros)
5. [Colocar los assets (modelos e imágenes)](#5-colocar-los-assets-modelos-e-imágenes)
6. [Primer arranque](#6-primer-arranque)
7. [Uso diario](#7-uso-diario)
8. [Verificación del sistema](#8-verificación-del-sistema)
9. [Resolución de problemas](#9-resolución-de-problemas)
10. [Desinstalación](#10-desinstalación)

---

## 1. Requisitos del sistema

### Hardware mínimo (modo CPU)

| Componente | Mínimo | Recomendado |
|---|---|---|
| CPU | 4 núcleos x86-64 | 6+ núcleos |
| RAM | 8 GB | 16 GB |
| Disco libre | 10 GB | 20 GB |
| Cámara web | USB o integrada | 1080p USB |

### Hardware recomendado (modo GPU)

| Componente | Requisito |
|---|---|
| GPU NVIDIA | GeForce GTX 1060 o superior |
| VRAM | 4 GB mínimo, 8 GB recomendado |
| Driver NVIDIA | 525.x o superior |
| CUDA | 11.8 (se instala dentro del contenedor) |

### Software base requerido

- Sistema operativo: Debian 11+, Ubuntu 20.04+, o Lliure Linux 1.x+
- Conexión a internet durante la primera instalación
- Navegador moderno: Firefox 90+, Chrome 90+, Edge 90+

---

## 2. Instalación de Docker

> Si ya tienes Docker instalado, salta al paso 3 o al paso 4.

### 2.1 Desinstalar versiones antiguas (si las hay)

```bash
sudo apt-get remove docker docker-engine docker.io containerd runc
```

### 2.2 Instalar Docker Engine (método oficial)

```bash
# Actualizar índice de paquetes e instalar dependencias
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg lsb-release

# Añadir clave GPG oficial de Docker
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/$(. /etc/os-release && echo "$ID")/gpg \
  | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

# Añadir repositorio Docker
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/$(. /etc/os-release && echo "$ID") \
  $(lsb_release -cs) stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Instalar Docker Engine + Compose plugin
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
```

> **Nota para Lliure Linux:** Lliure está basado en Ubuntu/Debian. Si el comando anterior falla por la detección de `$ID`, sustituye `$(. /etc/os-release && echo "$ID")` por `ubuntu` o `debian` según la base de tu versión.

### 2.3 Permitir usar Docker sin sudo (recomendado)

```bash
sudo usermod -aG docker $USER

# Cerrar sesión y volver a entrar, o ejecutar:
newgrp docker
```

### 2.4 Verificar instalación

```bash
docker --version
# Docker version 26.x.x, build ...

docker compose version
# Docker Compose version v2.x.x
```

---

## 3. Instalación de nvidia-container-toolkit (solo si tienes GPU NVIDIA)

> Si no tienes GPU NVIDIA, **salta directamente al paso 4**.

### 3.1 Verificar que los drivers NVIDIA están instalados

```bash
nvidia-smi
# Si no devuelve tabla con info de la GPU, instala los drivers primero:
# sudo apt-get install -y nvidia-driver-535
# sudo reboot
```

### 3.2 Instalar nvidia-container-toolkit

```bash
# Añadir clave GPG y repositorio NVIDIA (método estable 2024+)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# Generar fichero CDI (obligatorio en drivers 500+ como el tuyo)
sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml

# Configurar Docker para usar el runtime NVIDIA
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

### 3.3 Verificar soporte GPU en Docker

Usa la imagen más próxima a tu versión de CUDA. Para RTX 5070 con CUDA 13.2:

```bash
# Recomendado: usar imagen que ya tengas descargada (sin espera)
docker run --rm --gpus all nvidia/cuda:13.2.1-runtime-ubuntu22.04 nvidia-smi

# Alternativa si no tienes imagen 13.x
docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu22.04 nvidia-smi
```

> ⚠️ **NO uses** `nvidia/cuda:11.8.0-*` para verificar en GPUs con driver 500+.
> Usa siempre una imagen cuya versión CUDA ≤ la que muestra tu `nvidia-smi`.

---

## 4. Estructura de carpetas y ficheros

El ZIP proporcionado por JoseRa incluye ya toda la estructura de carpetas y todos los ficheros de la aplicación, incluidos los modelos. Descomprímelo directamente en el directorio donde quieras instalar la aplicación:

```bash
unzip feria-estudiante.zip
cd feria-estudiante
chmod +x start.sh
```

A continuación se muestra el mapa completo de todos los ficheros de la aplicación:

```
~/feria-estudiante/
│
├── start.sh                          ← Script de arranque principal
├── docker-compose.yml                ← Orquestación CPU
├── docker-compose.gpu.yml            ← Override GPU
│
├── backend/
│   ├── Dockerfile                    ← Imagen CPU (python:3.10-slim)
│   ├── Dockerfile.gpu                ← Imagen GPU (nvidia/cuda)
│   ├── requirements.txt              ← Dependencias Python CPU
│   ├── requirements.gpu.txt          ← Dependencias Python GPU
│   ├── main.py                       ← Servidor FastAPI + WebSocket
│   ├── gpu_check.py                  ← Detección de GPU
│   │
│   ├── processors/
│   │   ├── __init__.py
│   │   ├── face_blur.py              ← Desenfoque de caras (MediaPipe)
│   │   ├── object_detection.py       ← Detección de objetos (YOLO)
│   │   ├── face_swap.py              ← Intercambio de caras (InsightFace)
│   │   └── age_detection.py          ← Detección de edad (CNN)
│   │
│   └── assets/                       ← ⚠️ TUS FICHEROS (NO en Docker)
│       ├── haarcascade_frontalface_default.xml
│       ├── age_detect_cnn_model.h5
│       ├── yolov8n.pt
│       ├── cocoES.txt
│       ├── coco.txt
│       ├── H1.png
│       ├── H2.png
│       ├── M1.png
│       ├── M2.png
│       └── models/
│           ├── inswapper_128.onnx
│           └── buffalo_l/            ← Carpeta completa del modelo
│               ├── 1k3d68.onnx
│               ├── 2d106det.onnx
│               ├── det_10g.onnx
│               ├── genderage.onnx
│               └── w600k_r50.onnx
│
└── frontend/
    ├── Dockerfile                    ← Imagen nginx:alpine
    ├── nginx.conf                    ← Configuración nginx
    └── static/
        ├── index.html                ← Interfaz web principal
        ├── app.js                    ← Lógica webcam + WebSocket
        ├── style.css                 ← Estilos
        └── 50x.html                  ← Página de error
```

---

## 5. Assets (modelos e imágenes)

### 5.1 Ficheros incluidos en el ZIP

El ZIP completo de JoseRa ya incluye todos los modelos y assets necesarios en sus rutas correctas. La tabla siguiente es solo informativa:

| Fichero | Ubicación en el proyecto | Tamaño aprox. |
|---|---|---|
| `haarcascade_frontalface_default.xml` | `backend/assets/` | 930 KB |
| `age_detect_cnn_model.h5` | `backend/assets/` | variable |
| `yolov8n.pt` | `backend/assets/` | 6 MB |
| `cocoES.txt` + `coco.txt` | `backend/assets/` | pequeño |
| `H1.png`, `H2.png`, `M1.png`, `M2.png` | `backend/assets/` | variable |
| `inswapper_128.onnx` | `backend/assets/models/` | 554 MB |
| `buffalo_l/` | `backend/assets/models/buffalo_l/` | ~300 MB |

> Los assets se montan como volumen en Docker (`backend/assets/` → `/app/assets` dentro del contenedor) y **nunca se copian dentro de la imagen**.

---

### 5.2 Cómo descargar los modelos manualmente (versión sin modelos)

Esta sección es de referencia para el caso en que se distribuya una versión ligera del ZIP sin modelos incluidos.

#### InsightFace — buffalo_l e inswapper_128.onnx

```bash
cd ~/feria-estudiante

# Instalar herramientas necesarias
pip install --user insightface onnxruntime

# Descargar buffalo_l
# IMPORTANTE: root='backend/assets' para que se genere en backend/assets/models/buffalo_l
python3 -c "
from insightface.app import FaceAnalysis
app = FaceAnalysis(name='buffalo_l', root='backend/assets')
app.prepare(ctx_id=-1)
print('buffalo_l descargado en backend/assets/models/buffalo_l')
"

# Descargar inswapper_128.onnx
wget -O backend/assets/models/inswapper_128.onnx \
  "https://huggingface.co/deepinsight/inswapper/resolve/main/inswapper_128.onnx"
```

#### YOLOv8 — yolov8n.pt

```bash
pip install --user ultralytics
python3 -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
# Mover a la ruta correcta (la descarga va a ~/.config/Ultralytics/ o al directorio actual)
mv yolov8n.pt backend/assets/   # si descarga en el directorio actual
# o bien:
mv ~/.config/Ultralytics/yolov8n.pt backend/assets/
```

---

## 6. Primer arranque

### 6.1 Arranque estándar (detección automática de GPU)

```bash
cd ~/feria-estudiante
./start.sh
```

El script:
1. Comprueba que Docker y Docker Compose están instalados
2. Verifica que los assets críticos existen y avisa si falta alguno
3. Detecta si hay GPU NVIDIA disponible
4. Construye las imágenes Docker (solo la primera vez, puede tardar **5-15 minutos**)
5. Arranca los contenedores en segundo plano

### 6.2 Opciones de arranque manual

```bash
# Forzar modo CPU aunque haya GPU
./start.sh --cpu

# Forzar modo GPU (falla si no hay GPU)
./start.sh --gpu

# Modo CPU con Docker Compose directamente
docker compose up --build -d

# Modo GPU con Docker Compose directamente
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up --build -d
```

### 6.3 Esperar a que el backend esté listo

La carga de modelos tarda entre **1 y 3 minutos** la primera vez. Puedes monitorizarlo:

```bash
# Ver logs del backend en tiempo real
docker logs -f feria_backend

# O con el script
./start.sh --logs
```

Cuando veas esta línea en los logs, el servidor está listo:

```
[Startup] ✅ Todos los modelos cargados. Servidor listo.
```

### 6.4 Abrir la interfaz web

Abre el navegador y ve a:

```
http://localhost
```

El navegador pedirá permiso para acceder a la cámara — **acepta**.

---

## 7. Uso diario

### Comandos habituales

```bash
# Arrancar la aplicación
./start.sh

# Ver estado de los contenedores
./start.sh --status

# Ver logs en tiempo real
./start.sh --logs

# Parar la aplicación (conserva las imágenes Docker)
./start.sh --down

# Parar y eliminar todo (imágenes incluidas) — fuerza reconstrucción completa
docker compose down --rmi all
```

### Operaciones disponibles en la interfaz

| Tecla / Botón | Operación | Descripción |
|---|---|---|
| `1` | Edad | Detecta caras y estima el rango de edad |
| `2` | Blur Caras | Desenfoca todas las caras detectadas |
| `3` | Objetos | Detecta objetos con YOLOv8 y bounding boxes |
| `4` | Face Swap H1 | Intercambia tu cara con la imagen H1 |
| `5` | Face Swap H2 | Intercambia tu cara con la imagen H2 |
| `6` | Face Swap M1 | Intercambia tu cara con la imagen M1 |
| `7` | Face Swap M2 | Intercambia tu cara con la imagen M2 |

### Endpoints de la API (para diagnóstico)

```bash
# Estado general del servidor
curl http://localhost:8000/health

# Información detallada de GPU
curl http://localhost:8000/gpu-info

# Cambiar operación activa (ejemplo: operación 3)
curl -X POST http://localhost:8000/operation/3
```

---

## 8. Verificación del sistema

### 8.1 Verificación completa

```bash
cd ~/feria-estudiante
./start.sh --status
```

Debe mostrar los dos contenedores en estado `running` y el health del backend en JSON.

### 8.2 Verificación manual paso a paso

```bash
# 1. Contenedores en ejecución
docker ps
# Debe aparecer: feria_backend (puerto 8000) y feria_frontend (puerto 80)

# 2. Backend responde
curl -s http://localhost:8000/health | python3 -m json.tool
# Debe devolver: {"status": "ok", "use_gpu": false/true, ...}

# 3. Frontend accesible
curl -s -o /dev/null -w "%{http_code}" http://localhost
# Debe devolver: 200

# 4. WebSocket funcional (requiere websocat o similar)
# Instalar: sudo apt-get install -y websocat
echo '{"frame":""}' | websocat ws://localhost:8000/ws
```

### 8.3 Verificar modo GPU

```bash
curl -s http://localhost:8000/gpu-info | python3 -m json.tool
# Si use_gpu es true, debe mostrar nombre y memoria de la GPU
```

---

## 9. Resolución de problemas

### ❌ El navegador no pide permiso de cámara / muestra error

**Causa:** Los permisos de cámara en Chrome/Firefox solo funcionan en HTTPS o en `localhost`.

**Solución:** Accede siempre desde `http://localhost` (no desde la IP del equipo). Si necesitas acceder desde otro equipo en la red, configura HTTPS o usa Firefox que es más permisivo con HTTP en red local.

---

### ❌ `./start.sh` falla con "permission denied"

```bash
chmod +x ~/feria-estudiante/start.sh
```

---

### ❌ El backend tarda mucho en arrancar o falla al cargar modelos

**Verificar logs:**
```bash
docker logs feria_backend --tail 50
```

**Causas comunes:**
- Falta algún asset en `backend/assets/` — el script `start.sh` lo avisa al arrancar
- El modelo `inswapper_128.onnx` no existe en `backend/assets/models/`
- Poca RAM disponible — cierra otras aplicaciones

---

### ❌ `docker compose up` falla con "no space left on device"

```bash
# Limpiar imágenes Docker sin usar
docker system prune -a
# Libera varios GB de imágenes antiguas
```

---

### ❌ Error "nvidia runtime not found" al usar GPU

```bash
# Verificar que nvidia-container-toolkit está instalado
nvidia-ctk --version

# Reconfigurar el runtime
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker

# Verificar que aparece en Docker
docker info | grep -i runtime
```

---

### ❌ La interfaz web muestra "Desconectado" permanentemente

**1. Verificar que el backend está corriendo:**
```bash
docker ps | grep feria_backend
curl http://localhost:8000/health
```

**2. Comprobar que el puerto 8000 no está bloqueado:**
```bash
sudo ufw status
# Si ufw está activo, permitir el puerto:
sudo ufw allow 8000/tcp
```

**3. Reiniciar solo el backend:**
```bash
docker restart feria_backend
```

---

### ❌ La imagen Docker del backend tarda demasiado en construirse

La primera construcción descarga PyTorch, TensorFlow y otros paquetes pesados (~3-5 GB). Es normal que tarde **10-20 minutos** con conexión normal. Las veces siguientes usa la caché y tarda segundos.

```bash
# Para ver el progreso detallado durante el build
docker compose up --build --no-deps backend
```

---

### ❌ Errores de `onnxruntime` / conflicto CPU vs GPU

Nunca instales `onnxruntime` y `onnxruntime-gpu` a la vez. En el contenedor CPU solo va `requirements.txt`, en el GPU solo `requirements.gpu.txt`. Los Dockerfiles ya están configurados correctamente.

---

## 10. Desinstalación

### Parar y eliminar contenedores e imágenes

```bash
cd ~/feria-estudiante

# Parar contenedores
docker compose down

# Eliminar imágenes Docker (libera ~5-8 GB)
docker rmi feria-estudiante-backend feria-estudiante-frontend 2>/dev/null || true
docker image prune -f

# Eliminar la carpeta del proyecto (excepto assets si los quieres conservar)
# ⚠️ Esto elimina todo — haz backup de backend/assets/ primero
rm -rf ~/feria-estudiante
```

### Desinstalar Docker (opcional)

```bash
sudo apt-get purge docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
sudo rm -rf /var/lib/docker /var/lib/containerd
```

---

## Resumen rápido (chuleta)

```bash
# INSTALAR (una sola vez)
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER && newgrp docker

# PREPARAR EL PROYECTO
mkdir -p ~/feria-estudiante
# ... copiar ficheros según sección 4 ...
# ... copiar assets según sección 5 ...
chmod +x ~/feria-estudiante/start.sh

# ARRANCAR
cd ~/feria-estudiante && ./start.sh

# ABRIR EN EL NAVEGADOR
# http://localhost

# PARAR
./start.sh --down
```

---

*Documento generado para el proyecto FeriaEstudiante WebApp — IES Simarro*
*Arquitectura: FastAPI + WebSocket (backend) · nginx + HTML/JS vanilla (frontend) · Docker Compose*
