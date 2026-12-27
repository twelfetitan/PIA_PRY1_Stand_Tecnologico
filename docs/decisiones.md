# Registro de decisiones

## Registro 1. Lenguaje de la aplicación

### Contexto

La aplicación recibe fotogramas desde el navegador, los envía al servidor para procesarlos y devuelve las imágenes con las detecciones realizadas.

El objetivo es mantener una velocidad mínima de 10 FPS utilizando CPU.

### Opciones

| Característica | Python | C++ | JavaScript |
|---|---|---|---|
| Procesamiento de imágenes | OpenCV y NumPy | OpenCV nativo | Canvas y Web APIs |
| Inteligencia artificial | ONNX Runtime y Ultralytics | ONNX Runtime C++ | ONNX Runtime Web |
| Rendimiento | Alto al utilizar bibliotecas nativas | Alto, con mayor control de recursos | Dependiente del entorno de ejecución |
| Servidor web | FastAPI | Requiere implementar o integrar un servidor | Node.js |
| Interfaz web | Requiere JavaScript | Requiere JavaScript | Ejecución directa en el navegador |
| Despliegue | Docker y dependencias Python | Compilación y bibliotecas nativas | Navegador o Node.js |
| Complejidad | Baja | Alta | Baja en frontend |

### Mi medida

Se utilizó la herramienta `app/backend/tools/medir_tiempos.py` para medir la latencia del detector fuera de la aplicación.

Las pruebas se realizaron en CPU, utilizando seis hilos de ONNX Runtime y tres pasadas sobre cada conjunto de imágenes.

| Fase | Validación (150 imágenes) | Prueba (30 imágenes) |
|---|---:|---:|
| session.run() | 15,3 ms | 15,5 ms |
| detectar() | 17,6 ms | 17,9 ms |
| Diferencia detectar() - session.run() | 2,3 ms | 2,4 ms |
| process() | 18,7 ms | 19,5 ms |

En el conjunto de prueba, la diferencia entre detectar() y session.run() representa aproximadamente el 13 % del tiempo de detección.

Esta diferencia incluye el preprocesamiento y el posprocesamiento, realizados mediante Python, NumPy y OpenCV. Se trata de una estimación obtenida restando las medianas.

La mayor parte del tiempo de detección corresponde a la inferencia del modelo, no al código que organiza el procesamiento.

### Decisión

Mantener Python en el backend y JavaScript en el frontend, siguiendo la arquitectura de la aplicación proporcionada por el profesor.

Las principales razones son:

- Python permite integrar OpenCV y ONNX Runtime de forma sencilla.
- JavaScript permite acceder a la cámara y mostrar los resultados directamente en el navegador.
- Gran parte del procesamiento se ejecuta mediante bibliotecas nativas optimizadas.
- Se puede reutilizar la estructura existente sin aumentar la complejidad del proyecto.

La característica más importante para este stand es el rendimiento en tiempo real, ya que el usuario debe recibir una respuesta rápida al mostrar un objeto.

### Cuándo la cambiaría

Si el procesamiento de imágenes y el posprocesamiento se convirtieran en el principal cuello de botella, valoraría implementar esas operaciones mediante C++.

Actualmente, la diferencia entre detectar() y session.run() es de solamente 2,4 ms. Incluso eliminando hipotéticamente toda esa diferencia, el margen de mejora sería limitado.

Por tanto, antes de cambiar de lenguaje, resulta más razonable optimizar la inferencia y la comunicación entre el navegador y el servidor.

## Registro 2. Cómo se ejecuta el modelo

### Contexto

El modelo se entrena mediante YOLO26n y debe ejecutarse en la operación 9 de la aplicación utilizando CPU.

### Opciones

