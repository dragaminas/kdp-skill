"""Genera y comprueba la carpeta de entrega de créditos."""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf as fitz

BILINGUE_DIR = Path(__file__).resolve().parent.parent / "bilingue"
if str(BILINGUE_DIR) not in sys.path:
    sys.path.insert(0, str(BILINGUE_DIR))

from epub_creditos import insertar_creditos as insertar_creditos_bilingue  # noqa: E402
from maqueta_enfrentada import maquetar  # noqa: E402

from cubierta_lomo import ajustar_svg, comprobar_pdf, exportar_pdf  # noqa: E402
from creditos_texto import cargar_creditos  # noqa: E402
from epub_seccion_creditos import (  # noqa: E402
    comprobar as comprobar_epub_seccion,
    insertar_creditos as insertar_creditos_epub,
)
from interior_creditos import comprobar as comprobar_interior  # noqa: E402
from interior_creditos import montar_interior  # noqa: E402

SALIDAS = (
    "El-rompedor-de-burbujas-ebook-creditos.epub",
    "Interior-108-paginas-creditos.pdf",
    "Cubierta-108-paginas-300ppp.pdf",
    "cubierta-108-300ppp.svg",
    "bilingue-de/Interior-bilingue-creditos.pdf",
    "bilingue-de/Der-Blasenbrecher-bilingue-creditos.epub",
    "comprobacion.txt",
)

_NS_OPF = "http://www.idpf.org/2007/opf"


def partir_bilingue(parrafos: list[str]) -> tuple[list[str], list[str]]:
    """Parte la variante bilingüe por su última cadena vacía."""
    separadores = [indice for indice, parrafo in enumerate(parrafos) if parrafo == ""]
    if not separadores:
        raise ValueError("la variante bilingüe no tiene separador")
    indice = separadores[-1]
    es = [parrafo for parrafo in parrafos[:indice] if parrafo]
    de = [parrafo for parrafo in parrafos[indice + 1:] if parrafo]
    if not es or not de:
        raise ValueError("la variante bilingüe no tiene texto en los dos idiomas")
    return es, de


def limpiar_salidas(entrega: str) -> None:
    """Borra solo las salidas conocidas y sus versiones rechazadas."""
    carpeta = Path(entrega)
    for nombre in SALIDAS:
        ruta = carpeta / nombre
        ruta.unlink(missing_ok=True)
        Path(f"{ruta}.rechazado").unlink(missing_ok=True)

def _rutas(obra: Path, entrega: Path) -> dict[str, Path]:
    return {nombre: entrega / nombre for nombre in SALIDAS}



def _ilustraciones(obra: Path) -> dict[int, str]:
    paginas = (5, 8, 18, 51, 57, 64, 74, 88)
    revision = obra / "KDP-preparacion/revision-capitulos"
    if not (revision / "iglesia-gris.png").exists():
        revision = obra / "revision-capitulos"
    recursos = obra / "KDP-preparacion/recursos"
    if not (recursos / "1-gris.png").exists():
        recursos = obra / "recursos"
    return {
        pagina: str(revision / "iglesia-gris.png" if pagina == 51 else recursos / f"{indice}-gris.png")
        for indice, pagina in enumerate(paginas, start=1)
    }


def _sha256(ruta: Path) -> str:
    digest = hashlib.sha256()
    with ruta.open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(1024 * 1024), b""):
            digest.update(bloque)
    return digest.hexdigest()


def _normalizar(texto: str) -> str:
    return " ".join(texto.replace("\xa0", " ").split())


def _fallo(fallos: list[str], mensaje: str) -> None:
    if mensaje not in fallos:
        fallos.append(mensaje)


def _comprobar_interior_bilingue(nuevo_pdf: Path, viejo_pdf: Path, parrafos: list[str]) -> list[str]:
    fallos: list[str] = []
    with fitz.open(nuevo_pdf) as nuevo, fitz.open(viejo_pdf) as viejo:
        if len(nuevo) != len(viejo):
            _fallo(fallos, "número de páginas bilingüe incorrecto")
        for indice in range(min(len(nuevo), len(viejo))):
            if indice == 1:
                continue
            if nuevo[indice].get_text() != viejo[indice].get_text():
                _fallo(fallos, f"cambió el texto bilingüe de la página {indice + 1}")
        if len(nuevo) > 1:
            texto_creditos = _normalizar(nuevo[1].get_text())
            for parrafo in parrafos:
                if _normalizar(parrafo) not in texto_creditos:
                    _fallo(fallos, f"falta un párrafo bilingüe en la página 2: {parrafo!r}")
    return fallos


