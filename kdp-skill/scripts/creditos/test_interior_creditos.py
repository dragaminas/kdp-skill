import os
import shutil
import tempfile
import unittest
from pathlib import Path
import pymupdf as fitz

from interior_creditos import comprobar, montar_interior, partir_lineas, texto_sin_folio


FUENTE = "C:/Windows/Fonts/arial.ttf"
PARRAFOS = [
    "© 2026 Eric Cordero",
    "Todos los derechos reservados. Queda prohibida, salvo excepción prevista en la ley, cualquier forma de reproducción, distribución, comunicación pública o transformación de esta obra sin contar con la autorización escrita del titular de los derechos.",
    "",
    "ISBN: 9798149232673",
]


def _base(ruta, n=6):
    d = fitz.open()
    fuente = fitz.Font(fontfile=FUENTE)
    for k in range(1, n + 1):
        p = d.new_page(width=396, height=612)
        p.insert_font(fontname="Arial", fontfile=FUENTE)
        p.insert_text((54, 80), f"Página base {k}", fontsize=11, fontname="Arial")
        p.insert_text((196, 555), str(k), fontsize=9, fontname="Arial")
    d.save(str(ruta))
    d.close()


def _png(ruta):
    pix = fitz.Pixmap(fitz.csGRAY, fitz.IRect(0, 0, 40, 60))
    pix.clear_with(128)
    pix.save(str(ruta))


def _viejo(base, ilustraciones, ruta):
    base_doc = fitz.open(str(base))
    output = fitz.open()
    k = 0
    total = len(base_doc) + len(ilustraciones)
    fuente = fitz.Font(fontfile=FUENTE)
    for n in range(1, total + 1):
        if n in ilustraciones:
            pg = output.new_page(width=396, height=612)
            pg.insert_image(fitz.Rect(36, 36, 360, 540), filename=str(ilustraciones[n]), keep_proportion=True)
        else:
            output.insert_pdf(base_doc, from_page=k, to_page=k)
            k += 1
            pg = output[-1]
            pg.add_redact_annot(fitz.Rect(180, 545, 220, 559), fill=(1, 1, 1))
            pg.apply_redactions(images=0, graphics=0, text=0)
        pg.insert_font(fontname="Numeracion", fontfile=FUENTE)
        s = str(n)
        pg.insert_text(((396 - fuente.text_length(s, fontsize=9)) / 2, 555), s, fontsize=9, fontname="Numeracion")
    output.save(str(ruta), garbage=4, deflate=True)
    output.close()
    base_doc.close()


