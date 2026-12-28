import os
import subprocess
import sys
import tempfile
import warnings
from unittest import mock
import unittest
import zipfile

import pymupdf

from entrega_dnb import (
    OBLIGATORIOS,
    comprobar_epub,
    comprobar_leeme,
    comprobar_pdf,
    preparar,
    sha256,
)


class EntregaDnb(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.carpeta = self.temporal.name
        self.destino = os.path.join(self.carpeta, "destino")

    def tearDown(self):
        self.temporal.cleanup()

    def _epub(self, nombre, extra=None, mimetype=b"application/epub+zip", comprimido=False):
        ruta = os.path.join(self.carpeta, nombre)
        extra = extra or {}
        with zipfile.ZipFile(ruta, "w") as z:
            metodo = zipfile.ZIP_DEFLATED if comprimido else zipfile.ZIP_STORED
            z.writestr("mimetype", mimetype, compress_type=metodo)
            z.writestr("META-INF/container.xml", b"<container/>")
            z.writestr("OEBPS/a.xhtml", b"<html/>")
            for entrada, contenido in extra.items():
                z.writestr(entrada, contenido)
        return ruta

    def _pdf(self, nombre, clave=None):
        ruta = os.path.join(self.carpeta, nombre)
        documento = pymupdf.open()
        try:
            documento.new_page()
            if clave:
                documento.save(
                    ruta,
                    encryption=pymupdf.PDF_ENCRYPT_AES_256,
                    user_pw=clave,
                    owner_pw=clave,
                )
            else:
                documento.save(ruta)
        finally:
            documento.close()
        return ruta

    def _leeme(self, texto=None):
        ruta = os.path.join(self.carpeta, "LEEME.md")
        if texto is None:
            texto = "\n".join(OBLIGATORIOS)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
        return ruta

    def test_epub_bueno(self):
        self.assertEqual(comprobar_epub(self._epub("a.epub")), [])

    def test_epub_con_proteccion(self):
        ruta = self._epub("a.epub", extra={"META-INF/encryption.xml": b"<e/>"})
        self.assertEqual(comprobar_epub(ruta), ["lleva protección (META-INF/encryption.xml)"])

    def test_epub_con_mimetype_malo(self):
        self.assertIn("mimetype incorrecto", comprobar_epub(self._epub("a.epub", mimetype=b"text/plain")))
        self.assertIn("mimetype incorrecto", comprobar_epub(self._epub("b.epub", comprimido=True)))
        ruta = os.path.join(self.carpeta, "c.epub")
        with zipfile.ZipFile(ruta, "w") as archivo:
            archivo.writestr("mimetype", b"text/plain", compress_type=zipfile.ZIP_STORED)
            archivo.writestr("META-INF/container.xml", b"<container/>")
            archivo.writestr("OEBPS/a.xhtml", b"<html/>")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                archivo.writestr("mimetype", b"application/epub+zip", compress_type=zipfile.ZIP_STORED)
        self.assertIn("mimetype incorrecto", comprobar_epub(ruta))

    def test_epub_que_no_es_zip(self):
        ruta = os.path.join(self.carpeta, "no.epub")
        with open(ruta, "wb") as f:
            f.write(b"hola")
        self.assertEqual(comprobar_epub(ruta), ["no es un EPUB (ZIP) válido"])

    def test_epub_demasiado_grande(self):
        fallos = comprobar_epub(self._epub("a.epub"), limite=10)
        self.assertEqual(len(fallos), 1)
        self.assertTrue(fallos[0].endswith("el formulario admite 10"))

    def test_pdf_bueno_con_clave_y_no_valido(self):
        self.assertEqual(comprobar_pdf(self._pdf("a.pdf")), [])
        self.assertIn("lleva contraseña o protección", comprobar_pdf(self._pdf("b.pdf", clave="x")))
        ruta = os.path.join(self.carpeta, "no.pdf")
        with open(ruta, "wb") as f:
            f.write(b"hola")
        self.assertEqual(comprobar_pdf(ruta), ["no es un PDF válido"])

    def test_leeme(self):
        self.assertEqual(comprobar_leeme(self._leeme()), [])
        sin_isbn = self._leeme("\n".join(o for o in OBLIGATORIOS if o != "9798149232673"))
        self.assertEqual(comprobar_leeme(sin_isbn), ["falta en el LEEME: 9798149232673"])
        con_hueco = self._leeme("\n".join(OBLIGATORIOS) + "\nTeléfono: PENDIENTE\n")
        self.assertEqual(comprobar_leeme(con_hueco), ["hueco sin rellenar: PENDIENTE"])

    def test_preparar_copia_y_comprueba(self):
        epub, pdf = self._epub("origen.epub"), self._pdf("origen.pdf")
        destino = self.destino
        os.makedirs(destino)
        notas = os.path.join(destino, "notas.txt")
        with open(notas, "wb") as f:
            f.write(b"mias")
        bien, texto = preparar({"libro.epub": epub, "interior.pdf": pdf}, self._leeme(), destino, ahora="2026-12-28T17:30:00Z")
        self.assertTrue(bien)
        self.assertEqual(sha256(os.path.join(destino, "libro.epub")), sha256(epub))
        self.assertTrue(texto.startswith("FECHA: 2026-12-28T17:30:00Z\n"))
        self.assertIn("libro.epub: sha256=" + sha256(epub) + " origen=" + epub + " igual=SI", texto)
        self.assertTrue(texto.endswith("RESULTADO: OK\n"))
        self.assertTrue(os.path.isfile(os.path.join(destino, "comprobacion.txt")))
        with open(os.path.join(destino, "LEEME.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "\n".join(OBLIGATORIOS))
        with open(notas, "rb") as f:
            self.assertEqual(f.read(), b"mias")
        _, texto_sin_fecha = preparar({}, self._leeme(), os.path.join(self.carpeta, "sin-fecha"), ahora="")
        self.assertTrue(texto_sin_fecha.startswith("FECHA: \n"))

    def test_preparar_con_fallos(self):
        destino = self.destino
        bien, texto = preparar({"libro.epub": "no-existe.epub", "D:fuera.pdf": self._pdf("o2.pdf"), "../fuera.pdf": self._pdf("o.pdf"), "nota.txt": self._leeme()}, self._leeme(), destino)
        self.assertFalse(bien)
        self.assertIn("FALLO libro.epub: no existe el origen", texto)
        self.assertIn("FALLO D:fuera.pdf: nombre no válido", texto)
        self.assertIn("FALLO ../fuera.pdf: nombre no válido", texto)
        self.assertIn("FALLO nota.txt: tipo de fichero no previsto", texto)
        self.assertTrue(texto.endswith("RESULTADO: FALLO\n"))
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(destino), "fuera.pdf")))

    def test_preparar_no_deja_un_ok_antiguo(self):
        epub = self._epub("origen.epub")
        leeme = self._leeme()
        bien, _ = preparar({"libro.epub": epub}, leeme, self.destino, ahora="2026-12-28T17:30:00Z")
        self.assertTrue(bien)

        with mock.patch("entrega_dnb.comprobar_epub", side_effect=RuntimeError("x")):
            bien, texto = preparar({"libro.epub": epub}, leeme, self.destino, ahora="2026-12-28T17:31:00Z")

        self.assertFalse(bien)
        self.assertIn("FALLO libro.epub: error al comprobar (RuntimeError)", texto)
        with open(os.path.join(self.destino, "comprobacion.txt"), encoding="utf-8") as archivo:
            self.assertTrue(archivo.read().endswith("RESULTADO: FALLO\n"))

    def test_cli(self):
        epub = self._epub("origen.epub")
        leeme = self._leeme()
        destino = os.path.join(self.carpeta, "cli-destino")
        resultado = subprocess.run(
            [sys.executable, "entrega_dnb.py", destino, leeme, "libro.epub=" + epub],
            cwd=os.path.dirname(__file__),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )
        self.assertEqual(resultado.returncode, 0)
        self.assertIn("RESULTADO: OK", resultado.stdout)

        resultado = subprocess.run(
            [sys.executable, "entrega_dnb.py", destino, leeme, "libro.epub=no-existe.epub"],
            cwd=os.path.dirname(__file__),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )
        self.assertEqual(resultado.returncode, 1)
        resultado = subprocess.run(
            [sys.executable, "entrega_dnb.py", destino, leeme],
            cwd=os.path.dirname(__file__),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )
        self.assertEqual(resultado.returncode, 1)
        destino_repetido = os.path.join(self.carpeta, "cli-destino-repetido")
        resultado = subprocess.run(
            [
                sys.executable,
                "entrega_dnb.py",
                destino_repetido,
                leeme,
                "libro.epub=" + epub,
                "libro.epub=" + epub,
            ],
            cwd=os.path.dirname(__file__),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("FALLO libro.epub: nombre repetido", resultado.stdout)
        self.assertFalse(os.path.exists(destino_repetido))


if __name__ == "__main__":
    unittest.main()
