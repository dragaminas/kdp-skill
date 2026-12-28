import json
import generar_entrega

import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf as fitz
import pytest

from epub_creditos import insertar_creditos
from generar_entrega import (
    SALIDAS,
    _comprobar_epub_bilingue,
    _comprobar_interior_bilingue,
    _escribir_comprobacion,
    _ilustraciones,
    _rutas,
    generar,
    limpiar_salidas,
    partir_bilingue,
)
CONTAINER_MINIMO = """<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>"""

OPF_MINIMO = """<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0">
<metadata><meta property="dcterms:modified">2026-01-01T00:00:00Z</meta></metadata>
<manifest><item id="c00" href="c00.xhtml" media-type="application/xhtml+xml"/>
<item id="c01" href="c01.xhtml" media-type="application/xhtml+xml"/></manifest>
<spine><itemref idref="c00"/><itemref idref="c01"/></spine>
</package>"""


def _epub_bilingue_minimo(tmp_path):
    origen = tmp_path / "viejo.epub"
    with zipfile.ZipFile(origen, "w") as archivo:
        archivo.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip")
        archivo.writestr("META-INF/container.xml", CONTAINER_MINIMO)
        archivo.writestr("OEBPS/content.opf", OPF_MINIMO)
        archivo.writestr("OEBPS/c00.xhtml", b"<html><body>uno</body></html>")
        archivo.writestr("OEBPS/c01.xhtml", b"<html><body>dos</body></html>")
    return origen


def _reescribir_entrada_epub(origen, destino, nombre, datos):
    with zipfile.ZipFile(origen) as entrada, zipfile.ZipFile(destino, "w") as salida:
        for info in entrada.infolist():
            salida.writestr(info, datos if info.filename == nombre else entrada.read(info.filename))


ES_MINIMO = ["Todos los derechos reservados.", "ISBN: 1"]
DE_MINIMO = ["Alle Rechte vorbehalten.", "Druck: Amazon"]

PARRAFOS_BILINGUE_PDF = ["Todos los derechos reservados.", "", "Alle Rechte vorbehalten."]

def _parchear_generacion_minima(monkeypatch):
    def cargar(_ruta, variante):
        return {
            "rompedor-ebook": ["ebook"],
            "rompedor-impreso": ["impreso"],
            "bilingue-ebook": ["Todos los derechos reservados.", "", "Alle Rechte vorbehalten."],
            "bilingue-impreso": ["bilingue"],
        }[variante]

    def escribir_epub(_origen, destino, _parrafos):
        Path(destino).write_bytes(b"epub")

    def escribir_interior(_origen, _imagenes, destino, _parrafos):
        Path(destino).write_bytes(b"interior")

    def escribir_bilingue(_origen, destino, *_args, **_kwargs):
        Path(destino).write_bytes(b"epub bilingue")

    def ajustar(_origen, destino, _paginas):
        Path(destino).write_bytes(b"svg")

    def exportar(_origen, destino):
        Path(destino).write_bytes(b"pdf")

    def maquetar_falso(_libro, _imagenes, destino):
        Path(destino).write_bytes(b"pdf bilingue")
        return {"paginas": 1}

    monkeypatch.setattr("generar_entrega.cargar_creditos", cargar)
    monkeypatch.setattr("generar_entrega.insertar_creditos_epub", escribir_epub)
    monkeypatch.setattr("generar_entrega.comprobar_epub_seccion", lambda *args: [])
    monkeypatch.setattr("generar_entrega.montar_interior", escribir_interior)
    monkeypatch.setattr("generar_entrega.comprobar_interior", lambda *args: [])
    monkeypatch.setattr("generar_entrega.ajustar_svg", ajustar)
    monkeypatch.setattr("generar_entrega.exportar_pdf", exportar)
    monkeypatch.setattr("generar_entrega.comprobar_pdf", lambda *args: [])
    monkeypatch.setattr("generar_entrega.maquetar", maquetar_falso)
    monkeypatch.setattr("generar_entrega._comprobar_interior_bilingue", lambda *args: [])
    monkeypatch.setattr("generar_entrega.insertar_creditos_bilingue", escribir_bilingue)
    monkeypatch.setattr("generar_entrega._comprobar_epub_bilingue", lambda *args: [])
    monkeypatch.setattr("generar_entrega._entradas_para_hash", lambda *args: [])