class InteriorCreditos(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(self._tmp, ignore_errors=True))
        self.base = self._tmp / "base.pdf"
        self.png = self._tmp / "ilustracion.png"
        self.viejo = self._tmp / "viejo.pdf"
        self.salida = self._tmp / "salida.pdf"
        _base(self.base)
        _png(self.png)

    def test_paginas_y_orden(self):
        n = montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), PARRAFOS)
        self.assertEqual(n, 9)
        d = fitz.open(str(self.salida))
        self.assertEqual(texto_sin_folio(d[0]), "Página base 1")
        self.assertIn("© 2026 Eric Cordero", d[1].get_text())
        self.assertEqual(texto_sin_folio(d[2]), "Página base 2")
        self.assertEqual(d[2].get_text().strip().split("\n")[-1], "3")
        self.assertEqual(texto_sin_folio(d[3]), "")
        self.assertEqual(len(d[3].get_images()), 1)
        self.assertEqual(d[8].get_text().strip(), "")
        self.assertEqual(len(d[8].get_images()), 0)
        d.close()

    def test_creditos_sin_folio_y_dentro_de_la_caja(self):
        montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), PARRAFOS)
        pagina = fitz.open(str(self.salida))[1]
        lineas = pagina.get_text().strip().split("\n")
        self.assertFalse(lineas[-1].isdigit())
        for x0, y0, x1, y1, *_ in pagina.get_text("blocks"):
            self.assertGreaterEqual(x0, 53.5)
            self.assertLessEqual(x1, 345.5)
            self.assertGreaterEqual(y0, 51)
            self.assertLessEqual(y1, 536)

    def test_comprobar_contra_el_interior_de_antes(self):
        _viejo(self.base, {3: self.png}, self.viejo)
        montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), PARRAFOS)
        self.assertEqual(comprobar(str(self.salida), str(self.viejo), PARRAFOS), [])
    def test_creditos_con_guion_se_montan_y_comprueban(self):
        _viejo(self.base, {3: self.png}, self.viejo)
        parrafos = ["Albert-Einstein-Str. 47, 02977 Hoyerswerda"]
        montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), parrafos)
        self.assertEqual(comprobar(str(self.salida), str(self.viejo), parrafos), [])

    def test_creditos_con_guion_distinto_siguen_fallando(self):
        _viejo(self.base, {3: self.png}, self.viejo)
        montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), ["a-b"])
        self.assertTrue(comprobar(str(self.salida), str(self.viejo), ["a b"]))


    def test_comprobar_detecta_una_pagina_cambiada(self):
        _viejo(self.base, {3: self.png}, self.viejo)
        alterada = self._tmp / "alterada-base.pdf"
        _base(alterada)
        d = fitz.open(str(alterada))
        d[3].insert_text((54, 100), "Otra cosa", fontsize=11, fontfile=FUENTE)
        d.save(str(self._tmp / "alterada-base-guardada.pdf"))
        d.close()
        alterada_base = self._tmp / "alterada-base-guardada.pdf"
        salida_alterada = self._tmp / "salida-alterada.pdf"
        montar_interior(str(alterada_base), {3: str(self.png)}, str(salida_alterada), PARRAFOS)
        self.assertNotEqual(comprobar(str(salida_alterada), str(self.viejo), PARRAFOS), [])

    def test_creditos_que_no_caben(self):
        with self.assertRaisesRegex(ValueError, "no caben"):
            montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), ["línea"] * 60)
        self.assertFalse(os.path.exists(self.salida))

    def test_parrafo_largo_se_parte_y_el_vacio_deja_hueco(self):
        fuente = fitz.Font(fontfile=FUENTE)
        lineas = partir_lineas(["palabra " * 30, "", "fin"], fuente)
        self.assertGreater(len(lineas), 3)
        self.assertEqual(lineas[-2:], ["", "fin"])
        self.assertTrue(all(fuente.text_length(l, fontsize=9) <= 291 for l in lineas))

    def test_creditos_con_fuente_completa_conservan_caracteres(self):
        parrafos = ["Größe – «Ñandú» — ©"]
        montar_interior(str(self.base), {}, str(self.salida), parrafos)
        documento = fitz.open(str(self.salida))
        try:
            self.assertEqual(documento[1].get_text().strip(), parrafos[0])
        finally:
            documento.close()

    def test_comprobar_detecta_ilustracion_sustituida(self):
        _viejo(self.base, {3: self.png}, self.viejo)
        otra = self._tmp / "otra-ilustracion.png"
        pix = fitz.Pixmap(fitz.csGRAY, fitz.IRect(0, 0, 40, 60))
        pix.clear_with(200)
        pix.save(str(otra))
        montar_interior(str(self.base), {3: str(otra)}, str(self.salida), PARRAFOS)
        self.assertIn("cambió la imagen de la página 3", comprobar(
            str(self.salida), str(self.viejo), PARRAFOS
        ))

    def test_comprobar_detecta_rectangulo_en_la_ultima_pagina(self):
        _viejo(self.base, {3: self.png}, self.viejo)
        montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), PARRAFOS)
        alterada = self._tmp / "ultima-alterada.pdf"
        documento = fitz.open(str(self.salida))
        documento[-1].draw_rect(fitz.Rect(10, 10, 20, 20), color=(0, 0, 0), fill=(0, 0, 0))
        documento.save(str(alterada))
        documento.close()
        self.assertIn("la última página no está en blanco", comprobar(
            str(alterada), str(self.viejo), PARRAFOS
        ))

    def test_creditos_solo_numeros_no_son_folio(self):
        parrafos = ["9798149232673"]
        _viejo(self.base, {}, self.viejo)
        montar_interior(str(self.base), {}, str(self.salida), parrafos)
        self.assertEqual(comprobar(str(self.salida), str(self.viejo), parrafos), [])

    def test_no_sobrescribe(self):
        montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), PARRAFOS)
        Path(f"{self.salida}.tmp").write_bytes(b"temporal")
        with self.assertRaises(FileExistsError):
            montar_interior(str(self.base), {3: str(self.png)}, str(self.salida), PARRAFOS)
        self.assertFalse(Path(f"{self.salida}.tmp").exists())
