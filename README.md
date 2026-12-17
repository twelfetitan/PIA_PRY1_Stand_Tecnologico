# Stand tecnológico · detector del stand

Proyecto PIA: detector propio de **móvil, ratón y auriculares**, integrado como operación 9 en la aplicación de la feria.

## 1. Qué es
Detector de tres clases. **Pendiente:** definir objetivo medible por clase y FPS mínimos en `mi_plan.md` antes de entrenar.

## 2. Cómo se arranca
**Estado actual: preparación; todavía no está entrenado el detector propio.** La app no arrancará hasta que se genere `app/backend/assets/stand.onnx`, y la operación 3 necesita también `yolo26n.pt`.

Instalar Docker Desktop con el motor activo. Para obtener el modelo base de la operación 3 desde la raíz del repositorio (PowerShell):

```powershell
Invoke-WebRequest -Uri "https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26n.pt" -OutFile "app/backend/assets/yolo26n.pt"
cd app
docker compose -f docker-compose.lite.yml up --build -d
```

Abrir http://localhost en el navegador. El modelo `stand.onnx` lo generará `notebooks/01_entrenamiento.ipynb` tras entrenar. Verificar de nuevo estas órdenes desde un clon limpio antes de entregar.

## 3. La operación
**Operación 9**, botón *Stand* o tecla 9: detecta objetos tecnológicos mediante ONNX Runtime. Pendiente de incorporar la captura real `capturaRealOp9.png` en la raíz.

La aplicación conserva las operaciones **2 (ocultar caras), 3 (YOLO/COCO), 8 (grises) y 9 (stand)** del perfil ligero.

## 4. El modelo
**Pendiente de entrenamiento:** `app/backend/assets/stand.onnx` (opset 17), clases `movil`, `raton` y `auriculares`. Documentar IR, entrada, salida, versiones y medidas una vez generado. El modelo de fruta del ejemplo se ha retirado del repositorio.

## 5. Parámetros
`STAND_CONF` (confianza, inicialmente 0.40) y `STAND_IOU` (NMS, inicialmente 0.45). Justificar y documentar los valores finales.

## 6. Limitaciones
Pendiente de la evaluación sobre imágenes de prueba independientes. Si procede, ampliar en `docs/limitaciones.md` y `docs/fallos.md`.

## 7. Uso de IA
**Código base:** ejemplo común *La mesa de fruta* del profesor (IES Dr. Lluís Simarro), adaptado al perfil ligero para este proyecto. Documentar aquí cualquier uso de herramientas de IA, qué se ha conservado y qué se ha comprobado personalmente.