def _comprobar_epub_bilingue(nuevo_epub: Path, viejo_epub: Path) -> list[str]:
    fallos: list[str] = []
    credito = "OEBPS/creditos.xhtml"
    with zipfile.ZipFile(nuevo_epub) as nuevo, zipfile.ZipFile(viejo_epub) as viejo:
        nombres_viejo = viejo.namelist()
        nombres_nuevo = nuevo.namelist()
        if nombres_nuevo != nombres_viejo + [credito]:
            _fallo(fallos, "las entradas del EPUB bilingüe no son las originales más creditos.xhtml")
        for nombre in nombres_viejo:
            if nombre != "OEBPS/content.opf" and (
                nombre not in nombres_nuevo or nuevo.read(nombre) != viejo.read(nombre)
            ):
                _fallo(fallos, f"cambió una entrada del EPUB bilingüe: {nombre}")
        if credito not in nombres_nuevo:
            _fallo(fallos, "falta OEBPS/creditos.xhtml en el EPUB bilingüe")
        try:
            raiz = ET.fromstring(nuevo.read("OEBPS/content.opf"))
            spine = [element.get("idref") for element in raiz.iter(f"{{{_NS_OPF}}}itemref")]
            if "c00" not in spine or spine.index("creditos") != spine.index("c00") + 1:
                _fallo(fallos, "creditos no va justo detrás de c00 en el spine bilingüe")
        except (KeyError, ET.ParseError, ValueError) as error:
            _fallo(fallos, f"content.opf bilingüe no es válido: {error}")
    return fallos


def _rechazar(ruta: Path) -> None:
    if ruta.exists():
        os.replace(ruta, Path(f"{ruta}.rechazado"))


def _entradas_para_hash(obra: Path, creditos_json: Path) -> list[tuple[str, Path]]:
    entradas = [
        ("creditos.json", creditos_json),
        ("ebook original", obra / "KDP-preparacion/publicacion-ebook/Libro-Kindle-XIX-final.epub"),
        ("interior base", obra / "KDP-preparacion/publicacion-tapa-blanda/Interior-capitulos-parrafo-XIX-final.pdf"),
        ("interior publicado", obra / "KDP-preparacion/publicacion-tapa-blanda/Interior-impreso-XIX-final.pdf"),
        ("cubierta SVG original", obra / "cubierta-106-300ppp.svg"),
        ("bilingue.json", obra / "bilingue-de/bilingue.json"),
        ("interior bilingüe publicado", obra / "bilingue-de/Interior-bilingue-5.5x8.5.pdf"),
        ("EPUB bilingüe original", obra / "bilingue-de/Der-Blasenbrecher-bilingue.epub"),
        ("cubierta bilingüe vigente", obra / "bilingue-de/cubierta/cubierta-bilingue.pdf"),
    ]
    entradas.extend((f"ilustración {pagina}", Path(ruta)) for pagina, ruta in _ilustraciones(obra).items())
    return entradas


