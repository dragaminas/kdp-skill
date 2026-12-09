import tempfile
import unittest
from pathlib import Path

from docx import Document

from docx_lectura import generar_docx


class DocxLecturaTests(unittest.TestCase):
    def setUp(self):
        self.libro = {
            "titulo_es": "El rompedor de burbujas",
            "titulo_de": "Der Blasenbrecher",
            "autor": "Eric Cordero",
            "bloques": [
                {"id": "c00-001", "tipo": "titulo", "es": "TÍTULO", "de": "TITEL"},
                {"id": "c01-000", "tipo": "capitulo", "es": "I", "de": "I"},
                {"id": "c01-001", "tipo": "parrafo", "es": "Hola.", "de": "Hallo."},
                {"id": "c01-002", "tipo": "imagen", "src": "dibujo.png", "alt": "Dibujo"},
            ],
            "glosario": [],
        }

    def _generar_y_abrir(self, libro=None):
        with tempfile.TemporaryDirectory() as temporal:
            salida = Path(temporal) / "lectura.docx"
            filas = generar_docx(libro or self.libro, str(salida))
            documento = Document(str(salida))
            return filas, documento

    def test_una_fila_por_parrafo(self):
        filas, documento = self._generar_y_abrir()

        self.assertEqual(filas, 3)
        self.assertEqual(len(documento.tables), 1)
        tabla = documento.tables[0]
        self.assertEqual(len(tabla.rows), 4)
        filas_por_id = {fila.cells[0].text: fila for fila in tabla.rows[1:]}
        self.assertEqual(set(filas_por_id), {"c00-001", "c01-000", "c01-001"})
        self.assertEqual(filas_por_id["c01-001"].cells[2].text, "Hallo.")

    def test_marca_como_grado(self):
        libro = {
            **self.libro,
            "bloques": [
                {"id": "c01-001", "tipo": "parrafo", "es": "botella{{g:1}}", "de": "Flasche"},
            ],
        }
        filas, documento = self._generar_y_abrir(libro)

        self.assertEqual(filas, 1)
        textos = [celda.text for fila in documento.tables[0].rows for celda in fila.cells]
        self.assertTrue(any("°" in texto for texto in textos))
        self.assertTrue(all("{{g:" not in texto for texto in textos))


if __name__ == "__main__":
    unittest.main()
