<!-- PIA_VIDEO_REVISION -->
# Creación del vídeo del proyecto

## Objetivo

Mostrar el funcionamiento de la operación 9 y explicar el procesamiento de un
fotograma, los resultados y las limitaciones sin grabar mi cara ni mi propia voz.

## Herramientas utilizadas

| Herramienta | Función |
|---|---|
| OBS Studio | Captura de pantalla; control de grabación mediante WebSocket. |
| Python | Coordinación de tareas y procesamiento de archivos. |
| edge-tts | Narración con voz sintética en español. |
| Playwright | Automatización del navegador y selección de la fuente de vídeo. |
| PyAutoGUI / pywinauto | Navegación y enfoque de ventanas durante las grabaciones. |
| FFmpeg / FFprobe | Montaje, codificación y comprobación técnica. |

## Organización y proceso

La producción audiovisual se mantiene en una carpeta local independiente,
PIA_Video, junto al repositorio del detector. Las grabaciones y las pistas
de audio no forman parte del dataset ni se utilizan para entrenar el modelo.

1. guion.json divide la explicación en trece escenas, incluida la carátula.
2. 00_preparar_demo.py prepara un vídeo de entrada con fotografías del conjunto
   de prueba. La aplicación lo procesa a través del selector de fichero de vídeo;
   no se sustituye la salida del modelo ni se presenta como webcam en directo.
3. 01_generar_audios.py utiliza la voz sintética y obtiene la duración de cada escena.
4. 02_grabar_escenas.py automatiza la captura de la aplicación, la documentación
   y el código mediante OBS y el control de ventanas.
5. 03_montar_video.py combina las grabaciones y las pistas de voz.
6. 04_verificar_video.py comprueba las características del archivo resultante.
7. En la revisión final se reutilizan las grabaciones, se corrige la narración
   de la demostración y se muestra un resumen visual de las métricas reales
   del cuaderno de evaluación; FFmpeg monta de nuevo las escenas.

## Demostración y errores

La grabación muestra un acierto con un móvil, otro con un ratón y una fotografía
más compleja con las tres clases. En esta última fallan el móvil y el ratón y
los auriculares se detectan intermitentemente, cerca del umbral de confianza.
No se ocultan estos errores. El conjunto de prueba se utilizó previamente para
orientar decisiones del desarrollo, por lo que no es completamente independiente.

Las mediciones de FPS mostradas en la grabación son anteriores a la optimización
final. Las observaciones posteriores de 11,5–12 FPS se distinguen de las anteriores
y no garantizan ese rendimiento en todas las condiciones.

## Decisiones y uso de IA

Se empleó ChatGPT como apoyo para revisar el guion, preparar los scripts y
explicar el proceso; las pruebas y grabaciones del detector proceden del equipo
local. Se utiliza voz sintética.

Se optó por automatizar el montaje para mantener tiempos coherentes y poder
corregir escenas sin repetir toda la grabación. La demostración conserva las
predicciones reales del modelo.