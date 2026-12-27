"""Inserta una página de créditos en un EPUB ya hecho, sin tocar el resto.

Decisión sobre el índice: la página NO se añade al nav ni al NCX. Una página
de copyright no suele figurar en el índice, y así no se altera ningún
fichero de navegación ni los playOrder. Solo cambia el OPF (manifiesto y
spine) y se añade creditos.xhtml.
"""

from __future__ import annotations

import argparse
import posixpath
import re
import zipfile
import html
from html import escape
from xml.etree import ElementTree as ET

NS_OPF = "http://www.idpf.org/2007/opf"
NS_DC = "http://purl.org/dc/elements/1.1/"
NS_CONT = "urn:oasis:names:tc:opendocument:xmlns:container"
ID_CREDITOS = "creditos"
NOMBRE = "creditos.xhtml"


def _cuerpo(xhtml: bytes) -> str:
    """Texto visible del <body> (sin <head>, scripts ni estilos), en minúsculas."""
    texto = xhtml.decode("utf-8", "replace")
    m = re.search(r"<body\b[^>]*>(.*)</body>", texto, re.S | re.I)
    texto = m.group(1) if m else ""
    texto = re.sub(r"<(script|style)\b.*?</\1>", " ", texto, flags=re.S | re.I)
    texto = re.sub(r"<[^>]+>", " ", texto)
    return " ".join(html.unescape(texto).split()).casefold()


def _es_titlepage(xhtml: bytes) -> bool:
    return bool(re.search(r'epub:type\s*=\s*["\'][^"\']*\btitlepage\b', xhtml.decode("utf-8", "replace")))


def _xhtml_creditos(lineas_por_idioma: list[list[str]], idiomas: list[str]) -> bytes:
    bloques = []
    for lineas, idioma in zip(lineas_por_idioma, idiomas):
        parrafos = "\n".join(f"    <p>{escape(linea)}</p>" for linea in lineas if linea)
        bloques.append(f'  <div class="creditos" lang="{idioma}" xml:lang="{idioma}">\n{parrafos}\n  </div>')
    cuerpo = "\n".join(bloques)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="{idiomas[0]}" xml:lang="{idiomas[0]}">
<head>
  <meta charset="utf-8" />
  <title>Créditos</title>
  <style>
    body {{ text-align: center; font-size: 0.8em; margin: 2em 1em; }}
    .creditos {{ margin-bottom: 2em; }}
    .creditos p {{ margin: 0.4em 0; text-indent: 0; }}
  </style>
