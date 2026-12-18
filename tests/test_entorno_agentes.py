"""Demostración de kdp-skill#13: el entorno de los agentes dice cómo comprobar un correo sin leer Gmail."""
import pathlib
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
NOTA = RAIZ / "docs/entorno-agentes.md"


class EntornoAgentes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = NOTA.read_text(encoding="utf-8")

    def test_dice_que_no_hay_lectura_de_gmail_y_por_que(self):
        self.assertIn("no pueden leer el Gmail de Eric", self.t)
        self.assertIn("2026-12-02", self.t)
        for herramienta in ("search_threads", "get_thread", "list_drafts"):
            self.assertIn(herramienta, self.t)

    def test_da_el_camino_sin_lectura(self):
        self.assertIn("create_draft", self.t)
        self.assertIn("único botón «Hecho»", self.t)
        self.assertIn("respuesta de Eric en la sala", self.t)

    def test_cubre_el_ticket_4(self):
        self.assertIn("kdp-skill#4", self.t)
        self.assertIn("El Club de los Libros", self.t)


if __name__ == "__main__":
    unittest.main()
