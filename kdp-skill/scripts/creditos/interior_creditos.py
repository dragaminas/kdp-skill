"""Monta el interior de tapa blanda con una página de créditos."""

from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

import pymupdf as fitz


ANCHO, ALTO = 396, 612
X_TEXTO, X_FIN = 54, 345
Y_TOPE, Y_BASE = 51, 530
CUERPO, INTERLINEA = 9, 12
HUECO_FOLIO = (180, 545, 220, 559)
FOLIO_Y, FOLIO_CUERPO = 555, 9
CAJA_IMAGEN = (36, 36, 360, 540)


def partir_lineas(
    parrafos: list[str],
    fuente: fitz.Font,
    cuerpo: float = CUERPO,
    ancho: float = X_FIN - X_TEXTO,
) -> list[str]:
    """Parte cada párrafo por palabras sin superar el ancho disponible."""
    lineas: list[str] = []
    for parrafo in parrafos:
        palabras = parrafo.split()
        if not palabras:
            lineas.append("")
            continue
        actual: list[str] = []
        for palabra in palabras:
            if fuente.text_length(palabra, fontsize=cuerpo) > ancho:
                raise ValueError(f"Una palabra de los créditos no cabe en el ancho disponible: {palabra!r}")
            candidata = " ".join([*actual, palabra])
            if actual and fuente.text_length(candidata, fontsize=cuerpo) > ancho:
                lineas.append(" ".join(actual))
                actual = [palabra]
            else:
                actual.append(palabra)
        lineas.append(" ".join(actual))
    return lineas


def _poner_folio(pagina: fitz.Page, numero: int, fuente: str, fuente_pdf: fitz.Font) -> None:
    pagina.insert_font(fontname="Numeracion", fontfile=fuente)
    texto = str(numero)
    x = (ANCHO - fuente_pdf.text_length(texto, fontsize=FOLIO_CUERPO)) / 2
    pagina.insert_text((x, FOLIO_Y), texto, fontsize=FOLIO_CUERPO, fontname="Numeracion")


def _quitar_folio_del_stream(documento: fitz.Document, pagina: fitz.Page) -> bool:
    patron = re.compile(
        rb"/Artifact\s*<</Type/Pagination\s*/Subtype/Footer\s*>>\s*BDC.*?EMC",
        re.DOTALL,
    )
    for xref in pagina.get_contents():
        contenido = documento.xref_stream(xref)
        nuevo, cambios = patron.subn(b"", contenido, count=1)
        if cambios:
            documento.update_stream(xref, nuevo)
            return True
    return False


def _copiar_pagina_sin_folio(salida: fitz.Document, base: fitz.Document, indice: int) -> fitz.Page:
    salida.insert_pdf(base, from_page=indice, to_page=indice)
    pagina = salida[-1]
    if not _quitar_folio_del_stream(salida, pagina):
        pagina.add_redact_annot(fitz.Rect(*HUECO_FOLIO), fill=(1, 1, 1))
        pagina.apply_redactions(images=0, graphics=0, text=0)
    else:
        pagina.draw_rect(fitz.Rect(*HUECO_FOLIO), color=(1, 1, 1), fill=(1, 1, 1), overlay=True)
    return pagina


