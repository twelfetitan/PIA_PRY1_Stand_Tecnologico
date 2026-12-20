# Dataset del stand tecnológico

## 1. Clases

| ID | Clase | Clase en Open Images |
|---|---|---|
| 0 | movil | Mobile phone |
| 1 | raton | Computer mouse |
| 2 | auriculares | Headphones |

## 2. Origen de las imágenes

Las imágenes proceden de Open Images, con licencia CC BY 2.0. También se han realizado seis fotografías propias para la prueba independiente.

Los créditos de las imágenes descargadas se encuentran en `data/CREDITOS.csv`.

## 3. Distribución del dataset

| Conjunto | Imágenes |
|---|---:|
| Entrenamiento | 600 |
| Validación | 150 |
| Prueba independiente | 30 |
| Total | 780 |

La prueba independiente contiene 24 imágenes de Open Images y 6 fotografías propias.

## 4. Anotaciones

Las anotaciones utilizan el formato YOLO, con las coordenadas normalizadas de las cajas delimitadoras.

Número de cajas de entrenamiento y validación:

| Clase | Cajas |
|---|---:|
| movil | 324 |
| raton | 293 |
| auriculares | 283 |
| Total | 900 |

Las anotaciones de Open Images se han convertido automáticamente al formato YOLO. Las fotografías propias se han anotado manualmente mediante LabelImg.

## 5. Preparación y filtrado

Para preparar el dataset se ha adaptado el script del ejemplo del profesor.

Se han aplicado los siguientes filtros:

- Exclusión de imágenes con anotaciones de personas.
- Exclusión de objetos anotados como grupos o dibujos.
- Máximo de 15 cajas de las clases seleccionadas por imagen.
- Licencia CC BY 2.0.
- Redimensionado de las imágenes a un máximo de 640 píxeles por lado.
- Separación de imágenes entre entrenamiento, validación y prueba mediante sus identificadores.

Se ha realizado una revisión visual parcial de las imágenes seleccionadas.

## 6. Ampliación del dataset

Inicialmente se utilizaron 300 imágenes de entrenamiento y 75 de validación.

Tras evaluar el primer modelo, se decidió duplicar ambos conjuntos mediante el script `ampliar_dataset.py`, conservando las imágenes anteriores y evitando repetir sus identificadores.

Las 30 imágenes de prueba se mantuvieron sin cambios para comparar los resultados de ambos modelos.

## 7. Estructura

```text
data/
├── train/
│   ├── images/
│   └── labels/
├── val/
│   ├── images/
│   └── labels/
├── prueba/
│   ├── images/
│   └── labels/
├── CREDITOS.csv
└── data.yaml
```

## 8. Referencias

- Open Images: https://storage.googleapis.com/openimages/web/index.html
- Licencia CC BY 2.0: https://creativecommons.org/licenses/by/2.0/
- Ejemplo del profesor: La mesa de fruta.
