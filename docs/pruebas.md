# Pruebas automatizadas del detector

Se ha añadido una batería de pruebas para comprobar que la operación 9 mantiene su comportamiento al modificar el código. Las pruebas utilizan `unittest` (biblioteca estándar de Python).

## Qué se comprueba

| Prueba | Tipo | Qué verifica |
|---|---|---|
| Letterbox | Unitaria | Proporciones, escala y relleno en imágenes horizontal y vertical. |
| Preprocesamiento | Unitaria | BGR a RGB, forma NCHW, float32 y normalización. |
| Confianza, NMS y coordenadas | Unitaria | Descarte de una candidata, eliminación de solapamiento y recuperación de coordenadas. |
| Sin detecciones | Unitaria | Una imagen sin candidatas válidas no provoca errores. |
| Contrato de process | Unitaria | Dibuja la detección, mantiene formato y dimensiones y no modifica la imagen de entrada. |
| Latencia | Unitaria | Mediana y ventana de 30 inferencias. |
| ONNX real | Integración | Carga del modelo en CPU, metadatos de clases, tamaño de entrada/salida e inferencia sobre una fotografía propia de prueba. |

Las pruebas unitarias utilizan salidas sintéticas de ONNX Runtime para controlar los resultados esperados. La prueba de integración utiliza el modelo entregado y ejecuta la inferencia real; comprueba el contrato, no exige detectar todos los objetos de la fotografía.

## Ejecución local

Desde la raíz del repositorio, con el entorno del proyecto activado:

```powershell
python -m unittest discover -s tests -v
```

Si se utiliza un entorno independiente y vacío con Python 3.10 (versión del contenedor LITE), se pueden instalar solo las dependencias necesarias:

```bash
python -m pip install -r requirements.test.txt
python -m unittest discover -s tests -v
```

No se necesita entrenar el modelo, descargar los CSV de Open Images, abrir OBS, usar cámara ni arrancar Docker. El modelo ONNX y la fotografía de prueba deben estar disponibles en el repositorio.

## Integración continua

El flujo de trabajo de GitHub Actions ejecuta las mismas pruebas en Linux con Python 3.10 y las versiones del detector del contenedor LITE. Se ejecuta al abrir o actualizar una PR a main, al subir cambios a main y de forma manual. El resultado se consulta en la pestaña Actions o Checks de GitHub.

## Resultado registrado

El 27/12/2026, la [ejecución de GitHub Actions n.º 4](https://github.com/twelfetitan/PIA_PRY1_Stand_Tecnologico/actions/runs/52098364409) terminó correctamente. La primera ejecución también registró 7 pruebas superadas y 0 fallos; incluida la inferencia con el ONNX real. Esta comprobación se realizó en Linux, no es una medición de rendimiento del portátil.

## Alcance

Estas pruebas de software complementan la [evaluación de precisión y exhaustividad](../notebooks/02_evaluacion.ipynb) y las comprobaciones del [dataset](dataset.md). No sustituyen la evaluación sobre las 30 imágenes, las pruebas de la aplicación con cámara/vídeo y las mediciones de FPS en el equipo local. No se fija un umbral de latencia en CI, ya que el hardware es diferente.

El modelo y los datos no se modifican. Se utilizó ChatGPT como apoyo para diseñar las pruebas y documentarlas.