def _preparar_generacion_minima(tmp_path, monkeypatch):
    _parchear_generacion_minima(monkeypatch)
    obra = tmp_path / "obra"
    (obra / "bilingue-de").mkdir(parents=True)
    (obra / "bilingue-de/bilingue.json").write_text("{}", encoding="utf-8")
    creditos = tmp_path / "creditos.json"
    creditos.write_text("{}", encoding="utf-8")
    entrega = tmp_path / "entrega"
    entrega.mkdir()
    return obra, creditos, entrega


def test_fallo_al_publicar_no_deja_comprobacion_ok(tmp_path, monkeypatch):
    obra, creditos, entrega = _preparar_generacion_minima(tmp_path, monkeypatch)
    for nombre in SALIDAS:
        ruta = entrega / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(b"vieja")
    (entrega / "comprobacion.txt").write_text("RESULTADO: OK\n", encoding="utf-8")

    reemplazo_real = generar_entrega.os.replace
    llamadas = 0

    def fallar_en_segundo_reemplazo(origen, destino):
        nonlocal llamadas
        llamadas += 1
        if llamadas == 2:
            raise OSError("fallo de publicación")
        reemplazo_real(origen, destino)

    monkeypatch.setattr(generar_entrega.os, "replace", fallar_en_segundo_reemplazo)
    with pytest.raises(OSError, match="fallo de publicación"):
        generar(str(obra), str(creditos), str(entrega), rehacer=True)

    assert not (entrega / "comprobacion.txt").exists()
    assert not list(entrega.glob(".generando-*"))


def test_generar_bien_publica_todo(tmp_path, monkeypatch):
    obra, creditos, entrega = _preparar_generacion_minima(tmp_path, monkeypatch)

    generar(str(obra), str(creditos), str(entrega), rehacer=True)

    assert all((entrega / nombre).exists() for nombre in SALIDAS)
    assert (entrega / "comprobacion.txt").read_text(encoding="utf-8").endswith(
        "RESULTADO: OK\n"
    )
    assert not list(entrega.glob(".generando-*"))
    assert not list(entrega.rglob("*.rechazado"))


def test_rechazado_viejo_falla_sin_rehacer(tmp_path, monkeypatch):
    entrega = tmp_path / "entrega"
    entrega.mkdir()
    (entrega / f"{SALIDAS[1]}.rechazado").write_bytes(b"rechazado")

    def no_debe_leer_entradas(*_args):
        raise AssertionError("se leyó una entrada")

    monkeypatch.setattr("generar_entrega._entradas_para_hash", no_debe_leer_entradas)
    with pytest.raises(FileExistsError):
        generar(str(tmp_path / "obra-no-leida"), str(tmp_path / "creditos.json"), str(entrega))


def test_bilingue_de_enlazado_se_rechaza(tmp_path):
    entrega = tmp_path / "entrega"
    entrega.mkdir()
    destino = tmp_path / "fuera"
    destino.mkdir()
    esperado = destino / "Interior-bilingue-creditos.pdf"
    esperado.write_bytes(b"no tocar")
    try:
        (entrega / "bilingue-de").symlink_to(destino, target_is_directory=True)
    except OSError as error:
        pytest.skip(f"no se puede crear enlace de directorio: {error}")

    with pytest.raises(ValueError, match="bilingue-de no puede ser un enlace"):
        generar(
            str(tmp_path / "obra-no-leida"),
            str(tmp_path / "creditos.json"),
            str(entrega),
            rehacer=True,
        )

    assert esperado.read_bytes() == b"no tocar"


def _pdf_bilingue_minimo(ruta, creditos=("Todos los derechos reservados.", "Alle Rechte vorbehalten.")):
    documento = fitz.open()
    for numero in range(1, 5):
        pagina = documento.new_page(width=396, height=612)
        if numero == 1:
            pagina.insert_text((50, 80), "Página 1")
        elif numero == 2:
            pagina.insert_text((50, 80), creditos[0])
            pagina.insert_text((50, 110), creditos[1])
        elif numero == 3:
            pagina.insert_text((50, 80), "Página 3")
    documento.save(str(ruta))
    documento.close()


def test_interior_bilingue_igual_no_da_fallos(tmp_path):
    viejo = tmp_path / "viejo.pdf"
    nuevo = tmp_path / "nuevo.pdf"
    _pdf_bilingue_minimo(viejo)
    _pdf_bilingue_minimo(nuevo)

    assert _comprobar_interior_bilingue(nuevo, viejo, PARRAFOS_BILINGUE_PDF) == []


