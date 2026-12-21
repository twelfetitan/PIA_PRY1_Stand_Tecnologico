# Registro de decisiones

## Registro 1. Lenguaje de la aplicación

### Contexto

La aplicación debe capturar imágenes, procesarlas mediante el detector y mostrar los resultados en tiempo real.

### Opciones

| Opción | Ventajas | Inconvenientes |
|---|---|---|
| Python | Integración con OpenCV y ONNX Runtime. | Menor rendimiento potencial que C++. |
| C++ | Alto rendimiento. | Mayor complejidad de desarrollo. |
| JavaScript | Ejecución en el navegador. | Dependencia del navegador y sus capacidades. |

### Mi medida

Inicialmente, las capturas realizadas con la operación 9 mostraron un rendimiento inferior a 10 FPS.

Se realizaron tres modificaciones para mejorar el rendimiento:

| Parámetro | Original | Definitivo |
|---|---:|---:|
| TARGET_FPS | 15 | 30 |
| JPEG_QUALITY | 0,75 | 0,65 |
| intra_op_num_threads | Automático | 4 |

Los resultados obtenidos fueron:

| Objeto | FPS anteriores | FPS finales | Latencia anterior | Latencia final |
|---|---:|---:|---:|---:|
| Móvil | 8,9 | 10,2 | 23 ms | 21 ms |
| Ratón | 9,1 | 10,1 | 25 ms | 21 ms |
| Auriculares | 8,3 | 10,1 | 26 ms | 21 ms |

Las mediciones finales se encuentran en las capturas `capturaRealOp9.png`, `capturaRealOp9_2.png` y `capturaRealOp9_3.png`.

### Decisión

Mantener Python en el backend y JavaScript en el frontend, siguiendo la aplicación proporcionada por el profesor.

Esta opción facilita la integración del modelo ONNX y permite reutilizar la estructura existente.

Mediante pequeños ajustes de configuración se ha alcanzado el objetivo de rendimiento en las tres capturas sin cambiar el lenguaje ni la arquitectura de la aplicación.

### Cuándo la cambiaría

Si el rendimiento fuera insuficiente después de optimizar el procesamiento, valoraría utilizar C++ en las operaciones más costosas.

## Registro 2. Cómo se ejecuta el modelo

### Contexto

El modelo debe integrarse en la operación 9 y ejecutarse utilizando CPU.

### Opciones

| Opción | Ventajas | Inconvenientes |
|---|---|---|
| PyTorch (.pt) | Integración directa con Ultralytics. | Mayor dependencia del entorno de entrenamiento. |
| ONNX Runtime | Portabilidad y ejecución independiente de PyTorch. | Requiere exportar el modelo. |
| ONNX en navegador | Procesamiento en el cliente. | Dependencia del dispositivo y navegador. |

### Mi medida

Se han comparado ambos formatos utilizando las mismas 30 imágenes de validación, resolución de 640 × 640 y ejecución en CPU.

| Característica | PyTorch | ONNX |
|---|---:|---:|
| Tamaño | 5,2 MiB | 9,4 MiB |
| Latencia mediana de inferencia | 32,74 ms | 19,75 ms |
| Tiempo total mediano | 35,53 ms | 24,99 ms |

Los resultados se encuentran en `03_experimentos.ipynb`, en el apartado de comparación de PyTorch y ONNX en CPU.

En las capturas de la primera optimización se obtuvieron entre 10,1 y 10,2 FPS y una latencia de inferencia de 21 ms.

### Decisión

Utilizar ONNX Runtime con CPU.

ONNX reduce la latencia de inferencia un 39,7 % y el tiempo total de procesamiento un 29,7 % respecto a PyTorch en el experimento realizado.

Aunque el fichero ocupa más espacio, ofrece un mejor rendimiento y permite ejecutar el detector sin depender de PyTorch en la operación 9.

Además, cumple los requisitos de exportación e integración establecidos en el proyecto.

### Cuándo la cambiaría

Si la aplicación necesitara procesar más imágenes por segundo, valoraría utilizar aceleración mediante GPU o ejecutar el modelo en el navegador.

## Registro 3. Plataforma de entrenamiento

### Contexto

El entrenamiento requiere una plataforma capaz de ejecutar YOLO utilizando aceleración por GPU.

### Opciones

| Opción | Ventajas | Inconvenientes |
|---|---|---|
| Equipo local | Control del entorno y disponibilidad. | Dependencia del hardware propio. |
| Google Colab | Acceso a GPU sin instalación local. | Límites de sesión y disponibilidad. |
| Servicios cloud | Recursos escalables. | Posible coste económico. |

### Mi medida

El entrenamiento definitivo se realizó mediante una NVIDIA GeForce RTX 5070 Laptop GPU.

El entrenamiento de 100 épocas con 600 imágenes de entrenamiento y 150 de validación duró aproximadamente 14 minutos.

La configuración y los resultados se encuentran en `01_entrenamiento.ipynb`.

### Decisión

Realizar el entrenamiento en local utilizando Visual Studio Code, un entorno virtual de Python y PyTorch con CUDA.

El equipo dispone de una GPU compatible y permite mantener el control sobre los archivos y las dependencias.

### Cuándo la cambiaría

Utilizaría Google Colab o servicios cloud si el dataset aumentara considerablemente o el equipo local no dispusiera de suficientes recursos.

