"""Inserta créditos tras el título de la sección única del EPUB español."""

from __future__ import annotations

import argparse
import html
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET


ANCLA_ROMPEDOR = '<p class="para0"><span class="span0">EL ROMPEDOR DE BURBUJAS</span></p>'
SECCION = "OEBPS/sections/section0001.xhtml"
CSS = "OEBPS/styles/stylesheet.css"
OPF = "OEBPS/content.opf"
CSS_CREDITOS = "\n.creditos { page-break-before: always; break-before: page; margin-top: 3em; }\n.creditos-p { font-size: 0.85em; line-height: 1.3; margin: 0 0 0.5em 0; text-align: start; }\n"


def bloque_xhtml(parrafos: list[str]) -> str:
    """Construye el bloque XHTML de créditos sin saltos entre etiquetas."""
    partes = ['<div class="creditos">']
    for parrafo in parrafos:
        texto = "&#160;" if parrafo == "" else html.escape(parrafo, quote=False)
        partes.append(f'<p class="creditos-p">{texto}</p>')
    partes.append("</div>")
    return "".join(partes)


def _fecha_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _cambiar_modificado(opf: str, modificado: str) -> str:
    patron = re.compile(
        r'(<meta\b[^>]*\bproperty=["\']dcterms:modified["\'][^>]*>).*?(</meta>)',
        re.DOTALL,
    )
    actualizado, cambios = patron.subn(rf"\g<1>{modificado}\g<2>", opf, count=1)
    if cambios != 1:
        raise ValueError("No se encontró dcterms:modified en el OPF")
    return actualizado


def insertar_creditos(
    epub_origen: str,
    epub_destino: str,
    parrafos: list[str],
    ancla: str = ANCLA_ROMPEDOR,
    modificado: str | None = None,
) -> None:
    """Escribe un EPUB nuevo con créditos justo después de *ancla*."""
    if Path(epub_destino).exists():
        raise FileExistsError(epub_destino)

    with zipfile.ZipFile(epub_origen) as origen:
        nombres = origen.namelist()
        contenidos = {nombre: origen.read(nombre) for nombre in nombres}

    if SECCION not in contenidos:
        raise ValueError(f"No se encontró la sección {SECCION}")
    seccion = contenidos[SECCION].decode("utf-8")
    if 'class="creditos"' in seccion:
        raise ValueError("La sección ya contiene class=\"creditos\"")
    apariciones = seccion.count(ancla)
    if apariciones != 1:
        raise ValueError(f"El ancla debe aparecer exactamente una vez, aparece {apariciones}")

    fecha = modificado if modificado is not None else _fecha_utc()
    contenidos[SECCION] = seccion.replace(ancla, ancla + bloque_xhtml(parrafos), 1).encode("utf-8")
    contenidos[CSS] = contenidos[CSS].decode("utf-8").encode("utf-8") + CSS_CREDITOS.encode("utf-8")
    contenidos[OPF] = _cambiar_modificado(contenidos[OPF].decode("utf-8"), fecha).encode("utf-8")

    with zipfile.ZipFile(epub_destino, "w") as destino:
        for nombre in nombres:
            destino.writestr(
                nombre,
                contenidos[nombre],
                compress_type=zipfile.ZIP_STORED if nombre == "mimetype" else zipfile.ZIP_DEFLATED,
            )


def texto_plano(epub: str, sin_creditos: bool = False) -> str:
    """Extrae el texto visible de la sección, una línea por elemento."""
    with zipfile.ZipFile(epub) as archivo:
        texto = archivo.read(SECCION).decode("utf-8")
    if sin_creditos:
        texto = re.sub(r'<div\s+class="creditos">.*?</div>', "", texto, flags=re.DOTALL)
    texto = re.sub(r"<[^>]+>", "\n", texto)
    texto = html.unescape(texto)
    lineas = [linea.strip() for linea in texto.splitlines()]
    return "\n".join(linea for linea in lineas if linea)


def _fallo(fallos: list[str], mensaje: str) -> None:
    if mensaje not in fallos:
        fallos.append(mensaje)


def comprobar(epub_nuevo: str, epub_viejo: str, parrafos: list[str]) -> list[str]:
    """Comprueba que solo se modificaron las tres entradas previstas."""
    fallos: list[str] = []
    with zipfile.ZipFile(epub_nuevo) as nuevo, zipfile.ZipFile(epub_viejo) as viejo:
        nombres_nuevo = nuevo.namelist()
        nombres_viejo = viejo.namelist()
        if nombres_nuevo != nombres_viejo:
            _fallo(fallos, "las entradas del ZIP no coinciden o están en otro orden")

        nombres_comunes = set(nombres_nuevo) & set(nombres_viejo)
        for nombre in sorted(nombres_comunes - {SECCION, CSS, OPF}):
            if nuevo.read(nombre) != viejo.read(nombre):
                _fallo(fallos, f"cambió una entrada no permitida: {nombre}")

        if texto_plano(epub_nuevo, sin_creditos=True) != texto_plano(epub_viejo):
            _fallo(fallos, "cambió el texto ajeno a los créditos")

        try:
            ET.fromstring(nuevo.read(SECCION))
        except (ET.ParseError, KeyError) as error:
            _fallo(fallos, f"la sección no es XML válido: {error}")

        lineas = texto_plano(epub_nuevo).splitlines()
        try:
            titulo = lineas.index("EL ROMPEDOR DE BURBUJAS")
            esperados = [parrafo for parrafo in parrafos if parrafo]
            encontrados = lineas[titulo + 1:titulo + 1 + len(esperados)]
            if encontrados != esperados:
                _fallo(fallos, "los párrafos de créditos no siguen al título en el orden previsto")
            elif lineas[titulo + 1 + len(esperados)] != "I":
                _fallo(fallos, "los créditos no terminan justo antes del capítulo I")
        except (ValueError, IndexError):
            _fallo(fallos, "no se encontró la secuencia título, créditos y capítulo I")

    return fallos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("origen")
    parser.add_argument("destino")
    parser.add_argument("creditos_json")
    parser.add_argument("variante")
    args = parser.parse_args(argv)

    from creditos_texto import cargar_creditos

    parrafos = cargar_creditos(args.creditos_json, args.variante)
    insertar_creditos(args.origen, args.destino, parrafos)
    fallos = comprobar(args.destino, args.origen, parrafos)
    if fallos:
        for fallo in fallos:
            print(fallo)
        return 1
    print("OK epub_seccion_creditos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
