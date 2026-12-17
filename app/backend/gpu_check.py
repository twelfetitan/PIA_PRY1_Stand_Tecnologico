"""
Detección de GPU NVIDIA disponible en el sistema.
Se ejecuta al arrancar el contenedor backend.
"""
import subprocess
import os


def has_nvidia_gpu() -> bool:
    """Devuelve True si nvidia-smi responde correctamente."""
    try:
        result = subprocess.run(
            ["nvidia-smi"],
            capture_output=True,
            timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def get_gpu_info() -> dict:
    """
    Devuelve información detallada de la GPU si está disponible.
    Formato: { available, name, memory_total_mb, driver_version }
    """
    if not has_nvidia_gpu():
        return {"available": False, "name": None, "memory_total_mb": None, "driver_version": None}

    try:
        result = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,driver_version",
                "--format=csv,noheader,nounits"
            ],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            parts = [p.strip() for p in result.stdout.strip().split(",")]
            return {
                "available": True,
                "name": parts[0] if len(parts) > 0 else "Unknown",
                "memory_total_mb": int(parts[1]) if len(parts) > 1 else None,
                "driver_version": parts[2] if len(parts) > 2 else None,
            }
    except Exception as e:
        print(f"[gpu_check] Error obteniendo info GPU: {e}")

    return {"available": True, "name": "Unknown", "memory_total_mb": None, "driver_version": None}


# Leemos USE_GPU del entorno (seteado por docker-compose)
USE_GPU: bool = os.environ.get("USE_GPU", "false").lower() == "true"


if __name__ == "__main__":
    info = get_gpu_info()
    print(f"GPU disponible : {info['available']}")
    print(f"Nombre         : {info['name']}")
    print(f"Memoria total  : {info['memory_total_mb']} MB")
    print(f"Driver         : {info['driver_version']}")
    print(f"USE_GPU env    : {USE_GPU}")