def test_interior_bilingue_imagen_cambiada_es_fallo(tmp_path):
    viejo = tmp_path / "viejo.pdf"
    nuevo = tmp_path / "nuevo.pdf"
    _pdf_bilingue_minimo(viejo)
    _pdf_bilingue_minimo(nuevo)
    documento = fitz.open(str(nuevo))
    documento[2].draw_rect(fitz.Rect(10, 10, 40, 40), color=(0, 0, 0), fill=(0, 0, 0))
    documento.save(str(tmp_path / "alterado.pdf"))
    documento.close()

    fallos = _comprobar_interior_bilingue(tmp_path / "alterado.pdf", viejo, PARRAFOS_BILINGUE_PDF)
    assert "cambió la imagen bilingüe de la página 3" in fallos


def test_interior_bilingue_creditos_reordenados_es_fallo(tmp_path):
    viejo = tmp_path / "viejo.pdf"
    nuevo = tmp_path / "nuevo.pdf"
    _pdf_bilingue_minimo(viejo)
    _pdf_bilingue_minimo(nuevo, ("Alle Rechte vorbehalten.", "Todos los derechos reservados."))

    fallos = _comprobar_interior_bilingue(nuevo, viejo, PARRAFOS_BILINGUE_PDF)
    assert "los créditos bilingües de la página 2 no son los pedidos" in fallos


def _epub_bilingue_generado(tmp_path):
    viejo = _epub_bilingue_minimo(tmp_path)
    nuevo = tmp_path / "nuevo.epub"
    insertar_creditos(str(viejo), str(nuevo), [ES_MINIMO, DE_MINIMO], tras_idref="c00", idiomas=["es", "de"])
    return nuevo, viejo


def test_epub_bilingue_bueno_no_da_fallos(tmp_path):
    nuevo, viejo = _epub_bilingue_generado(tmp_path)

    assert _comprobar_epub_bilingue(nuevo, viejo, ES_MINIMO, DE_MINIMO) == []


def test_epub_bilingue_creditos_vacios_es_fallo(tmp_path):
    nuevo, viejo = _epub_bilingue_generado(tmp_path)
    alterado = tmp_path / "creditos-vacios.epub"
    _reescribir_entrada_epub(
        nuevo,
        alterado,
        "OEBPS/creditos.xhtml",
        b'<html xmlns="http://www.w3.org/1999/xhtml"><body></body></html>',
    )

    assert _comprobar_epub_bilingue(alterado, viejo, ES_MINIMO, DE_MINIMO)


def test_epub_bilingue_manifiesto_cambiado_es_fallo(tmp_path):
    nuevo, viejo = _epub_bilingue_generado(tmp_path)
    with zipfile.ZipFile(nuevo) as archivo:
        raiz = ET.fromstring(archivo.read("OEBPS/content.opf"))
    ns = "{http://www.idpf.org/2007/opf}"
    manifest = raiz.find(f"{ns}manifest")
    item = next(element for element in manifest if element.get("id") == "c01")
    manifest.remove(item)
    alterado = tmp_path / "manifiesto-cambiado.epub"
    _reescribir_entrada_epub(
        nuevo,
        alterado,
        "OEBPS/content.opf",
        ET.tostring(raiz, encoding="utf-8", xml_declaration=True),
    )

    assert _comprobar_epub_bilingue(alterado, viejo, ES_MINIMO, DE_MINIMO)

def test_epub_bilingue_spine_alterado_es_fallo(tmp_path):
    nuevo, viejo = _epub_bilingue_generado(tmp_path)
    with zipfile.ZipFile(viejo) as archivo:
        raiz = ET.fromstring(archivo.read("OEBPS/content.opf"))
    ns = "{http://www.idpf.org/2007/opf}"
    itemref = next(element for element in raiz.iter(f"{ns}itemref") if element.get("idref") == "c01")
    itemref.set("linear", "no")
    alterado = tmp_path / "spine-alterado.epub"
    _reescribir_entrada_epub(
        viejo,
        alterado,
        "OEBPS/content.opf",
        ET.tostring(raiz, encoding="utf-8", xml_declaration=True),
    )

    assert _comprobar_epub_bilingue(nuevo, alterado, ES_MINIMO, DE_MINIMO)



