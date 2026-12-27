import os
import tempfile
import unittest
import zipfile
from pathlib import Path

from epub_seccion_creditos import (
    CSS,
    OPF,
    SECCION,
    bloque_xhtml,
    comprobar,
    insertar_creditos,
    texto_plano,
)


ANCLA = '<p class="para0"><span class="span0">EL ROMPEDOR DE BURBUJAS</span></p>'
PARRAFOS = [
    "© 2026 Eric Cordero",
    "Todos los derechos reservados.",
    "",
    "ISBN (tapa blanda): 9798149232673",
    "Tom & Jerry <prueba>",
]


def _epub_sintetico(ruta):
    container = b'''<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'''
    opf = b'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="bookid" version="3.0">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Prueba</dc:title><meta property="dcterms:modified">2026-12-05T16:31:57Z</meta></metadata>
<manifest><item id="s" href="sections/section0001.xhtml" media-type="application/xhtml+xml"/><item id="css" href="styles/stylesheet.css" media-type="text/css"/></manifest><spine><itemref idref="s"/></spine></package>'''
    css = b".capitulo { page-break-before: always; }"
    seccion = (
        '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>t</title></head><body>'
        + ANCLA
        + '<p class="para0 capitulo" id="cap-i"><span>I</span></p><p class="para1"><span>Papá no lloraba.</span></p></body></html>'
    ).encode("utf-8")
    with zipfile.ZipFile(ruta, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr(OPF, opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr(CSS, css, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr(SECCION, seccion, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/images/a.png", b"\x89PNG-falso", compress_type=zipfile.ZIP_DEFLATED)


def _alterar_seccion(origen, destino):
    with zipfile.ZipFile(origen) as entrada, zipfile.ZipFile(destino, "w") as salida:
        for info in entrada.infolist():
            datos = entrada.read(info.filename)
            if info.filename == SECCION:
                datos = datos.replace("Papá".encode("utf-8"), "Mamá".encode("utf-8"))
            copia = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            copia.compress_type = info.compress_type
            salida.writestr(copia, datos)

def _alterar_entrada(origen, destino, nombre, transformar):
    with zipfile.ZipFile(origen) as entrada, zipfile.ZipFile(destino, "w") as salida:
        for info in entrada.infolist():
            datos = entrada.read(info.filename)
            if info.filename == nombre:
                datos = transformar(datos)
            copia = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            copia.compress_type = info.compress_type
            salida.writestr(copia, datos)



class EpubSeccionCreditos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.origen = os.path.join(self.tmp.name, "origen.epub")
        self.destino = os.path.join(self.tmp.name, "destino.epub")
        _epub_sintetico(self.origen)

    def test_los_creditos_van_justo_detras_del_titulo(self):
        insertar_creditos(self.origen, self.destino, PARRAFOS, modificado="2026-12-27T16:00:00Z")
        lineas = texto_plano(self.destino).split("\n")
        i = lineas.index("EL ROMPEDOR DE BURBUJAS")
        self.assertEqual(lineas[i + 1:i + 5], [p for p in PARRAFOS if p])
        self.assertEqual(lineas[i + 5], "I")

    def test_el_resto_queda_igual(self):
        insertar_creditos(self.origen, self.destino, PARRAFOS, modificado="2026-12-27T16:00:00Z")
        self.assertEqual(texto_plano(self.destino, sin_creditos=True), texto_plano(self.origen))
        self.assertEqual(comprobar(self.destino, self.origen, PARRAFOS), [])
        with zipfile.ZipFile(self.origen) as a, zipfile.ZipFile(self.destino) as b:
            self.assertEqual(a.namelist(), b.namelist())
            self.assertEqual(a.read("OEBPS/images/a.png"), b.read("OEBPS/images/a.png"))
            self.assertEqual(b.infolist()[0].filename, "mimetype")
            self.assertEqual(b.infolist()[0].compress_type, zipfile.ZIP_STORED)
            self.assertIn("2026-12-27T16:00:00Z", b.read(OPF).decode("utf-8"))
            self.assertIn(".creditos {", b.read(CSS).decode("utf-8"))

    def test_escapa_los_caracteres_especiales(self):
        self.assertIn("Tom &amp; Jerry &lt;prueba&gt;", bloque_xhtml(PARRAFOS))
        self.assertIn('<p class="creditos-p">&#160;</p>', bloque_xhtml(PARRAFOS))

    def test_ancla_ausente_o_repetida_no_escribe_el_destino(self):
        with self.assertRaises(ValueError):
            insertar_creditos(self.origen, self.destino, PARRAFOS, ancla="<p>no está</p>")
        with self.assertRaises(ValueError):
            insertar_creditos(self.origen, self.destino, PARRAFOS, ancla="<span>")
        self.assertFalse(os.path.exists(self.destino))

    def test_no_inserta_dos_veces_ni_sobrescribe(self):
        insertar_creditos(self.origen, self.destino, PARRAFOS)
        Path(f"{self.destino}.tmp").write_bytes(b"temporal")
        with self.assertRaises(FileExistsError):
            insertar_creditos(self.origen, self.destino, PARRAFOS)
        self.assertFalse(Path(f"{self.destino}.tmp").exists())
        with self.assertRaises(ValueError):
            insertar_creditos(self.destino, self.destino + ".2", PARRAFOS)

    def test_comprobar_detecta_un_cambio_en_el_texto(self):
        insertar_creditos(self.origen, self.destino, PARRAFOS)
        alterado = os.path.join(self.tmp.name, "alterado.epub")
        _alterar_seccion(self.destino, alterado)
        self.assertNotEqual(comprobar(alterado, self.origen, PARRAFOS), [])
    def test_comprobar_detecta_css_vaciado(self):
        insertar_creditos(self.origen, self.destino, PARRAFOS)
        alterado = os.path.join(self.tmp.name, "css-vacio.epub")
        _alterar_entrada(self.destino, alterado, CSS, lambda _datos: b"")
        self.assertNotEqual(comprobar(alterado, self.origen, PARRAFOS), [])

    def test_comprobar_detecta_opf_roto(self):
        insertar_creditos(self.origen, self.destino, PARRAFOS)
        alterado = os.path.join(self.tmp.name, "opf-roto.epub")
        _alterar_entrada(self.destino, alterado, OPF, lambda _datos: b"roto")
        self.assertNotEqual(comprobar(alterado, self.origen, PARRAFOS), [])

    def test_comprobar_detecta_clase_de_parrafo_quitada(self):
        insertar_creditos(self.origen, self.destino, PARRAFOS)
        alterado = os.path.join(self.tmp.name, "clase-quita.epub")
        _alterar_entrada(
            self.destino,
            alterado,
            SECCION,
            lambda datos: datos.replace(b'class="creditos-p"', b'class="otro-p"', 1),
        )
        self.assertNotEqual(comprobar(alterado, self.origen, PARRAFOS), [])

