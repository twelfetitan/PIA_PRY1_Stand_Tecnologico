#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════
#  start.sh — Arranque inteligente de FeriaEstudiante
#
#  Detecta automáticamente si hay GPU NVIDIA disponible y lanza
#  el stack Docker con la configuración adecuada.
#
#  Uso:
#    ./start.sh           → detecta GPU y arranca
#    ./start.sh --cpu     → fuerza modo CPU aunque haya GPU
#    ./start.sh --gpu     → fuerza modo GPU (falla si no hay GPU)
#    ./start.sh --down    → detiene y elimina los contenedores
#    ./start.sh --logs    → muestra logs en tiempo real
#    ./start.sh --status  → muestra estado de los contenedores
# ══════════════════════════════════════════════════════════════════

set -euo pipefail

# ── Colores ────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # sin color

# ── Banner ─────────────────────────────────────────────────────────
print_banner() {
  echo -e "${CYAN}"
  echo "  ███████╗███████╗██████╗ ██╗ █████╗ "
  echo "  ██╔════╝██╔════╝██╔══██╗██║██╔══██╗"
  echo "  █████╗  █████╗  ██████╔╝██║███████║"
  echo "  ██╔══╝  ██╔══╝  ██╔══██╗██║██╔══██║"
  echo "  ██║     ███████╗██║  ██║██║██║  ██║"
  echo "  ╚═╝     ╚══════╝╚═╝  ╚═╝╚═╝╚═╝  ╚═╝"
  echo -e "${NC}"
  echo -e "${BOLD}  FeriaEstudiante WebApp — IES Simarro${NC}"
  echo "  ─────────────────────────────────────"
  echo ""
}

# ── Detección de GPU ───────────────────────────────────────────────
detect_gpu() {
  if command -v nvidia-smi &>/dev/null && nvidia-smi &>/dev/null 2>&1; then
    GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1 || echo "GPU NVIDIA")
    return 0
  fi
  return 1
}

# ── Comprobaciones previas ─────────────────────────────────────────
check_requirements() {
  echo -e "${BOLD}[·] Comprobando requisitos...${NC}"

  # Docker
  if ! command -v docker &>/dev/null; then
    echo -e "${RED}[✗] Docker no está instalado. Instálalo con: curl -fsSL https://get.docker.com | sh${NC}"
    exit 1
  fi
  echo -e "${GREEN}[✓] Docker: $(docker --version | cut -d' ' -f3 | tr -d ',')${NC}"

  # Docker Compose (plugin v2)
  if ! docker compose version &>/dev/null 2>&1; then
    echo -e "${RED}[✗] Docker Compose plugin no encontrado. Actualiza Docker Desktop o instala el plugin.${NC}"
    exit 1
  fi
  echo -e "${GREEN}[✓] Docker Compose: $(docker compose version --short)${NC}"

  # Comprobar que los assets críticos existen
  check_assets
}

check_assets() {
  echo ""
  echo -e "${BOLD}[·] Comprobando assets en backend/assets/...${NC}"

  MISSING=0
  REQUIRED_FILES=(
    "backend/assets/haarcascade_frontalface_default.xml"
    "backend/assets/age_detect_cnn_model.h5"
    "backend/assets/yolov8n.pt"
    "backend/assets/cocoES.txt"
    "backend/assets/H1.png"
    "backend/assets/H2.png"
    "backend/assets/M1.png"
    "backend/assets/M2.png"
    "backend/assets/models/inswapper_128.onnx"
    "backend/assets/models/buffalo_l"
  )

  for f in "${REQUIRED_FILES[@]}"; do
    if [ -e "$f" ]; then
      echo -e "${GREEN}  [✓] $f${NC}"
    else
      echo -e "${YELLOW}  [!] FALTA: $f${NC}"
      MISSING=$((MISSING + 1))
    fi
  done

  if [ $MISSING -gt 0 ]; then
    echo ""
    echo -e "${YELLOW}[!] Faltan ${MISSING} asset(s). Algunas funciones pueden no funcionar.${NC}"
    echo -e "${YELLOW}    Coloca los ficheros en backend/assets/ antes de arrancar.${NC}"
    echo ""
    read -r -p "    ¿Continuar de todas formas? [s/N]: " REPLY
    if [[ ! "$REPLY" =~ ^[sS]$ ]]; then
      echo "Cancelado."
      exit 0
    fi
  else
    echo -e "${GREEN}  Todos los assets presentes.${NC}"
  fi
  echo ""
}

# ── Arranque CPU ───────────────────────────────────────────────────
start_cpu() {
  echo -e "${CYAN}[→] Arrancando en modo ${BOLD}CPU${NC}${CYAN}...${NC}"
  docker compose -f docker-compose.yml up --build -d
  wait_for_backend "CPU"
}

# ── Arranque GPU ───────────────────────────────────────────────────
start_gpu() {
  echo -e "${GREEN}[→] Arrancando en modo ${BOLD}GPU${NC}${GREEN} (${GPU_NAME:-GPU NVIDIA})...${NC}"

  # Verificar nvidia-container-toolkit
  if ! docker info 2>/dev/null | grep -q "Runtimes.*nvidia\|nvidia.*Runtimes"; then
    echo -e "${YELLOW}[!] nvidia-container-toolkit no detectado en Docker.${NC}"
    echo -e "${YELLOW}    Instálalo con:${NC}"
    echo "      distribution=\$(. /etc/os-release; echo \$ID\$VERSION_ID)"
    echo "      curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -"
    echo "      curl -s -L https://nvidia.github.io/nvidia-docker/\$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list"
    echo "      sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit"
    echo "      sudo systemctl restart docker"
    echo ""
    echo -e "${YELLOW}    Intentando arrancar en GPU de todas formas...${NC}"
  fi

  docker compose -f docker-compose.yml -f docker-compose.gpu.yml up --build -d
  wait_for_backend "GPU"
}

