import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from construir import construir


class ConstruirTests(unittest.TestCase):
    def _crear_libro(self):
        temporal = tempfile.TemporaryDirectory()
        base = Path(temporal.name)
        (base / "de").mkdir()
        (base / "imagenes").mkdir()
        (base / "fuente-es.json").write_text(
            json.dumps(
                {
                    "titulo_es": "El libro",
                    "autor": "Eric Cordero",
                    "bloques": [
                        {"id": "c01-000", "tipo": "capitulo", "texto": "I"},
                        {"id": "c01-001", "tipo": "parrafo", "texto": "Uno."},
                        {"id": "c01-002", "tipo": "parrafo", "texto": "Dos."},
                        {"id": "c01-003", "tipo": "parrafo", "texto": "Tres."},
                    ],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        (base / "de" / "c01.json").write_text(
            json.dumps(
                [
                    {"id": "c01-000", "de": "I"},
                    {"id": "c01-001", "de": "Eins."},
                    {"id": "c01-002", "de": "Zwei."},
                    {"id": "c01-003", "de": "Drei."},
                ],
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        (base / "glosario.json").write_text(
            json.dumps(
                [{"termino": "uno", "patron": "Uno", "ids": ["c01-001"], "de": "eins"}],
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return temporal, base

    def test_construye_sin_cubierta(self):
        temporal, base = self._crear_libro()
        try:
            resultado = construir(str(base), None)
            for nombre in (
                "bilingue.json",
                "bilingue.json.sha256",
                "Interior-bilingue-5.5x8.5.pdf",
                "Der-Blasenbrecher-bilingue.epub",
                "Der-Blasenbrecher-zum-Lesen.docx",
            ):
                self.assertTrue((base / nombre).is_file(), nombre)
            contenido = (base / "bilingue.json").read_bytes()
            self.assertGreaterEqual(resultado["paginas"], 2)
            self.assertEqual(resultado["sha256"], hashlib.sha256(contenido).hexdigest())
            self.assertEqual(
                (base / "bilingue.json.sha256").read_text(encoding="utf-8").strip(),
                resultado["sha256"],
            )
            self.assertEqual(resultado["bloques"], 4)
        finally:
            temporal.cleanup()

    def test_titulo_de(self):
        temporal, base = self._crear_libro()
        try:
            construir(str(base), None, titulo_de="Der Seifenblasenbrecher")
            libro = json.loads((base / "bilingue.json").read_text(encoding="utf-8"))
            self.assertEqual(libro["titulo_de"], "Der Seifenblasenbrecher")
        finally:
            temporal.cleanup()


if __name__ == "__main__":
    unittest.main()
