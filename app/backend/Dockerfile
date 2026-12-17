# ──────────────────────────────────────────────────────────────────
#  FeriaEstudiante Backend — Modo CPU
#  Base: python:3.10-slim-bullseye
# ──────────────────────────────────────────────────────────────────
FROM python:3.10-slim-bullseye

# Evitar prompts interactivos de apt
ENV DEBIAN_FRONTEND=noninteractive

# Variables de entorno para Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    USE_GPU=false

# ─── Dependencias del sistema ─────────────────────────────────────
# libGL y libglib2 son necesarios para opencv-python-headless
# build-essential y g++ son necesarios para compilar insightface (extensión Cython)
RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1-mesa-glx \
        libglib2.0-0 \
        libgomp1 \
        wget \
        curl \
        ca-certificates \
        build-essential \
        g++ \
        gcc \
    && rm -rf /var/lib/apt/lists/*

# ─── Directorio de trabajo ────────────────────────────────────────
WORKDIR /app

# ─── Instalar dependencias Python ────────────────────────────────
# Copiamos primero solo requirements para aprovechar la caché de capas
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ─── Copiar código fuente ─────────────────────────────────────────
# Los assets (modelos, imágenes) se montan como volumen — no se copian aquí
COPY main.py .
COPY gpu_check.py .
COPY processors/ ./processors/

# ─── Crear directorio de assets (el volumen se monta aquí) ───────
RUN mkdir -p /app/assets

# ─── Puerto expuesto ──────────────────────────────────────────────
EXPOSE 8000

# ─── Comando de arranque ─────────────────────────────────────────
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