| Característica | PyTorch (.pt) | ONNX Runtime | ONNX en navegador |
|---|---|---|---|
| Formato | .pt | .onnx | .onnx |
| Dependencias | PyTorch y Ultralytics | ONNX Runtime, NumPy y OpenCV | ONNX Runtime Web |
| Tamaño del modelo propio | 5,2 MiB | 9,4 MiB | 9,4 MiB si se utiliza el mismo fichero |
| Lugar de ejecución | Servidor | Servidor | Dispositivo del usuario |
| Lenguaje | Python | Python o C++ | JavaScript |
| Entrenamiento | Sí | No en el entorno de inferencia utilizado | No en la implementación planteada |
| Limitaciones | Dependencias del entrenamiento | Requiere exportación compatible | Compatibilidad y rendimiento del navegador |

### Mi medida

Se realizaron dos comparaciones entre PyTorch y ONNX.

La primera se encuentra en `notebooks/03_experimentos.ipynb`, utilizando 30 imágenes de validación, resolución de 640 y ejecución en CPU.

| Característica | PyTorch | ONNX |
|---|---:|---:|
| Tamaño | 5,2 MiB | 9,4 MiB |
| Latencia mediana de inferencia | 32,74 ms | 19,75 ms |
| Tiempo total mediano | 35,53 ms | 24,99 ms |

En este experimento, ONNX redujo la latencia de inferencia un 39,7 % y el tiempo total de procesamiento un 29,7 %.

Posteriormente, se utilizó `medir_tiempos.py` para comparar el procesador de la aplicación con PyTorch mediante Ultralytics.

Se utilizaron las mismas 30 imágenes de prueba, tres pasadas, CPU y una resolución de 640.

| Característica | PyTorch con Ultralytics | Procesador ONNX |
|---|---:|---:|
| Detección completa | 23,8 ms | 17,9 ms |
| Tamaño del modelo | 5,2 MiB | 9,4 MiB |

La implementación ONNX presenta una latencia de detección un 24,8 % inferior.

La comparación mide las dos implementaciones completas de detección, incluyendo el preprocesamiento y el posprocesamiento. No es una comparación aislada de los motores de inferencia.

Ambas utilizan el mismo umbral de confianza, aunque no se han igualado explícitamente todas las opciones internas de posprocesamiento de Ultralytics.

No se ha medido la ejecución en el navegador.

### Decisión

Utilizar PyTorch y Ultralytics para entrenar el modelo y ONNX Runtime para desplegarlo en la aplicación.

PyTorch facilita el entrenamiento, la actualización de los pesos y el uso de CUDA.

ONNX Runtime permite ejecutar el modelo entrenado sin importar PyTorch ni Ultralytics en el procesador de la operación 9.

Aunque el fichero ONNX es más grande, las mediciones muestran una menor latencia en nuestro equipo.

Las otras operaciones de la aplicación pueden seguir utilizando sus dependencias originales.

### Cuándo la cambiaría

Si fuera necesario aumentar considerablemente el número de fotogramas procesados, valoraría utilizar aceleración mediante GPU.

También consideraría ejecutar el modelo directamente en el navegador si fuera necesario eliminar el envío de fotogramas al servidor.

Antes de realizar cualquiera de estos cambios, comprobaría la compatibilidad, la latencia y la velocidad real de la aplicación.

## Registro 3. Plataforma de entrenamiento

### Contexto

El modelo definitivo se ha entrenado utilizando 600 imágenes de entrenamiento, 150 de validación, 100 épocas y una resolución de 640 × 640.

### Opciones

| Característica | Equipo local | Google Colab | Servicio cloud con GPU |
|---|---|---|---|
| Hardware | GPU propia | GPU remota según disponibilidad | GPU seleccionable |
| Coste | Electricidad y hardware propio | Modalidad gratuita o planes de pago | Pago por uso |
| Disponibilidad | Depende del equipo | Límites de sesión y recursos | Depende del servicio contratado |
| Dependencias | Instalación y configuración local | Entorno remoto | Configuración de la instancia |
| Datos | Procesamiento local | Dataset y cuadernos enviados al entorno remoto | Dataset y cuadernos enviados al proveedor |
| Control | Alto | Limitado por la plataforma | Alto según el servicio |