def _escribir_comprobacion(
    ruta: Path,
    fallos: dict[str, list[str]],
    salidas: dict[str, Path],
    entradas: list[tuple[str, Path]],
) -> None:
    lineas = [f"FECHA: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}", "", "SALIDAS:"]
    for nombre in SALIDAS[:-1]:
        salida = salidas[nombre]
        hash_ruta = salida if salida.exists() else Path(f"{salida}.rechazado")
        if hash_ruta.exists():
            lineas.append(f"{nombre}: sha256={_sha256(hash_ruta)}")
        else:
            lineas.append(f"{nombre}: SIN FICHERO")
    lineas.extend(("", "ENTRADAS:"))
    for nombre, entrada in entradas:
        lineas.append(f"{nombre}: sha256={_sha256(entrada)}")
    lineas.extend(("", "COMPROBACIONES:"))
    hay_fallos = False
    for nombre in SALIDAS[:-1]:
        lista = fallos.get(nombre, [])
        if lista:
            hay_fallos = True
            lineas.append(f"{nombre}: FALLOS")
            lineas.extend(f"  - {fallo}" for fallo in lista)
        else:
            lineas.append(f"{nombre}: OK")
    lineas.append("")
    lineas.append("RESULTADO: FALLOS" if hay_fallos else "RESULTADO: OK")
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def generar(obra: str, creditos_json: str, entrega: str, rehacer: bool = False) -> dict[str, list[str]]:
    """Genera todos los ficheros de entrega y devuelve sus fallos de comprobación."""
    obra_path = Path(obra)
    entrega_path = Path(entrega)
    salidas = _rutas(obra_path, entrega_path)
    existentes = [ruta for ruta in salidas.values() if ruta.exists()]
    if existentes and not rehacer:
        raise FileExistsError(str(existentes[0]))
    entrega_path.mkdir(parents=True, exist_ok=True)
    if rehacer:
        limpiar_salidas(entrega)
    (entrega_path / "bilingue-de").mkdir(parents=True, exist_ok=True)

    fallos = {nombre: [] for nombre in SALIDAS}
    creditos_path = Path(creditos_json)
    parrafos_ebook = cargar_creditos(str(creditos_path), "rompedor-ebook")
    parrafos_impreso = cargar_creditos(str(creditos_path), "rompedor-impreso")
    bilingue_es, bilingue_de = partir_bilingue(
        cargar_creditos(str(creditos_path), "bilingue-ebook")
    )
    parrafos_bilingue_impreso = cargar_creditos(str(creditos_path), "bilingue-impreso")

    ebook_original = obra_path / "KDP-preparacion/publicacion-ebook/Libro-Kindle-XIX-final.epub"
    interior_base = obra_path / "KDP-preparacion/publicacion-tapa-blanda/Interior-capitulos-parrafo-XIX-final.pdf"
    interior_publicado = obra_path / "KDP-preparacion/publicacion-tapa-blanda/Interior-impreso-XIX-final.pdf"
    svg_original = obra_path / "cubierta-106-300ppp.svg"
    interior_bilingue_publicado = obra_path / "bilingue-de/Interior-bilingue-5.5x8.5.pdf"
    epub_bilingue_original = obra_path / "bilingue-de/Der-Blasenbrecher-bilingue.epub"
    json_bilingue = obra_path / "bilingue-de/bilingue.json"
    cubierta_bilingue = obra_path / "bilingue-de/cubierta/cubierta-bilingue.pdf"

    insertar_creditos_epub(str(ebook_original), str(salidas[SALIDAS[0]]), parrafos_ebook)
    fallos[SALIDAS[0]].extend(
        comprobar_epub_seccion(str(salidas[SALIDAS[0]]), str(ebook_original), parrafos_ebook)
    )

    montar_interior(
        str(interior_base), _ilustraciones(obra_path), str(salidas[SALIDAS[1]]), parrafos_impreso
    )
    fallos[SALIDAS[1]].extend(
        comprobar_interior(str(salidas[SALIDAS[1]]), str(interior_publicado), parrafos_impreso)
    )

    ajustar_svg(str(svg_original), str(salidas[SALIDAS[3]]), 108)
    exportar_pdf(str(salidas[SALIDAS[3]]), str(salidas[SALIDAS[2]]))
    fallos[SALIDAS[2]].extend(comprobar_pdf(str(salidas[SALIDAS[2]]), 108))

    with json_bilingue.open(encoding="utf-8") as archivo:
        libro = __import__("json").load(archivo)
    libro["creditos"] = parrafos_bilingue_impreso
    resultado_bilingue = maquetar(
        libro,
        str(obra_path / "bilingue-de/imagenes"),
        str(salidas[SALIDAS[4]]),
    )
    fallos[SALIDAS[4]].extend(
        _comprobar_interior_bilingue(
            salidas[SALIDAS[4]], interior_bilingue_publicado, parrafos_bilingue_impreso
        )
    )

    insertar_creditos_bilingue(
        str(epub_bilingue_original),
        str(salidas[SALIDAS[5]]),
        [bilingue_es, bilingue_de],
        tras_idref="c00",
        idiomas=["es", "de"],
    )
    fallos[SALIDAS[5]].extend(_comprobar_epub_bilingue(salidas[SALIDAS[5]], epub_bilingue_original))
    fallos[SALIDAS[4]].extend(
        comprobar_pdf(str(cubierta_bilingue), int(resultado_bilingue["paginas"]))
    )

    if fallos[SALIDAS[0]]:
        _rechazar(salidas[SALIDAS[0]])
    if fallos[SALIDAS[1]]:
        _rechazar(salidas[SALIDAS[1]])
    if fallos[SALIDAS[2]]:
        _rechazar(salidas[SALIDAS[2]])
        _rechazar(salidas[SALIDAS[3]])
    if fallos[SALIDAS[4]]:
        _rechazar(salidas[SALIDAS[4]])
    if fallos[SALIDAS[5]]:
        _rechazar(salidas[SALIDAS[5]])

    _escribir_comprobacion(
        salidas[SALIDAS[6]], fallos, salidas, _entradas_para_hash(obra_path, creditos_path)
    )
    return fallos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("obra")
    parser.add_argument("creditos_json")
    parser.add_argument("entrega")
    parser.add_argument("--rehacer", action="store_true")
    args = parser.parse_args(argv)
    fallos = generar(args.obra, args.creditos_json, args.entrega, args.rehacer)
    for nombre, lista in fallos.items():
        for fallo in lista:
            print(f"{nombre}: {fallo}")
    return 1 if any(fallos.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
