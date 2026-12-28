"""Genera y comprueba la carpeta de entrega de créditos."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
import tempfile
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
    texto_es = " ".join(es)
    texto_de = " ".join(de)
    if (
        "Todos los derechos reservados" not in texto_es
        or "Alle Rechte vorbehalten" in texto_es
        or "Alle Rechte vorbehalten" not in texto_de
        or "Todos los derechos reservados" in texto_de
    ):
        raise ValueError("la variante bilingüe no separa bien los idiomas")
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
            pagina_nueva = nuevo[indice]
            pagina_vieja = viejo[indice]
            if (
                pagina_nueva.rect != pagina_vieja.rect
                or pagina_nueva.get_pixmap(dpi=72).samples
                != pagina_vieja.get_pixmap(dpi=72).samples
            ):
                _fallo(fallos, f"cambió la imagen bilingüe de la página {indice + 1}")
            if pagina_nueva.get_text() != pagina_vieja.get_text():
                _fallo(fallos, f"cambió el texto bilingüe de la página {indice + 1}")
        if len(nuevo) > 1:
            esperado = _normalizar(" ".join(parrafo for parrafo in parrafos if parrafo))
            if _normalizar(nuevo[1].get_text()) != esperado:
                _fallo(fallos, "los créditos bilingües de la página 2 no son los pedidos")
        else:
            _fallo(fallos, "los créditos bilingües de la página 2 no son los pedidos")
    return fallos
_NS_XML = "http://www.w3.org/XML/1998/namespace"
_NS_DCTERMS = "http://purl.org/dc/terms/"


def _firma_opf(element: ET.Element, excluir_estructura: bool = False):
    if element.tag == f"{{{_NS_DCTERMS}}}modified":
        return None
    if (
        element.tag == f"{{{_NS_OPF}}}meta"
        and element.get("property") == "dcterms:modified"
    ):
        return None
    if excluir_estructura and element.tag in {
        f"{{{_NS_OPF}}}manifest",
        f"{{{_NS_OPF}}}spine",
    }:
        return None
    hijos = tuple(
        firma
        for hijo in element
        for firma in [_firma_opf(hijo, excluir_estructura)]
        if firma is not None
    )
    return (
        element.tag,
        tuple(sorted(element.attrib.items())),
        _normalizar(element.text or ""),
        hijos,
    )


def _idioma_xml(element: ET.Element) -> str | None:
    return element.get("lang") or element.get(f"{{{_NS_XML}}}lang")


def _texto_elemento(element: ET.Element) -> str:
    return _normalizar(" ".join(element.itertext()))


def _comprobar_epub_bilingue(
    nuevo_epub: Path,
    viejo_epub: Path,
    es: list[str],
    de: list[str],
) -> list[str]:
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
        else:
            try:
                raiz_creditos = ET.fromstring(nuevo.read(credito))
                cuerpo = next(
                    (element for element in raiz_creditos.iter() if element.tag.rsplit("}", 1)[-1] == "body"),
                    None,
                )
                bloques = (
                    [
                        element
                        for element in cuerpo.iter()
                        if element.tag.rsplit("}", 1)[-1] == "div"
                        and "creditos" in (element.get("class") or "").split()
                    ]
                    if cuerpo is not None
                    else []
                )
                esperado = _normalizar(" ".join([*es, *de]))
                if cuerpo is None or _texto_elemento(cuerpo) != esperado:
                    _fallo(fallos, "el texto de creditos.xhtml bilingüe no coincide con los créditos pedidos")
                if (
                    len(bloques) != 2
                    or _idioma_xml(bloques[0]) != "es"
                    or _idioma_xml(bloques[1]) != "de"
                    or _texto_elemento(bloques[0]) != _normalizar(" ".join(es))
                    or _texto_elemento(bloques[1]) != _normalizar(" ".join(de))
                    or "Alle Rechte vorbehalten" not in _texto_elemento(bloques[1])
                ):
                    _fallo(fallos, "los bloques de idioma de creditos.xhtml bilingüe no son válidos")
            except ET.ParseError as error:
                _fallo(fallos, f"creditos.xhtml bilingüe no es XML válido: {error}")

        try:
            raiz_nueva = ET.fromstring(nuevo.read("OEBPS/content.opf"))
            raiz_vieja = ET.fromstring(viejo.read("OEBPS/content.opf"))
            items_viejos = [
                tuple(sorted(element.attrib.items()))
                for element in raiz_vieja.iter(f"{{{_NS_OPF}}}item")
            ]
            items_nuevos = [
                tuple(sorted(element.attrib.items()))
                for element in raiz_nueva.iter(f"{{{_NS_OPF}}}item")
            ]
            esperado_creditos = (
                ("href", "creditos.xhtml"),
                ("id", "creditos"),
                ("media-type", "application/xhtml+xml"),
            )
            creditos_items = [item for item in items_nuevos if ("id", "creditos") in item]
            sin_creditos = [item for item in items_nuevos if item not in creditos_items]
            if len(creditos_items) != 1 or creditos_items[0] != esperado_creditos:
                _fallo(fallos, "el ítem de créditos del manifiesto bilingüe no es el esperado")
            if sin_creditos != items_viejos:
                _fallo(fallos, "el manifiesto del EPUB bilingüe no conserva todos los ítems originales")

            spine_elemento_viejo = next(
                raiz_vieja.iter(f"{{{_NS_OPF}}}spine"), None
            )
            spine_elemento_nuevo = next(
                raiz_nueva.iter(f"{{{_NS_OPF}}}spine"), None
            )
            spine_viejo = (
                [
                    tuple(sorted(element.attrib.items()))
                    for element in spine_elemento_viejo.iter(f"{{{_NS_OPF}}}itemref")
                ]
                if spine_elemento_viejo is not None
                else []
            )
            spine_nuevo = (
                [
                    tuple(sorted(element.attrib.items()))
                    for element in spine_elemento_nuevo.iter(f"{{{_NS_OPF}}}itemref")
                ]
                if spine_elemento_nuevo is not None
                else []
            )
            if (
                spine_elemento_viejo is None
                or spine_elemento_nuevo is None
                or spine_elemento_nuevo.attrib != spine_elemento_viejo.attrib
            ):
                _fallo(fallos, "los atributos del spine bilingüe no se conservan")
            idrefs_viejos = [dict(atributos).get("idref") for atributos in spine_viejo]
            if "c00" not in idrefs_viejos or spine_nuevo != (
                spine_viejo[: idrefs_viejos.index("c00") + 1]
                + [(("idref", "creditos"),)]
                + spine_viejo[idrefs_viejos.index("c00") + 1 :]
            ):
                _fallo(fallos, "el spine bilingüe no conserva todos los atributos con creditos tras c00")
            if _firma_opf(raiz_nueva, excluir_estructura=True) != _firma_opf(
                raiz_vieja, excluir_estructura=True
            ):
                _fallo(fallos, "cambió el resto de content.opf bilingüe")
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
            _fallo(fallos.setdefault(nombre, []), "falta el fichero")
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
    bilingue_de = entrega_path / "bilingue-de"
    if bilingue_de.resolve() != entrega_path.resolve() / "bilingue-de":
        raise ValueError("bilingue-de no puede ser un enlace")
    existentes = [
        ruta
        for ruta in salidas.values()
        if ruta.exists() or Path(f"{ruta}.rechazado").exists()
    ]
    if existentes and not rehacer:
        raise FileExistsError(str(existentes[0]))

    creditos_path = Path(creditos_json)
    entradas = _entradas_para_hash(obra_path, creditos_path)
    salidas_resueltas = {
        ruta.resolve()
        for ruta in salidas.values()
    } | {
        Path(f"{ruta}.rechazado").resolve()
        for ruta in salidas.values()
    }
    for _, entrada in entradas:
        entrada_resuelta = entrada.resolve()
        if entrada_resuelta in salidas_resueltas:
            raise ValueError(f"una salida coincide con una entrada: {entrada_resuelta}")

    entrega_path.mkdir(parents=True, exist_ok=True)
    (entrega_path / "bilingue-de").mkdir(exist_ok=True)
    temporal_path = Path(tempfile.mkdtemp(dir=entrega_path, prefix=".generando-"))
    (temporal_path / "bilingue-de").mkdir()
    temporales = _rutas(obra_path, temporal_path)
    try:
        fallos = {nombre: [] for nombre in SALIDAS}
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

        insertar_creditos_epub(str(ebook_original), str(temporales[SALIDAS[0]]), parrafos_ebook)
        fallos[SALIDAS[0]].extend(
            comprobar_epub_seccion(str(temporales[SALIDAS[0]]), str(ebook_original), parrafos_ebook)
        )

        montar_interior(
            str(interior_base), _ilustraciones(obra_path), str(temporales[SALIDAS[1]]), parrafos_impreso
        )
        fallos[SALIDAS[1]].extend(
            comprobar_interior(str(temporales[SALIDAS[1]]), str(interior_publicado), parrafos_impreso)
        )

        ajustar_svg(str(svg_original), str(temporales[SALIDAS[3]]), 108)
        exportar_pdf(str(temporales[SALIDAS[3]]), str(temporales[SALIDAS[2]]))
        fallos[SALIDAS[2]].extend(comprobar_pdf(str(temporales[SALIDAS[2]]), 108))

        with json_bilingue.open(encoding="utf-8") as archivo:
            libro = __import__("json").load(archivo)
        libro["creditos"] = parrafos_bilingue_impreso
        resultado_bilingue = maquetar(
            libro,
            str(obra_path / "bilingue-de/imagenes"),
            str(temporales[SALIDAS[4]]),
        )
        fallos[SALIDAS[4]].extend(
            _comprobar_interior_bilingue(
                temporales[SALIDAS[4]], interior_bilingue_publicado, parrafos_bilingue_impreso
            )
        )

        insertar_creditos_bilingue(
            str(epub_bilingue_original),
            str(temporales[SALIDAS[5]]),
            [bilingue_es, bilingue_de],
            tras_idref="c00",
            idiomas=["es", "de"],
        )
        fallos[SALIDAS[5]].extend(
            _comprobar_epub_bilingue(
                temporales[SALIDAS[5]], epub_bilingue_original, bilingue_es, bilingue_de
            )
        )
        fallos[SALIDAS[4]].extend(
            comprobar_pdf(str(cubierta_bilingue), int(resultado_bilingue["paginas"]))
        )

        if fallos[SALIDAS[0]]:
            _rechazar(temporales[SALIDAS[0]])
        if fallos[SALIDAS[1]]:
            _rechazar(temporales[SALIDAS[1]])
        if fallos[SALIDAS[2]]:
            _rechazar(temporales[SALIDAS[2]])
            _rechazar(temporales[SALIDAS[3]])
        if fallos[SALIDAS[4]]:
            _rechazar(temporales[SALIDAS[4]])
        if fallos[SALIDAS[5]]:
            _rechazar(temporales[SALIDAS[5]])

        _escribir_comprobacion(
            temporales[SALIDAS[6]], fallos, temporales, entradas
        )
        (entrega_path / SALIDAS[6]).unlink(missing_ok=True)
        if rehacer:
            for nombre in SALIDAS[:-1]:
                ruta = salidas[nombre]
                ruta.unlink(missing_ok=True)
                Path(f"{ruta}.rechazado").unlink(missing_ok=True)
        for nombre in SALIDAS[:-1]:
            origen = temporales[nombre]
            destino = salidas[nombre]
            if origen.exists():
                os.replace(origen, destino)
            else:
                rechazado = Path(f"{origen}.rechazado")
                if rechazado.exists():
                    os.replace(rechazado, Path(f"{destino}.rechazado"))
        os.replace(temporales[SALIDAS[6]], salidas[SALIDAS[6]])
    finally:
        shutil.rmtree(temporal_path, ignore_errors=True)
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
