import unittest

from combinar import ErrorAlineacion, combinar


class CombinarTests(unittest.TestCase):
    def setUp(self):
        self.fuente = {
            "bloques": [
                {"id": "c01-000", "tipo": "capitulo", "texto": "I"},
                {"id": "c01-001", "tipo": "parrafo", "texto": "Hola."},
                {"id": "c01-002", "tipo": "imagen", "src": "dibujo.png", "alt": "Dibujo"},
            ]
        }

    def test_une_por_id(self):
        libro = combinar(
            self.fuente,
            [{"id": "c01-000", "de": "I"}, {"id": "c01-001", "de": "Hallo."}],
            [],
            "Der Blasenbrecher",
            "Eric Cordero",
        )

        self.assertEqual(
            libro["bloques"][1],
            {"id": "c01-001", "tipo": "parrafo", "es": "Hola.", "de": "Hallo."},
        )
        self.assertEqual(
            libro["bloques"][2],
            {"id": "c01-002", "tipo": "imagen", "src": "dibujo.png", "alt": "Dibujo"},
        )

    def test_falta_id(self):
        with self.assertRaisesRegex(ErrorAlineacion, "c01-001"):
            combinar(
                self.fuente,
                [{"id": "c01-000", "de": "I"}],
                [],
                "Der Blasenbrecher",
                "Eric Cordero",
            )

    def test_sobra_id(self):
        with self.assertRaisesRegex(ErrorAlineacion, "c09-999"):
            combinar(
                self.fuente,
                [
                    {"id": "c01-000", "de": "I"},
                    {"id": "c01-001", "de": "Hallo."},
                    {"id": "c09-999", "de": "Zu viel."},
                ],
                [],
                "Der Blasenbrecher",
                "Eric Cordero",
            )

    def test_de_vacio(self):
        with self.assertRaisesRegex(ErrorAlineacion, "c01-001"):
            combinar(
                self.fuente,
                [{"id": "c01-000", "de": "I"}, {"id": "c01-001", "de": "  "}],
                [],
                "Der Blasenbrecher",
                "Eric Cordero",
            )

    def test_marca_primera_por_capitulo(self):
        fuente = {
            "bloques": [
                {"id": "c01-001", "tipo": "parrafo", "texto": "Pidió botella. Otra botella."},
                {"id": "c01-003", "tipo": "parrafo", "texto": "sin"},
                {"id": "c02-000", "tipo": "capitulo", "texto": "II"},
                {"id": "c02-001", "tipo": "parrafo", "texto": "Las botellas"},
            ]
        }
        traducciones = [
            {"id": "c01-001", "de": "Er bat um eine Flasche. Eine weitere Flasche."},
            {"id": "c01-003", "de": "ohne"},
            {"id": "c02-000", "de": "II"},
            {"id": "c02-001", "de": "Die Flaschen"},
        ]
        libro = combinar(
            fuente,
            traducciones,
            [{
                "termino": "botella",
                "patron": "botellas?",
                "ids": ["c01-001", "c01-003", "c02-001"],
                "de": "X",
            }],
            "Der Blasenbrecher",
            "Eric Cordero",
        )

        self.assertEqual(libro["bloques"][0]["es"], "Pidió botella{{g:1}}. Otra botella.")
        self.assertEqual(libro["bloques"][1]["es"], "sin")
        self.assertEqual(libro["bloques"][3]["es"], "Las botellas{{g:1}}")

    def test_glosario_ordenado_y_numerado(self):
        libro = combinar(
            self.fuente,
            [{"id": "c01-000", "de": "I"}, {"id": "c01-001", "de": "Hallo."}],
            [
                {"termino": "primero", "patron": "Hola", "ids": ["c01-001"], "de": "erstens"},
                {"termino": "segundo", "patron": "I", "ids": ["c01-000"], "de": "zweitens"},
            ],
            "Der Blasenbrecher",
            "Eric Cordero",
        )

        self.assertEqual(
            libro["glosario"],
            [
                {"n": 1, "termino": "primero", "de": "erstens"},
                {"n": 2, "termino": "segundo", "de": "zweitens"},
            ],
        )
        self.assertNotIn("patron", libro["glosario"][0])
        self.assertNotIn("ids", libro["glosario"][0])


if __name__ == "__main__":
    unittest.main()
