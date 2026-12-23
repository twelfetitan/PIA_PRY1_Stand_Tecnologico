# Análisis de errores

## 1. Resultados de la evaluación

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

## 2. Análisis de imágenes con errores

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

## 3. Resumen de errores

- Verdaderos positivos: 34.
- Falsos positivos: 5.
- Falsos negativos: 6.
- Errores totales: 11.
- Imágenes con errores: 7 de 30.
- Latencia mediana en la evaluación offline: 14,5 ms.

## 4. Evolución del modelo

Sobre el conjunto de prueba original, el primer modelo obtuvo 22 errores y el segundo modelo obtuvo 11 errores.

La ampliación del dataset de entrenamiento permitió reducir los errores un 50 %.

Posteriormente se sustituyeron dos imágenes de prueba que no cumplían adecuadamente los criterios del dataset. El modelo definitivo no se modificó y obtuvo 11 errores sobre el conjunto corregido.

## 5. Rendimiento de la aplicación

| Objeto | FPS iniciales | FPS finales | Latencia final |
|---|---:|---:|---:|
| Móvil | 8,9 | 10,2 | 21 ms |
| Ratón | 9,1 | 10,1 | 21 ms |
| Auriculares | 8,3 | 10,1 | 21 ms |

Para mejorar el rendimiento se aumentó TARGET_FPS de 15 a 30, se redujo JPEG_QUALITY de 0,75 a 0,65 y se configuraron cuatro hilos para el paralelismo interno de ONNX Runtime.

No se modificó ni se volvió a entrenar el modelo.

## 6. Conclusiones

El modelo cumple los objetivos de precisión y exhaustividad en las tres clases.

Los principales errores se producen con objetos parcialmente visibles, dispositivos similares, fondos complejos y escenas con varios objetos.

La latencia mediana del modelo en la evaluación offline es de 14,5 ms.

Tras las optimizaciones realizadas, la aplicación registra entre 10,1 y 10,2 FPS en las tres capturas, alcanzando el objetivo de rendimiento establecido.

Estos resultados corresponden a las condiciones de las pruebas realizadas y pueden variar en otros equipos o situaciones.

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
