#!/usr/bin/env python3
"""Create editable paperback-cover and interior-illustration SVG templates."""

import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path


SPINE_IN_PER_PAGE = {
    "white": Decimal("0.002252"),
    "cream": Decimal("0.0025"),
    "standard-color": Decimal("0.002252"),
    "premium-color": Decimal("0.002347"),
}
BLEED = Decimal("0.125")
def fmt(value):
    return format(value.normalize(), "f")


def document(width, height, title, guide_content):
    # Native Inkscape layers make the marks easy to hide before final export.
    # The guide layer is intentionally visible and therefore must not be printed.
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{fmt(width)}in" height="{fmt(height)}in" viewBox="0 0 {fmt(width)} {fmt(height)}">
  <title>{title}</title>
  <g inkscape:groupmode="layer" inkscape:label="Dibujo" id="dibujo"/>
  <g inkscape:groupmode="layer" inkscape:label="Guías - ocultar antes de exportar" id="guias" fill="none" stroke="#0077cc" stroke-width="0.005" stroke-dasharray="0.04 0.03">
{guide_content}
  </g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--pages", type=int, required=True)
    parser.add_argument("--paper", choices=SPINE_IN_PER_PAGE, required=True)
    parser.add_argument("--width-in", type=Decimal, default=Decimal("5.5"))
    parser.add_argument("--height-in", type=Decimal, default=Decimal("8.5"))
    parser.add_argument("--margin-horizontal-in", type=Decimal, default=Decimal("0.75"))
    parser.add_argument("--margin-vertical-in", type=Decimal, default=Decimal("0.71"))
    args = parser.parse_args()
    if not 24 <= args.pages <= 828 or args.pages % 2:
        parser.error("--pages debe ser par, entre 24 y 828; comprueba los límites para tu edición")
    try:
        if not (Decimal("4") <= args.width_in <= Decimal("8.5") and Decimal("6") <= args.height_in <= Decimal("11.69")):
            parser.error("dimensiones fuera del rango general de KDP")
        if not (args.margin_horizontal_in > 0 and args.margin_vertical_in > 0 and
                2 * args.margin_horizontal_in < args.width_in and 2 * args.margin_vertical_in < args.height_in):
            parser.error("los márgenes deben ser positivos y caber dentro de la página")
    except InvalidOperation:
        parser.error("dimensiones no válidas")

    spine = args.pages * SPINE_IN_PER_PAGE[args.paper]
    seam1 = BLEED + args.width_in
    seam2 = seam1 + spine
    cover_width = 2 * args.width_in + spine + 2 * BLEED
    cover_height = args.height_in + 2 * BLEED
    cover_guides = f'''    <line id="limite-contraportada-lomo" x1="{fmt(seam1)}" y1="0" x2="{fmt(seam1)}" y2="{fmt(cover_height)}"/>
    <line id="limite-lomo-portada" x1="{fmt(seam2)}" y1="0" x2="{fmt(seam2)}" y2="{fmt(cover_height)}"/>'''
    art_guides = f'''    <rect id="area-de-ilustracion" x="{fmt(args.margin_horizontal_in)}" y="{fmt(args.margin_vertical_in)}" width="{fmt(args.width_in - 2 * args.margin_horizontal_in)}" height="{fmt(args.height_in - 2 * args.margin_vertical_in)}"/>'''
    files = {
        "plantilla-cubierta.svg": document(cover_width, cover_height, "Cubierta: contraportada, lomo y portada", cover_guides),
        "plantilla-ilustracion.svg": document(args.width_in, args.height_in, "Ilustración interior: página completa", art_guides),
    }
    existing = [str(args.outdir / name) for name in files if (args.outdir / name).exists()]
    if existing:
        parser.error("no se sobrescriben archivos existentes: " + ", ".join(existing))
    args.outdir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (args.outdir / name).write_text(content, encoding="utf-8")
    print(f"Cubierta: {fmt(cover_width)} × {fmt(cover_height)} in; lomo: {fmt(spine)} in ({args.pages} páginas, {args.paper}).")
    print(f"Ilustración: {fmt(args.width_in)} × {fmt(args.height_in)} in; las guías son visibles y deben ocultarse al exportar.")
    print(f"Archivos: {args.outdir / 'plantilla-cubierta.svg'}, {args.outdir / 'plantilla-ilustracion.svg'}")
    print("Medidas de cubierta provisionales hasta confirmar páginas finales y calculadora KDP.")


if __name__ == "__main__":
    main()