def test_salidas():
    assert SALIDAS == (
        "El-rompedor-de-burbujas-ebook-creditos.epub",
        "Interior-108-paginas-creditos.pdf",
        "Cubierta-108-paginas-300ppp.pdf",
        "cubierta-108-300ppp.svg",
        "bilingue-de/Interior-bilingue-creditos.pdf",
        "bilingue-de/Der-Blasenbrecher-bilingue-creditos.epub",
        "comprobacion.txt",
    )


def test_entrega_con_una_salida_falla_sin_rehacer(tmp_path, monkeypatch):
    entrega = tmp_path / "entrega"
    entrega.mkdir()
    (entrega / SALIDAS[0]).write_bytes(b"ya existe")
    creditos = tmp_path / "creditos.json"
    creditos.write_text("no debe leerse", encoding="utf-8")
    monkeypatch.setattr("generar_entrega.cargar_creditos", lambda *args: (_ for _ in ()).throw(AssertionError("se leyó una entrada")))
    with pytest.raises(FileExistsError):
        generar(str(tmp_path / "obra-no-leida"), str(creditos), str(entrega))

def test_fallo_a_mitad_conserva_la_entrega_anterior(tmp_path):
    entrega = tmp_path / "entrega"
    entrega.mkdir()
    for nombre in SALIDAS:
        ruta = entrega / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(b"vieja")

    creditos = tmp_path / "creditos.json"
    creditos.write_text(
        json.dumps(
            {
                "rompedor-ebook": ["ebook"],
                "rompedor-impreso": ["impreso"],
                "bilingue-ebook": ["Todos los derechos reservados.", "", "Alle Rechte vorbehalten."],
                "bilingue-impreso": ["bilingue"],
            }
        ),
        encoding="utf-8",
    )
    obra = tmp_path / "obra"
    obra.mkdir()

    with pytest.raises(FileNotFoundError):
        generar(str(obra), str(creditos), str(entrega), rehacer=True)

    assert all((entrega / nombre).read_bytes() == b"vieja" for nombre in SALIDAS)
    assert not list(entrega.glob(".generando-*"))

def test_generar_prepara_y_borra_subcarpeta_temporal(tmp_path, monkeypatch):
    creditos = tmp_path / "creditos.json"
    creditos.write_text("{}", encoding="utf-8")
    obra = tmp_path / "obra"
    obra.mkdir()
    entrega = tmp_path / "entrega"
    (obra / "bilingue-de").mkdir()
    (obra / "bilingue-de/bilingue.json").write_text("{}", encoding="utf-8")

    def cargar(_ruta, variante):
        return {
            "rompedor-ebook": ["ebook"],
            "rompedor-impreso": ["impreso"],
            "bilingue-ebook": ["Todos los derechos reservados.", "", "Alle Rechte vorbehalten."],
            "bilingue-impreso": ["bilingue"],
        }[variante]

    def escribir_epub(_origen, destino, _parrafos):
        Path(destino).write_bytes(b"salida")

    def escribir_interior(_origen, _imagenes, destino, _parrafos):
        Path(destino).write_bytes(b"salida")
    def escribir_bilingue(_origen, destino, *_args, **_kwargs):
        Path(destino).write_bytes(b"salida")

    def ajustar(_origen, destino, _paginas):
        Path(destino).write_bytes(b"svg")

    def exportar(_origen, destino):
        Path(destino).write_bytes(b"pdf")

    def maquetar_falso(_libro, _imagenes, destino):
        assert Path(destino).parent.is_dir()
        Path(destino).write_bytes(b"pdf bilingue")
        return {"paginas": 1}

    def escribir_comprobacion(destino, *_args):
        Path(destino).write_text("RESULTADO: OK\n", encoding="utf-8")

    monkeypatch.setattr("generar_entrega.cargar_creditos", cargar)
    monkeypatch.setattr("generar_entrega.insertar_creditos_epub", escribir_epub)
    monkeypatch.setattr("generar_entrega.comprobar_epub_seccion", lambda *args: [])
    monkeypatch.setattr("generar_entrega.montar_interior", escribir_interior)
    monkeypatch.setattr("generar_entrega.comprobar_interior", lambda *args: [])
    monkeypatch.setattr("generar_entrega.ajustar_svg", ajustar)
    monkeypatch.setattr("generar_entrega.exportar_pdf", exportar)
    monkeypatch.setattr("generar_entrega.comprobar_pdf", lambda *args: [])
    monkeypatch.setattr("generar_entrega.maquetar", maquetar_falso)
    monkeypatch.setattr("generar_entrega._comprobar_interior_bilingue", lambda *args: [])
    monkeypatch.setattr("generar_entrega.insertar_creditos_bilingue", escribir_bilingue)
    monkeypatch.setattr("generar_entrega._comprobar_epub_bilingue", lambda *args: [])
    monkeypatch.setattr("generar_entrega._escribir_comprobacion", escribir_comprobacion)

    generar(str(obra), str(creditos), str(entrega))

    assert not list(entrega.glob(".generando-*"))
