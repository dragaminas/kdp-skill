"""Genera la cubierta bilingüe a partir de la cubierta publicada."""

from __future__ import annotations

import subprocess
import sys
import textwrap
from pathlib import Path
from xml.etree import ElementTree as ET


LOMO_POR_PAGINA = 0.0025  # papel crema, pulgadas

TEXTOS_DE = {
    "titulo_de": "Der Blasenbrecher",
    "franja": "Edición bilingüe Español–Deutsch",
    "lomo": "EL ROMPEDOR DE BURBUJAS · DER BLASENBRECHER",
    "autor": "Eric Cordero",
    "contra": [
        "¿Y si el mundo estuviera lleno de cosas que no sabemos ver? – Und wenn die Welt voller Dinge wäre, die wir nicht sehen können?",
        "Seit dem Tod seiner Großmutter spürt Ismael, dass in seinem Haus und in seinem Leben etwas fehlt. Sein Vater schweigt lieber. Dann taucht Lucio auf: ein seltsamer Mann mit einem Sack voller Bücher, einer Landkarte voller Zeichen und einem Regenschirm ohne Stoff. Lucio ist überzeugt, dass die Welt von unsichtbaren Blasen umgeben ist – und dass man einen Weg finden kann, sie zu durchqueren.",
        "Ein kurzer Roman aus einem Dorf auf Kuba, über Freundschaft, Verlust und das Außergewöhnliche im Alltag.",
        "Zweisprachige Ausgabe: links der spanische Originaltext, rechts die deutsche Übersetzung, Absatz für Absatz auf gleicher Höhe. Mit einem Glossar der kubanischen Ausdrücke. Für Spanischlernende ab Niveau B1.",
    ],
    "bio": "Eric Cordero schreibt und illustriert seine eigenen Geschichten. In „Der Blasenbrecher“ erzählt er von Freundschaft, Verlust und davon, wie man die Welt anders sehen kann.",
}

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
INKSCAPE_NS = "http://www.inkscape.org/namespaces/inkscape"
SODIPODI_NS = "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
CC_NS = "http://creativecommons.org/ns#"
DC_NS = "http://purl.org/dc/elements/1.1/"

for _prefijo, _uri in (
    ("", SVG_NS),
    ("xlink", XLINK_NS),
    ("inkscape", INKSCAPE_NS),
    ("sodipodi", SODIPODI_NS),
    ("rdf", RDF_NS),
    ("cc", CC_NS),
    ("dc", DC_NS),
):
    ET.register_namespace(_prefijo, _uri)


_COVER_IDS = (
    "path1",
    "path9",
    "path9-1",
    "path10",
    "text11",
    "text11-4",
    "text11-4-3",
)


def lomo_pulgadas(paginas: int) -> float:
    return paginas * LOMO_POR_PAGINA


def _q(nombre: str) -> str:
    return f"{{{SVG_NS}}}{nombre}"


def _numero(valor: float) -> str:
    return f"{valor:.4f}".rstrip("0").rstrip(".") or "0"


def _buscar_id(raiz: ET.Element, id_elemento: str) -> ET.Element | None:
    return raiz.find(f".//*[@id='{id_elemento}']")


def _buscar_padre(raiz: ET.Element, objetivo: ET.Element) -> ET.Element | None:
    for padre in raiz.iter():
        if objetivo in list(padre):
            return padre
    return None


def _texto(
    id_elemento: str,
    contenido: str,
    atributos: dict[str, str],
    tspans: list[tuple[str, float, dict[str, str] | None]] | None = None,
) -> ET.Element:
    # La capa «guias» hereda un trazo azul discontinuo: los textos nuevos lo anulan.
    elemento = ET.Element(_q("text"), {"id": id_elemento, "stroke": "none", **atributos})
    if tspans is None:
        elemento.text = contenido
        return elemento
    for indice, (linea, y, extras) in enumerate(tspans):
        atributos_tspan = {"x": atributos["x"], "y": _numero(y)}
        if extras:
            atributos_tspan.update(extras)
        tspan = ET.SubElement(elemento, _q("tspan"), atributos_tspan)
        tspan.text = linea
        if indice < len(tspans) - 1:
            tspan.tail = ""
    return elemento