# ── Espera activa hasta que el backend esté listo ──────────────────
wait_for_backend() {
  MODE=$1
  local MAX_WAIT=180
  local INTERVAL=3
  local ELAPSED=0
  local SPINNER=('⠋' '⠙' '⠹' '⠸' '⠼' '⠴' '⠦' '⠧' '⠇' '⠏')
  local i=0

  echo ""
  echo -e "${YELLOW}[·] Cargando modelos de IA — esto puede tardar 1-2 minutos...${NC}"
  echo -e "${YELLOW}    (Ctrl+C para salir a terminal; la app seguirá corriendo)${NC}"
  echo ""

  while [ $ELAPSED -lt $MAX_WAIT ]; do
    RESPONSE=$(curl -s --max-time 2 http://localhost:8000/health 2>/dev/null)

    if echo "$RESPONSE" | grep -q '"status":"ok"'; then
      GPU_ACTIVE=$(echo "$RESPONSE" | grep -o '"use_gpu":[a-z]*' | cut -d: -f2)
      GPU_NAME_R=$(echo "$RESPONSE" | grep -o '"gpu_name":"[^"]*"' | cut -d'"' -f4)

      echo -e "\r${GREEN}[✓] Backend listo.${NC}                              "
      echo ""
      echo -e "${GREEN}╔═══════════════════════════════════════════════╗${NC}"
      echo -e "${GREEN}║  ${BOLD}🚀 FeriaEstudiante LISTA  (${MODE})${NC}${GREEN}          ║${NC}"
      echo -e "${GREEN}╠═══════════════════════════════════════════════╣${NC}"
      echo -e "${GREEN}║  🌐 Interfaz:  http://localhost               ║${NC}"
      echo -e "${GREEN}║  🔌 API:       http://localhost:8000/health   ║${NC}"
      echo -e "${GREEN}║  📋 Logs:      ./start.sh --logs              ║${NC}"
      echo -e "${GREEN}║  🛑 Parar:     ./start.sh --down              ║${NC}"
      echo -e "${GREEN}╠═══════════════════════════════════════════════╣${NC}"
      if [ "$GPU_ACTIVE" = "true" ]; then
        echo -e "${GREEN}║  🎮 GPU: ${GPU_NAME_R}${NC}"
      else
        echo -e "${GREEN}║  💻 Modo CPU                                  ║${NC}"
      fi
      echo -e "${GREEN}╚═══════════════════════════════════════════════╝${NC}"
      echo ""
      return 0
    fi

    printf "\r${YELLOW}  ${SPINNER[$i]} Esperando backend... %ds${NC}  " "$ELAPSED"
    i=$(( (i+1) % 10 ))
    sleep $INTERVAL
    ELAPSED=$((ELAPSED + INTERVAL))
  done

  echo ""
  echo -e "${RED}[✗] El backend no respondió en ${MAX_WAIT}s.${NC}"
  echo -e "${YELLOW}    Revisa los logs con:  ./start.sh --logs${NC}"
  echo -e "${YELLOW}    Estado del contenedor: docker ps${NC}"
}

# ── Comandos de gestión ────────────────────────────────────────────
cmd_down() {
  echo -e "${RED}[·] Deteniendo y eliminando contenedores...${NC}"
  docker compose -f docker-compose.yml down
  echo -e "${GREEN}[✓] Contenedores detenidos.${NC}"
}

cmd_logs() {
  echo -e "${CYAN}[·] Mostrando logs (Ctrl+C para salir)...${NC}"
  docker compose -f docker-compose.yml logs -f
}

cmd_status() {
  echo -e "${BOLD}[·] Estado de los contenedores:${NC}"
  docker compose -f docker-compose.yml ps
  echo ""
  echo -e "${BOLD}[·] Health del backend:${NC}"
  curl -s http://localhost:8000/health 2>/dev/null | python3 -m json.tool 2>/dev/null || \
    echo -e "${YELLOW}  Backend no disponible todavía.${NC}"
}

# ── Main ───────────────────────────────────────────────────────────
print_banner

# Movernos al directorio del script (por si se ejecuta desde otro lugar)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Parsear argumentos
ARG="${1:-auto}"
GPU_NAME=""

case "$ARG" in
  --down)
    cmd_down
    exit 0
    ;;
  --logs)
    cmd_logs
    exit 0
    ;;
  --status)
    cmd_status
    exit 0
    ;;
  --cpu)
    check_requirements
    start_cpu
    ;;
  --gpu)
    check_requirements
    if detect_gpu; then
      start_gpu
    else
      echo -e "${RED}[✗] No se detectó GPU NVIDIA. Usa ./start.sh para modo CPU automático.${NC}"
      exit 1
    fi
    ;;
  auto|*)
    check_requirements
    if detect_gpu; then
      echo -e "${GREEN}[✓] GPU detectada: ${GPU_NAME}${NC}"
      start_gpu
    else
      echo -e "${YELLOW}[·] No se detectó GPU NVIDIA — arrancando en modo CPU.${NC}"
      start_cpu
    fi
    ;;
esac