### Mi medida

El entrenamiento definitivo se realizó en un equipo con una NVIDIA GeForce RTX 5070 Laptop GPU.

| Parámetro | Valor |
|---|---|
| Imágenes de entrenamiento | 600 |
| Imágenes de validación | 150 |
| Épocas | 100 |
| Resolución | 640 × 640 |
| Aceleración | CUDA |
| Tiempo de entrenamiento | 0,242 horas |
| Equivalencia | 14,52 minutos |

El tiempo de entrenamiento se encuentra en la salida de `notebooks/01_entrenamiento.ipynb`.

Durante la preparación del entorno fue necesario configurar el intérprete de Python, instalar las dependencias compatibles con CUDA y comprobar la disponibilidad de la GPU mediante PyTorch.

No fue necesario utilizar una plataforma remota para completar el entrenamiento.

Las imágenes y las anotaciones se procesaron localmente. Esto evita tener que subir el dataset a un servicio de entrenamiento externo, aunque posteriormente los archivos de entrega se publican en el repositorio.

### Decisión

Entrenar en local utilizando Visual Studio Code, Jupyter, un entorno virtual de Python y PyTorch con CUDA.

El equipo dispone de una GPU adecuada y permite completar el entrenamiento en un tiempo reducido, sin contratar recursos adicionales ni depender de los límites de sesión de Colab.

### Cuándo la cambiaría

Si se duplicara el número de épocas, el tiempo de entrenamiento podría aproximarse a 29 minutos, suponiendo que las demás condiciones permanecieran constantes.

Este tiempo seguiría siendo asumible en mi equipo.

Valoraría utilizar Colab o un servicio cloud si necesitara realizar numerosos entrenamientos consecutivos, utilizar un modelo que superara la memoria disponible de mi GPU o reducir considerablemente los tiempos de experimentación.

## Registro 4. Entorno de modelado

### Contexto

El flujo del proyecto comienza con la obtención de imágenes y anotaciones, continúa con el entrenamiento y la exportación del modelo y termina con su integración y evaluación en la aplicación.

### Opciones

| Herramienta | Función | Formato de entrada y salida |
|---|---|---|
| Open Images V7 | Obtención de imágenes y anotaciones | JPEG y CSV |
| Python | Preparación y ampliación del dataset | CSV a etiquetas YOLO TXT |
| LabelImg | Anotación de fotografías propias | JPEG a etiquetas YOLO TXT |
| Ultralytics | Entrenamiento del modelo | Dataset YOLO a best.pt |
| PyTorch | Ejecución y entrenamiento de la red neuronal | Tensores y pesos .pt |
| CUDA | Aceleración del entrenamiento | Operaciones de PyTorch en GPU |
| ONNX | Formato de intercambio del modelo | .pt a .onnx mediante exportación |
| ONNX Runtime | Inferencia del modelo exportado | Tensor de entrada a predicciones |
| OpenCV y NumPy | Preprocesamiento y posprocesamiento | Fotogramas, tensores y cajas |
| Jupyter y VS Code | Desarrollo y experimentación | Cuadernos .ipynb |
| Docker | Despliegue de la aplicación | Imágenes y contenedores |
| JavaScript | Captura y visualización | Fotogramas del navegador |

### Mi medida

Versiones comprobadas en el entorno local:

| Herramienta | Versión |
|---|---|
| Python | 3.12.10 |
| PyTorch | 2.11.0+cu128 |
| Ultralytics | 8.4.236 |
| ONNX | 1.23.2 |
| ONNX Runtime | 1.32.0 |
| OpenCV | 4.11.0 |

El perfil Docker Lite utiliza ONNX Runtime 1.17.0, según `app/backend/requirements.lite.txt`.