def montar_interior(
    base_pdf: str,
    ilustraciones_106: dict[int, str],
    salida: str,
    parrafos: list[str],
    fuente: str = "C:/Windows/Fonts/arial.ttf",
) -> int:
    """Escribe el interior de 108 páginas y devuelve su número de páginas."""
    temporal = Path(f"{salida}.tmp")
    temporal.unlink(missing_ok=True)
    if Path(salida).exists():
        raise FileExistsError(salida)
    fuente_pdf = fitz.Font(fontfile=fuente)
    lineas = partir_lineas(parrafos, fuente_pdf)
    if lineas:
        primera_y = Y_BASE - (len(lineas) - 1) * INTERLINEA
        if primera_y < Y_TOPE + CUERPO:
            raise ValueError("los créditos no caben")

    base = fitz.open(base_pdf)
    salida_doc = fitz.open()
    try:
        total_antes = len(base) + len(ilustraciones_106)
        if set(ilustraciones_106) - set(range(1, total_antes + 1)):
            raise ValueError("las páginas de las ilustraciones no son válidas")

        indice_base = 0

        def anadir_pagina(numero: int, folio: int) -> None:
            nonlocal indice_base
            if numero in ilustraciones_106:
                pagina = salida_doc.new_page(width=ANCHO, height=ALTO)
                pagina.insert_image(
                    fitz.Rect(*CAJA_IMAGEN),
                    filename=str(ilustraciones_106[numero]),
                    keep_proportion=True,
                )
            else:
                pagina = _copiar_pagina_sin_folio(salida_doc, base, indice_base)
                indice_base += 1
            _poner_folio(pagina, folio, fuente, fuente_pdf)

        anadir_pagina(1, 1)

        for numero in range(2, total_antes + 1):
            anadir_pagina(numero, numero + 1)

        pagina_creditos = salida_doc.new_page(pno=1, width=ANCHO, height=ALTO)
        pagina_creditos.insert_font(fontname="Creditos", fontfile=fuente)
        for indice, linea in enumerate(lineas):
            y = Y_BASE - (len(lineas) - indice - 1) * INTERLINEA
            x = X_TEXTO
            if not linea:
                continue
            espacio = fuente_pdf.text_length(" ", fontsize=CUERPO)
            for palabra in linea.split(" "):
                pagina_creditos.insert_text(
                    (x, y),
                    palabra,
                    fontsize=CUERPO,
                    fontname="Creditos",
                )
                x += fuente_pdf.text_length(palabra, fontsize=CUERPO) + espacio
        texto_real = _normalizar(pagina_creditos.get_text().replace("\u00ad", "-"))
        texto_pedido = _normalizar(" ".join(parrafo for parrafo in parrafos if parrafo))
        if texto_real != texto_pedido:
            raise ValueError(f"los créditos no se han escrito bien: {texto_real!r} != {texto_pedido!r}")

        salida_doc.new_page(width=ANCHO, height=ALTO)
        salida_doc.save(str(temporal), garbage=4, deflate=True)
        os.replace(temporal, salida)
        return len(salida_doc)
    finally:
        salida_doc.close()
        base.close()
        temporal.unlink(missing_ok=True)


def texto_sin_folio(pagina: fitz.Page) -> str:
    """Devuelve el texto de una página omitiendo los folios de su posición."""
    lineas: list[str] = []
    hueco = fitz.Rect(*HUECO_FOLIO)
    for bloque in pagina.get_text("dict").get("blocks", []):
        if bloque.get("type") != 0:
            continue
        if hueco.intersects(fitz.Rect(*bloque["bbox"])):
            continue
        for linea in bloque.get("lines", []):
            lineas.append("".join(span["text"] for span in linea.get("spans", [])))
    if lineas and re.fullmatch(r"\d+", lineas[-1].strip()):
        lineas.pop()
    return "\n".join(lineas).replace("\xa0", " ").strip()


def _normalizar(texto: str) -> str:
    return " ".join(texto.split())


def _ultimo_folio(pagina: fitz.Page) -> str:
    lineas = pagina.get_text().strip().splitlines()
    return lineas[-1].strip() if lineas else ""

def _render_gris(pagina: fitz.Page, rect: fitz.Rect) -> bytes:
    pixmap = pagina.get_pixmap(
        matrix=fitz.Matrix(1, 1),
        colorspace=fitz.csGRAY,
        clip=rect,
        alpha=False,
    )
    return bytes(pixmap.samples)


def _hay_texto_en_hueco_folio(pagina: fitz.Page) -> bool:
    hueco = fitz.Rect(*HUECO_FOLIO)
    return any(
        hueco.intersects(fitz.Rect(*bloque[:4]))
        for bloque in pagina.get_text("blocks")
        if len(bloque) >= 4 and bloque[4].strip()
    )



