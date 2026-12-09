"""Genera el documento de lectura para la revisión alemana."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.shared import Mm, Pt


INSTRUCCIONES = (
    "Bitte lesen Sie nur die rechte Spalte (Deutsch). Korrekturen bitte direkt im Text "
    "mit „Änderungen nachverfolgen“ oder als Kommentar. Die linke Spalte ist das "
    "spanische Original und bleibt unverändert."
)
_MARCA = re.compile(r"\{\{g:\d+\}\}")
_TIPOS_TEXTO = {"titulo", "capitulo", "parrafo"}


def _sin_marcas(texto: str) -> str:
    return _MARCA.sub("°", texto)


def _configurar_fuente(parrafo, negrita: bool = False) -> None:
    for run in parrafo.runs:
        run.font.size = Pt(10)
        if negrita:
            run.bold = True


def _poner_celda(celda, texto: str, negrita: bool = False) -> None:
    celda.text = _sin_marcas(texto)
    for parrafo in celda.paragraphs:
        _configurar_fuente(parrafo, negrita)


def generar_docx(libro: dict, salida: str) -> int:
    """Genera un DOCX de lectura y devuelve el número de filas de texto."""
    documento = Document()
    seccion = documento.sections[0]
    seccion.orientation = WD_ORIENT.LANDSCAPE
    seccion.page_width = Mm(297)
    seccion.page_height = Mm(210)
    documento.styles["Normal"].font.size = Pt(10)

    instrucciones = documento.add_paragraph(INSTRUCCIONES)
    _configurar_fuente(instrucciones)
    documento.add_page_break()

    tabla = documento.add_table(rows=1, cols=3)
    tabla.style = "Table Grid"
    tabla.autofit = True
    encabezados = ("Nr.", "Español", "Deutsch")
    for celda, texto in zip(tabla.rows[0].cells, encabezados):
        _poner_celda(celda, texto, negrita=True)

    filas = 0
    for bloque in libro.get("bloques", []):
        if bloque.get("tipo") not in _TIPOS_TEXTO:
            continue
        fila = tabla.add_row()
        negrita = bloque["tipo"] == "capitulo"
        _poner_celda(fila.cells[0], bloque["id"], negrita)
        _poner_celda(fila.cells[1], bloque.get("es", ""), negrita)
        _poner_celda(fila.cells[2], bloque.get("de", ""), negrita)
        filas += 1

    documento.save(salida)
    return filas


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv if argv is None else argv
    if len(argv) != 3:
        raise SystemExit(f"Uso: {Path(argv[0]).name} <bilingue.json> <salida.docx>")
    with open(argv[1], "r", encoding="utf-8") as archivo:
        libro = json.load(archivo)
    filas = generar_docx(libro, argv[2])
    print(json.dumps({"filas": filas}, ensure_ascii=False))


if __name__ == "__main__":
    main()
