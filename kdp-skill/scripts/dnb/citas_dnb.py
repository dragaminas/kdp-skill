import json
import os
import sys


def normalizar(texto: str) -> str:
    texto = texto.replace("\u00ad", "").replace("\xa0", " ")
    return " ".join(texto.split())


def cargar_citas(ruta: str) -> list[dict]:
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)

    if not isinstance(datos, list):
        raise ValueError("las citas deben ser una lista")

    citas = []
    ids = set()
    claves = ("id", "fichero", "url", "cita")
    for dato in datos:
        identificador = dato.get("id") if isinstance(dato, dict) else None
        etiqueta = f" ({identificador})" if identificador else ""
        if not isinstance(dato, dict):
            raise ValueError(f"cita no válida{etiqueta}")
        for clave in claves:
            if clave not in dato or not isinstance(dato[clave], str) or not normalizar(dato[clave]):
                raise ValueError(f"cita no válida{etiqueta}: falta {clave}")
        if dato["id"] in ids:
            raise ValueError(f"id repetido: {dato['id']}")
        ids.add(dato["id"])
        citas.append(dato)
    return citas


def comprobar_citas(citas: list[dict], carpeta_fuentes: str) -> list[str]:
    fallos = []
    for cita in citas:
        identificador = cita["id"]
        fichero = cita["fichero"]
        if "/" in fichero or "\\" in fichero or ":" in fichero or ".." in fichero:
            fallos.append(f"{identificador}: nombre de fuente no válido")
            continue
        ruta = os.path.join(carpeta_fuentes, fichero)
        if not os.path.isfile(ruta):
            fallos.append(f"{identificador}: falta la fuente {fichero}")
            continue
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
        if normalizar(cita["cita"]) not in normalizar(texto):
            fallos.append(f"{identificador}: la cita no está literal en {fichero}")
    return fallos


def citas_del_documento(ruta_md: str) -> list[str]:
    citas = []
    with open(ruta_md, encoding="utf-8") as f:
        for linea in f:
            if not linea.startswith(">"):
                continue
            inicio = linea.find("«")
            fin = linea.rfind("»")
            if inicio != -1 and fin > inicio:
                citas.append(linea[inicio + 1:fin])
    return citas


def comprobar_documento(citas: list[dict], ruta_md: str) -> list[str]:
    nombre = os.path.basename(ruta_md)
    citas_con_fuente = {normalizar(cita["cita"]) for cita in citas}
    citas_documento = citas_del_documento(ruta_md)
    if not citas_documento:
        return [f"{nombre}: no tiene ninguna cita"]
    fallos = []
    for cita in citas_documento:
        normalizada = normalizar(cita)
        if normalizada not in citas_con_fuente:
            fallos.append(f"{nombre}: cita sin fuente: {normalizada[:60]}")
    return fallos


def main(argv=None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 2:
        print("uso: citas_dnb.py <citas.json> <carpeta_fuentes> [documento.md ...]")
        return 1
    try:
        citas = cargar_citas(argv[0])
        fallos = comprobar_citas(citas, argv[1])
        total_documento = 0
        for documento in argv[2:]:
            total_documento += len(citas_del_documento(documento))
            fallos.extend(comprobar_documento(citas, documento))
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(str(error))
        return 1
    if fallos:
        print("\n".join(fallos))
        return 1
    print(f"OK citas_dnb: {len(citas)} citas literales, {total_documento} citas en documentos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
