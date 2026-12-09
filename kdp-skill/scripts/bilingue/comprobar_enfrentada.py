"""Comprueba la alineación de los destinos del PDF bilingüe enfrentado."""

from __future__ import annotations

import io
import re
import sys

from pypdf import PdfReader


def _leer(pdf: str) -> PdfReader:
    """Lee el PDF entero en memoria para no dejar el fichero abierto (en Windows lo bloquearía)."""
    with open(pdf, "rb") as f:
        return PdfReader(io.BytesIO(f.read()))


_DESTINO = re.compile(r"^(?P<base>.+)-(?P<lado>es|de)-(?P<trozo>\d+)$")


def _pagina(reader: PdfReader, destino) -> int:
    """Devuelve la página 1-based de un destino pypdf."""
    return reader.get_destination_page_number(destino) + 1


def comprobar(pdf: str) -> list[str]:
    """Devuelve una lista de errores; una pareja de destinos produce como máximo uno."""
    reader = _leer(pdf)
    destinos = reader.named_destinations
    parejas: dict[tuple[str, int], dict[str, object]] = {}
    for nombre, destino in destinos.items():
        coincidencia = _DESTINO.match(nombre)
        if not coincidencia:
            continue
        clave = (coincidencia.group("base"), int(coincidencia.group("trozo")))
        parejas.setdefault(clave, {})[coincidencia.group("lado")] = destino

    errores: list[str] = []
    for (base, trozo), lados in sorted(parejas.items()):
        nombre = f"{base}-es-{trozo}/{base}-de-{trozo}"
        es = lados.get("es")
        de = lados.get("de")
        causas: list[str] = []
        if es is None:
            causas.append("falta el destino español")
        if de is None:
            causas.append("falta el destino alemán")
        if causas:
            errores.append(f"{nombre}: " + "; ".join(causas))
            continue

        pagina_es = _pagina(reader, es)
        pagina_de = _pagina(reader, de)
        if pagina_es % 2 != 0:
            causas.append(f"español en página impar {pagina_es}")
        if pagina_de != pagina_es + 1:
            causas.append(f"alemán en página {pagina_de}, esperada {pagina_es + 1}")
        top_es = getattr(es, "top", None)
        top_de = getattr(de, "top", None)
        if top_es is None or top_de is None:
            causas.append("falta la altura de un destino")
        elif abs(float(top_es) - float(top_de)) >= 0.5:
            causas.append(f"alturas desalineadas ({top_es} y {top_de})")
        if causas:
            errores.append(f"{nombre}: " + "; ".join(causas))
    return errores


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Uso: python comprobar_enfrentada.py <pdf>", file=sys.stderr)
        return 2
    errores = comprobar(argv[1])
    if errores:
        print("\n".join(errores))
        return 1
    reader = _leer(argv[1])
    parejas = sum(1 for nombre in reader.named_destinations if _DESTINO.fullmatch(nombre)
                  and nombre.endswith("-es-0"))
    print(f"OK {parejas} parejas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
