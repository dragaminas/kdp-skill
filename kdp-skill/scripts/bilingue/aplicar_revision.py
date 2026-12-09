"""Aplica las correcciones de un informe de revisión a los ficheros de traducción de/cNN.json.

Uso: python aplicar_revision.py <dir_libro> <informe.md> [<informe2.md> ...]
El informe lleva un bloque ```json con [{"id","gravedad","motivo","de_nuevo"}].
Escribe <dir_libro>/revision-aplicada.json con el texto anterior y el nuevo de cada cambio.
"""
import json
import os
import re
import sys


def leer_correcciones(texto: str) -> list:
    m = re.search(r"```json\s*(\[.*?\])\s*```", texto, re.S)
    if not m:
        raise ValueError("el informe no tiene bloque ```json")
    return json.loads(m.group(1))


def aplicar(traducciones: dict, correcciones: list) -> list:
    """traducciones: {cap: [{"id","de"}]}. Modifica en el sitio; devuelve el registro de cambios."""
    indice = {x["id"]: x for lista in traducciones.values() for x in lista}
    registro = []
    for c in correcciones:
        if c["id"] not in indice:
            raise KeyError(f"id desconocido en la revisión: {c['id']}")
        nuevo = c["de_nuevo"].strip()
        if not nuevo:
            raise ValueError(f"de_nuevo vacío en {c['id']}")
        antes = indice[c["id"]]["de"]
        indice[c["id"]]["de"] = nuevo
        registro.append({"id": c["id"], "gravedad": c.get("gravedad", ""), "motivo": c.get("motivo", ""),
                         "antes": antes, "despues": nuevo})
    return registro


def main(argv):
    base = argv[1]
    dir_de = os.path.join(base, "de")
    traducciones = {}
    for nombre in sorted(os.listdir(dir_de)):
        if nombre.endswith(".json"):
            with open(os.path.join(dir_de, nombre), encoding="utf-8") as f:
                traducciones[nombre] = json.load(f)
    registro = []
    for informe in argv[2:]:
        with open(informe, encoding="utf-8") as f:
            registro += aplicar(traducciones, leer_correcciones(f.read()))
    for nombre, lista in traducciones.items():
        with open(os.path.join(dir_de, nombre), "w", encoding="utf-8", newline="\n") as f:
            json.dump(lista, f, ensure_ascii=False, indent=0)
    with open(os.path.join(base, "revision-aplicada.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(registro, f, ensure_ascii=False, indent=1)
    print(json.dumps({"cambios": len(registro)}))


if __name__ == "__main__":
    main(sys.argv)