Características comprobadas del modelo exportado:

| Característica | Valor |
|---|---|
| Modelo | YOLO26n |
| Formato | ONNX |
| Tamaño | 9,4 MiB |
| IR | 8 |
| Opset | 17 |
| Entrada | [1, 3, 640, 640] |
| Salida | [1, 7, 8400] |
| Clases | movil, raton, auriculares |
| Proveedor de ejecución | CPUExecutionProvider |

La entrada contiene un batch de una imagen, tres canales de color y una resolución de 640 × 640.

La salida contiene 8400 candidatas con siete valores: cuatro coordenadas y tres puntuaciones de clase.

El procesador obtiene la resolución y los nombres de las clases directamente del modelo ONNX.

La compatibilidad entre el modelo exportado y el entorno de ejecución se ha comprobado ejecutando la operación 9 en Docker.

Durante la anotación de las fotografías propias también aparecieron errores de compatibilidad entre LabelImg y PyQt relacionados con argumentos de tipo float en funciones que esperaban valores enteros.

Fue necesario corregir estos problemas para completar las anotaciones.

### Decisión

Utilizar Ultralytics y PyTorch para entrenar, ONNX como formato de intercambio y ONNX Runtime para realizar la inferencia.

Se mantiene el opset 17 para conservar la compatibilidad con el entorno de ejecución de la aplicación.

### Cuándo la cambiaría

Si se actualizara ONNX Runtime o cambiara el formato de exportación, volvería a comprobar el IR, el opset, las dimensiones de entrada y salida y los metadatos.

También repetiría las pruebas de funcionamiento y las mediciones de latencia.

## Registro 5. Modelo elegido

### Contexto

El stand detecta tres clases de objetos: móviles, ratones y auriculares.

Los objetivos establecidos previamente en `mi_plan.md` son:

- Precisión mínima por clase: 80 %.
- Exhaustividad mínima por clase: 75 %.
- Velocidad mínima de la aplicación: 10 FPS.

Se prioriza evitar detecciones falsas, manteniendo una respuesta fluida.

### Opciones

| Alternativa | Ventaja | Inconveniente |
|---|---|---|
| YOLO26n | Modelo ligero y adecuado para CPU | Menor capacidad que modelos más grandes |
| YOLO26s | Mayor capacidad de aprendizaje | Mayor coste computacional |
| YOLO26m | Mayor capacidad de representación | Mayor tamaño y posible aumento de latencia |
| Entrada de 416 × 416 | Menor cantidad de píxeles que procesar | Menor detalle en objetos pequeños |
| Entrada de 640 × 640 | Mayor detalle de los objetos | Mayor coste computacional |
| Menos épocas | Entrenamiento más rápido | Posible aprendizaje insuficiente |
| Más épocas | Posibilidad de seguir mejorando | Mayor tiempo y riesgo de sobreajuste |

### Mi medida

#### Distribución del dataset

| Clase | Imágenes train | Cajas train | Imágenes val | Cajas val |
|---|---:|---:|---:|---:|
| Móvil | 204 | 258 | 52 | 66 |
| Ratón | 201 | 231 | 50 | 62 |
| Auriculares | 201 | 221 | 50 | 62 |

El conjunto contiene 600 imágenes de entrenamiento y 150 de validación, con un total de 900 cajas anotadas.

Una imagen puede contener objetos de varias clases, por lo que la suma de imágenes por clase puede superar el número total de imágenes.

#### Tamaño de los objetos

Se ha calculado el lado corto de las cajas anotadas después de aplicar la escala correspondiente al letterbox.

La comparación permite estimar cuántos píxeles ocuparían los objetos utilizando diferentes resoluciones de entrada.

Resultados sobre las imágenes de entrenamiento:

