import unittest

from aplicar_revision import aplicar, leer_correcciones

INFORME = 'texto\n```json\n[{"id": "c01-001", "gravedad": "P1", "motivo": "m", "de_nuevo": "Neu."}]\n```\nresumen'


class AplicarRevision(unittest.TestCase):
    def test_lee_bloque_json(self):
        self.assertEqual(leer_correcciones(INFORME)[0]["id"], "c01-001")

    def test_aplica_y_registra(self):
        t = {"c01.json": [{"id": "c01-001", "de": "Alt."}]}
        reg = aplicar(t, leer_correcciones(INFORME))
        self.assertEqual(t["c01.json"][0]["de"], "Neu.")
        self.assertEqual(reg[0]["antes"], "Alt.")

    def test_id_desconocido(self):
        with self.assertRaises(KeyError):
            aplicar({"c01.json": []}, leer_correcciones(INFORME))


if __name__ == "__main__":
    unittest.main()
