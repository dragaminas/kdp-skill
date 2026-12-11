"""Reconstruye todos los productos de la edición bilingüe."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path

import combinar
import comprobar_enfrentada
import cubierta_bilingue
import docx_lectura
import ebook_alterno
import maqueta_enfrentada


_NOMBRE_PDF = "Interior-bilingue-5.5x8.5.pdf"
_NOMBRE_EPUB = "Der-Blasenbrecher-bilingue.epub"
_NOMBRE_DOCX = "Der-Blasenbrecher-zum-Lesen.docx"


def _cargar(ruta: Path):
    with ruta.open(encoding="utf-8") as archivo:
        return json.load(archivo)


def _textos_con_titulo(valor, titulo_de: str):
    if isinstance(valor, str):
        return valor.replace("Der Blasenbrecher", titulo_de).replace(
            "DER BLASENBRECHER", titulo_de.upper()
        )
    if isinstance(valor, list):
        return [_textos_con_titulo(item, titulo_de) for item in valor]
    if isinstance(valor, dict):
        return {clave: _textos_con_titulo(item, titulo_de) for clave, item in valor.items()}
    return valor


def _cargar_entradas(dir_libro: Path) -> tuple[dict, list[dict], list[dict]]:
    fuente = _cargar(dir_libro / "fuente-es.json")
    traducciones: list[dict] = []
    for ruta in sorted((dir_libro / "de").glob("*.json")):
        datos = _cargar(ruta)
        if not isinstance(datos, list):
            raise ValueError(f"La traducción no es una lista: {ruta}")
        traducciones.extend(datos)
    glosario = _cargar(dir_libro / "glosario.json")
    return fuente, traducciones, glosario


def _guardar_libro(ruta: Path, libro: dict) -> str:
    with ruta.open("w", encoding="utf-8", newline="\n") as archivo:
        json.dump(libro, archivo, ensure_ascii=False, indent=1)
        archivo.write("\n")
    digest = hashlib.sha256(ruta.read_bytes()).hexdigest()
    ruta.with_name(ruta.name + ".sha256").write_text(digest + "\n", encoding="utf-8", newline="\n")
    return digest


def construir(dir_libro: str, svg_cubierta: str | None, titulo_de: str = "Der Blasenbrecher") -> dict:
    """Reconstruye el JSON alineado, el PDF, el EPUB, el DOCX y opcionalmente la cubierta."""
    base = Path(dir_libro)
    fuente, traducciones, glosario = _cargar_entradas(base)
    libro = combinar.combinar(
        fuente,
        traducciones,
        glosario,
        titulo_de,
        fuente.get("autor", combinar.AUTOR_POR_DEFECTO),
    )
    digest = _guardar_libro(base / "bilingue.json", libro)

    ruta_pdf = base / _NOMBRE_PDF
    resultado_pdf = maqueta_enfrentada.maquetar(
        libro,
        str(base / "imagenes"),
        str(ruta_pdf),
    )
    paginas = int(resultado_pdf["paginas"])
    errores = comprobar_enfrentada.comprobar(str(ruta_pdf))
    if errores:
        raise RuntimeError("\n".join(errores))

    portada: str | None = None
    if svg_cubierta is not None:
        textos = _textos_con_titulo(copy.deepcopy(cubierta_bilingue.TEXTOS_DE), titulo_de)
        cubierta = cubierta_bilingue.exportar(
            cubierta_bilingue.generar_svg(svg_cubierta, paginas, textos),
            str(base / "cubierta"),
        )
        portada = cubierta["jpg"]
    else:
        ruta_portada = base / "cubierta" / "portada-ebook.jpg"
        if ruta_portada.is_file():
            portada = str(ruta_portada)

    ebook_alterno.generar_epub(
        libro,
        str(base / "imagenes"),
        portada,
        str(base / _NOMBRE_EPUB),
    )
    docx_lectura.generar_docx(libro, str(base / _NOMBRE_DOCX))
    return {"paginas": paginas, "bloques": len(libro.get("bloques", [])), "sha256": digest}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dir_libro")
    parser.add_argument("svg_cubierta", nargs="?", default="-")
    parser.add_argument("--titulo-de", default="Der Blasenbrecher")
    argumentos = parser.parse_args(argv[1:] if argv is not None else None)
    svg_cubierta = None if argumentos.svg_cubierta == "-" else argumentos.svg_cubierta
    resultado = construir(argumentos.dir_libro, svg_cubierta, argumentos.titulo_de)
    print(json.dumps(resultado, ensure_ascii=False))


if __name__ == "__main__":
    main()
