# Análisis de errores

## Resultados generales

El modelo se ha evaluado sobre 30 imágenes de prueba independiente, utilizando un umbral de confianza de 0.40 y un IoU de NMS de 0.45.

Se han obtenido:

- 35 verdaderos positivos (VP).
- 5 falsos positivos (FP).
- 6 falsos negativos (FN).
- 11 errores distribuidos en 8 imágenes.

## Análisis de los fallos

| Imagen               | Error               | Posible causa                                                                         | Propuesta de mejora                                                                |
| -------------------- | ------------------- | ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| 25d9787f2ccde077.jpg | FN auriculares      | Auriculares intrauditivos con una forma diferente a los de diadema.                   | Revisar la definición de la clase y la variedad de ejemplos.                       |
| 2c9c2d81fff100a2.jpg | FP y FN ratón       | Ratón parcialmente visible y situado en segundo plano. Posible error de localización. | Añadir imágenes con objetos parcialmente visibles.                                 |
| 4692c20ea7b56a34.jpg | FP ratón            | Presencia de accesorios electrónicos que podrían generar confusión.                   | Incorporar ejemplos con accesorios similares.                                      |
| 700ae7809d70d38e.jpg | FP móvil            | Dos fotografías del mismo teléfono dentro de una captura de pantalla.                 | Revisar las anotaciones de objetos representados en pantallas.                     |
| 7408fef212a5d3bc.jpg | FP y FN ratón       | Imagen en blanco y negro con un ratón de tipo trackball parcialmente visible.         | Añadir diferentes tipos de ratones y condiciones de iluminación.                   |
| 99a5f2675d442461.jpg | FP móvil            | Presencia de una tableta y una PDA con características similares a un teléfono móvil. | Incorporar ejemplos negativos de dispositivos similares.                           |
| edede358fde9f04a.jpg | FN auriculares      | Posibles auriculares del piloto de tamaño muy reducido dentro de la cabina.           | Revisar la anotación e incorporar ejemplos de objetos pequeños.                    |
| prueba6.jpeg         | FN ratón y FN móvil | Escena con varios objetos, fondos diferentes y perspectiva inclinada.                 | Añadir imágenes de varios objetos simultáneamente en condiciones reales del stand. |

## Conclusión

La ampliación del dataset ha permitido reducir los errores de 22 a 11, lo que supone una reducción del 50 % sobre las mismas imágenes de prueba.

Aunque todavía existen errores relacionados con la variedad de objetos, su tamaño y las condiciones de la escena, el modelo cumple los objetivos de precisión y exhaustividad establecidos en el plan.

Como mejora futura, se podrían incorporar más imágenes representativas de las condiciones reales del stand y revisar las anotaciones ambiguas.
