"""
Prepara el dataset del stand tecnológico a partir de Open Images V7.

Clases: movil (Mobile phone), raton (Computer mouse), auriculares (Headphones).
- Entrenamiento y validación: imágenes del split «train» de Open Images.
- Prueba aparte: 24 imágenes candidatas de los splits «test» y «validation».
  Posteriormente se añadirán 6 fotografías propias.

Filtros por imagen:
- ninguna caja de Person, Man, Woman, Boy, Girl ni de ninguna clase «Human …»;
- ninguna caja de las 3 clases marcada como grupo o dibujo;
- como mucho 15 cajas de las 3 clases; licencia CC BY 2.0.
Además, revisión visual de todas las imágenes elegidas.

Adaptado del ejemplo común «La mesa de fruta» del profesor.

Uso:
    python preparar_dataset.py openimages_csv
"""
import concurrent.futures as cf
import io
import os
import sys
import urllib.request

import pandas as pd
from PIL import Image

CSV = sys.argv[1]
CLASES = {"Mobile phone": "movil", "Computer mouse": "raton", "Headphones": "auriculares"}
POR_CLASE = {"train": 100, "val": 25, "prueba": 8}
SEMILLA = 0
LADO_MAX = 640

# Imágenes descartadas durante la revisión visual.
CON_PERSONAS = set()
DIBUJOS = set()
OTRAS_EXCLUIDAS = set()
EXCLUIDAS = CON_PERSONAS | DIBUJOS | OTRAS_EXCLUIDAS

clases = pd.read_csv(os.path.join(CSV, "oidv7-class-descriptions-boxable.csv"), header=None, names=["id", "name"])
nombre_a_id = dict(zip(clases.name, clases.id))
ids_objetivo = {nombre_a_id[n]: i for i, n in enumerate(CLASES)}
humanos = {nombre_a_id[n] for n in clases.name if n in ("Person", "Man", "Woman", "Boy", "Girl") or n.startswith("Human")}


def candidatas(f_cajas, f_imagenes):
    """Imágenes válidas de un split: sus cajas y su información de licencia."""
    cajas = pd.read_csv(f_cajas, usecols=["ImageID", "LabelName", "XMin", "XMax", "YMin", "YMax", "IsGroupOf", "IsDepiction"])
    con_humanos = set(cajas.ImageID[cajas.LabelName.isin(humanos)])
    obj = cajas[cajas.LabelName.isin(ids_objetivo)].copy()
    ambiguas = set(obj.ImageID[(obj.IsGroupOf == 1) | (obj.IsDepiction == 1)])
    obj = obj[~obj.ImageID.isin(con_humanos | ambiguas)]
    obj = obj[obj.groupby("ImageID").ImageID.transform("size") <= 15]
    obj["clase"] = obj.LabelName.map(ids_objetivo)
    info = pd.read_csv(f_imagenes, usecols=["ImageID", "Subset", "OriginalLandingURL", "License", "Author", "AuthorProfileURL", "Title"])
    info = info[info.License == "https://creativecommons.org/licenses/by/2.0/"]
    obj = obj[obj.ImageID.isin(set(info.ImageID))]
    return obj, info.set_index("ImageID")


def elegir(obj, cuantas, semilla):
    """Selecciona y reparte imágenes por clase principal."""
    principal = obj.groupby("ImageID").clase.agg(lambda s: s.value_counts().index[0])
    partes = [[] for _ in cuantas]
    for c in range(len(CLASES)):
        ids = pd.Series(sorted(principal[principal == c].index)).sample(frac=1, random_state=semilla)
        ids = [i for i in ids if i not in EXCLUIDAS]
        inicio = 0
        for k, n in enumerate(cuantas):
            partes[k] += ids[inicio:inicio + n]
            inicio += n
    return partes


def descargar(split, image_id, destino):
    """Descarga la imagen, reduce a LADO_MAX y guarda en JPEG."""
    if os.path.exists(destino):
        return
    url = f"https://open-images-dataset.s3.amazonaws.com/{split}/{image_id}.jpg"
    img = Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=60).read())).convert("RGB")
    img.thumbnail((LADO_MAX, LADO_MAX))
    img.save(destino, quality=90)


def escribir(parte, carpeta, split, ids, obj, info, creditos):
    os.makedirs(os.path.join(carpeta, "images"), exist_ok=True)
    os.makedirs(os.path.join(carpeta, "labels"), exist_ok=True)
    print(f"Descargando {len(ids)} imágenes de {parte} ({split})...")
    with cf.ThreadPoolExecutor(16) as ex:
        list(ex.map(lambda i: descargar(split, i, os.path.join(carpeta, "images", f"{i}.jpg")), ids))
    for i in ids:
        lineas = [f"{r.clase} {(r.XMin + r.XMax) / 2:.6f} {(r.YMin + r.YMax) / 2:.6f} "
                  f"{r.XMax - r.XMin:.6f} {r.YMax - r.YMin:.6f}" for r in obj[obj.ImageID == i].itertuples()]
        with open(os.path.join(carpeta, "labels", f"{i}.txt"), "w") as f:
            f.write("\n".join(lineas) + "\n")
        r = info.loc[i]
        creditos.append({"parte": parte, "fichero": f"{i}.jpg", "autor": r.Author, "perfil": r.AuthorProfileURL,
                         "original": r.OriginalLandingURL, "titulo": r.Title, "licencia": r.License})


# Entrenamiento y validación.
creditos = []
print("Procesando anotaciones de entrenamiento...")
obj_tr, info_tr = candidatas(os.path.join(CSV, "oidv6-train-annotations-bbox.csv"),
                             os.path.join(CSV, "train-images-boxable-with-rotation.csv"))

train, val = elegir(obj_tr, (POR_CLASE["train"], POR_CLASE["val"]), SEMILLA)
escribir("train", "data/train", "train", train, obj_tr, info_tr, creditos)
escribir("val", "data/val", "train", val, obj_tr, info_tr, creditos)


# Prueba independiente: 4 imágenes por clase de cada split.
prueba = []
usados = set(train + val)

for split in ("test", "validation"):
    print(f"Procesando anotaciones de {split}...")
    obj_p, info_p = candidatas(os.path.join(CSV, f"{split}-annotations-bbox.csv"),
                               os.path.join(CSV, f"{split}-images-with-rotation.csv"))
    obj_p = obj_p[~obj_p.ImageID.isin(usados)]
    ids, = elegir(obj_p, (POR_CLASE["prueba"] // 2,), SEMILLA)
    escribir("prueba", "data/prueba", split, ids, obj_p, info_p, creditos)
    prueba += ids
    usados.update(ids)


# Configuración YOLO y créditos.
with open("data/data.yaml", "w") as f:
    f.write("train: train/images\nval: val/images\ntest: prueba/images\nnames:\n")
    f.write("".join(f"  {i}: {n}\n" for i, n in enumerate(CLASES.values())))

pd.DataFrame(creditos).to_csv("data/CREDITOS.csv", index=False)

for parte, ids in (("train", train), ("val", val), ("prueba", prueba)):
    print(f"{parte}: {len(ids)} imágenes")