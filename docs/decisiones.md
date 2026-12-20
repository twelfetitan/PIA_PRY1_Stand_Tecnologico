# Registro de decisiones

## 1. Selección y preparación del dataset

**Decisión:** utilizar Open Images como fuente principal de imágenes para las clases movil, raton y auriculares.

**Motivo:** permite obtener imágenes variadas con anotaciones existentes y licencia CC BY 2.0.

**Resultado:** 600 imágenes de entrenamiento, 150 de validación y 900 cajas anotadas entre ambos conjuntos.

## 2. Prueba independiente

**Decisión:** utilizar 24 imágenes de Open Images y 6 fotografías propias.

**Motivo:** evaluar el modelo tanto con imágenes externas como en condiciones reales del stand.

**Resultado:** 30 imágenes de prueba que no se han utilizado para entrenar el modelo.

## 3. Entorno de entrenamiento

**Decisión:** realizar el entrenamiento en local utilizando una NVIDIA RTX 5070 Laptop GPU.

**Motivo:** disponer de aceleración mediante CUDA y evitar las limitaciones de tiempo de Google Colab.

Se ha utilizado Python, un entorno virtual y Visual Studio Code. La aplicación ejecuta el modelo ONNX mediante ONNX Runtime en CPU.

## 4. Exportación e integración

**Decisión:** exportar el modelo entrenado al formato ONNX con opset 17.

**Motivo:** mantener la compatibilidad con la aplicación proporcionada por el profesor y realizar inferencias sin depender de PyTorch en el detector personalizado.

El modelo se encuentra en `app/backend/assets/stand.onnx` y se utiliza en la operación 9.

## 5. Entrenamiento y mejora del modelo

Se ha utilizado YOLO26n con los siguientes parámetros:

- Resolución: 640 × 640.
- Épocas: 100.
- Semilla: 0.

El primer entrenamiento utilizó 300 imágenes de entrenamiento y 75 de validación. Los resultados no alcanzaron todos los objetivos establecidos.

Se realizaron experimentos con diferentes umbrales de confianza: 0.40, 0.35, 0.30 y 0.25. Reducir el umbral no solucionó suficientemente los problemas de detección.

Por este motivo, se decidió duplicar el conjunto de entrenamiento y validación, manteniendo las 30 imágenes de prueba originales.

### Comparación de resultados

| Métrica | Primer modelo | Segundo modelo |
|---|---:|---:|
| Precisión móvil | 91,67 % | 88,24 % |
| Exhaustividad móvil | 68,75 % | 93,75 % |
| Precisión ratón | 71,43 % | 80 % |
| Exhaustividad ratón | 66,67 % | 80 % |
| Precisión auriculares | 100 % | 100 % |
| Exhaustividad auriculares | 30 % | 80 % |
| Errores totales | 22 | 11 |

Se ha seleccionado el segundo modelo, manteniendo un umbral de confianza de 0.40 y un IoU de NMS de 0.45.

El modelo definitivo cumple los objetivos de precisión y exhaustividad sin necesidad de modificar los porcentajes establecidos en el plan.

La comparación se ha realizado sobre las mismas 30 imágenes de prueba, por lo que este conjunto ya había sido evaluado anteriormente.