def test_salida_igual_a_una_entrada_se_rechaza(tmp_path):
    entrega = tmp_path / "entrega"
    entrega.mkdir()
    creditos = entrega / "comprobacion.txt"
    contenido = json.dumps(
        {
            "rompedor-ebook": ["ebook"],
            "rompedor-impreso": ["impreso"],
            "bilingue-ebook": ["es", "", "de"],
            "bilingue-impreso": ["bilingue"],
        }
    )
    creditos.write_text(contenido, encoding="utf-8")

    with pytest.raises(ValueError, match=r"^una salida coincide con una entrada:"):
        generar(str(tmp_path / "obra"), str(creditos), str(entrega), rehacer=True)

    assert creditos.read_text(encoding="utf-8") == contenido

def test_comprobacion_sin_fichero_es_fallo(tmp_path):
    salidas = _rutas(tmp_path / "obra", tmp_path / "entrega")
    fallos = {nombre: [] for nombre in SALIDAS}
    ruta = tmp_path / "comprobacion.txt"

    _escribir_comprobacion(ruta, fallos, salidas, [])

    texto = ruta.read_text(encoding="utf-8")
    assert "RESULTADO: FALLOS" in texto
    assert "RESULTADO: OK" not in texto
    assert all(fallos[nombre] == ["falta el fichero"] for nombre in SALIDAS[:-1])

def test_partir_bilingue_rechaza_aleman_en_el_bloque_espanol():
    with pytest.raises(ValueError, match="la variante bilingüe no separa bien los idiomas"):
        partir_bilingue(
            [
                "Todos los derechos reservados.",
                "",
                "Alle Rechte vorbehalten.",
                "",
                "Druck: Amazon",
            ]
        )

def test_rehacer_borra_solo_las_salidas(tmp_path):
    entrega = tmp_path / "entrega"
    (entrega / "bilingue-de").mkdir(parents=True)
    ajeno = entrega / "no-borrar.txt"
    ajeno.write_text("conservar", encoding="utf-8")
    for nombre in SALIDAS[:-1]:
        ruta = entrega / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(b"salida")
        (Path(f"{ruta}.rechazado")).write_bytes(b"rechazado")
    limpiar_salidas(str(entrega))
    assert ajeno.read_text(encoding="utf-8") == "conservar"
    assert all(not (entrega / nombre).exists() for nombre in SALIDAS[:-1])
    assert all(not Path(f"{entrega / nombre}.rechazado").exists() for nombre in SALIDAS[:-1])


def test_partir_bilingue():
    es, de = partir_bilingue(
        ["Título", "Todos los derechos reservados.", "", "Alle Rechte vorbehalten.", "Druck: Amazon"]
    )
    assert es == ["Título", "Todos los derechos reservados."]
    assert de == ["Alle Rechte vorbehalten.", "Druck: Amazon"]

def test_ilustraciones_usa_recursos_de_kdp_preparacion(tmp_path):
    recursos = tmp_path / "KDP-preparacion" / "recursos"
    recursos.mkdir(parents=True)
    ruta = recursos / "1-gris.png"
    ruta.write_bytes(b"png")
    assert _ilustraciones(tmp_path)[5] == str(ruta)

def test_ilustracion_51_usa_revision_de_kdp_preparacion(tmp_path):
    revision = tmp_path / "KDP-preparacion" / "revision-capitulos"
    revision.mkdir(parents=True)
    ruta = revision / "iglesia-gris.png"
    ruta.write_bytes(b"png")
    assert _ilustraciones(tmp_path)[51] == str(ruta)

def test_rutas_de_salida_se_resuelven_en_la_entrega(tmp_path):
    rutas = _rutas(tmp_path / "obra", tmp_path / "entrega")
    assert rutas[SALIDAS[0]] == tmp_path / "entrega" / SALIDAS[0]

