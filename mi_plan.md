# Mi plan · Modest Luis · Dispositivos y accesorios tecnológicos

## 1. Calendario

| Paso | Fecha prevista | Hecho |
|---|---|---|
| 1. Prepara tu repositorio | 20/12 | [x] |
| 2. Fija tu stand y tu objetivo | 20/12 | [x] |
| 3. Reúne y anota tu dataset | 21/12 – 27/12 | [ ] |
| 4. Haz tu prueba aparte | 21/12 – 27/12 | [ ] |
| 5. Entrena y exporta tu modelo | 26/12 – 30/12 | [ ] |
| 6. Pon tu modelo en la app y pruébala | 28/12 – 02/01 | [ ] |
| 7. Evalúa sobre tu prueba aparte | 29/12 – 04/01 | [ ] |
| 8. Escribe tu README | 02/01 – 05/01 | [ ] |
| 9. Escribe docs/decisiones.md | 02/01 – 05/01 | [ ] |
| 10. Revisa y entrega (hasta el viernes 8/1) | 05/01 – 08/01 | [ ] |

## 2. Mi stand y mi objetivo

Clases: `movil`, `raton`, `auriculares`.

| Clase | Precisión mínima | Exhaustividad mínima |
|---|---|---|
| movil | 80 % | 75 % |
| raton | 80 % | 75 % |
| auriculares | 80 % | 75 % |

FPS mínimos en la app: 10.

Por qué estas cifras: prefiero evitar detecciones falsas, aunque algún objeto no se detecte, y mantener una visualización fluida.

## 3. Decisiones de mi stand

**a) Mis imágenes:** utilizaré al menos 120 imágenes de Open Images (CC BY 2.0, comprobando la licencia de cada imagen), repartidas entre entrenamiento y validación, con un mínimo de 40 cajas por clase. Aprovecharé las anotaciones disponibles, las convertiré a formato YOLO y revisaré las etiquetas.

**b) Mi prueba aparte:** reservaré 30 imágenes combinando Open Images y algunas fotografías propias, con diferentes fondos, posiciones e iluminación, representativas del stand. No reutilizaré imágenes de entrenamiento o validación ni imágenes casi idénticas.

**c) Dónde entrenaré:** en mi equipo, con una NVIDIA RTX 5070 Laptop GPU, utilizando CUDA para acelerar el entrenamiento sin depender de Colab.

**d) Con qué modelo empezaré:** YOLO26n por su tamaño reducido y velocidad de inferencia, con una resolución de 640 × 640 para conservar detalles y 100 épocas iniciales para permitir el aprendizaje del modelo. Exportaré a ONNX con opset 17.

**e) Mejoras opcionales:** comparar el rendimiento de los formatos .pt y .onnx, probar diferentes resoluciones y analizar las causas de los errores de detección, según el tiempo disponible.

## 4. Vídeo y/o defensa (en firme)

- Vídeo: sí.
- Defensa: no.
- Consentimiento para redes sociales: no.

## 5. Dudas para preguntar en clase

- Paso 4: ¿Se pueden combinar imágenes de un dataset abierto y fotografías propias para la prueba aparte?
