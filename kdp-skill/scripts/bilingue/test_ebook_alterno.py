import re
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from ebook_alterno import generar_epub


NS = {
    "xhtml": "http://www.w3.org/1999/xhtml",
    "opf": "http://www.idpf.org/2007/opf",
}


class EbookAlternoTests(unittest.TestCase):
    def setUp(self):
        self.libro = {
            "titulo_es": "El rompedor de burbujas",
            "titulo_de": "Der Blasenbrecher",
            "autor": "Eric Cordero",
            "bloques": [
                {"id": "c00-001", "tipo": "titulo", "es": "TÍTULO & <", "de": "TITEL & <"},
                {"id": "c01-000", "tipo": "capitulo", "es": "I", "de": "I"},
                {"id": "c01-001", "tipo": "parrafo", "es": "botella{{g:1}} & <c>", "de": "Flasche & <d>"},
                {"id": "c01-002", "tipo": "parrafo", "es": "Otro.", "de": "Noch eins."},
                {"id": "c02-000", "tipo": "capitulo", "es": "II", "de": "II"},
                {"id": "c02-001", "tipo": "parrafo", "es": "Último.", "de": "Letzter."},
            ],
            "glosario": [{"n": 1, "termino": "botella", "de": "Flasche — explicación"}],
        }

    def _generar_y_abrir(self, libro=None, portada=None):
        temporal = tempfile.TemporaryDirectory()
        salida = Path(temporal.name) / "libro.epub"
        generar_epub(libro or self.libro, temporal.name, portada, str(salida))
        archivo = zipfile.ZipFile(salida)
        self.addCleanup(temporal.cleanup)
        self.addCleanup(archivo.close)
        return archivo

    def test_alterna_es_de(self):
        archivo = self._generar_y_abrir()
        esperados = {
            bloque["id"]: bloque["de"]
            for bloque in self.libro["bloques"]
            if bloque["tipo"] in {"titulo", "capitulo", "parrafo"}
        }
        nombres = sorted(
            nombre for nombre in archivo.namelist()
            if re.fullmatch(r"OEBPS/c\d+\.xhtml", nombre)
        )
        self.assertEqual(nombres, ["OEBPS/c00.xhtml", "OEBPS/c01.xhtml", "OEBPS/c02.xhtml"])
        for nombre in nombres:
            raiz = ET.fromstring(archivo.read(nombre))
            cuerpo = raiz.find("xhtml:body", NS)
            elementos = list(cuerpo)
            for posicion, elemento in enumerate(elementos):
                if elemento.get("class") != "es":
                    continue
                self.assertLess(posicion + 1, len(elementos))
                siguiente = elementos[posicion + 1]
                self.assertEqual(siguiente.get("class"), "de")
                self.assertEqual("".join(siguiente.itertext()), esperados[elemento.get("id")])

    def test_mimetype_primero_sin_comprimir(self):
        archivo = self._generar_y_abrir()
        info = archivo.infolist()[0]
        self.assertEqual(info.filename, "mimetype")
        self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
        self.assertEqual(archivo.read("mimetype"), b"application/epub+zip")

    def test_css_sin_tamanos_fijos(self):
        archivo = self._generar_y_abrir()
        css = archivo.read("OEBPS/styles.css").decode("utf-8")
        self.assertIsNone(re.search(r"font-size\s*:\s*[^;]*(?:px|pt)", css, re.IGNORECASE))
        self.assertIn(".de", css)

    def test_enlaces_glosario(self):
        archivo = self._generar_y_abrir()
        raiz = ET.fromstring(archivo.read("OEBPS/c01.xhtml"))
        enlaces = raiz.findall(".//xhtml:a", NS)
        self.assertTrue(any(enlace.get("href") == "glosario.xhtml#g-1" for enlace in enlaces))

        glosario = ET.fromstring(archivo.read("OEBPS/glosario.xhtml"))
        self.assertIsNotNone(glosario.find(".//*[@id='g-1']"))

    def test_xml_bien_formado(self):
        archivo = self._generar_y_abrir()
        nombres = [
            nombre for nombre in archivo.namelist()
            if nombre.endswith((".xhtml", ".opf", ".ncx"))
        ]
        for nombre in nombres:
            raiz = ET.fromstring(archivo.read(nombre))
            self.assertIsNotNone(raiz)
        contenido = ET.fromstring(archivo.read("OEBPS/c00.xhtml"))
        texto = "".join(contenido.itertext())
        self.assertIn("&", texto)
        self.assertIn("<", texto)


if __name__ == "__main__":
    unittest.main()
