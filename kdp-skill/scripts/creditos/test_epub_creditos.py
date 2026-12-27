import hashlib
import zipfile
from xml.etree import ElementTree as ET

import pytest

from epub_creditos import insertar_creditos

OPF_NS = "{http://www.idpf.org/2007/opf}"

CONTAINER = """<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>"""

OPF = """<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>El rompedor de burbujas</dc:title><dc:identifier id="id">x</dc:identifier></metadata>
<manifest>
<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="portada" href="portada.xhtml" media-type="application/xhtml+xml"/>
<item id="titulo" href="titulo.xhtml" media-type="application/xhtml+xml"/>
<item id="cap1" href="cap1.xhtml" media-type="application/xhtml+xml"/>
</manifest>
<spine>
<itemref idref="portada"/>
<itemref idref="titulo"/>
<itemref idref="cap1"/>
</spine>
</package>"""


def _xhtml(texto):
    return f'<html xmlns="http://www.w3.org/1999/xhtml"><body><p>{texto}</p></body></html>'.encode()


@pytest.fixture
def epub(tmp_path):
    ruta = tmp_path / "in.epub"
    with zipfile.ZipFile(ruta, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip")  # stored
        z.writestr("META-INF/container.xml", CONTAINER, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", OPF, zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", _xhtml("Índice"), zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/portada.xhtml", _xhtml("Portada"), zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/titulo.xhtml", _xhtml("El Rompedor de Burbujas"), zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/cap1.xhtml", _xhtml("Capítulo I"), zipfile.ZIP_DEFLATED)
    return ruta


def _sha(z, nombre):
    return hashlib.sha256(z.read(nombre)).hexdigest()


def _spine(z):
    raiz = ET.fromstring(z.read("OEBPS/content.opf"))
    return [e.get("idref") for e in raiz.iter(f"{OPF_NS}itemref")]


LINEAS = [["© 2026 Eric Cordero", "ISBN: 9798149232673"], ["Alle Rechte vorbehalten"]]


def test_spine_creditos_tras_titulo(epub, tmp_path):
    out = tmp_path / "out.epub"
    assert insertar_creditos(str(epub), str(out), LINEAS) == "titulo"
    with zipfile.ZipFile(out) as z:
        assert _spine(z) == ["portada", "titulo", "creditos", "cap1"]
        raiz = ET.fromstring(z.read("OEBPS/content.opf"))
        item = [e for e in raiz.iter(f"{OPF_NS}item") if e.get("id") == "creditos"][0]
        assert item.get("href") == "creditos.xhtml"
        assert item.get("media-type") == "application/xhtml+xml"
        cuerpo = z.read("OEBPS/creditos.xhtml").decode()
        ET.fromstring(cuerpo.replace("<!DOCTYPE html>\n", ""))
        assert "© 2026 Eric Cordero" in cuerpo and "Alle Rechte vorbehalten" in cuerpo


def test_mimetype_primero_y_sin_comprimir(epub, tmp_path):
    out = tmp_path / "out.epub"
    insertar_creditos(str(epub), str(out), LINEAS)
    with zipfile.ZipFile(out) as z:
        primero = z.infolist()[0]
        assert primero.filename == "mimetype"
        assert primero.compress_type == zipfile.ZIP_STORED
        assert z.read("mimetype") == b"application/epub+zip"


def test_demas_ficheros_identicos(epub, tmp_path):
    out = tmp_path / "out.epub"
    insertar_creditos(str(epub), str(out), LINEAS)
    with zipfile.ZipFile(epub) as a, zipfile.ZipFile(out) as b:
        for nombre in a.namelist():
            if nombre != "OEBPS/content.opf":
                assert _sha(a, nombre) == _sha(b, nombre), nombre
        assert sorted(b.namelist()) == sorted(a.namelist() + ["OEBPS/creditos.xhtml"])


def test_tras_idref_forzado(epub, tmp_path):
    out = tmp_path / "out.epub"
    insertar_creditos(str(epub), str(out), LINEAS, tras_idref="portada")
    with zipfile.ZipFile(out) as z:
        assert _spine(z) == ["portada", "creditos", "titulo", "cap1"]


def test_idref_inexistente(epub, tmp_path):
    with pytest.raises(ValueError):
        insertar_creditos(str(epub), str(tmp_path / "o.epub"), LINEAS, tras_idref="nope")


def test_entrada_no_se_modifica(epub, tmp_path):
    antes = hashlib.sha256(epub.read_bytes()).hexdigest()
    insertar_creditos(str(epub), str(tmp_path / "out.epub"), LINEAS)
    assert hashlib.sha256(epub.read_bytes()).hexdigest() == antes
