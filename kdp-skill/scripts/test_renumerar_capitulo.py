import os
import pathlib
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).parent))

from renumerar_capitulo import main, renumerar_fichero, renumerar_texto_xml


class RenumerarCapituloTest(unittest.TestCase):
    def crear_zip(self, ruta, miembros, mimetype=None):
        with zipfile.ZipFile(ruta, "w") as zf:
            if mimetype is not None:
                info = zipfile.ZipInfo("mimetype")
                info.compress_type = zipfile.ZIP_STORED
                zf.writestr(info, mimetype)
            for nombre, contenido in miembros.items():
                zf.writestr(nombre, contenido)

    def test_xhtml_titulo(self):
        self.assertEqual(
            renumerar_texto_xml(
                '<h2 id="XX">Capítulo XX</h2><p>XX años</p>',
                "xhtml",
                "XX",
                "XIX",
            ),
            ('<h2 id="XX">Capítulo XIX</h2><p>XX años</p>', 1),
        )

    def test_no_toca_xxi(self):
        self.assertEqual(
            renumerar_texto_xml(
                "<h1>XXI</h1><h1>XXX</h1>", "xhtml", "XX", "XIX"
            ),
            ("<h1>XXI</h1><h1>XXX</h1>", 0),
        )

    def test_nav(self):
        self.assertEqual(
            renumerar_texto_xml(
                '<li><a href="c20.xhtml#XX">XX</a></li>',
                "nav",
                "XX",
                "XIX",
            ),
            ('<li><a href="c20.xhtml#XX">XIX</a></li>', 1),
        )

    def test_ncx(self):
        self.assertEqual(
            renumerar_texto_xml(
                '<navLabel><text>XX</text></navLabel><content src="XX.xhtml"/>',
                "ncx",
                "XX",
                "XIX",
            ),
            (
                '<navLabel><text>XIX</text></navLabel><content src="XX.xhtml"/>',
                1,
            ),
        )

    def test_odt_titulo_e_indice(self):
        xml = (
            '<text:index-body><text:p text:style-name="C1">XX<text:tab/>87'
            '</text:p></text:index-body><text:h text:outline-level="1">XX'
            "</text:h><text:p>XX años</text:p>"
        )
        esperado = (
            '<text:index-body><text:p text:style-name="C1">XIX<text:tab/>87'
            '</text:p></text:index-body><text:h text:outline-level="1">XIX'
            "</text:h><text:p>XX años</text:p>"
        )
        self.assertEqual(renumerar_texto_xml(xml, "odt", "XX", "XIX"), (esperado, 2))

    def test_xhtml_parrafo_de_capitulo(self):
        # Así viene en Libro-Kindle-capitulos-revisados.epub: el número es un <p class="capitulo">.
        xml = (
            '<p class="para0 capitulo" id="cap-xx"><span class="span1">XX</span></p>'
            '<p class="para1"><span class="span1">XX años después</span></p>'
        )
        esperado = (
            '<p class="para0 capitulo" id="cap-xx"><span class="span1">XIX</span></p>'
            '<p class="para1"><span class="span1">XX años después</span></p>'
        )
        self.assertEqual(renumerar_texto_xml(xml, "xhtml", "XX", "XIX"), (esperado, 1))

    def test_odt_parrafo_de_capitulo(self):
        # Así viene en Interior-capitulos-parrafo.odt: el número es un <text:p> con estilo P5.
        xml = (
            '<text:p text:style-name="P5">XVIII</text:p><text:p text:style-name="P6">Texto.</text:p>'
            '<text:p text:style-name="P5">XX</text:p><text:p text:style-name="P6">XX veces.</text:p>'
        )
        esperado = (
            '<text:p text:style-name="P5">XVIII</text:p><text:p text:style-name="P6">Texto.</text:p>'
            '<text:p text:style-name="P5">XIX</text:p><text:p text:style-name="P6">XX veces.</text:p>'
        )
        self.assertEqual(renumerar_texto_xml(xml, "odt", "XX", "XIX"), (esperado, 1))

    def test_ya_existe_como_parrafo(self):
        with tempfile.TemporaryDirectory() as tmp:
            entrada = os.path.join(tmp, "libro.odt")
            self.crear_zip(
                entrada,
                {"content.xml": '<text:p text:style-name="P5">XIX</text:p><text:p text:style-name="P5">XX</text:p>'},
            )
            with self.assertRaises(ValueError):
                renumerar_fichero(entrada, os.path.join(tmp, "salida.odt"), "XX", "XIX")

    def test_epub_completo(self):
        with tempfile.TemporaryDirectory() as directorio:
            entrada = os.path.join(directorio, "entrada.epub")
            salida = os.path.join(directorio, "salida.epub")
            miembros = {
                "OEBPS/nav.xhtml": (
                    "<nav><ol><li><a href=\"c19.xhtml\">XVIII</a></li>"
                    "<li><a href=\"c20.xhtml\">XX</a></li></ol></nav>"
                ),
                "OEBPS/toc.ncx": (
                    "<navPoint><navLabel><text>XX</text></navLabel>"
                    "</navPoint>"
                ),
                "OEBPS/c20.xhtml": "<h2>XX</h2><p>texto</p>",
                "OEBPS/cover.jpg": b"\xff\xd8\xff",
            }
            with zipfile.ZipFile(entrada, "w") as zf:
                info = zipfile.ZipInfo("mimetype")
                info.compress_type = zipfile.ZIP_STORED
                zf.writestr(info, "application/epub+zip")
                for nombre, contenido in miembros.items():
                    zf.writestr(nombre, contenido)

            cambios = renumerar_fichero(entrada, salida, "XX", "XIX")

            self.assertEqual(
                cambios,
                {
                    "OEBPS/nav.xhtml": 1,
                    "OEBPS/toc.ncx": 1,
                    "OEBPS/c20.xhtml": 1,
                },
            )
            with zipfile.ZipFile(salida) as zf:
                nombres = zf.namelist()
                self.assertEqual(nombres[0], "mimetype")
                self.assertEqual(zf.getinfo("mimetype").compress_type, zipfile.ZIP_STORED)
                self.assertEqual(zf.read("OEBPS/cover.jpg"), b"\xff\xd8\xff")
                self.assertIn(b">XIX</a>", zf.read("OEBPS/nav.xhtml"))
                self.assertIn(b">XVIII</a>", zf.read("OEBPS/nav.xhtml"))

    def test_odt_completo(self):
        with tempfile.TemporaryDirectory() as directorio:
            entrada = os.path.join(directorio, "entrada.odt")
            salida = os.path.join(directorio, "salida.odt")
            xml = (
                '<text:index-body><text:p text:style-name="C1">XX<text:tab/>87'
                '</text:p></text:index-body><text:h text:outline-level="1">XX'
                "</text:h><text:p>XX años</text:p>"
            )
            self.crear_zip(
                entrada,
                {"content.xml": xml},
                "application/vnd.oasis.opendocument.text",
            )

            self.assertEqual(renumerar_fichero(entrada, salida, "XX", "XIX"), {"content.xml": 2})

    def test_ya_existe(self):
        with tempfile.TemporaryDirectory() as directorio:
            entrada = os.path.join(directorio, "entrada.epub")
            salida = os.path.join(directorio, "salida.epub")
            self.crear_zip(
                entrada,
                {"c19.xhtml": "<h2>XIX</h2>", "c20.xhtml": "<h2>XX</h2>"},
                "application/epub+zip",
            )

            with self.assertRaisesRegex(ValueError, "ya existe"):
                renumerar_fichero(entrada, salida, "XX", "XIX")
            self.assertFalse(os.path.exists(salida))

    def test_no_sobrescribo(self):
        with tempfile.TemporaryDirectory() as directorio:
            ruta = os.path.join(directorio, "entrada.epub")
            self.crear_zip(ruta, {}, "application/epub+zip")

            with self.assertRaisesRegex(ValueError, "no sobrescribo"):
                renumerar_fichero(ruta, ruta, "XX", "XIX")

    def test_cli_sin_cambios(self):
        with tempfile.TemporaryDirectory() as directorio:
            entrada = os.path.join(directorio, "entrada.epub")
            salida = os.path.join(directorio, "salida.epub")
            self.crear_zip(
                entrada,
                {"c20.xhtml": "<h2>XXI</h2>"},
                "application/epub+zip",
            )

            self.assertEqual(main([entrada, salida]), 1)

    def test_cli_ok(self):
        with tempfile.TemporaryDirectory() as directorio:
            entrada = os.path.join(directorio, "entrada.epub")
            salida = os.path.join(directorio, "salida.epub")
            self.crear_zip(
                entrada,
                {"c20.xhtml": "<h2>XX</h2>"},
                "application/epub+zip",
            )

            self.assertEqual(main([entrada, salida]), 0)
            self.assertTrue(os.path.exists(salida))


    def test_atributo_con_mayor_que(self):
        self.assertEqual(
            renumerar_texto_xml('<h2 data-label=">XX">XX</h2>', "xhtml", "XX", "XIX"),
            ('<h2 data-label=">XX">XIX</h2>', 1),
        )

    def test_nav_llamado_toc(self):
        with tempfile.TemporaryDirectory() as tmp:
            entrada = os.path.join(tmp, "libro.epub")
            salida = os.path.join(tmp, "salida.epub")
            self.crear_zip(
                entrada,
                {
                    "OEBPS/Text/toc.xhtml": '<nav epub:type="toc"><ol><li><a href="c20.xhtml">XX</a></li></ol></nav>',
                    "OEBPS/Text/indice-libro.xhtml": '<nav epub:type="toc"><a href="c20.xhtml">XX</a></nav>',
                    "OEBPS/Text/c20.xhtml": "<h2>XX</h2>",
                },
                mimetype="application/epub+zip",
            )
            cambios = renumerar_fichero(entrada, salida, "XX", "XIX")
            self.assertEqual(
                cambios,
                {"OEBPS/Text/toc.xhtml": 1, "OEBPS/Text/indice-libro.xhtml": 1, "OEBPS/Text/c20.xhtml": 1},
            )


if __name__ == "__main__":
    unittest.main()
