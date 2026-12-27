# Fallos tecnicos y limitaciones

## 1. Anotacion de fotografias propias

### Problema

LabelImg se cerraba al intentar dibujar las cajas de los objetos.

### Resultado esperado

Poder anotar las fotografias y guardar las etiquetas en formato YOLO.

### Causa

Se produjeron errores de compatibilidad relacionados con argumentos
de tipo float en funciones de PyQt que esperaban valores enteros.

Tambien fue necesario proporcionar el fichero classes.txt.

### Solucion

Se corrigieron los problemas de compatibilidad y se completaron
las anotaciones de las seis fotografias propias.

## 2. Rendimiento inicial de la aplicacion

### Problema

La operacion 9 funcionaba inicialmente entre 8,3 y 9,1 FPS.

### Resultado esperado

Alcanzar al menos 10 FPS utilizando CPU.

### Intentos realizados

- Aumentar TARGET_FPS de 15 a 30.
- Reducir la calidad JPEG.
- Modificar el numero de hilos de ONNX Runtime.
- Aumentar TARGET_FPS de 30 a 60.

### Resultado

Con la ultima configuracion se observaron entre 11,5 y 12 FPS.

No fue necesario modificar ni volver a entrenar el modelo.

Los detalles y las mediciones se encuentran en
[decisiones.md](decisiones.md).

## 3. Errores del modelo

Los errores de deteccion, sus posibles causas y la comparacion
con los objetivos se documentan en
[02_evaluacion.ipynb](../notebooks/02_evaluacion.ipynb).

## 4. Limitaciones

El rendimiento depende del equipo y de las condiciones de uso.

La revision visual del dataset ha sido parcial.
Las comprobaciones automaticas de integridad no encontraron incidencias.

Los resultados de la evaluacion no garantizan la generalizacion
del modelo a todas las situaciones posibles.
