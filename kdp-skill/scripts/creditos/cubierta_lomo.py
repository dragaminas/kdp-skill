"""Ancho de cubierta KDP y ajuste del SVG de cubierta a otro número de páginas.

Reutiliza de bilingue/cubierta_bilingue.py la capa plana id="guias" y los ids
de la portada. Decisión de ajuste: la contraportada (mitad izquierda) no se
mueve; el lomo crece en delta pulgadas (fondo id="image1-0" y máscara
id="rect3"); la portada y sus textos se desplazan +delta; el texto del lomo
(id="text11-6") se desplaza delta/2 para seguir centrado.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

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
    if Path(svg_in).resolve() == Path(svg_out).resolve():
        raise ValueError("La salida no puede sobrescribir el SVG de entrada")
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


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("svg_in")
    p.add_argument("svg_out")
    p.add_argument("--paginas", type=int, required=True, help="páginas nuevas")
    p.add_argument("--paginas-antes", type=int, default=106)
    p.add_argument("--papel", default="crema", choices=sorted(LOMO_POR_PAGINA))
    a = p.parse_args(argv)
    print(f"ancho nuevo: {ajustar_svg(a.svg_in, a.svg_out, a.paginas, a.paginas_antes, a.papel)} in")


if __name__ == "__main__":
    main()
