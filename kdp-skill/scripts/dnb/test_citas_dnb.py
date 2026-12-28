import json
import os
import subprocess
import sys
import tempfile
import unittest

from citas_dnb import (
    cargar_citas,
    citas_del_documento,
    comprobar_citas,
    comprobar_documento,
    normalizar,
)


CITA = "Wir sammeln sie in der Regel in digitaler Form als Netzpublikation, bei höheren Auflagen, ab 25 Stück"
FUENTE = "Titel\nWir sammeln sie in der Regel in digitaler Form\nals Netz­publikation, bei höheren Auflagen, ab 25 Stück, wird\n"


class CitasDnb(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.carpeta = self.temporal.name

    def tearDown(self):
        self.temporal.cleanup()

    def _fuentes(self, fuentes):
        carpeta = tempfile.mkdtemp(dir=self.carpeta, prefix="fuentes-")
        for nombre, texto in fuentes.items():
            with open(os.path.join(carpeta, nombre), "w", encoding="utf-8") as f:
                f.write(texto)
        return carpeta

    def _cita(self, **cambios):
        cita = {"id": "bod", "fichero": "a.txt", "url": "https://www.dnb.de/x", "cita": CITA}
        cita.update(cambios)
        return cita

    def _json(self, valor):
        ruta = os.path.join(self.carpeta, "citas.json")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(valor, f, ensure_ascii=False)
        return ruta

    def _md(self, texto):
        ruta = os.path.join(self.carpeta, "LEEME.md")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
        return ruta

    def test_normalizar(self):
        self.assertEqual(normalizar("  un­kör­per­lich e\n\n Medien  werke "), "unkörperlich e Medien werke")

    def test_cita_literal_aunque_cambien_saltos_y_guiones_blandos(self):
        self.assertEqual(comprobar_citas([self._cita()], self._fuentes({"a.txt": FUENTE})), [])

    def test_cita_con_una_palabra_cambiada(self):
        cita = self._cita(cita=CITA.replace("25", "20"))
        self.assertEqual(comprobar_citas([cita], self._fuentes({"a.txt": FUENTE})), ["bod: la cita no está literal en a.txt"])

    def test_falta_la_fuente(self):
        self.assertEqual(comprobar_citas([self._cita(fichero="b.txt")], self._fuentes({"a.txt": FUENTE})), ["bod: falta la fuente b.txt"])

    def test_fuente_fuera_de_la_carpeta(self):
        for nombre in ("../a.txt", "sub/a.txt", "sub\\a.txt", "D:a.txt"):
            self.assertEqual(comprobar_citas([self._cita(fichero=nombre)], self._fuentes({"a.txt": FUENTE})), ["bod: nombre de fuente no válido"])

    def test_cargar_citas(self):
        self.assertEqual(cargar_citas(self._json([self._cita()])), [self._cita()])
        for malo in ({"id": "x"}, [self._cita(cita="")], [self._cita(cita=" ­ ")], [self._cita(), self._cita()], [{"id": "x", "fichero": "a.txt", "url": "u"}]):
            with self.assertRaises(ValueError):
                cargar_citas(self._json(malo))

    def test_documento_con_cita_sin_fuente(self):
        md = self._md("# T\n\n> **C1** «" + CITA + "» ([fuente](https://www.dnb.de/x))\n\n> «Esto no lo dice la biblioteca.»\n")
        self.assertEqual(citas_del_documento(md), [CITA, "Esto no lo dice la biblioteca."])
        fallos = comprobar_documento([self._cita()], md)
        self.assertEqual(len(fallos), 1)
        self.assertIn("cita sin fuente: Esto no lo dice la biblioteca.", fallos[0])

    def test_documento_sin_citas(self):
        md = self._md("# T\n\nSin citas.\n")
        self.assertEqual(comprobar_documento([self._cita()], md), [os.path.basename(md) + ": no tiene ninguna cita"])

    def test_cli(self):
        json_ruta = self._json([self._cita()])
        fuentes = self._fuentes({"a.txt": FUENTE})
        md = self._md("> **C1** «" + CITA + "» ([fuente](https://www.dnb.de/x))\n")
        resultado = subprocess.run([sys.executable, "citas_dnb.py", json_ruta, fuentes, md], cwd=os.path.dirname(__file__), capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(resultado.returncode, 0)
        self.assertTrue(resultado.stdout.startswith("OK citas_dnb: 1 citas literales, 1 citas en documentos"))

        json_malo = self._json([self._cita(cita=CITA.replace("25", "20"))])
        resultado = subprocess.run([sys.executable, "citas_dnb.py", json_malo, fuentes, md], cwd=os.path.dirname(__file__), capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("bod: la cita no está literal en a.txt", resultado.stdout)



if __name__ == "__main__":
    unittest.main()
