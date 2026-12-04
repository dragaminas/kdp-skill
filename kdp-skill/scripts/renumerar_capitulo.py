#!/usr/bin/env python3
"""Corrige la numeración de un capítulo en maquetas EPUB y ODT."""

from __future__ import annotations

import argparse
import copy
import os
import re
import sys
import tempfile
import zipfile
from typing import Optional


_ATR = r"""(?:[^>"']|"[^"]*"|'[^']*')*"""
_ETIQUETA = "<" + _ATR + ">"
_TEXTO_O_ETIQUETA = re.compile(r"(" + _ETIQUETA + r")|([^<]+)", re.DOTALL)
_ELEMENTOS_XHTML = re.compile(
    r"(?P<apertura><(?P<tag>h[1-6])\b" + _ATR + r">)"
    r"(?P<contenido>.*?)"
    r"(?P<cierre></(?P=tag)\s*>)",
    re.DOTALL,
)
_ELEMENTOS_NAV = re.compile(
    r"(?P<apertura><a\b" + _ATR + r">)(?P<contenido>.*?)(?P<cierre></a\s*>)", re.DOTALL
)
_ELEMENTOS_NCX = re.compile(
    r"(?P<apertura><text\b" + _ATR + r">)(?P<contenido>.*?)(?P<cierre></text\s*>)",
    re.DOTALL,
)
_ELEMENTOS_ODT_TITULO = re.compile(
    r"(?P<apertura><text:h\b" + _ATR + r">)(?P<contenido>.*?)(?P<cierre></text:h\s*>)",
    re.DOTALL,
)
_CUERPO_INDICE_ODT = re.compile(
    r"(?P<apertura><text:index-body\b" + _ATR + r">)"
    r"(?P<contenido>.*?)"
    r"(?P<cierre></text:index-body\s*>)",
    re.DOTALL,
)
# Párrafos sueltos: en muchas maquetas el número de capítulo es un párrafo con estilo
# (<p class="capitulo"> en el EPUB, <text:p text:style-name="P5"> en el ODT), no un título.
# Solo cuentan si todo su texto es exactamente el número.
_PARRAFOS_XHTML = re.compile(
    r"(?P<apertura><p\b" + _ATR + r">)(?P<contenido>.*?)(?P<cierre></p\s*>)", re.DOTALL
)
_PARRAFOS_ODT = re.compile(
    r"(?P<apertura><text:p\b" + _ATR + r">)(?P<contenido>.*?)(?P<cierre></text:p\s*>)",
    re.DOTALL,
)
_ELEMENTOS_ODT_INDICE = re.compile(
    r"(?P<apertura><text:p\b" + _ATR + r">)(?P<contenido>.*?)(?P<cierre></text:p\s*>)",
    re.DOTALL,
)


def _patron_palabra(de: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![A-Za-z]){re.escape(de)}(?![A-Za-z])")


def _sustituir_en_texto(texto: str, patron: re.Pattern[str], a: str) -> tuple[str, int]:
    cambios = 0

    def reemplazar_parte(coincidencia: re.Match[str]) -> str:
        nonlocal cambios
        etiqueta, parte_texto = coincidencia.groups()
        if etiqueta is not None:
            return etiqueta
        parte_nueva, n = patron.subn(a, parte_texto)
        cambios += n
        return parte_nueva

    return _TEXTO_O_ETIQUETA.sub(reemplazar_parte, texto), cambios


def _sustituir_en_elementos(
    xml: str,
    elementos: re.Pattern[str],
    patron: re.Pattern[str],
    a: str,
) -> tuple[str, int]:
    cambios = 0

    def reemplazar_elemento(coincidencia: re.Match[str]) -> str:
        nonlocal cambios
        apertura = coincidencia.group("apertura")
        contenido = coincidencia.group("contenido")
        cierre = coincidencia.group("cierre")
        contenido_nuevo, n = _sustituir_en_texto(contenido, patron, a)
        cambios += n
        return apertura + contenido_nuevo + cierre

    return elementos.sub(reemplazar_elemento, xml), cambios


def _contiene_en_elementos(
    xml: str, elementos: re.Pattern[str], patron: re.Pattern[str]
) -> bool:
    for coincidencia in elementos.finditer(xml):
        contenido = coincidencia.group("contenido")
        for parte in _TEXTO_O_ETIQUETA.finditer(contenido):
            if parte.group(1) is None and patron.search(parte.group(2)):
                return True
    return False


