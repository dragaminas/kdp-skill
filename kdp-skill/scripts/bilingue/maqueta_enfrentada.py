"""Genera el interior bilingüe con el español en páginas pares y el alemán en impares."""

from __future__ import annotations

import html
import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from pypdf import PdfWriter
from pypdf.generic import Fit

from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


PAGE_WIDTH = 396.0
PAGE_HEIGHT = 612.0
MARGIN_INNER = 54.0
MARGIN_OUTER = 40.0
MARGIN_TOP = 50.0
MARGIN_BOTTOM = 56.0
TEXT_TOP = PAGE_HEIGHT - MARGIN_TOP
TEXT_BOTTOM = MARGIN_BOTTOM
TEXT_WIDTH = PAGE_WIDTH - MARGIN_INNER - MARGIN_OUTER
IMAGE_MAX_HEIGHT = (TEXT_TOP - TEXT_BOTTOM) * 0.45
TEXT_SIZE = 10.5
TEXT_LEADING = 13.5
PARAGRAPH_GAP = 4.0

FONT_REGULAR = "Libertine"
FONT_ITALIC = "Libertine-Italic"
FONT_BOLD = "Libertine-Bold"

_MARK = re.compile(r"\{\{g:(\d+)\}\}")
_REGISTERED_FONTS: set[str] = set()


@dataclass
class _PairState:
    y: float = TEXT_TOP
    es: list[dict] = field(default_factory=list)
    de: list[dict] = field(default_factory=list)
    has_content: bool = False


def _register_fonts(dir_fuentes: str) -> None:
    """Registra las tres variantes de Linux Libertine exigidas por la maqueta."""
    key = str(Path(dir_fuentes).resolve())
    if key in _REGISTERED_FONTS:
        return
    base = Path(dir_fuentes)
    paths = {
        FONT_REGULAR: base / "LinLibertine_R_G.ttf",
        FONT_ITALIC: base / "LinLibertine_RI_G.ttf",
        FONT_BOLD: base / "LinLibertine_RB_G.ttf",
    }
    missing = [str(path) for path in paths.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError("Faltan fuentes Linux Libertine: " + ", ".join(missing))
    for name, path in paths.items():
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(path)))
    pdfmetrics.registerFontFamily(
        FONT_REGULAR,
        normal=FONT_REGULAR,
        bold=FONT_BOLD,
        italic=FONT_ITALIC,
        boldItalic=FONT_BOLD,
    )
    _REGISTERED_FONTS.add(key)


def _style(name: str, *, size: float = TEXT_SIZE, leading: float = TEXT_LEADING,
           alignment: int = TA_LEFT, italic: bool = False) -> ParagraphStyle:
    return ParagraphStyle(
        name,
        fontName=FONT_ITALIC if italic else FONT_REGULAR,
        fontSize=size,
        leading=leading,
        alignment=alignment,
        spaceAfter=0,
        spaceBefore=0,
        allowWidows=0,
        allowOrphans=0,
    )


TEXT_STYLE = _style("BilingueTexto")
CHAPTER_STYLE = _style("BilingueCapitulo", size=18, leading=22, alignment=TA_CENTER)
GLOSSARY_STYLE = _style("BilingueGlosario")
GLOSSARY_TITLE_STYLE = _style("BilingueTituloGlosario", size=18, leading=22, alignment=TA_CENTER)
CREDIT_STYLE = _style("BilingueCreditos", size=11, leading=15, alignment=TA_CENTER)
CREDIT_STYLE_FINO = _style("BilingueCreditosFino", size=9, leading=12, alignment=TA_CENTER)


def _pagina_x(page_number: int) -> float:
    """Devuelve el borde izquierdo: exterior en el margen externo de cada verso/recto."""
    return MARGIN_OUTER if page_number % 2 == 0 else MARGIN_INNER


def _texto_pdf(texto: str) -> str:
    """Escapa texto plano y convierte las marcas del glosario en superíndices."""
    escapado = html.escape(str(texto), quote=False)
    return _MARK.sub(r"<super>°</super>", escapado)


def _parrafo(texto: str, estilo: ParagraphStyle = TEXT_STYLE) -> Paragraph:
    return Paragraph(_texto_pdf(texto), estilo)


def _fit(parrafo: Paragraph, ancho: float, disponible: float):
    """Devuelve (primer_fragmento, resto, alto), o None si no cabe ni una parte."""
    disponible = max(0.0, disponible)
    _, alto = parrafo.wrap(ancho, disponible)
    if alto <= disponible + 0.01:
        return parrafo, [], alto
    if disponible < 2 * TEXT_LEADING - 0.01:
        return None
    partes = parrafo.split(ancho, disponible)
    if not partes:
        return None
    primero = partes[0]
    _, alto_primero = primero.wrap(ancho, disponible)
    if alto_primero > disponible + 0.01:
        return None
    return primero, partes[1:], alto_primero


