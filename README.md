# PIA PRY1 - Stand tecnológico

## 1. Descripción del proyecto

Proyecto de detección de objetos mediante visión artificial para un stand tecnológico.

El sistema permite detectar tres tipos de objetos:

- Móviles.
- Ratones.
- Auriculares.

El proyecto está basado en la aplicación proporcionada por el profesor, incorporando un modelo YOLO entrenado para estas tres clases.

## 2. Puesta en marcha

### Requisitos

- Docker Desktop.
- Cámara web o archivo de vídeo.
- Modelo `stand.onnx` incluido en el proyecto.

Descargar el modelo general utilizado por la operación 3, si no está disponible:

```powershell
Invoke-WebRequest -Uri "https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo26n.pt" -OutFile "app/backend/assets/yolo26n.pt"
```

Desde la raíz del proyecto:

```powershell
cd app
docker compose -f docker-compose.lite.yml up --build -d
```

Acceder a la aplicación desde:

[http://localhost](http://localhost)

Para detener la aplicación:

```powershell
docker compose -f docker-compose.lite.yml down
```

## 3. Funcionamiento

La operación 9 permite detectar los objetos del stand utilizando el modelo personalizado.

El procesamiento de cada imagen consiste en:

1. Redimensionar la imagen mediante letterbox.
2. Preparar la entrada del modelo en formato NCHW.
3. Ejecutar la inferencia mediante ONNX Runtime.
4. Filtrar las detecciones por confianza.
5. Aplicar NMS para eliminar detecciones redundantes.
6. Recuperar las coordenadas originales.
7. Dibujar las cajas y etiquetas sobre la imagen.

## 4. Modelo y entrenamiento

| Parámetro                   | Valor                      |
| --------------------------- | -------------------------- |
| Modelo                      | YOLO26n                    |
| Resolución                  | 640 × 640                  |
| Épocas                      | 100                        |
| Semilla                     | 0                          |
| Entrenamiento               | 600 imágenes               |
| Validación                  | 150 imágenes               |
| Prueba independiente        | 30 imágenes                |
| GPU de entrenamiento        | NVIDIA RTX 5070 Laptop GPU |
| Formato de exportación      | ONNX                       |
| Opset                       | 17                         |
| Inferencia en la aplicación | CPU                        |

El entrenamiento se encuentra en `notebooks/01_entrenamiento.ipynb`.

La información sobre el dataset se encuentra en [docs/dataset.md](docs/dataset.md).

## 5. Parámetros y resultados

### Parámetros de detección

| Parámetro                | Valor |
| ------------------------ | ----- |
| Umbral de confianza      | 0.40  |
| IoU de NMS               | 0.45  |
| IoU mínimo de evaluación | 0.50  |

### Resultados sobre las 30 imágenes de prueba

| Clase       | Precisión | Exhaustividad |
| ----------- | --------: | ------------: |
| Móvil       |   88,24 % |       93,75 % |
| Ratón       |      80 % |          80 % |
| Auriculares |     100 % |          80 % |

Los objetivos establecidos son una precisión mínima del 80 % y una exhaustividad mínima del 75 % por clase.

El modelo cumple ambos objetivos en las tres clases.

La latencia mediana obtenida durante la evaluación es de 14,4 ms por imagen. Este valor corresponde a la evaluación del detector y no a los FPS reales de la aplicación.

El objetivo de rendimiento en la aplicación es de al menos 10 FPS.

La evaluación se encuentra en `notebooks/02_evaluacion.ipynb`.

## 6. Limitaciones y posibles mejoras

El modelo puede presentar dificultades cuando:

- Los objetos aparecen parcialmente visibles.
- Existen dispositivos con formas similares.
- Los objetos son demasiado pequeños.
- Aparecen varios objetos en escenas complejas.
- Los objetos presentan formas diferentes a las habituales.

La ampliación del dataset ha permitido reducir los errores de 22 a 11 sobre las mismas imágenes de prueba.

Documentación adicional:

- [Dataset](docs/dataset.md).
- [Registro de decisiones](docs/decisiones.md).
- [Análisis de errores](docs/fallos.md).

## 7. Créditos y uso de inteligencia artificial

El proyecto parte del ejemplo «La mesa de fruta» proporcionado por el profesor.

Las imágenes externas proceden de Open Images y tienen licencia CC BY 2.0.

Se ha utilizado ChatGPT como herramienta de apoyo para la adaptación del código, la resolución de errores y la preparación de la documentación.

Las pruebas, el entrenamiento y la ejecución de la aplicación se han realizado en el equipo local.