def _envolver_portada(raiz: ET.Element, delta: float) -> None:
    guias = _buscar_id(raiz, "guias")
    if guias is None:
        raise ValueError('No se encuentra la capa SVG id="guias"')
    elementos = list(guias)
    seleccionados = [elemento for elemento in elementos if elemento.get("id") in _COVER_IDS]
    if not seleccionados:
        raise ValueError("No se encuentran los elementos de la portada")
    grupo = ET.Element(_q("g"), {"transform": f"translate({_numero(delta)},0)"})
    posiciones = [elementos.index(elemento) for elemento in seleccionados]
    for elemento in seleccionados:
        guias.remove(elemento)
        grupo.append(elemento)
    guias.insert(min(posiciones), grupo)


def _sustituir_lomo(raiz: ET.Element, lomo: float, textos: dict) -> None:
    viejo = _buscar_id(raiz, "text11-6")
    if viejo is None:
        raise ValueError('No se encuentra el texto del lomo id="text11-6"')
    padre = _buscar_padre(raiz, viejo)
    if padre is None:
        raise ValueError("No se encuentra el padre del texto del lomo")
    posicion = list(padre).index(viejo)
    padre.remove(viejo)
    x_lomo = 5.625 + lomo / 2
    y_base = _numero(x_lomo + 0.045)
    titulo = _texto(
        "lomo-titulo",
        str(textos["lomo"]),
        {
            "x": _numero(-4.375),
            "y": y_base,
            "transform": "rotate(-90)",
            "text-anchor": "middle",
            "font-family": "Liberation Serif",
            "font-size": "0.15",
            "fill": "#000000",
        },
    )
    autor = _texto(
        "lomo-autor",
        str(textos["autor"]),
        {
            "x": _numero(-8.15),
            "y": y_base,
            "transform": "rotate(-90)",
            "text-anchor": "middle",
            "font-family": "Liberation Serif",
            "font-size": "0.13",
            "fill": "#000000",
        },
    )
    padre.insert(posicion, titulo)
    padre.insert(posicion + 1, autor)


def _envolver_palabras(texto: str, maximo: int) -> list[str]:
    return textwrap.wrap(
        texto,
        width=maximo,
        break_long_words=False,
        break_on_hyphens=False,
    ) or [""]


def _texto_contraportada(raiz: ET.Element, textos: dict) -> None:
    guias = _buscar_id(raiz, "guias")
    if guias is None:
        raise ValueError('No se encuentra la capa SVG id="guias"')
    for id_elemento in ("text2", "text2-8"):
        viejo = _buscar_id(raiz, id_elemento)
        if viejo is not None:
            padre = _buscar_padre(raiz, viejo)
            if padre is not None:
                padre.remove(viejo)

    lineas: list[tuple[str, float, dict[str, str] | None]] = []
    y = 0.95
    for numero_parrafo, parrafo in enumerate(textos["contra"]):
        for linea in _envolver_palabras(str(parrafo), 68):
            extras = {"font-style": "italic"} if numero_parrafo == 0 else None
            lineas.append((linea, y, extras))
            y += 0.195
        if numero_parrafo < len(textos["contra"]) - 1:
            y += 0.195
    contra = _texto(
        "contra-bilingue",
        "",
        {
            "x": "0.55",
            "y": "0.95",
            "font-family": "Liberation Serif",
            "font-size": "0.135",
            "fill": "#000000",
        },
        lineas,
    )
    guias.append(contra)

    bio_lineas = []
    y = 6.10
    for linea in _envolver_palabras(str(textos["bio"]), 45):
        bio_lineas.append((linea, y, None))
        y += 0.195
    bio = _texto(
        "bio-bilingue",
        "",
        {
            "x": "2.10",
            "y": "6.10",
            "font-family": "Liberation Serif",
            "font-size": "0.115",
            "fill": "#000000",
        },
        bio_lineas,
    )
    guias.append(bio)


def _anadir_portada(raiz: ET.Element, lomo: float, textos: dict) -> None:
    guias = _buscar_id(raiz, "guias")
    if guias is None:
        raise ValueError('No se encuentra la capa SVG id="guias"')
    inicio_portada = 5.625 + lomo
    centro_portada = inicio_portada + 2.875
    titulo = _texto(
        "titulo-aleman",
        str(textos["titulo_de"]),
        {
            "x": _numero(centro_portada),
            "y": "2.62",
            "text-anchor": "middle",
            "font-family": "Liberation Serif",
            "font-style": "italic",
            "font-size": "0.26",
            "fill": "#000000",
        },
    )
    guias.append(titulo)
    ET.SubElement(
        guias,
        _q("rect"),
        {
            "id": "franja-bilingue",
            "x": _numero(inicio_portada),
            "y": "7.62",
            "width": _numero(5.625),
            "height": "0.42",
            "fill": "#3b2a1a",
            "opacity": "0.88",
            "stroke": "none",
        },
    )
    texto_franja = _texto(
        "texto-franja-bilingue",
        str(textos["franja"]),
        {
            "x": _numero(centro_portada),
            "y": "7.90",
            "text-anchor": "middle",
            "font-family": "Liberation Serif",
            "font-size": "0.19",
            "fill": "#f4e9d8",
        },
    )
    guias.append(texto_franja)


