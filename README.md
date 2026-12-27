# Stand tecnológico · detector del stand

## 1. Qué es

Aplicación de visión artificial capaz de detectar tres tipos de dispositivos y accesorios tecnológicos:

- Móviles.
- Ratones.
- Auriculares.

El detector se integra en la operación 9 de la aplicación proporcionada por el profesor.

### Objetivos y resultados

| Clase | Precisión objetivo | Precisión obtenida | Exhaustividad objetivo | Exhaustividad obtenida |
|---|---:|---:|---:|---:|
| Móvil | 80 % | 93,33 % | 75 % | 93,33 % |
| Ratón | 80 % | 80 % | 75 % | 80 % |
| Auriculares | 80 % | 88,89 % | 75 % | 80 % |

| Rendimiento | Objetivo | Resultado |
|---|---:|---:|
| FPS en CPU | 10 FPS | 11,5-12 FPS observados |

La latencia mediana registrada en la evaluación offline anterior fue de 14,5 ms.

Se cumplen los objetivos de precisión y exhaustividad, así como el objetivo de FPS en las tres capturas realizadas.

## 2. Cómo se arranca

### Requisitos

- Docker y Docker Compose.
- Conexión a Internet durante la primera instalación.
- Puertos 80 y 8000 disponibles.

Clonar el repositorio:

```bash
git clone https://github.com/twelfetitan/PIA_PRY1_Stand_Tecnologico.git
cd PIA_PRY1_Stand_Tecnologico
```

Descargar el modelo general utilizado por la operación 3:

```bash
curl -L -o app/backend/assets/yolo26n.pt https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26n.pt
```

Arrancar la aplicación:

```bash
cd app
docker compose -f docker-compose.lite.yml up --build -d
```

Comprobar el estado del backend:

```bash
curl http://localhost:8000/health
```

Abrir en el navegador:

http://localhost

Para detener la aplicación:

```bash
docker compose -f docker-compose.lite.yml down
```

## 3. La operación

La operación 9 permite detectar los objetos del stand utilizando la cámara o un fichero de vídeo.

Para activarla, seleccionar la operación correspondiente al stand o pulsar la tecla 9.

El procesamiento realizado es:

1. Captura de la imagen.
2. Redimensionamiento mediante letterbox.
3. Normalización y conversión al formato NCHW.
4. Inferencia mediante ONNX Runtime.
5. Filtrado por confianza.
6. Aplicación de NMS.
7. Conversión de las coordenadas al tamaño original.
8. Representación de las cajas, clases y confianza.

### Capturas de funcionamiento

| Objeto | Confianza | FPS | Latencia de inferencia |
|---|---:|---:|---:|
| Móvil | 88 % | 10,2 | 21 ms |
| Ratón | 81 % | 10,1 | 21 ms |
| Auriculares | 66 % | 10,1 | 21 ms |

![Detección de móvil](capturaRealOp9.png)

![Detección de ratón](capturaRealOp9_2.png)

![Detección de auriculares](capturaRealOp9_3.png)

## 4. El modelo

Se utiliza un modelo YOLO26n entrenado específicamente para el stand tecnológico.

| Característica | Valor |
|---|---|
| Arquitectura | YOLO26n |
| Formato | ONNX |
| Opset | 17 |
| IR | 8 |
| Entrada | `[1, 3, 640, 640]` |
| Salida | `[1, 7, 8400]` |
| Tamaño aproximado | 9,4 MB |
| Épocas | 100 |
| Imágenes de entrenamiento | 600 |
| Imágenes de validación | 150 |
| Imágenes de prueba | 30 |

### Clases

| ID | Clase |
|---|---|
| 0 | movil |
| 1 | raton |
| 2 | auriculares |

El entrenamiento se realizó en local utilizando una NVIDIA GeForce RTX 5070 Laptop GPU.

La inferencia en la aplicación se realiza mediante ONNX Runtime con CPU.

### Versiones utilizadas

- Python 3.12.
- Ultralytics 8.4.236.
- ONNX 1.23.2.
- ONNX Runtime 1.17.0 en Docker.

### Entrenamiento y evaluación