</head>
<body>
{cuerpo}
</body>
</html>
""".encode("utf-8")


def _detectar_titulo(raiz, items: dict, spine: list[str], leer) -> str:
    titulo = (raiz.findtext(f".//{{{NS_DC}}}title") or "").strip().casefold()
    candidatos = [i for i in spine if "nav" not in (items[i].get("properties") or "").split()]
    datos = {i: leer(items[i]["href"]) for i in candidatos}
    con_texto = [i for i in candidatos if _cuerpo(datos[i])]  # salta ítems solo-imagen
    for idref in con_texto:
        if _es_titlepage(datos[idref]):
            return idref
    if titulo:
        for idref in con_texto:
            if titulo in _cuerpo(datos[idref]):
                return idref
    # Sin título localizable: el primero con texto tras la cubierta.
    for idref in con_texto:
        if "cover" not in idref.casefold() and "portada" not in idref.casefold():
            return idref
    return (con_texto or candidatos)[0]


def insertar_creditos(
    epub_in: str,
    epub_out: str,
    lineas_por_idioma: list[list[str]],
    tras_idref: str | None = None,
    idiomas: list[str] | None = None,
) -> str:
    """Copia *epub_in* a *epub_out* con creditos.xhtml tras la página de título.

    Devuelve el idref tras el que se insertó.
    """
    idiomas = idiomas or ["es"] * len(lineas_por_idioma)
    if len(idiomas) != len(lineas_por_idioma):
        raise ValueError("idiomas y lineas_por_idioma deben tener la misma longitud")
    if epub_in == epub_out:
        raise ValueError("La salida no puede ser el mismo fichero que la entrada")
    with zipfile.ZipFile(epub_in) as zin:
        contenido = {i.filename: zin.read(i.filename) for i in zin.infolist()}
        infos = zin.infolist()
        contenedor = ET.fromstring(contenido["META-INF/container.xml"])
        ruta_opf = contenedor.find(f".//{{{NS_CONT}}}rootfile").get("full-path")
        base = posixpath.dirname(ruta_opf)
        opf_bytes = contenido[ruta_opf]
        raiz = ET.fromstring(opf_bytes)
        items = {
            e.get("id"): {"href": e.get("href"), "properties": e.get("properties")}
            for e in raiz.iterfind(f"{{{NS_OPF}}}manifest/{{{NS_OPF}}}item")
        }
        spine = [e.get("idref") for e in raiz.iterfind(f"{{{NS_OPF}}}spine/{{{NS_OPF}}}itemref")]
        if ID_CREDITOS in items:
            raise ValueError(f'El manifiesto ya tiene un ítem con id="{ID_CREDITOS}"')
        ruta_nueva = posixpath.join(base, NOMBRE)
        if ruta_nueva in contenido:
            raise ValueError(f"{ruta_nueva} ya existe en el EPUB")

        def leer(href: str) -> bytes:
            return contenido.get(posixpath.normpath(posixpath.join(base, href)), b"")

        if tras_idref is None:
            tras_idref = _detectar_titulo(raiz, items, spine, leer)
        elif tras_idref not in spine:
            raise ValueError(f"idref {tras_idref!r} no está en el spine")

        opf = opf_bytes.decode("utf-8")
        cierre = re.search(r"(\s*)</(\w+:)?manifest>", opf)
        patron = re.compile(r'<(\w+:)?itemref\b[^>]*\bidref\s*=\s*["\']' + re.escape(tras_idref) + r'["\'][^>]*?/?>(\s*</(\w+:)?itemref>)?')
        coincidencia = patron.search(opf)
        if not cierre or not coincidencia:
            raise ValueError("No se pudo localizar </manifest> o el itemref en el OPF (¿OPF con espacio de nombres no estándar?)")
        pm, pi = cierre.group(2) or "", coincidencia.group(1) or ""
        item = f'<{pm}item id="{ID_CREDITOS}" href="{NOMBRE}" media-type="application/xhtml+xml"/>'
        ref = f'<{pi}itemref idref="{ID_CREDITOS}"/>'
        # Primero el itemref (posición posterior en el fichero), luego el item.
        fin = coincidencia.end()
        opf = opf[:fin] + ref + opf[fin:]
        opf = opf[: cierre.start()] + f"{cierre.group(1)}  {item}" + opf[cierre.start():]

        with zipfile.ZipFile(epub_out, "w") as zout:
            for info in infos:
                datos = opf.encode("utf-8") if info.filename == ruta_opf else contenido[info.filename]
                nuevo = zipfile.ZipInfo(info.filename, info.date_time)
                nuevo.external_attr = info.external_attr
                nuevo.compress_type = zipfile.ZIP_STORED if info.filename == "mimetype" else info.compress_type
                zout.writestr(nuevo, datos)
            nuevo = zipfile.ZipInfo(ruta_nueva, infos[-1].date_time)
            nuevo.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(nuevo, _xhtml_creditos(lineas_por_idioma, idiomas))
    return tras_idref


def main(argv: list[str] | None = None) -> None:
    from creditos_texto import anadir_argumentos, lineas_desde_args

    p = argparse.ArgumentParser(description="Inserta la página de créditos en un EPUB")
    p.add_argument("epub_in")
    p.add_argument("epub_out")
    p.add_argument("--idiomas", default="es", help="códigos separados por comas, p. ej. es,de")
    p.add_argument("--tras-idref", default=None, help="fuerza el idref tras el que se inserta")
    anadir_argumentos(p)
    a = p.parse_args(argv)
    idiomas = [i.strip() for i in a.idiomas.split(",")]
    lineas = [lineas_desde_args(i, a) for i in idiomas]
    print(f"Insertado tras idref={insertar_creditos(a.epub_in, a.epub_out, lineas, a.tras_idref, idiomas)}")


if __name__ == "__main__":
    main()
