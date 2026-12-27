# Fallos técnicos y limitaciones

## 1. Anotación de fotografías propias

### Problema

LabelImg se cerraba al intentar dibujar las cajas de los objetos.

### Resultado esperado

Poder anotar las fotografías y guardar las etiquetas en formato YOLO.

### Causa

Se produjeron errores de compatibilidad relacionados con argumentos
de tipo float en funciones de PyQt que esperaban valores enteros.

También fue necesario proporcionar el fichero classes.txt.

### Solución

Se corrigieron los problemas de compatibilidad y se completaron
las anotaciones de las seis fotografías propias.

## 2. Rendimiento inicial de la aplicacion

### Problema

La operación 9 funcionaba inicialmente entre 8,3 y 9,1 FPS.

### Resultado esperado

Alcanzar al menos 10 FPS utilizando CPU.

### Intentos realizados

- Aumentar TARGET_FPS de 15 a 30.
- Reducir la calidad JPEG.
- Modificar el número de hilos de ONNX Runtime.
- Aumentar TARGET_FPS de 30 a 60.

### Resultado

Con la última configuracion se observaron entre 11,5 y 12 FPS.

No fue necesario modificar ni volver a entrenar el modelo.

Los detalles y las mediciones se encuentran en
[decisiones.md](decisiones.md).

## 3. Errores del modelo

La evaluación se ha realizado sobre las 30 imágenes del conjunto de prueba utilizando el modelo ONNX definitivo.

- Umbral de confianza: 0,40.
- Umbral NMS IoU: 0,45.
- IoU mínimo para considerar una detección correcta: 0,50.

| Clase | VP | FP | FN | Precisión | Exhaustividad |
|---|---:|---:|---:|---:|---:|
| Móvil | 14 | 1 | 1 | 93,33 % | 93,33 % |
| Ratón | 12 | 3 | 3 | 80 % | 80 % |
| Auriculares | 8 | 1 | 2 | 88,89 % | 80 % |
| Total | 34 | 5 | 6 | | |

### Imágenes con errores

| Imagen | Error | Posible causa | Posible mejora |
|---|---|---|---|
| `25d9787f2ccde077.jpg` | FN auriculares | Auriculares intrauditivos, diferentes de los de diadema. | Incorporar más variedad de auriculares. |
| `2c9c2d81fff100a2.jpg` | FP y FN ratón | Ratón parcialmente recortado. | Incorporar objetos parcialmente visibles. |
| `4692c20ea7b56a34.jpg` | FP ratón | Posible confusión con los accesorios. | Incorporar imágenes con cables y receptores. |
| `7408fef212a5d3bc.jpg` | FP y FN ratón | Perspectiva, escala de grises y recorte del objeto. | Incorporar diferentes perspectivas e iluminaciones. |
| `99a5f2675d442461.jpg` | FP móvil | Confusión con dispositivos electrónicos similares. | Incorporar ejemplos negativos de dispositivos similares. |
| `aefbe8e355b22942.jpg` | FP y FN auriculares | Posible localización incorrecta del objeto. | Incorporar auriculares con micrófono y diferentes perspectivas. |
| `prueba6.jpeg` | FN ratón y móvil | Fondo complejo, perspectiva y presencia de varios objetos. | Incorporar escenas con varios objetos simultáneamente. |

Las causas indicadas son hipótesis obtenidas mediante el análisis visual de las imágenes.

En total se obtuvieron 34 VP, 5 FP y 6 FN (11 errores repartidos en 7 imágenes). La comparación con los objetivos y el análisis completo se encuentran en [02_evaluacion.ipynb](../notebooks/02_evaluacion.ipynb).

## 4. Limitaciones

El rendimiento depende del equipo y de las condiciones de uso.

La revisión visual del dataset ha sido parcial.
Las comprobaciones automáticas de integridad no encontraron incidencias.

Los resultados de la evaluación no garantizan la generalización
del modelo a todas las situaciones posibles.
