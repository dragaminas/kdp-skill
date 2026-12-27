"""Inserta una página de créditos en un PDF maquetado.

Decisión de páginas (106 -> 108): créditos tras la página 1 y una página en
blanco justo después de los créditos. Así el capítulo I, que estaba en la
página 2 (par), pasa a la 4 (par) y todo el libro conserva su paridad
verso/recto. Con paginas_extra=1 solo se añaden los créditos (el libro
queda con el capítulo I en página impar). Las páginas originales se copian
sin re-renderizar.
"""

from __future__ import annotations

import argparse
import io
import os
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FUENTES_CANDIDATAS = [
    "LinLibertine_R_G.ttf",
    "C:/Windows/Fonts/times.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
]
NOMBRE_FUENTE = "CreditosFuente"


def _registrar_fuente(fuente: str | None) -> str:
    candidatas = [fuente] if fuente else FUENTES_CANDIDATAS
    for ruta in candidatas:
        if ruta and os.path.isfile(ruta):
            if NOMBRE_FUENTE in pdfmetrics.getRegisteredFontNames():
                pdfmetrics._fonts.pop(NOMBRE_FUENTE, None)
            pdfmetrics.registerFont(TTFont(NOMBRE_FUENTE, ruta))
            return NOMBRE_FUENTE
    raise FileNotFoundError("No hay fuente TTF con ©/ü/ß; pasa --fuente <ruta.ttf>")


def _pagina_creditos(ancho: float, alto: float, lineas: list[str], fuente: str, cuerpo: float = 8.5):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(ancho, alto), initialFontName=fuente, initialFontSize=cuerpo)
    c.setFont(fuente, cuerpo)
    max_ancho = ancho * 0.6
    avance = cuerpo * 1.35
    filas: list[str] = []
    for linea in lineas:
        filas.extend(simpleSplit(linea, fuente, cuerpo, max_ancho) or [""])
    y = 72 + avance * (len(filas) - 1)  # 1 in desde el borde inferior hasta la última línea
    for fila in filas:
        c.drawCentredString(ancho / 2, y, fila)
        y -= avance
    c.showPage()
    c.save()
    buf.seek(0)
    return PdfReader(buf).pages[0]


def unir_bloques(bloques: list[list[str]]) -> list[str]:
    """Concatena bloques de idiomas separándolos con dos líneas en blanco."""
    lineas: list[str] = []
    for i, bloque in enumerate(bloques):
        if i:
            lineas.extend(["", ""])
        lineas.extend(bloque)
    return lineas


def insertar_creditos_pdf(
    pdf_in: str,
    pdf_out: str,
    lineas: list[str],
    tras_pagina: int = 1,
    paginas_extra: int = 2,
    fuente: str | None = None,
) -> int:
    """Escribe *pdf_out*; devuelve el total de páginas."""
    if paginas_extra < 1:
        raise ValueError("paginas_extra debe ser >= 1 (créditos + blancas)")
    if str(pdf_in) == str(pdf_out):
        raise ValueError("La salida no puede ser la entrada")
    nombre = _registrar_fuente(fuente)
    lector = PdfReader(pdf_in)
    total = len(lector.pages)
    if not 1 <= tras_pagina <= total:
        raise ValueError(f"tras_pagina fuera de rango (1..{total})")
    escritor = PdfWriter(clone_from=lector)
    caja = lector.pages[tras_pagina - 1].mediabox
    ancho, alto = float(caja.width), float(caja.height)
    escritor.insert_page(_pagina_creditos(ancho, alto, lineas, nombre), tras_pagina)
    for i in range(paginas_extra - 1):
        escritor.add_blank_page(width=ancho, height=alto)
        # add_blank_page añade al final: se mueve a su sitio
        pagina = escritor.pages[-1]
        escritor.remove_page(len(escritor.pages) - 1)
        escritor.insert_page(pagina, tras_pagina + 1 + i)
    with open(pdf_out, "wb") as f:
        escritor.write(f)
    return total + paginas_extra


def main(argv: list[str] | None = None) -> None:
    from creditos_texto import anadir_argumentos, lineas_desde_args

    p = argparse.ArgumentParser(description="Inserta la página de créditos en un PDF")
    p.add_argument("pdf_in")
    p.add_argument("pdf_out")
    p.add_argument("--idiomas", default="es", help="códigos separados por comas, p. ej. es,de")
    p.add_argument("--tras-pagina", type=int, default=1)
    p.add_argument("--paginas-extra", type=int, default=2)
    p.add_argument("--fuente", default=None, help="ruta a un TTF con ©/ü/ß")
    anadir_argumentos(p)
    a = p.parse_args(argv)
    lineas = unir_bloques([lineas_desde_args(i.strip(), a) for i in a.idiomas.split(",")])
    total = insertar_creditos_pdf(a.pdf_in, a.pdf_out, lineas, a.tras_pagina, a.paginas_extra, a.fuente)
    print(f"{a.pdf_out}: {total} páginas")


if __name__ == "__main__":
    main()