def _texto_plano(contenido: str) -> str:
    return "".join(
        parte.group(2) for parte in _TEXTO_O_ETIQUETA.finditer(contenido) if parte.group(1) is None
    ).strip()


def _sustituir_en_parrafos_solos(
    xml: str, elementos: re.Pattern[str], de: str, a: str
) -> tuple[str, int]:
    """Cambia el número en los párrafos cuyo texto entero es exactamente `de`."""
    patron = _patron_palabra(de)
    cambios = 0

    def reemplazar(coincidencia: re.Match[str]) -> str:
        nonlocal cambios
        contenido = coincidencia.group("contenido")
        if _texto_plano(contenido) != de:
            return coincidencia.group(0)
        contenido_nuevo, n = _sustituir_en_texto(contenido, patron, a)
        cambios += n
        return coincidencia.group("apertura") + contenido_nuevo + coincidencia.group("cierre")

    return elementos.sub(reemplazar, xml), cambios


def _hay_parrafo_solo(xml: str, elementos: re.Pattern[str], numero: str) -> bool:
    return any(_texto_plano(c.group("contenido")) == numero for c in elementos.finditer(xml))


def renumerar_texto_xml(xml: str, tipo: str, de: str, a: str) -> tuple[str, int]:
    """Devuelve el XML corregido y el número de sustituciones realizadas."""
    patron = _patron_palabra(de)

    if tipo == "xhtml":
        xml_nuevo, cambios = _sustituir_en_elementos(xml, _ELEMENTOS_XHTML, patron, a)
        xml_nuevo, n = _sustituir_en_parrafos_solos(xml_nuevo, _PARRAFOS_XHTML, de, a)
        return xml_nuevo, cambios + n
    if tipo == "nav":
        return _sustituir_en_elementos(xml, _ELEMENTOS_NAV, patron, a)
    if tipo == "ncx":
        return _sustituir_en_elementos(xml, _ELEMENTOS_NCX, patron, a)
    if tipo == "odt":
        xml_nuevo, cambios = _sustituir_en_elementos(
            xml, _ELEMENTOS_ODT_TITULO, patron, a
        )

        def reemplazar_indice(coincidencia: re.Match[str]) -> str:
            cuerpo, n = _sustituir_en_elementos(
                coincidencia.group("contenido"), _ELEMENTOS_ODT_INDICE, patron, a
            )
            nonlocal cambios
            cambios += n
            return (
                coincidencia.group("apertura")
                + cuerpo
                + coincidencia.group("cierre")
            )

        xml_nuevo = _CUERPO_INDICE_ODT.sub(reemplazar_indice, xml_nuevo)
        xml_nuevo, n = _sustituir_en_parrafos_solos(xml_nuevo, _PARRAFOS_ODT, de, a)
        return xml_nuevo, cambios + n
    raise ValueError(f"tipo desconocido: {tipo}")


def _miembro_tipo(nombre: str, extension: str) -> Optional[str]:
    nombre_bajo = nombre.lower()
    if extension == ".odt":
        return "odt" if nombre == "content.xml" else None
    if nombre_bajo.endswith(".ncx"):
        return "ncx"
    if nombre_bajo.endswith((".xhtml", ".html", ".htm")):
        return "xhtml"
    return None


_NOMBRES_INDICE = ("nav", "toc", "indice", "índice", "contents", "contenido")


def _es_nav(nombre: str, texto: str = "") -> bool:
    """Documento de navegación o página de índice del EPUB: por nombre o por epub:type="toc"."""
    nombre_bajo = nombre.lower()
    if not nombre_bajo.endswith((".xhtml", ".html", ".htm")):
        return False
    base = nombre_bajo.rsplit("/", 1)[-1]
    return any(clave in base for clave in _NOMBRES_INDICE) or re.search(
        r"epub:type\s*=\s*[\"'][^\"']*\btoc\b", texto
    ) is not None


