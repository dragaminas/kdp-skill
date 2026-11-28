#!/usr/bin/env python3
"""Estimate KDP paperback cover dimensions in millimeters; verify with KDP's calculator."""
import argparse
import json

PAPER_MM_PER_PAGE = {"white": 0.0572, "cream": 0.0635, "standard-color": 0.0572, "premium-color": 0.0596}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, required=True)
    parser.add_argument("--width-mm", type=float, required=True)
    parser.add_argument("--height-mm", type=float, required=True)
    parser.add_argument("--paper", choices=PAPER_MM_PER_PAGE, required=True)
    args = parser.parse_args()
    if args.pages < 24 or args.pages > 828 or args.pages % 2:
        parser.error("--pages debe ser un número par entre 24 y 828; comprueba los límites de la edición en KDP")
    if not (101.6 <= args.width_mm <= 215.9 and 152.4 <= args.height_mm <= 296.92):
        parser.error("Dimensiones fuera del rango general KDP; comprueba los tamaños admitidos para tu edición")
    spine = args.pages * PAPER_MM_PER_PAGE[args.paper]
    bleed = 3.175
    print(json.dumps({"pages": args.pages, "paper": args.paper, "trim_mm": [args.width_mm, args.height_mm], "bleed_each_edge_mm": bleed, "spine_mm": round(spine, 3), "full_cover_mm": [round(2 * args.width_mm + spine + 2 * bleed, 3), round(args.height_mm + 2 * bleed, 3)], "note": "Estimación de tapa blanda; verificar plantilla, elegibilidad y tamaño final con la calculadora de KDP."}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