- [Entrenamiento](notebooks/01_entrenamiento.ipynb).
- [Evaluación](notebooks/02_evaluacion.ipynb).
- [Experimentos](notebooks/03_experimentos.ipynb).
- [Documentación del dataset](docs/dataset.md).
- [Créditos de las imágenes](data/CREDITOS.csv).
- [Análisis de errores](docs/fallos.md).
- [Registro de decisiones](docs/decisiones.md).
- [Pruebas automatizadas](docs/pruebas.md).

### Pruebas del software

Desde la raíz del repositorio, con el entorno Python del proyecto activado:

```powershell
python -m unittest discover -s tests -v
```

Las pruebas comprueban el preprocesamiento, el posprocesamiento y la inferencia real con ONNX Runtime. También se ejecutan mediante GitHub Actions con las dependencias CPU del perfil LITE. No sustituyen la evaluación de precisión, exhaustividad ni FPS.

## 5. Parámetros

| Parámetro | Valor |
|---|---:|
| Resolución de entrada | 640 × 640 |
| STAND_CONF | 0,40 |
| STAND_IOU | 0,45 |
| TARGET_FPS | 60 |
| JPEG_QUALITY | 0,60 |
| intra_op_num_threads | 6 |

`STAND_CONF` establece el umbral de confianza de las detecciones.

`STAND_IOU` establece el umbral utilizado durante la supresión de detecciones superpuestas mediante NMS.

`TARGET_FPS` establece la frecuencia objetivo de los intentos de captura del frontend.

`JPEG_QUALITY` establece la calidad JPEG de los fotogramas enviados al servidor.

`intra_op_num_threads` establece el número de hilos utilizados para el paralelismo interno de las operaciones de ONNX Runtime.

### Optimización del rendimiento

Inicialmente, la aplicación obtenía entre 8,3 y 9,1 FPS.

Se aumentó la frecuencia objetivo de captura de 15 a 30 FPS, se redujo la calidad JPEG de 0,75 a 0,65 y se configuraron cuatro hilos para el paralelismo interno de ONNX Runtime.

Tras estos cambios, las tres capturas registraron entre 10,1 y 10,2 FPS, sin modificar el modelo entrenado.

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

## 6. Limitaciones

El modelo puede presentar errores en las siguientes situaciones:

- Objetos parcialmente visibles.
- Fondos complejos.
- Dispositivos electrónicos similares.
- Perspectivas poco habituales.
- Presencia de varios objetos simultáneamente.
- Tipos de auriculares poco representados en el entrenamiento.

En la evaluación definitiva se obtuvieron 34 verdaderos positivos, 5 falsos positivos y 6 falsos negativos.

El total es de 11 errores distribuidos en 7 de las 30 imágenes de prueba.

La latencia mediana del modelo en la evaluación offline fue de 14,5 ms. En las capturas de la aplicación se registraron 21 ms de inferencia y entre 10,1 y 10,2 FPS.

El rendimiento puede variar según el equipo, la cámara, la iluminación y la carga del sistema. Las capturas representan mediciones puntuales y no una prueba prolongada.

## 7. Uso de IA

Se ha utilizado ChatGPT como herramienta de apoyo durante el desarrollo del proyecto, principalmente para:

- Adaptar los scripts de preparación del dataset.
- Resolver errores de configuración y ejecución.
- Interpretar los resultados del entrenamiento y la evaluación.
- Optimizar el rendimiento de la aplicación.
- Preparar y revisar la documentación.
- Diseñar y documentar las pruebas automatizadas.

La aplicación y los cuadernos se basan en el ejemplo proporcionado por el profesor y se han adaptado al stand tecnológico.

El entrenamiento, las pruebas y la integración del modelo se han realizado en el equipo local.

<!-- PIA_VIDEO_INICIO -->
Para la elaboración del vídeo también se ha utilizado ChatGPT como apoyo en la
revisión del guion y la automatización del montaje, junto con voz sintética.
La demostración utiliza la aplicación real y un fichero de vídeo con fotografías
de prueba. Véase [Creación del vídeo](docs/creacion_video.md).
<!-- PIA_VIDEO_FIN -->
