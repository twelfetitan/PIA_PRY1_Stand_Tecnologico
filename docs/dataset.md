# Dataset del stand tecnológico

## 1. Clases

| ID | Clase | Clase en Open Images |
|---|---|---|
| 0 | movil | Mobile phone |
| 1 | raton | Computer mouse |
| 2 | auriculares | Headphones |

## 2. Procedencia de las imágenes

Las imágenes proceden de Open Images V7, con licencia CC BY 2.0.

La información sobre la autoría, procedencia y licencia de cada imagen se encuentra en `data/CREDITOS.csv`.

También se han incorporado seis fotografías propias, desde `prueba1.jpeg` hasta `prueba6.jpeg`, realizadas por mí y anotadas manualmente mediante LabelImg. Estas fotografías pertenecen exclusivamente al conjunto de prueba.

## 3. Distribución del dataset

| Conjunto | Imágenes |
|---|---:|
| Entrenamiento | 600 |
| Validación | 150 |
| Prueba | 30 |
| Total | 780 |

El conjunto de prueba contiene 24 imágenes de Open Images y 6 fotografías propias.

### Anotaciones de entrenamiento y validación

| Clase | Cajas |
|---|---:|
| Móvil | 324 |
| Ratón | 293 |
| Auriculares | 283 |
| Total | 900 |

## 4. Formato de las anotaciones

Las anotaciones utilizan el formato YOLO:

Las coordenadas están normalizadas entre 0 y 1.

Las etiquetas de Open Images se han convertido automáticamente mediante Python. Las fotografías propias se han anotado utilizando LabelImg.

## 5. Selección de imágenes

Para preparar el dataset se aplicaron los siguientes criterios:

- Exclusión de imágenes con personas anotadas.
- Exclusión de objetos anotados como grupos o representaciones.
- Máximo de 15 cajas por imagen.
- Licencia CC BY 2.0.
- Redimensionamiento a un máximo de 640 píxeles por lado.
- Separación de los identificadores de entrenamiento, validación y prueba.

Se realizó una revisión visual parcial de las imágenes seleccionadas.

## 6. Ampliación del dataset

Inicialmente se utilizaron 300 imágenes de entrenamiento y 75 de validación.

Tras evaluar el primer modelo, se decidió ampliar el dataset hasta 600 imágenes de entrenamiento y 150 de validación mediante `ampliar_dataset.py`.

La ampliación permitió mejorar los resultados del modelo, especialmente en la clase auriculares.

## 7. Revisión del conjunto de prueba

Durante la revisión se identificaron dos imágenes que no cumplían adecuadamente las condiciones del stand.

| Imagen original | Motivo | Imagen sustituta |
|---|---|---|
| `700ae7809d70d38e.jpg` | Captura de pantalla | `6df2808575da8d2e.jpg` |
| `edede358fde9f04a.jpg` | Presencia de una persona | `aefbe8e355b22942.jpg` |

Las nuevas imágenes proceden de Open Images y fueron seleccionadas mediante revisión visual, sin consultar sus predicciones.

Se actualizaron las etiquetas YOLO y el fichero `CREDITOS.csv`.

Se mantienen las 30 imágenes de prueba y no se modificaron los conjuntos de entrenamiento y validación ni el modelo entrenado.

Los resultados anteriores se conservaron para documentar la evolución del proyecto.

## 8. Estructura

```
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

## 9. Referencias

- Open Images: https://storage.googleapis.com/openimages/web/index.html
- Licencia: https://creativecommons.org/licenses/by/2.0/
- LabelImg: https://github.com/HumanSignal/labelImg

## 10. Comprobación final del dataset

Se realizó una comprobación automática de integridad del dataset.

| Comprobacion | Resultado |
|---|---:|
| Imágenes | 780 |
| Ficheros de etiquetas | 780 |
| Imágenes corruptas detectadas | 0 |
| Etiquetas incorrectas detectadas | 0 |
| Grupos de archivos identicos | 0 |
| Identificadores compartidos entre conjuntos | 0 |
| Registros de creditos | 774 |
| Creditos duplicados | 0 |
| Incidencias detectadas | 0 |

### Distribución de las cajas

| Clase | Train | Val | Prueba |
|---|---:|---:|---:|
| Móvil | 258 | 66 | 15 |
| Ratón | 231 | 62 | 15 |
| Auriculares | 221 | 62 | 10 |
| Total | 710 | 190 | 40 |

Todas las imágenes disponen de sus etiquetas correspondientes.
Los registros de creditos coinciden con las imágenes de Open Images
y contienen la licencia CC BY 2.0.
