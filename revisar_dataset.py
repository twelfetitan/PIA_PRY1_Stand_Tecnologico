import cv2
from pathlib import Path

CLASES = ["movil", "raton", "auriculares"]
COLORES = [(0, 255, 0), (255, 0, 0), (0, 165, 255)]

imagenes = []

for parte in ["train", "val", "prueba"]:
    imagenes.extend(sorted(Path(f"data/{parte}/images").glob("*.jpg")))

indice = 0
descartadas = set()
archivo = Path("descartadas.txt")

if archivo.exists():
    descartadas = set(archivo.read_text().splitlines())

while 0 <= indice < len(imagenes):

    ruta = imagenes[indice]
    img = cv2.imread(str(ruta))
    alto, ancho = img.shape[:2]

    etiqueta = ruta.parent.parent / "labels" / (ruta.stem + ".txt")

    if etiqueta.exists():
        for linea in etiqueta.read_text().splitlines():

            clase, cx, cy, w, h = map(float, linea.split())
            clase = int(clase)

            x1 = int((cx - w / 2) * ancho)
            y1 = int((cy - h / 2) * alto)
            x2 = int((cx + w / 2) * ancho)
            y2 = int((cy + h / 2) * alto)

            color = COLORES[clase]

            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            cv2.putText(img, CLASES[clase], (x1, max(y1 - 5, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    estado = "DESCARTADA" if ruta.stem in descartadas else ""
    titulo = f"{indice + 1}/{len(imagenes)} | {ruta.parent.parent.name} | {ruta.stem} | {estado}"

    cv2.imshow("Revision dataset", img)
    cv2.setWindowTitle("Revision dataset", titulo)

    tecla = cv2.waitKey(0)

    if tecla == ord("n"):
        indice += 1

    elif tecla == ord("a"):
        indice = max(0, indice - 1)

    elif tecla == ord("d"):
        descartadas.add(ruta.stem)
        archivo.write_text("\n".join(sorted(descartadas)))
        print(f"Descartada: {ruta.stem}")
        indice += 1

    elif tecla == 27:
        break

cv2.destroyAllWindows()

print(f"Total de imágenes descartadas: {len(descartadas)}")