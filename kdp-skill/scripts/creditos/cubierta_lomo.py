"""Ancho de cubierta KDP y ajuste del SVG de cubierta a otro número de páginas.

Reutiliza de bilingue/cubierta_bilingue.py la capa plana id="guias" y los ids
de la portada. Decisión de ajuste: la contraportada (mitad izquierda) no se
mueve; el lomo crece en delta pulgadas (fondo id="image1-0" y máscara
id="rect3"); la portada y sus textos se desplazan +delta; el texto del lomo
(id="text11-6") se desplaza delta/2 para seguir centrado.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf as fitz

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bilingue"))
from cubierta_bilingue import (  # noqa: E402
    _buscar_id,
    _buscar_padre,
    _envolver_portada,
    _numero,
    _q,
)

LOMO_POR_PAGINA = {"crema": 0.0025, "blanco": 0.002252}
ALTO_DEFECTO = 8.75


def ancho_cubierta(paginas: int, trim_ancho: float = 5.5, papel: str = "crema", sangrado: float = 0.125) -> float:
    """Ancho total de la cubierta en pulgadas (dos tapas + lomo + sangrado)."""
    if papel not in LOMO_POR_PAGINA:
        raise ValueError(f"papel desconocido: {papel!r}")
    return round(2 * trim_ancho + paginas * LOMO_POR_PAGINA[papel] + 2 * sangrado, 4)


def ajustar_svg(
    svg_in: str,
    svg_out: str,
    paginas_nuevas: int,
    paginas_antes: int = 106,
    papel: str = "crema",
) -> float:
    """Escribe *svg_out* con la cubierta para *paginas_nuevas*; devuelve el ancho nuevo."""
    if Path(svg_out).exists():
        raise FileExistsError(svg_out)
    arbol = ET.parse(svg_in)
    raiz = arbol.getroot()
    ancho_antes = ancho_cubierta(paginas_antes, papel=papel)
    if raiz.get("viewBox") != f"0 0 {_numero(ancho_antes)} {_numero(ALTO_DEFECTO)}" or raiz.get("width") != f"{_numero(ancho_antes)}in":
        raise ValueError(
            f"El SVG no es el de {paginas_antes} páginas: esperado viewBox "
            f"'0 0 {_numero(ancho_antes)} 8.75' y width '{_numero(ancho_antes)}in', "
            f"hallado {raiz.get('viewBox')!r} / {raiz.get('width')!r}"
        )
    ancho = ancho_cubierta(paginas_nuevas, papel=papel)
    delta = round(ancho - ancho_antes, 4)
    raiz.set("width", f"{_numero(ancho)}in")
    raiz.set("viewBox", f"0 0 {_numero(ancho)} {_numero(ALTO_DEFECTO)}")

    imagen = _buscar_id(raiz, "image1")
    rect = _buscar_id(raiz, "rect3")
    fondo = _buscar_id(raiz, "image1-0")
    for nombre, elem in (("image1", imagen), ("rect3", rect), ("image1-0", fondo)):
        if elem is None:
            raise ValueError(f'No se encuentra id="{nombre}" en el SVG')
    imagen.set("x", _numero(float(imagen.get("x", "0")) + delta))
    rect.set("width", _numero(float(rect.get("width")) + delta))
    fondo.set("width", _numero(float(fondo.get("width", "0")) + delta))
    _envolver_portada(raiz, delta)

    texto_lomo = _buscar_id(raiz, "text11-6")
    if texto_lomo is not None:
        padre = _buscar_padre(raiz, texto_lomo)
        pos = list(padre).index(texto_lomo)
        padre.remove(texto_lomo)
        grupo = ET.Element(_q("g"), {"transform": f"translate({_numero(delta / 2)},0)"})
        grupo.append(texto_lomo)
        padre.insert(pos, grupo)
    arbol.write(svg_out, encoding="utf-8", xml_declaration=True)
    return ancho


def exportar_pdf(
    svg: str,
    pdf: str,
    inkscape: str = "C:/Program Files/Inkscape/bin/inkscape.exe",
) -> None:
    """Exporta un SVG a PDF con Inkscape sin sobrescribir la salida."""
    temporal = Path(f"{pdf}.tmp.pdf")
    temporal.unlink(missing_ok=True)
    if Path(pdf).exists():
        raise FileExistsError(pdf)
    if not Path(inkscape).exists():
        raise FileNotFoundError(inkscape)
    try:
        subprocess.run(
            [
                inkscape,
                svg,
                "--export-type=pdf",
                "--export-text-to-path",
                f"--export-filename={temporal}",
            ],
            check=True,
            timeout=600,
        )
        os.replace(temporal, pdf)
    finally:
        temporal.unlink(missing_ok=True)


def comprobar_pdf(
    pdf: str,
    paginas: int,
    papel: str = "crema",
    ppp_minimo: float = 300.0,
) -> list[str]:
    """Comprueba tamaño, resolución de imágenes y ausencia de texto extraíble."""
    fallos: list[str] = []
    documento = fitz.open(pdf)
    try:
        if len(documento) != 1:
            fallos.append("el PDF debe tener una sola página")
            return fallos

        pagina = documento[0]
        ancho_esperado = ancho_cubierta(paginas, papel=papel) * 72
        if abs(pagina.rect.width - ancho_esperado) > 0.05:
            fallos.append(
                f"ancho incorrecto: {pagina.rect.width:.2f} pt; "
                f"se esperaban {ancho_esperado:.2f} pt"
            )
        if abs(pagina.rect.height - 630.0) > 0.05:
            fallos.append(
                f"alto incorrecto: {pagina.rect.height:.2f} pt; se esperaban 630.00 pt"
            )
        if pagina.get_text().strip():
            fallos.append("el PDF contiene texto extraíble")

        for imagen in pagina.get_image_info(xrefs=True):
            if imagen.get("xref", 0) == 0:
                continue
            x0, y0, x1, y1 = imagen["bbox"]
            ancho_pulgadas = (x1 - x0) / 72
            alto_pulgadas = (y1 - y0) / 72
            ppp_x = imagen["width"] / ancho_pulgadas if ancho_pulgadas > 0 else 0
            ppp_y = imagen["height"] / alto_pulgadas if alto_pulgadas > 0 else 0
            if ppp_x < ppp_minimo or ppp_y < ppp_minimo:
                fallos.append(
                    f"imagen xref {imagen['xref']} por debajo de {ppp_minimo:g} ppp: "
                    f"{ppp_x:.1f} × {ppp_y:.1f} ppp"
                )
        return fallos
    finally:
        documento.close()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("svg_in")
    p.add_argument("svg_out")
    p.add_argument("--paginas", type=int, required=True, help="páginas nuevas")
    p.add_argument("--paginas-antes", type=int, default=106)
    p.add_argument("--papel", default="crema", choices=sorted(LOMO_POR_PAGINA))
    p.add_argument("--pdf", help="PDF de cubierta que se exportará y comprobará")
    p.add_argument("--inkscape", default="C:/Program Files/Inkscape/bin/inkscape.exe")
    a = p.parse_args(argv)
    if a.pdf:
        if Path(a.pdf).exists():
            raise FileExistsError(a.pdf)
        if not Path(a.inkscape).exists():
            raise FileNotFoundError(a.inkscape)
    ajustar_svg(a.svg_in, a.svg_out, a.paginas, a.paginas_antes, a.papel)
    if a.pdf:
        exportar_pdf(a.svg_out, a.pdf, a.inkscape)
        fallos = comprobar_pdf(a.pdf, a.paginas, a.papel)
        if fallos:
            for destino in (a.svg_out, a.pdf):
                if Path(destino).exists():
                    os.replace(destino, f"{destino}.rechazado")
            for fallo in fallos:
                print(fallo)
            return 1
        print("OK cubierta_lomo")
        return 0
    print(f"ancho nuevo: {ancho_cubierta(a.paginas, papel=a.papel)} in")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


