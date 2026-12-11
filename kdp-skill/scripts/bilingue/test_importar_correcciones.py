import contextlib
from copy import deepcopy
import io
import json
import tempfile
import unittest
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement

import aplicar_revision
import docx_lectura
from importar_correcciones import diferencias, leer_docx, main


class ImportarCorreccionesTests(unittest.TestCase):
    def setUp(self):
        self.libro = {
            "titulo_es": "El libro",
            "titulo_de": "Das Buch",
            "autor": "Eric Cordero",
            "bloques": [
                {"id": "c01-001", "tipo": "parrafo", "es": "Uno.", "de": "Eins."},
                {"id": "c01-002", "tipo": "parrafo", "es": "Dos.", "de": "Zwei."},
                {"id": "c01-003", "tipo": "parrafo", "es": "Tres.", "de": "Drei."},
            ],
            "glosario": [],
        }

    def _crear_docx(self, modificar=None):
        temporal = tempfile.TemporaryDirectory()
        ruta = Path(temporal.name) / "lectura.docx"
        docx_lectura.generar_docx(self.libro, str(ruta))
        documento = Document(str(ruta))
        if modificar is not None:
            modificar(documento)
            documento.save(ruta)
        return temporal, ruta

    def test_sin_cambios(self):
        temporal, ruta = self._crear_docx()
        try:
            corregido, comentarios = leer_docx(str(ruta))
            self.assertEqual(diferencias(self.libro, corregido), [])
            self.assertEqual(comentarios, [])
        finally:
            temporal.cleanup()

    def test_texto_editado(self):
        def editar(documento):
            documento.tables[0].rows[2].cells[2].text = "Neu."

        temporal, ruta = self._crear_docx(editar)
        try:
            corregido, _ = leer_docx(str(ruta))
            self.assertEqual(
                diferencias(self.libro, corregido),
                [{
                    "id": "c01-002",
                    "gravedad": "nativo",
                    "motivo": "corrección del lector nativo",
                    "de_nuevo": "Neu.",
                }],
            )
        finally:
            temporal.cleanup()

    def test_cambios_controlados(self):
        def editar(documento):
            parrafo = documento.tables[0].rows[1].cells[2].paragraphs[0]._p
            borrado = OxmlElement("w:del")
            run_borrado = OxmlElement("w:r")
            texto_borrado = OxmlElement("w:delText")
            texto_borrado.text = " alt"
            run_borrado.append(texto_borrado)
            borrado.append(run_borrado)
            insertado = OxmlElement("w:ins")
            run_insertado = OxmlElement("w:r")
            texto_insertado = OxmlElement("w:t")
            texto_insertado.text = " neu"
            run_insertado.append(texto_insertado)
            insertado.append(run_insertado)
            parrafo.append(borrado)
            parrafo.append(insertado)

        temporal, ruta = self._crear_docx(editar)
        try:
            corregido, _ = leer_docx(str(ruta))
            self.assertTrue(corregido["c01-001"].endswith(" neu"))
            self.assertNotIn("alt", corregido["c01-001"])
        finally:
            temporal.cleanup()

    def test_separadores_word_se_convierten_en_espacios(self):
        def editar(documento):
            parrafo = documento.tables[0].rows[1].cells[2].paragraphs[0]
            parrafo.text = "Hallo"
            run = parrafo.runs[0]._r
            for etiqueta, texto in (
                ("tab", "Welt"),
                ("br", "Ende"),
                ("cr", "Schluss"),
            ):
                run.append(OxmlElement(f"w:{etiqueta}"))
                nodo_texto = OxmlElement("w:t")
                nodo_texto.text = texto
                run.append(nodo_texto)
            run.append(OxmlElement("w:noBreakHyphen"))
            nodo_texto = OxmlElement("w:t")
            nodo_texto.text = "Test"
            run.append(nodo_texto)

        temporal, ruta = self._crear_docx(editar)
        try:
            corregido, _ = leer_docx(str(ruta))
            self.assertEqual(
                corregido["c01-001"],
                "Hallo Welt Ende Schluss-Test",
            )
        finally:
            temporal.cleanup()

    def test_id_duplicado_rechazado(self):
        def duplicar(documento):
            tabla = documento.tables[0]
            tabla._tbl.append(deepcopy(tabla.rows[1]._tr))

        temporal, ruta = self._crear_docx(duplicar)
        try:
            with self.assertRaisesRegex(ValueError, "c01-001"):
                leer_docx(str(ruta))
        finally:
            temporal.cleanup()

    def test_fila_borrada_controlada(self):
        def borrar(documento):
            fila = documento.tables[0].rows[2]._tr
            trpr = fila.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}trPr")
            if trpr is None:
                trpr = OxmlElement("w:trPr")
                fila.insert(0, trpr)
            trpr.append(OxmlElement("w:del"))

        temporal, ruta = self._crear_docx(borrar)
        try:
            corregido, _ = leer_docx(str(ruta))
            with self.assertRaisesRegex(ValueError, "c01-002"):
                diferencias(self.libro, corregido)
        finally:
            temporal.cleanup()

    def test_celda_deutsch_vacia_rechazada(self):
        def vaciar(documento):
            documento.tables[0].rows[1].cells[2].text = ""

        temporal, ruta = self._crear_docx(vaciar)
        try:
            corregido, _ = leer_docx(str(ruta))
            with self.assertRaisesRegex(ValueError, "c01-001"):
                diferencias(self.libro, corregido)
        finally:
            temporal.cleanup()

    def test_comentario(self):
        def comentar(documento):
            fila = documento.tables[0].rows[3]
            documento.add_comment(
                fila.cells[2].paragraphs[0].runs,
                text="Besser: Eimer",
                author="Lektor",
            )

        temporal, ruta = self._crear_docx(comentar)
        try:
            _, comentarios = leer_docx(str(ruta))
            self.assertEqual(
                comentarios,
                [{"id": "c01-003", "autor": "Lektor", "texto": "Besser: Eimer"}],
            )
        finally:
            temporal.cleanup()

    def test_fila_borrada(self):
        def borrar(documento):
            tabla = documento.tables[0]
            tabla._tbl.remove(tabla.rows[2]._tr)

        temporal, ruta = self._crear_docx(borrar)
        try:
            corregido, _ = leer_docx(str(ruta))
            with self.assertRaisesRegex(ValueError, "c01-002"):
                diferencias(self.libro, corregido)
        finally:
            temporal.cleanup()

    def test_cli_formato_aplicar_revision(self):
        def editar(documento):
            documento.tables[0].rows[2].cells[2].text = "Neu."

        temporal, ruta = self._crear_docx(editar)
        try:
            bilingue = Path(temporal.name) / "bilingue.json"
            salida = Path(temporal.name) / "informe.md"
            bilingue.write_text(json.dumps(self.libro, ensure_ascii=False), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                main(["importar_correcciones.py", str(bilingue), str(ruta), str(salida)])
            correcciones = aplicar_revision.leer_correcciones(salida.read_text(encoding="utf-8"))
            self.assertEqual(
                correcciones,
                [{
                    "id": "c01-002",
                    "gravedad": "nativo",
                    "motivo": "corrección del lector nativo",
                    "de_nuevo": "Neu.",
                }],
            )
        finally:
            temporal.cleanup()


if __name__ == "__main__":
    unittest.main()
