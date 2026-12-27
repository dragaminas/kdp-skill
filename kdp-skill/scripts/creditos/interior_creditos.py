"""Monta el interior de tapa blanda con una página de créditos."""

from __future__ import annotations

import argparse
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


def _copiar_pagina_sin_folio(salida: fitz.Document, base: fitz.Document, indice: int) -> fitz.Page:
    salida.insert_pdf(base, from_page=indice, to_page=indice)
    pagina = salida[-1]
    pagina.add_redact_annot(fitz.Rect(*HUECO_FOLIO), fill=(1, 1, 1))
    pagina.apply_redactions(images=0, graphics=0, text=0)
    return pagina


def montar_interior(
    base_pdf: str,
    ilustraciones_106: dict[int, str],
    salida: str,
    parrafos: list[str],
    fuente: str = "C:/Windows/Fonts/arial.ttf",
) -> int:
    """Escribe el interior de 108 páginas y devuelve su número de páginas."""
    if Path(salida).exists():
        raise FileExistsError(salida)

    fuente_pdf = fitz.Font(fontfile=fuente)
    lineas = partir_lineas(parrafos, fuente_pdf)
    if lineas:
        primera_y = Y_BASE - (len(lineas) - 1) * INTERLINEA
        if primera_y < Y_TOPE + CUERPO:
            raise ValueError("los créditos no caben")

    base = fitz.open(base_pdf)
    total_antes = len(base) + len(ilustraciones_106)
    if set(ilustraciones_106) - set(range(1, total_antes + 1)):
        base.close()
        raise ValueError("las páginas de las ilustraciones no son válidas")

    salida_doc = fitz.open()
    try:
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

        pagina_creditos = salida_doc.new_page(width=ANCHO, height=ALTO)
        for indice, linea in enumerate(lineas):
            y = Y_BASE - (len(lineas) - indice - 1) * INTERLINEA
            pagina_creditos.insert_text(
                (X_TEXTO, y),
                linea,
                fontsize=CUERPO,
                fontname="Creditos",
                fontfile=fuente,
                set_simple=1,
            )

        for numero in range(2, total_antes + 1):
            anadir_pagina(numero, numero + 1)

        salida_doc.new_page(width=ANCHO, height=ALTO)
        salida_doc.save(salida, garbage=4, deflate=True)
        return len(salida_doc)
    finally:
        salida_doc.close()
        base.close()


def texto_sin_folio(pagina: fitz.Page) -> str:
    """Devuelve el texto de una página omitiendo un folio final aislado."""
    lineas = pagina.get_text().replace("\xa0", " ").splitlines()
    if lineas and re.fullmatch(r"\d+", lineas[-1].strip()):
        lineas.pop()
    return "\n".join(lineas).strip()


def _normalizar(texto: str) -> str:
    return " ".join(texto.split())


def _ultimo_folio(pagina: fitz.Page) -> str:
    lineas = pagina.get_text().strip().splitlines()
    return lineas[-1].strip() if lineas else ""


def comprobar(nuevo_pdf: str, viejo_pdf: str, parrafos: list[str]) -> list[str]:
    """Comprueba la estructura y el contenido del interior nuevo."""
    fallos: list[str] = []
    nuevo = fitz.open(nuevo_pdf)
    viejo = fitz.open(viejo_pdf)
    try:
        if len(nuevo) != len(viejo) + 2:
            fallos.append("número de páginas incorrecto")

        for indice, pagina in enumerate(nuevo, start=1):
            if abs(pagina.rect.width - ANCHO) > 0.01 or abs(pagina.rect.height - ALTO) > 0.01:
                fallos.append(f"tamaño incorrecto en la página {indice}")
            for fuente in pagina.get_fonts():
                if len(fuente) > 1 and str(fuente[1]).lower() == "n/a":
                    fallos.append(f"fuente no incrustada en la página {indice}")

        if nuevo and viejo and texto_sin_folio(nuevo[0]) != texto_sin_folio(viejo[0]):
            fallos.append("cambió el texto de la página 1")
        if nuevo and _ultimo_folio(nuevo[0]) != "1":
            fallos.append("folio incorrecto en la página 1")

        limite = min(len(viejo), max(0, len(nuevo) - 2))
        for pagina_vieja in range(2, limite + 1):
            pagina_nueva = pagina_vieja
            if texto_sin_folio(nuevo[pagina_nueva]) != texto_sin_folio(viejo[pagina_vieja - 1]):
                fallos.append(f"cambió el texto de la página {pagina_vieja}")
            if _ultimo_folio(nuevo[pagina_nueva]) != str(pagina_vieja + 1):
                fallos.append(f"folio incorrecto en la página {pagina_vieja + 1}")
            if not texto_sin_folio(viejo[pagina_vieja - 1]) and not nuevo[pagina_nueva].get_images():
                fallos.append(f"falta la ilustración de la página {pagina_vieja + 1}")

        if len(nuevo) > 1:
            texto_creditos = _normalizar(texto_sin_folio(nuevo[1]))
            for parrafo in parrafos:
                if parrafo and _normalizar(parrafo) not in texto_creditos:
                    fallos.append(f"falta un párrafo de créditos: {parrafo!r}")
            if _ultimo_folio(nuevo[1]).isdigit():
                fallos.append("la página de créditos tiene folio")

        if len(nuevo) >= 1:
            ultima = nuevo[-1]
            if ultima.get_text().strip() or ultima.get_images():
                fallos.append("la última página no está en blanco")

        return fallos
    finally:
        nuevo.close()
        viejo.close()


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
        for fallo in fallos:
            print(fallo)
        return 1
    print("OK interior_creditos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