def _hay_titulo_con_destino(
    xml: str, tipo: str, patron: re.Pattern[str], numero: str = ""
) -> bool:
    if tipo == "xhtml":
        return _contiene_en_elementos(xml, _ELEMENTOS_XHTML, patron) or (
            bool(numero) and _hay_parrafo_solo(xml, _PARRAFOS_XHTML, numero)
        )
    if tipo == "odt":
        return _contiene_en_elementos(xml, _ELEMENTOS_ODT_TITULO, patron) or (
            bool(numero) and _hay_parrafo_solo(xml, _PARRAFOS_ODT, numero)
        )
    return False


def _leer_miembros(entrada: str) -> list[tuple[zipfile.ZipInfo, bytes]]:
    with zipfile.ZipFile(entrada, "r") as archivo:
        return [(info, archivo.read(info)) for info in archivo.infolist()]


def renumerar_fichero(entrada: str, salida: str, de: str, a: str) -> dict[str, int]:
    """Renumerar los miembros aplicables de un EPUB u ODT sin alterar los demás."""
    if os.path.abspath(os.path.normcase(entrada)) == os.path.abspath(os.path.normcase(salida)):
        raise ValueError("no sobrescribo la entrada")

    extension = os.path.splitext(entrada)[1].lower()
    if extension not in {".epub", ".odt"}:
        raise ValueError("extensión distinta de .epub/.odt")

    miembros = _leer_miembros(entrada)
    patron_destino = _patron_palabra(a)
    for info, datos in miembros:
        tipo = _miembro_tipo(info.filename, extension)
        if tipo is None:
            continue
        texto = datos.decode("utf-8")
        if _hay_titulo_con_destino(texto, tipo, patron_destino, a):
            raise ValueError(f"ya existe {a} en un título")

    cambios: dict[str, int] = {}
    datos_nuevos: list[tuple[zipfile.ZipInfo, bytes]] = []
    for info, datos in miembros:
        tipo = _miembro_tipo(info.filename, extension)
        datos_nuevos_miembro = datos
        n_cambios = 0
        if tipo is not None:
            texto = datos.decode("utf-8")
            texto_nuevo, n_cambios = renumerar_texto_xml(texto, tipo, de, a)
            if extension == ".epub" and _es_nav(info.filename, texto):
                texto_nuevo, n_nav = renumerar_texto_xml(texto_nuevo, "nav", de, a)
                n_cambios += n_nav
            datos_nuevos_miembro = texto_nuevo.encode("utf-8")
            if n_cambios:
                cambios[info.filename] = n_cambios
        datos_nuevos.append((info, datos_nuevos_miembro))

    indice_mimetype = next(
        (indice for indice, (info, _) in enumerate(datos_nuevos) if info.filename == "mimetype"),
        None,
    )
    if indice_mimetype is not None and indice_mimetype != 0:
        datos_nuevos.insert(0, datos_nuevos.pop(indice_mimetype))

    directorio_salida = os.path.dirname(os.path.abspath(salida)) or "."
    descriptor, temporal = tempfile.mkstemp(
        dir=directorio_salida, prefix=".renumerar-", suffix=".tmp"
    )
    os.close(descriptor)
    try:
        with zipfile.ZipFile(temporal, "w") as archivo:
            for info, datos in datos_nuevos:
                info_nuevo = copy.copy(info)
                if info_nuevo.filename == "mimetype":
                    info_nuevo.compress_type = zipfile.ZIP_STORED
                archivo.writestr(info_nuevo, datos)
        os.replace(temporal, salida)
    finally:
        if os.path.exists(temporal):
            os.unlink(temporal)

    return cambios


def main(argv=None) -> int:
    """Punto de entrada de la interfaz de línea de órdenes."""
    parser = argparse.ArgumentParser()
    parser.add_argument("entrada")
    parser.add_argument("salida")
    parser.add_argument("--de", default="XX")
    parser.add_argument("--a", default="XIX")
    args = parser.parse_args(argv)

    try:
        cambios = renumerar_fichero(args.entrada, args.salida, args.de, args.a)
    except (ValueError, FileNotFoundError, OSError, UnicodeError, zipfile.BadZipFile) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    total = sum(cambios.values())
    for nombre, n_cambios in cambios.items():
        print(f"{nombre}: {n_cambios} cambio(s)")
    if total == 0:
        print(f"Sin cambios: no aparece {args.de}")
    print(f"Total: {total}")
    return 0 if total else 1


if __name__ == "__main__":
    raise SystemExit(main())