| Clase | Mediana a 640 | P10 a 640 | Mediana a 416 | P10 a 416 |
|---|---:|---:|---:|---:|
| Móvil | 229,4 px | 72,0 px | 149,1 px | 46,8 px |
| Ratón | 146,4 px | 44,4 px | 95,2 px | 28,9 px |
| Auriculares | 268,6 px | 106,8 px | 174,6 px | 69,4 px |

El percentil 10 representa aproximadamente el tamaño por debajo del cual se encuentra el 10 % de las cajas más pequeñas.

Los ratones son la clase con menor tamaño mediano en las imágenes de entrenamiento.

Al reducir la resolución de 640 a 416, el P10 del lado corto de los ratones pasa de 44,4 a 28,9 píxeles.

Esto supone una menor cantidad de información visual disponible para reconocer los objetos más pequeños.

La comparación se basa en el tamaño de las anotaciones. No se ha entrenado un segundo modelo con resolución de 416, por lo que no se puede afirmar qué precisión o latencia tendría esa alternativa.

#### Evolución del entrenamiento

Se realizaron dos entrenamientos con YOLO26n.

| Característica | V1 | V2 |
|---|---:|---:|
| Imágenes de entrenamiento | 300 | 600 |
| Imágenes de validación | 75 | 150 |
| Épocas | 100 | 100 |
| Resolución | 640 | 640 |
| Errores sobre la prueba original | 22 | 11 |

La ampliación del dataset mejoró los resultados sin aumentar el tamaño de la arquitectura.

Se probaron diferentes umbrales de confianza sobre el conjunto de validación mediante `notebooks/03_experimentos.ipynb`.

Se mantuvieron los siguientes valores:

- Umbral de confianza: 0,40.
- Umbral NMS IoU: 0,45.

Posteriormente se sustituyeron dos imágenes de prueba que no cumplían adecuadamente los criterios del dataset.

No se modificaron ni se volvieron a entrenar los pesos del modelo durante esta corrección.

El conjunto de prueba original se había utilizado para evaluar la primera versión y orientar mejoras del proyecto. Por tanto, aunque sus imágenes no se utilizaron para entrenar, no constituye una evaluación completamente independiente de las decisiones de desarrollo.

#### Resultados definitivos

| Clase | Precisión | Objetivo | Margen | Exhaustividad | Objetivo | Margen |
|---|---:|---:|---:|---:|---:|---:|
| Móvil | 93,33 % | 80 % | +13,33 pp | 93,33 % | 75 % | +18,33 pp |
| Ratón | 80 % | 80 % | 0 pp | 80 % | 75 % | +5 pp |
| Auriculares | 88,89 % | 80 % | +8,89 pp | 80 % | 75 % | +5 pp |

Los márgenes se expresan en puntos porcentuales.

Todas las clases alcanzan los objetivos de precisión y exhaustividad en el conjunto de prueba definitivo.

La clase ratón alcanza exactamente el objetivo de precisión, por lo que presenta el menor margen de mejora.

#### Rendimiento

En una evaluación offline anterior se registró una latencia mediana de inferencia de 14,5 ms.

En la medición posterior mediante `medir_tiempos.py`, utilizando 30 imágenes de prueba y tres pasadas, se obtuvieron:

| Fase | Latencia mediana |
|---|---:|
| Inferencia del modelo | 15,5 ms |
| Detección completa | 17,9 ms |
| Detección y dibujo | 19,5 ms |

Estas medidas corresponden al detector fuera de la aplicación.

Los FPS de la aplicación también dependen de la captura de fotogramas, la codificación JPEG, la comunicación con el servidor y la visualización de los resultados.

### Decisión

Utilizar YOLO26n con una resolución de 640 × 640 y 100 épocas.

La variante nano permite mantener un modelo ligero y una latencia adecuada para la ejecución en CPU.

La resolución de 640 permite conservar más información visual, especialmente en las cajas pequeñas de la clase ratón.

Las 100 épocas permiten realizar un entrenamiento completo en un tiempo asumible de aproximadamente 14,52 minutos.

