"""Genera un EPUB bilingüe con los párrafos español-alemán alternos."""

from __future__ import annotations

import html
import json
import mimetypes
import re
import sys
import uuid
import zipfile
from collections import OrderedDict
from pathlib import Path


_XHTML_NS = "http://www.w3.org/1999/xhtml"
_OPF_NS = "http://www.idpf.org/2007/opf"
_DCTERMS_NS = "http://purl.org/dc/terms/"
_DC_NS = "http://purl.org/dc/elements/1.1/"
_EPUB_NS = "http://www.idpf.org/2007/ops"
_TIPOS_TEXTO = {"titulo", "capitulo", "parrafo"}
_MARCA = re.compile(r"\{\{g:(\d+)\}\}")


def _atributo(valor: object) -> str:
    return html.escape(str(valor), quote=True)


def _texto_xml(texto: str) -> str:
    """Escapa texto y convierte las marcas del glosario en enlaces EPUB."""
    partes = []
    inicio = 0
    for coincidencia in _MARCA.finditer(texto):
        partes.append(html.escape(texto[inicio:coincidencia.start()], quote=False))
        numero = coincidencia.group(1)
        partes.append(
            f'<sup><a href="glosario.xhtml#g-{numero}">°</a></sup>'
        )
        inicio = coincidencia.end()
    partes.append(html.escape(texto[inicio:], quote=False))
    return "".join(partes)


def _prefijo_capitulo(id_bloque: str) -> str:
    return id_bloque.split("-", 1)[0]


def _agrupar_bloques(bloques: list[dict]) -> OrderedDict[str, list[dict]]:
    grupos: OrderedDict[str, list[dict]] = OrderedDict()
    for bloque in bloques:
        prefijo = _prefijo_capitulo(bloque["id"])
        grupos.setdefault(prefijo, []).append(bloque)
    return grupos


def _xhtml_capitulo(bloques: list[dict], titulo: str) -> str:
    cuerpo = []
    for bloque in bloques:
        tipo = bloque.get("tipo")
        if tipo in _TIPOS_TEXTO:
            id_bloque = _atributo(bloque["id"])
            es = _texto_xml(str(bloque.get("es", "")))
            de = _texto_xml(str(bloque.get("de", "")))
            cuerpo.append(
                f'<p class="es" lang="es" id="{id_bloque}">{es}</p>'
            )
            cuerpo.append(f'<p class="de" lang="de">{de}</p>')
        elif tipo == "imagen":
            nombre = Path(str(bloque.get("src", ""))).name
            cuerpo.append(
                f'<p class="imagen"><img src="images/{_atributo(nombre)}" '
                f'alt="{_atributo(bloque.get("alt", ""))}" /></p>'
            )
    cuerpo_xml = "\n".join(cuerpo)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="{_XHTML_NS}" xmlns:epub="{_EPUB_NS}" lang="es">
  <head>
    <meta charset="utf-8" />
    <title>{_texto_xml(titulo)}</title>
    <link rel="stylesheet" type="text/css" href="styles.css" />
  </head>
  <body>
{cuerpo_xml}
  </body>
</html>
'''


def _xhtml_glosario(glosario: list[dict]) -> str:
    entradas = []
    for entrada in glosario:
        numero = int(entrada["n"])
        termino = _texto_xml(str(entrada.get("termino", "")))
        explicacion = _texto_xml(str(entrada.get("de", "")))
        entradas.append(
            f'<p id="g-{numero}"><strong>{termino}</strong> — {explicacion}</p>'
        )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="{_XHTML_NS}" lang="de">
  <head>
    <meta charset="utf-8" />
    <title>Glossar</title>
    <link rel="stylesheet" type="text/css" href="styles.css" />
  </head>
  <body>
    <h1>Glossar</h1>
{chr(10).join(entradas)}
  </body>
</html>
'''