def comprobar(nuevo_pdf: str, viejo_pdf: str, parrafos: list[str]) -> list[str]:
    """Comprueba la estructura y el contenido del interior nuevo."""
    fallos: list[str] = []
    with fitz.open(nuevo_pdf) as nuevo, fitz.open(viejo_pdf) as viejo:
        if len(nuevo) != len(viejo) + 2:
            fallos.append("número de páginas incorrecto")

        for indice, pagina in enumerate(nuevo, start=1):
            if abs(pagina.rect.width - ANCHO) > 0.01 or abs(pagina.rect.height - ALTO) > 0.01:
                fallos.append(f"tamaño incorrecto en la página {indice}")
            for fuente in pagina.get_fonts():
                if len(fuente) > 1 and str(fuente[1]).lower() == "n/a":
                    fallos.append(f"fuente no incrustada en la página {indice}")

        if nuevo and viejo:
            if texto_sin_folio(nuevo[0]) != texto_sin_folio(viejo[0]):
                fallos.append("cambió el texto de la página 1")
            if _ultimo_folio(nuevo[0]) != "1":
                fallos.append("folio incorrecto en la página 1")

        limite = min(len(viejo), max(0, len(nuevo) - 2))
        zona_superior = fitz.Rect(0, 0, ANCHO, 540)
        for pagina_vieja in range(1, limite + 1):
            indice_nuevo = 0 if pagina_vieja == 1 else pagina_vieja
            pagina_original = viejo[pagina_vieja - 1]
            pagina_generada = nuevo[indice_nuevo]
            if _render_gris(pagina_original, zona_superior) != _render_gris(
                pagina_generada, zona_superior
            ):
                fallos.append(f"cambió la imagen de la página {pagina_vieja}")
            if pagina_vieja == 1:
                continue
            if texto_sin_folio(pagina_generada) != texto_sin_folio(pagina_original):
                fallos.append(f"cambió el texto de la página {pagina_vieja}")
            if _ultimo_folio(pagina_generada) != str(pagina_vieja + 1):
                fallos.append(f"folio incorrecto en la página {pagina_vieja + 1}")
            if not texto_sin_folio(pagina_original) and not pagina_generada.get_images():
                fallos.append(f"falta la ilustración de la página {pagina_vieja + 1}")

        if len(nuevo) > 1:
            texto_creditos = _normalizar(nuevo[1].get_text().replace("\u00ad", "-"))
            for parrafo in parrafos:
                if parrafo and _normalizar(parrafo) not in texto_creditos:
                    fallos.append(f"falta un párrafo de créditos: {parrafo!r}")
            if _hay_texto_en_hueco_folio(nuevo[1]):
                fallos.append("la página de créditos tiene folio")

        if len(nuevo) >= 1:
            pixmap = nuevo[-1].get_pixmap(
                matrix=fitz.Matrix(1, 1),
                colorspace=fitz.csGRAY,
                alpha=False,
            )
            if any(pixel != 255 for pixel in pixmap.samples):
                fallos.append("la última página no está en blanco")

        return fallos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("obra")
    parser.add_argument("salida")
    parser.add_argument("creditos_json")
    parser.add_argument("variante")
    args = parser.parse_args(argv)

    from creditos_texto import cargar_creditos

    obra = Path(args.obra)
    tapa = obra / "publicacion-tapa-blanda"
    base = tapa / "Interior-capitulos-parrafo-XIX-final.pdf"
    viejo = tapa / "Interior-impreso-XIX-final.pdf"
    revision = obra / "revision-capitulos"
    recursos = obra / "recursos"
    paginas = (5, 8, 18, 51, 57, 64, 74, 88)
    ilustraciones = {
        pagina: str(revision / "iglesia-gris.png" if pagina == 51 else recursos / f"{indice}-gris.png")
        for indice, pagina in enumerate(paginas, start=1)
    }

    parrafos = cargar_creditos(args.creditos_json, args.variante)
    total = montar_interior(str(base), ilustraciones, args.salida, parrafos)
    print(f"PAGINAS {total}")
    fallos = comprobar(args.salida, str(viejo), parrafos)
    if fallos:
        os.replace(args.salida, f"{args.salida}.rechazado")
        for fallo in fallos:
            print(fallo)
        return 1
    print("OK interior_creditos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