def _accion_texto(identificador: str, k: int, parrafo: Paragraph | None,
                  alto: float, y: float) -> dict:
    return {
        "id": identificador,
        "k": k,
        "kind": "paragraph" if parrafo is not None else "bookmark",
        "paragraph": parrafo,
        "height": alto,
        "y": y,
    }


def _accion_imagen(identificador: str, ruta: str, ancho: float, alto: float, y: float) -> dict:
    return {
        "id": identificador,
        "k": 0,
        "kind": "image",
        "path": ruta,
        "width": ancho,
        "height": alto,
        "y": y,
    }


def _dibujar_accion(pdf: canvas.Canvas, accion: dict, page_number: int,
                    destinos: list[tuple[str, int, float]]) -> None:
    y = accion["y"]
    destino = f'{accion["id"]}-es-{accion["k"]}' if page_number % 2 == 0 else f'{accion["id"]}-de-{accion["k"]}'
    pdf.bookmarkHorizontalAbsolute(destino, y)
    destinos.append((destino, page_number - 1, y))
    x = _pagina_x(page_number)
    if accion["kind"] == "paragraph":
        accion["paragraph"].drawOn(pdf, x, y - accion["height"])
    elif accion["kind"] == "image":
        pdf.drawImage(
            ImageReader(accion["path"]),
            x,
            y - accion["height"],
            width=accion["width"],
            height=accion["height"],
            preserveAspectRatio=True,
            mask="auto",
        )


def _dibujar_numero(pdf: canvas.Canvas) -> None:
    pdf.setFont(FONT_REGULAR, 9)
    pdf.drawCentredString(PAGE_WIDTH / 2, 24, str(pdf.getPageNumber()))


def _vaciar_pareja(pdf: canvas.Canvas, estado: _PairState, page_number: int,
                   avanzar: bool, destinos: list[tuple[str, int, float]]) -> int:
    """Pinta una pareja almacenada y deja el canvas en la siguiente página par si procede."""
    _dibujar_numero(pdf)
    for accion in estado.es:
        _dibujar_accion(pdf, accion, page_number, destinos)
    pdf.showPage()
    page_number += 1
    _dibujar_numero(pdf)
    for accion in estado.de:
        _dibujar_accion(pdf, accion, page_number, destinos)
    if avanzar:
        pdf.showPage()
        page_number += 1
    return page_number


def _nuevo_estado() -> _PairState:
    return _PairState()


def _anadir_parrafo(pdf: canvas.Canvas, estado: _PairState, page_number: int,
                    identificador: str, texto_es: str, texto_de: str,
                    destinos: list[tuple[str, int, float]]):
    """Añade un párrafo, partiéndolo en parejas completas cuando es necesario."""
    pendiente_es = [_parrafo(texto_es)]
    pendiente_de = [_parrafo(texto_de)]
    k = 0
    while pendiente_es or pendiente_de:
        disponible = estado.y - TEXT_BOTTOM
        resultado_es = _fit(pendiente_es[0], TEXT_WIDTH, disponible) if pendiente_es else (None, [], 0.0)
        resultado_de = _fit(pendiente_de[0], TEXT_WIDTH, disponible) if pendiente_de else (None, [], 0.0)
        if resultado_es is None or resultado_de is None:
            if not estado.has_content:
                raise RuntimeError(f"No cabe una línea del párrafo {identificador} en una página vacía")
            page_number = _vaciar_pareja(pdf, estado, page_number, avanzar=True, destinos=destinos)
            estado = _nuevo_estado()
            continue

        primero_es, resto_es, alto_es = resultado_es
        primero_de, resto_de, alto_de = resultado_de
        alto = max(alto_es, alto_de)
        y = estado.y
        estado.es.append(_accion_texto(identificador, k, primero_es, alto_es, y))
        estado.de.append(_accion_texto(identificador, k, primero_de, alto_de, y))
        estado.y -= alto + PARAGRAPH_GAP
        estado.has_content = True
        pendiente_es = resto_es
        pendiente_de = resto_de
        if pendiente_es or pendiente_de:
            page_number = _vaciar_pareja(pdf, estado, page_number, avanzar=True, destinos=destinos)
            estado = _nuevo_estado()
            k += 1
    return estado, page_number