def _nav_xhtml(
    titulo: str, grupos: OrderedDict[str, list[dict]], glosario: list[dict]
) -> str:
    elementos = []
    for prefijo, bloques in grupos.items():
        if prefijo == "c00":
            continue
        capitulo = next(
            (bloque for bloque in bloques if bloque.get("tipo") == "capitulo"),
            None,
        )
        etiqueta = (capitulo or bloques[0]).get("es", prefijo)
        elementos.append(
            f'<li><a href="{_atributo(prefijo)}.xhtml">'
            f"{_texto_xml(str(etiqueta))}</a></li>"
        )
    elementos.append('<li><a href="glosario.xhtml">Glossar</a></li>')
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="{_XHTML_NS}" xmlns:epub="{_EPUB_NS}" lang="es">
  <head><title>{_texto_xml(titulo)}</title></head>
  <body>
    <nav epub:type="toc" id="toc">
      <h1>Inhalt</h1>
      <ol>
        {chr(10).join(elementos)}
      </ol>
    </nav>
  </body>
</html>
'''


def _toc_ncx(
    titulo: str, grupos: OrderedDict[str, list[dict]], glosario: list[dict]
) -> str:
    puntos = []
    orden = 1
    for prefijo, bloques in grupos.items():
        if prefijo == "c00":
            continue
        capitulo = next(
            (bloque for bloque in bloques if bloque.get("tipo") == "capitulo"),
            None,
        )
        etiqueta = (capitulo or bloques[0]).get("es", prefijo)
        puntos.append(
            f'''    <navPoint id="navPoint-{orden}" playOrder="{orden}">
      <navLabel><text>{_texto_xml(str(etiqueta))}</text></navLabel>
      <content src="{_atributo(prefijo)}.xhtml" />
    </navPoint>'''
        )
        orden += 1
    puntos.append(
        f'''    <navPoint id="navPoint-{orden}" playOrder="{orden}">
      <navLabel><text>Glossar</text></navLabel>
      <content src="glosario.xhtml" />
    </navPoint>'''
    )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE ncx PUBLIC "-//NISO//DTD ncx 2005-1//EN"
  "http://www.daisy.org/z3986/2005/ncx-2005-1.dtd">
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="book-id" />
    <meta name="dtb:depth" content="1" />
    <meta name="dtb:totalPageCount" content="0" />
    <meta name="dtb:maxPageNumber" content="0" />
  </head>
  <docTitle><text>{_texto_xml(titulo)}</text></docTitle>
  <navMap>
{chr(10).join(puntos)}
  </navMap>
</ncx>
'''


def _opciones_css() -> str:
    return """body { margin: 0 1em; line-height: 1.35; }
p { margin: 0 0 0.9em; }
.es { margin-bottom: 0.2em; }
.de { color: #444; font-style: italic; margin-bottom: 0.9em; }
.capitulo { font-weight: bold; }
sup { line-height: 0; }
"""


def _container_xml() -> str:
    return '''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0"
  xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf"
      media-type="application/oebps-package+xml" />
  </rootfiles>
</container>
'''


def _content_opf(
    libro: dict,
    grupos: OrderedDict[str, list[dict]],
    imagenes: list[tuple[str, str]],
    portada: tuple[str, str] | None,
) -> str:
    titulo_es = str(libro.get("titulo_es", ""))
    titulo_de = str(libro.get("titulo_de", ""))
    titulo = f"{titulo_es} / {titulo_de}"
    autor = str(libro.get("autor", ""))
    identificador = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, titulo)}"

    manifest = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" '
        'properties="nav" />',
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml" />',
        '<item id="css" href="styles.css" media-type="text/css" />',
        '<item id="glosario" href="glosario.xhtml" '
        'media-type="application/xhtml+xml" />',
    ]
    spine = []
    for prefijo in grupos:
        manifest.append(
            f'<item id="{_atributo(prefijo)}" href="{_atributo(prefijo)}.xhtml" '
            'media-type="application/xhtml+xml" />'
        )
        spine.append(f'<itemref idref="{_atributo(prefijo)}" />')
    for indice, (nombre, media_type) in enumerate(imagenes, 1):
        manifest.append(
            f'<item id="imagen-{indice}" href="images/{_atributo(nombre)}" '
            f'media-type="{_atributo(media_type)}" />'
        )
    if portada is not None:
        nombre, media_type = portada
        manifest.append(
            f'<item id="cover-image" href="images/{_atributo(nombre)}" '
            f'media-type="{_atributo(media_type)}" properties="cover-image" />'
        )
    spine.append('<itemref idref="glosario" />')
    cover_meta = (
        '<meta name="cover" content="cover-image" />\n    '
        if portada is not None
        else ""
    )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="{_OPF_NS}" xmlns:dc="{_DC_NS}"
  xmlns:dcterms="{_DCTERMS_NS}" unique-identifier="book-id" version="3.0">
  <metadata>
    <dc:identifier id="book-id">{_atributo(identificador)}</dc:identifier>
    <dc:title>{_texto_xml(titulo)}</dc:title>
    <dc:language>es</dc:language>
    <dc:language>de</dc:language>
    <dc:creator>{_texto_xml(autor)}</dc:creator>
    {cover_meta}<meta property="dcterms:modified">2026-01-01T00:00:00Z</meta>
  </metadata>
  <manifest>
    {chr(10).join(manifest)}
  </manifest>
  <spine toc="ncx">
    {chr(10).join(spine)}
  </spine>