No se ha realizado una comparación específica con otras cantidades de épocas, por lo que no se afirma que 100 sea el valor óptimo.

Se mantienen los objetivos originales de `mi_plan.md`, sin reducirlos después de conocer los resultados.

### Cuándo la cambiaría

Si la precisión o la exhaustividad fueran insuficientes en nuevas condiciones, ampliaría el dataset con imágenes representativas de los errores observados.

Si el tamaño de los objetos fuera un problema, comprobaría el efecto de modificar la resolución mediante un entrenamiento controlado.

Si la capacidad del modelo resultara insuficiente, valoraría utilizar YOLO26s, comprobando que el aumento de precisión compensa el posible incremento de latencia.

Si fuera necesario mejorar la velocidad, probaría una resolución inferior y compararía sus resultados antes de sustituir el modelo actual.

## Evolución del rendimiento de la aplicación

| Configuración | TARGET_FPS | JPEG_QUALITY | Hilos ONNX | FPS observados |
|---|---:|---:|---:|---:|
| Inicial | 15 | 0,75 | Automático | 8,3-9,1 |
| Primera optimización | 30 | 0,65 | 4 | 10,1-10,2 |
| Segunda optimización | 30 | 0,60 | 6 | Aproximadamente 10 |
| Tercera optimización | 60 | 0,60 | 6 | 11,5-12 |

Resultados registrados durante la primera optimización:

| Objeto | FPS iniciales | FPS posteriores | Latencia inicial | Latencia posterior |
|---|---:|---:|---:|---:|
| Móvil | 8,9 | 10,2 | 23 ms | 21 ms |
| Ratón | 9,1 | 10,1 | 25 ms | 21 ms |
| Auriculares | 8,3 | 10,1 | 26 ms | 21 ms |

La segunda optimización no produjo una mejora apreciable.

Al revisar el frontend se observó que el envío de fotogramas está limitado por un temporizador y por la variable isSending, que impide enviar otro fotograma mientras se espera la respuesta del servidor.

Se aumentó TARGET_FPS de 30 a 60 para reducir el intervalo entre intentos de captura de aproximadamente 33 a 17 ms.

TARGET_FPS representa una frecuencia objetivo de captura, no la velocidad real de procesamiento de la aplicación.

Con la última configuración se observaron entre 11,5 y 12 FPS, superando el objetivo de 10 FPS.

El modelo ONNX, la resolución de entrada y los umbrales de confianza y NMS permanecieron sin cambios.

Las capturas anteriores conservan sus mediciones originales.

Queda pendiente registrar nuevas capturas y mediciones individuales por clase con la configuración definitiva.

## Preparación del vídeo de demostración

Se decidió utilizar grabación de pantalla automatizada, voz sintética y
fotografías reproducidas como fichero de vídeo en la aplicación. Se conservan
los resultados reales, incluidos los errores de detección, y se reutilizan las
grabaciones para corregir el montaje sin modificar el modelo.

El procedimiento, las herramientas y las limitaciones están descritos en
[Creación del vídeo](creacion_video.md).


## Pruebas automatizadas e integración continua

Se decidió incorporar pruebas automatizadas mediante `unittest` para
comprobar que el detector mantiene su funcionamiento ante posibles
modificaciones del código.

Se han implementado seis pruebas unitarias y una prueba de integración
con el modelo ONNX real.

También se ha configurado GitHub Actions para ejecutar automáticamente
las pruebas, facilitando la detección de errores antes de integrar
cambios en la rama principal.

En las ejecuciones realizadas en GitHub Actions se superaron las siete
pruebas sin errores.

Estas pruebas complementan la evaluación del modelo, pero no sustituyen
las mediciones de precisión, exhaustividad y rendimiento.

El procedimiento y las instrucciones de ejecución se encuentran en
[pruebas.md](pruebas.md).