## Registro 4. Entorno de modelado

### Contexto

Es necesario preparar las imágenes, entrenar el modelo, exportarlo y evaluar su funcionamiento.

### Opciones

| Herramienta | Uso |
|---|---|
| Open Images | Obtención de imágenes y anotaciones. |
| Python | Preparación y ampliación del dataset. |
| LabelImg | Anotación de fotografías propias. |
| Ultralytics | Entrenamiento y exportación. |
| ONNX Runtime | Inferencia del modelo. |
| Visual Studio Code | Desarrollo y ejecución de notebooks. |

### Mi medida

El modelo exportado presenta las siguientes características:

- Entrada: `[1, 3, 640, 640]`.
- Salida: `[1, 7, 8400]`.
- ONNX opset: 17.
- ONNX IR: 8.
- Tamaño aproximado: 9,4 MB.
- Latencia mediana en la evaluación offline: 14,5 ms.

Las características se comprobaron mediante `01_entrenamiento.ipynb` y `02_evaluacion.ipynb`.

### Decisión

Utilizar Ultralytics para entrenar y exportar el modelo, ONNX Runtime para la inferencia y Python para preparar el dataset.

Se utiliza LabelImg únicamente para las fotografías propias.

Estas herramientas permiten reutilizar los cuadernos del profesor y mantener la compatibilidad con la aplicación.

### Cuándo la cambiaría

Si fuera necesario utilizar otro formato de exportación, otra arquitectura o un sistema de anotación colaborativo.

## Registro 5. Modelo elegido

### Contexto

El modelo debe detectar móviles, ratones y auriculares, manteniendo un equilibrio entre precisión y velocidad.

### Opciones

| Opción | Ventajas | Inconvenientes |
|---|---|---|
| YOLO26n | Modelo ligero y adecuado para CPU. | Menor capacidad que modelos más grandes. |
| YOLO26s | Mayor capacidad de aprendizaje. | Mayor coste computacional. |
| YOLO26m | Mayor capacidad de representación. | Mayor tamaño y latencia potencial. |

### Mi medida

Se realizaron dos entrenamientos con YOLO26n.

| Característica | V1 | V2 |
|---|---:|---:|
| Imágenes de entrenamiento | 300 | 600 |
| Imágenes de validación | 75 | 150 |
| Épocas | 100 | 100 |
| Resolución | 640 | 640 |
| Errores sobre la prueba original | 22 | 11 |

También se probaron diferentes umbrales de confianza sobre el conjunto de validación mediante `03_experimentos.ipynb`.

Se mantuvo el umbral de confianza de 0,40 y el umbral NMS IoU de 0,45.

Posteriormente se corrigieron dos imágenes del conjunto de prueba por incumplir los criterios del dataset. No se modificó ni se volvió a entrenar el modelo.

Los resultados sobre el conjunto de prueba definitivo son:

| Clase | Precisión | Exhaustividad |
|---|---:|---:|
| Móvil | 93,33 % | 93,33 % |
| Ratón | 80 % | 80 % |
| Auriculares | 88,89 % | 80 % |

La latencia mediana en la evaluación offline es de 14,5 ms.

Tras optimizar la aplicación, las tres capturas registraron entre 10,1 y 10,2 FPS utilizando CPU.

### Decisión

Utilizar YOLO26n por su tamaño reducido y su velocidad de inferencia en CPU.

Se ha elegido una resolución de 640 × 640 para mantener los detalles de los objetos sin aumentar excesivamente el coste computacional.

Se han utilizado 100 épocas para permitir que el modelo aprenda las características de las tres clases.

El modelo cumple los objetivos de precisión y exhaustividad, y la aplicación alcanza el objetivo de FPS en las capturas realizadas.

La ampliación del dataset permitió mejorar los resultados sin aumentar el tamaño de la arquitectura.

### Cuándo la cambiaría

Si el modelo no cumpliera los objetivos en nuevas condiciones, ampliaría el dataset con imágenes representativas.

Si esto no fuera suficiente, valoraría utilizar YOLO26s, teniendo en cuenta el aumento de latencia y coste computacional.

### Evolución del rendimiento

| Configuración | TARGET_FPS | JPEG_QUALITY | Hilos ONNX | FPS observados |
|---|---:|---:|---:|---:|
| Inicial | 15 | 0,75 | Automático | 8,3-9,1 |
| Primera optimización | 30 | 0,65 | 4 | 10,1-10,2 |
| Segunda optimización | 30 | 0,60 | 6 | Aproximadamente 10 |
| Tercera optimización | 60 | 0,60 | 6 | 11,5-12 |

La segunda optimización no produjo una mejora apreciable.

Al revisar el frontend se observó que el envío de fotogramas
está limitado por un temporizador y por la variable isSending,
que impide enviar otro fotograma mientras se espera la respuesta.

Se aumentó TARGET_FPS de 30 a 60 para reducir el intervalo
entre intentos de captura de aproximadamente 33 a 17 ms.

Con esta configuración se observaron entre 11,5 y 12 FPS,
superando el objetivo de 10 FPS.

El modelo ONNX, la resolución de entrada y los umbrales
de confianza y NMS permanecen sin cambios.

Las capturas anteriores conservan sus mediciones originales.
Queda pendiente registrar la latencia y las mediciones
individuales por clase con la nueva configuración.