def generar_svg(svg_origen: str, paginas: int, textos: dict) -> str:
    """Devuelve el SVG bilingüe con el lomo ajustado a *paginas*."""
    raiz = ET.parse(svg_origen).getroot()
    lomo = lomo_pulgadas(paginas)
    delta = lomo - 0.265
    ancho = 11.25 + lomo
    raiz.set("width", f"{_numero(ancho)}in")
    raiz.set("viewBox", f"0 0 {_numero(ancho)} 8.75")

    imagen_portada = _buscar_id(raiz, "image1")
    if imagen_portada is None:
        raise ValueError('No se encuentra la imagen de portada id="image1"')
    imagen_portada.set("x", _numero(float(imagen_portada.get("x", "0")) + delta))

    recto = _buscar_id(raiz, "rect3")
    if recto is None:
        raise ValueError('No se encuentra la máscara del lomo id="rect3"')
    recto.set("x", "5.625")
    recto.set("width", _numero(lomo))
    fondo_lomo = _buscar_id(raiz, "image1-0")
    if fondo_lomo is None:
        raise ValueError('No se encuentra el fondo del lomo id="image1-0"')
    fondo_lomo.set("x", _numero(5.625 - 0.35))
    fondo_lomo.set("width", _numero(lomo + 0.7))

    _envolver_portada(raiz, delta)
    _sustituir_lomo(raiz, lomo, textos)
    _texto_contraportada(raiz, textos)
    _anadir_portada(raiz, lomo, textos)
    return ET.tostring(raiz, encoding="unicode", xml_declaration=True)


def exportar(
    svg_texto: str,
    dir_salida: str,
    inkscape: str = "C:/Program Files/Inkscape/bin/inkscape.exe",
) -> dict:
    """Escribe SVG, PDF y la portada JPG exportada por Inkscape."""
    salida = Path(dir_salida)
    salida.mkdir(parents=True, exist_ok=True)
    svg = salida / "cubierta-bilingue.svg"
    pdf = salida / "cubierta-bilingue.pdf"
    png = salida / "portada-ebook.png"
    jpg = salida / "portada-ebook.jpg"
    svg.write_text(svg_texto, encoding="utf-8", newline="\n")
    subprocess.run(
        [
            inkscape,
            str(svg),
            "--export-type=pdf",
            "--export-text-to-path",
            f"--export-filename={pdf}",
        ],
        check=True,
        timeout=600,
    )
    raiz = ET.fromstring(svg_texto)
    viewbox = [float(parte) for parte in raiz.get("viewBox", "0 0 0 0").split()]
    # Portada sin sangrado. --export-area va en px (96 por pulgada), no en unidades del viewBox.
    x0, x1 = (viewbox[2] - 5.625) * 96, (viewbox[2] - 0.125) * 96
    y0, y1 = 0.125 * 96, 8.625 * 96
    subprocess.run(
        [
            inkscape,
            str(svg),
            f"--export-area={_numero(x0)}:{_numero(y0)}:{_numero(x1)}:{_numero(y1)}",
            "--export-type=png",
            f"--export-filename={png}",
            "--export-height=2560",
        ],
        check=True,
        timeout=600,
    )
    from PIL import Image

    with Image.open(png) as imagen:
        imagen.convert("RGB").save(jpg, "JPEG", quality=92)
    png.unlink()
    return {"svg": str(svg), "pdf": str(pdf), "jpg": str(jpg)}


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv if argv is None else argv
    if len(argv) != 4:
        raise SystemExit(f"Uso: {Path(argv[0]).name} <svg_origen> <paginas> <dir_salida>")
    svg = generar_svg(argv[1], int(argv[2]), TEXTOS_DE)
    print(exportar(svg, argv[3]))


if __name__ == "__main__":
    main()
