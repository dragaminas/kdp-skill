import json
import os
import tempfile
import unittest

from creditos_texto import cargar_creditos


class CargarCreditos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def _json(self, valor):
        ruta = os.path.join(self.tmp.name, "creditos.json")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(valor, f, ensure_ascii=False)
        return ruta

    def test_devuelve_los_parrafos_de_la_variante(self):
        ruta = self._json({"rompedor-impreso": ["© 2026 Eric Cordero", "", "ISBN: 9798149232673"]})
        self.assertEqual(cargar_creditos(ruta, "rompedor-impreso"),
                         ["© 2026 Eric Cordero", "", "ISBN: 9798149232673"])

    def test_variante_que_no_esta(self):
        ruta = self._json({"rompedor-impreso": ["a"]})
        with self.assertRaisesRegex(ValueError, "rompedor-ebook"):
            cargar_creditos(ruta, "rompedor-ebook")

    def test_hueco_sin_rellenar(self):
        for texto in ("Edita: [dirección]", "PENDIENTE de Eric", "TODO"):
            ruta = self._json({"v": ["© 2026", texto]})
            with self.assertRaisesRegex(ValueError, "hueco"):
                cargar_creditos(ruta, "v")
    def test_guion_blando_se_rechaza(self):
        ruta = self._json({"v": ["a\u00adb"]})
        with self.assertRaisesRegex(ValueError, "los créditos no pueden llevar guion blando"):
            cargar_creditos(ruta, "v")


    def test_no_es_lista_de_cadenas(self):
        for valor in ("texto", ["a", 3], []):
            with self.assertRaises(ValueError):
                cargar_creditos(self._json({"v": valor}), "v")

    def test_solo_lineas_en_blanco_o_blanco_en_los_extremos(self):
        for valor in (["", ""], ["", "a"], ["a", ""]):
            with self.assertRaises(ValueError):
                cargar_creditos(self._json({"v": valor}), "v")

    def test_parrafos_solo_con_espacios_son_vacios(self):
        for valor in (["   "], [" ", "a"], ["a", "  "]):
            with self.assertRaises(ValueError):
                cargar_creditos(self._json({"v": valor}), "v")