def _anadir_capitulo(pdf: canvas.Canvas, estado: _PairState, page_number: int,
                     identificador: str, texto_es: str, texto_de: str,
                     destinos: list[tuple[str, int, float]]):
    if estado.has_content:
        page_number = _vaciar_pareja(pdf, estado, page_number, avanzar=True, destinos=destinos)
        estado = _nuevo_estado()
    parrafo_es = _parrafo(texto_es, CHAPTER_STYLE)
    parrafo_de = _parrafo(texto_de, CHAPTER_STYLE)
    _, alto_es = parrafo_es.wrap(TEXT_WIDTH, TEXT_TOP - TEXT_BOTTOM)
    _, alto_de = parrafo_de.wrap(TEXT_WIDTH, TEXT_TOP - TEXT_BOTTOM)
    alto = max(alto_es, alto_de)
    y = estado.y
    estado.es.append(_accion_texto(identificador, 0, parrafo_es, alto_es, y))
    estado.de.append(_accion_texto(identificador, 0, parrafo_de, alto_de, y))
    estado.y -= alto + 40.0
    estado.has_content = True
    return estado, page_number


def _anadir_imagen(pdf: canvas.Canvas, estado: _PairState, page_number: int,
                   identificador: str, ruta: str,
                   destinos: list[tuple[str, int, float]]):
    imagen = ImageReader(ruta)
    ancho_original, alto_original = imagen.getSize()
    escala = min(TEXT_WIDTH / ancho_original, IMAGE_MAX_HEIGHT / alto_original)
    ancho = ancho_original * escala
    alto = alto_original * escala
    if estado.y - alto < TEXT_BOTTOM and estado.has_content:
        page_number = _vaciar_pareja(pdf, estado, page_number, avanzar=True, destinos=destinos)
        estado = _nuevo_estado()
    if estado.y - alto < TEXT_BOTTOM:
        raise RuntimeError(f"No cabe la imagen {identificador} en una página vacía")
    y = estado.y
    estado.es.append(_accion_imagen(identificador, ruta, ancho, alto, y))
    estado.de.append(_accion_imagen(identificador, ruta, ancho, alto, y))
    estado.y -= alto + PARAGRAPH_GAP
    estado.has_content = True
    return estado, page_number


def _portadilla(pdf: canvas.Canvas, libro: dict) -> None:
    pdf.setFont(FONT_BOLD, 22)
    pdf.drawCentredString(PAGE_WIDTH / 2, 410, libro.get("titulo_es", ""))
    pdf.drawCentredString(PAGE_WIDTH / 2, 370, libro.get("titulo_de", ""))
    pdf.setFont(FONT_REGULAR, 14)
    pdf.drawCentredString(PAGE_WIDTH / 2, 315, libro.get("autor", ""))


def _creditos(pdf: canvas.Canvas, libro: dict) -> None:
    if "creditos" not in libro:
        creditos = [
            "© 2026 Eric Cordero",
            "Traducción al alemán: Eric Cordero con ayuda de inteligencia artificial; "
            "revisada por un lector nativo",
            "Edición bilingüe español–alemán",
        ]
        y = 410.0
        for texto in creditos:
            parrafo = Paragraph(html.escape(texto, quote=False), CREDIT_STYLE)
            _, alto = parrafo.wrap(TEXT_WIDTH, 120)
            parrafo.drawOn(pdf, MARGIN_OUTER, y - alto)
            y -= alto + 24
        return

    y = 560.0
    for texto in libro["creditos"]:
        if texto == "":
            y -= 10
            if y < MARGIN_BOTTOM:
                raise ValueError("los créditos no caben")
            continue
        parrafo = Paragraph(html.escape(texto, quote=False), CREDIT_STYLE_FINO)
        _, alto = parrafo.wrap(TEXT_WIDTH, 120)
        if y - alto < MARGIN_BOTTOM:
            raise ValueError("los créditos no caben")
        parrafo.drawOn(pdf, MARGIN_OUTER, y - alto)
        y -= alto + 5


def _glosario_parrafos(libro: dict) -> list[Paragraph]:
    items = [Paragraph("Glossar", GLOSSARY_TITLE_STYLE)]
    for entrada in libro.get("glosario", []):
        termino = html.escape(str(entrada.get("termino", "")), quote=False)
        explicacion = html.escape(str(entrada.get("de", "")), quote=False)
        items.append(Paragraph(f"<b>{termino}</b> — {explicacion}", GLOSSARY_STYLE))
    return items