</package>
'''


def _media_type(ruta: Path) -> str:
    return mimetypes.guess_type(ruta.name)[0] or "application/octet-stream"


def generar_epub(
    libro: dict, dir_imagenes: str, portada: str | None, salida: str
) -> None:
    """Genera el EPUB alterno en *salida*."""
    grupos = _agrupar_bloques(libro.get("bloques", []))
    titulo = f'{libro.get("titulo_es", "")} / {libro.get("titulo_de", "")}'
    imagenes: list[tuple[str, str]] = []
    archivos_imagen: list[tuple[str, bytes]] = []
    vistos: set[str] = set()
    ruta_imagenes = Path(dir_imagenes)
    for bloque in libro.get("bloques", []):
        if bloque.get("tipo") != "imagen":
            continue
        nombre = Path(str(bloque.get("src", ""))).name
        if nombre in vistos:
            continue
        origen = ruta_imagenes / str(bloque.get("src", ""))
        if not origen.is_file():
            origen = ruta_imagenes / nombre
        contenido = origen.read_bytes()
        vistos.add(nombre)
        imagenes.append((nombre, _media_type(origen)))
        archivos_imagen.append((f"OEBPS/images/{nombre}", contenido))

    portada_info: tuple[str, str] | None = None
    if portada and portada != "-":
        ruta_portada = Path(portada)
        nombre = ruta_portada.name
        portada_info = (nombre, _media_type(ruta_portada))
        archivos_imagen.append((f"OEBPS/images/{nombre}", ruta_portada.read_bytes()))

    ruta_salida = Path(salida)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ruta_salida, "w") as archivo:
        archivo.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        archivo.writestr("META-INF/container.xml", _container_xml())
        archivo.writestr("OEBPS/styles.css", _opciones_css())
        archivo.writestr("OEBPS/glosario.xhtml", _xhtml_glosario(libro.get("glosario", [])))
        for prefijo, bloques in grupos.items():
            capitulo = next(
                (bloque for bloque in bloques if bloque.get("tipo") == "capitulo"),
                None,
            )
            titulo_capitulo = str((capitulo or {}).get("es", prefijo))
            archivo.writestr(
                f"OEBPS/{prefijo}.xhtml",
                _xhtml_capitulo(bloques, titulo_capitulo),
            )
        archivo.writestr("OEBPS/nav.xhtml", _nav_xhtml(titulo, grupos, libro.get("glosario", [])))
        archivo.writestr("OEBPS/toc.ncx", _toc_ncx(titulo, grupos, libro.get("glosario", [])))
        archivo.writestr(
            "OEBPS/content.opf",
            _content_opf(libro, grupos, imagenes, portada_info),
        )
        for nombre, contenido in archivos_imagen:
            archivo.writestr(nombre, contenido)


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv if argv is None else argv
    if len(argv) != 5:
        raise SystemExit(
            f"Uso: {Path(argv[0]).name} <bilingue.json> <dir_imagenes> "
            "<portada.jpg|-> <salida.epub>"
        )
    with open(argv[1], "r", encoding="utf-8") as archivo:
        libro = json.load(archivo)
    portada = None if argv[3] == "-" else argv[3]
    generar_epub(libro, argv[2], portada, argv[4])


if __name__ == "__main__":
    main()