def _dibujar_flujo_glosario(pdf: canvas.Canvas, page_number: int,
                            items: list[Paragraph]) -> tuple[int, list[Paragraph]]:
    """Dibuja en la página actual lo que quepa; devuelve lo que pasa a la siguiente."""
    y = TEXT_TOP
    x = _pagina_x(page_number)
    while items:
        resultado = _fit(items[0], TEXT_WIDTH, y - TEXT_BOTTOM)
        if resultado is None:
            break
        primero, resto, alto = resultado
        primero.drawOn(pdf, x, y - alto)
        y -= alto + PARAGRAPH_GAP
        items = list(resto) + items[1:]
        if resto:
            break
    return page_number, items


def _anadir_glosario(pdf: canvas.Canvas, page_number: int, libro: dict) -> int:
    """El glosario va a una columna corrida, sin enfrentamiento, en las páginas que haga falta."""
    restantes = _glosario_parrafos(libro)
    _dibujar_numero(pdf)
    _, restantes = _dibujar_flujo_glosario(pdf, page_number, restantes)
    while restantes:
        pdf.showPage()
        page_number += 1
        _dibujar_numero(pdf)
        _, restantes = _dibujar_flujo_glosario(pdf, page_number, restantes)
    return page_number


def _anadir_destinos_pdf(salida_pdf: str, destinos: list[tuple[str, int, float]]) -> None:
    """Publica los destinos como nombres PDF; ReportLab 5 no los añade al catálogo."""
    if not destinos:
        return
    ruta = Path(salida_pdf)
    escritor = PdfWriter(clone_from=str(ruta))
    vistos: set[str] = set()
    for nombre, pagina, y in destinos:
        if nombre in vistos:
            continue
        escritor.add_named_destination(nombre, pagina, Fit.xyz(left=0, top=y, zoom=0))
        vistos.add(nombre)
    temporal = tempfile.NamedTemporaryFile(
        mode="wb", suffix=".pdf", prefix=".interior-", dir=ruta.parent, delete=False)
    temporal.close()
    try:
        escritor.write(temporal.name)
        os.replace(temporal.name, ruta)
    finally:
        if os.path.exists(temporal.name):
            os.unlink(temporal.name)


def maquetar(libro: dict, dir_imagenes: str, salida_pdf: str,
             dir_fuentes: str = "C:/Windows/Fonts") -> dict:
    """Genera el PDF y devuelve su número total de páginas."""
    _register_fonts(dir_fuentes)
    pdf = canvas.Canvas(salida_pdf, pagesize=(PAGE_WIDTH, PAGE_HEIGHT), pageCompression=1)
    pdf.setTitle(f'{libro.get("titulo_es", "")} / {libro.get("titulo_de", "")}')
    pdf.setAuthor(libro.get("autor", ""))

    _portadilla(pdf, libro)
    pdf.showPage()
    _creditos(pdf, libro)
    pdf.showPage()
    # Página de cortesía para que el primer capítulo empiece en un verso par.
    pdf.showPage()
    page_number = 4
    estado = _nuevo_estado()
    destinos: list[tuple[str, int, float]] = []

    for bloque in libro.get("bloques", []):
        tipo = bloque.get("tipo")
        identificador = bloque["id"]
        if tipo == "titulo":
            continue
        if tipo == "capitulo":
            estado, page_number = _anadir_capitulo(
                pdf, estado, page_number, identificador, bloque.get("es", ""), bloque.get("de", ""), destinos)
        elif tipo == "parrafo":
            estado, page_number = _anadir_parrafo(
                pdf, estado, page_number, identificador, bloque.get("es", ""), bloque.get("de", ""), destinos)
        elif tipo == "imagen":
            ruta = str(Path(dir_imagenes) / bloque["src"])
            estado, page_number = _anadir_imagen(pdf, estado, page_number, identificador, ruta, destinos)

    if estado.has_content:
        page_number = _vaciar_pareja(pdf, estado, page_number, avanzar=True, destinos=destinos)
        estado = _nuevo_estado()
    if libro.get("glosario"):
        page_number = _anadir_glosario(pdf, page_number, libro)
    else:
        # Tras avanzar una pareja queda abierta la página par siguiente, aún no escrita.
        page_number -= 1

    pdf.save()
    _anadir_destinos_pdf(salida_pdf, destinos)
    return {"paginas": page_number}


def main(argv: list[str]) -> None:
    if len(argv) != 4:
        raise SystemExit("Uso: python maqueta_enfrentada.py <bilingue.json> <dir_imagenes> <salida.pdf>")
    with open(argv[1], encoding="utf-8") as archivo:
        libro = json.load(archivo)
    resultado = maquetar(libro, argv[2], argv[3])
    print(json.dumps(resultado, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv)
