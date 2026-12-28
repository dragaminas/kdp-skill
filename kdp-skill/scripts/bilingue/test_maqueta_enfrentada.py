import os
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import Fit
from reportlab.pdfgen import canvas

from comprobar_enfrentada import comprobar
from maqueta_enfrentada import maquetar


def _png_10x10() -> bytes:
    fila = b"\x00" + (b"\xff\xff\xff\xff" * 10)
    datos = zlib.compress(fila * 10)

    def bloque(tipo: bytes, contenido: bytes) -> bytes:
        return (struct.pack(">I", len(contenido)) + tipo + contenido +
                struct.pack(">I", zlib.crc32(tipo + contenido) & 0xffffffff))

    return (b"\x89PNG\r\n\x1a\n" +
            bloque(b"IHDR", struct.pack(">IIBBBBB", 10, 10, 8, 6, 0, 0, 0)) +
            bloque(b"IDAT", datos) + bloque(b"IEND", b""))


PNG_10X10 = _png_10x10()


def libro_sintetico():
    bloques = [
        {"id": "c00-001", "tipo": "titulo", "es": "EL ROMPEDOR DE BURBUJAS",
         "de": "DER BLASENBRECHER"},
        {"id": "c01-000", "tipo": "capitulo", "es": "I", "de": "I"},
    ]
    for n in range(1, 61):
        bloques.append({
            "id": f"c01-{n:03d}",
            "tipo": "parrafo",
            "es": f"Párrafo breve {n}. A & B <c>.",
            "de": f"Kurzer Absatz {n}. A & B <c>.",
        })
    bloques.append({
        "id": "c01-061",
        "tipo": "parrafo",
        "es": " ".join(["palabra"] * 900),
        "de": " ".join(["Wort"] * 1100),
    })
    bloques.append({
        "id": "c01-062",
        "tipo": "parrafo",
        "es": "Pidió botella{{g:1}} junto a la ventana.",
        "de": "Er bat um eine Flasche am Fenster.",
    })
    bloques.append({
        "id": "c01-063",
        "tipo": "imagen",
        "src": "ilustracion.png",
        "alt": "El sillón junto a la ventana",
    })
    bloques.extend([
        {"id": "c02-000", "tipo": "capitulo", "es": "II", "de": "II"},
        {"id": "c02-001", "tipo": "parrafo", "es": "Segundo capítulo.",
         "de": "Zweites Kapitel."},
    ])
    return {
        "titulo_es": "El rompedor de burbujas",
        "titulo_de": "Der Blasenbrecher",
        "autor": "Eric Cordero",
        "bloques": bloques,
        "glosario": [{"n": 1, "termino": "botella", "de": "Flasche"}],
    }


class MaquetaEnfrentadaTests(unittest.TestCase):
    def test_pdf_enfrentado_sin_errores(self):
        with tempfile.TemporaryDirectory() as tmp:
            imagen = Path(tmp) / "ilustracion.png"
            imagen.write_bytes(PNG_10X10)
            pdf = Path(tmp) / "interior.pdf"

            resultado = maquetar(libro_sintetico(), tmp, str(pdf))

            self.assertGreater(resultado["paginas"], 4)
            self.assertEqual(comprobar(str(pdf)), [])

    def test_parrafo_largo_partido(self):
        with tempfile.TemporaryDirectory() as tmp:
            imagen = Path(tmp) / "ilustracion.png"
            imagen.write_bytes(PNG_10X10)
            pdf = Path(tmp) / "interior.pdf"
            maquetar(libro_sintetico(), tmp, str(pdf))

            destinos = PdfReader(str(pdf)).named_destinations

            self.assertIn("c01-061-es-1", destinos)
            self.assertIn("c01-061-de-1", destinos)

    def test_capitulo_en_pareja_nueva(self):
        with tempfile.TemporaryDirectory() as tmp:
            imagen = Path(tmp) / "ilustracion.png"
            imagen.write_bytes(PNG_10X10)
            pdf = Path(tmp) / "interior.pdf"
            maquetar(libro_sintetico(), tmp, str(pdf))
            reader = PdfReader(str(pdf))
            destinos = reader.named_destinations

            destino = destinos["c02-000-es-0"]
            pagina = reader.get_destination_page_number(destino) + 1
            self.assertEqual(pagina % 2, 0)

            destinos_de_pagina = []
            for nombre, otro in destinos.items():
                if reader.get_destination_page_number(otro) + 1 == pagina:
                    destinos_de_pagina.append((otro.top, nombre))
            destinos_de_pagina.sort(reverse=True)
            self.assertEqual(destinos_de_pagina[0][1], "c02-000-es-0")

    def test_comprobar_detecta_desalineado(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "desalineado.pdf"
            salida = canvas.Canvas(str(pdf), pagesize=(396, 612))
            salida.drawString(1, 1, "1")
            salida.showPage()
            salida.bookmarkHorizontalAbsolute("x-es-0", 400)
            salida.drawString(1, 1, "2")
            salida.showPage()
            salida.bookmarkHorizontalAbsolute("x-de-0", 300)
            salida.drawString(1, 1, "3")
            salida.save()

            escritor = PdfWriter(clone_from=str(pdf))
            escritor.add_named_destination("x-es-0", 1, Fit.xyz(left=0, top=400, zoom=0))
            escritor.add_named_destination("x-de-0", 2, Fit.xyz(left=0, top=300, zoom=0))
            temporal = Path(tmp) / "con-destinos.pdf"
            escritor.write(str(temporal))
            os.replace(temporal, pdf)

            errores = comprobar(str(pdf))

            self.assertEqual(len(errores), 1)
            self.assertIn("x-es-0", errores[0])

    def test_glosario_con_todas_las_entradas(self):
        libro = libro_sintetico()
        libro["glosario"] = [{"n": i, "termino": f"termino{i}", "de": "Erklärung " * 30} for i in range(1, 41)]
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "ilustracion.png").write_bytes(PNG_10X10)
            pdf = Path(tmp) / "interior.pdf"
            maquetar(libro, tmp, str(pdf))
            with open(pdf, "rb") as f:
                texto = "".join(p.extract_text() for p in PdfReader(f).pages)
        self.assertEqual(texto.count("Glossar"), 1)
        for i in (1, 20, 40):
            self.assertIn(f"termino{i}", texto)

    def test_fuentes_incrustadas(self):
        with tempfile.TemporaryDirectory() as tmp:
            imagen = Path(tmp) / "ilustracion.png"
            imagen.write_bytes(PNG_10X10)
            pdf = Path(tmp) / "interior.pdf"
            maquetar(libro_sintetico(), tmp, str(pdf))
            reader = PdfReader(str(pdf))

            fuentes = []
            for pagina in reader.pages:
                recursos = pagina.get("/Resources")
                if not recursos or "/Font" not in recursos:
                    continue
                for fuente in recursos["/Font"].values():
                    fuentes.append(fuente.get_object())

            self.assertTrue(fuentes)
            descriptores = []
            for fuente in fuentes:
                if "/FontDescriptor" in fuente:
                    descriptores.append(fuente["/FontDescriptor"].get_object())
                for descendiente in fuente.get("/DescendantFonts", []):
                    descendiente = descendiente.get_object()
                    if "/FontDescriptor" in descendiente:
                        descriptores.append(descendiente["/FontDescriptor"].get_object())

            self.assertTrue(descriptores)
            for descriptor in descriptores:
                self.assertIn("/FontFile2", descriptor)


    def test_creditos_del_libro_van_en_la_pagina_2_sin_cambiar_el_total(self):
        with tempfile.TemporaryDirectory() as tmp:
            imagen = Path(tmp) / "ilustracion.png"
            imagen.write_bytes(PNG_10X10)
            salida_a = Path(tmp) / "sin-creditos.pdf"
            salida_b = Path(tmp) / "con-creditos.pdf"
            libro = libro_sintetico()
            sin = maquetar(libro, tmp, str(salida_a))["paginas"]
            libro["creditos"] = [
                "© 2026 Eric Cordero",
                "Todos los derechos reservados.",
                "",
                "Alle Rechte vorbehalten.",
            ]
            con = maquetar(libro, tmp, str(salida_b))["paginas"]
            self.assertEqual(sin, con)
            texto = PdfReader(str(salida_b)).pages[1].extract_text()
            self.assertIn("Alle Rechte vorbehalten.", texto)
            self.assertNotIn("Traducción al alemán", texto)

    def test_creditos_con_direccion_en_dos_idiomas_caben(self):
        creditos = [
            "El rompedor de burbujas / Der Blasenbrecher",
            "Edición bilingüe español–alemán · Zweisprachige Ausgabe Spanisch–Deutsch",
            "",
            "© 2026 Eric Cordero, por el texto y las ilustraciones",
            "Traducción al alemán: Eric Cordero con ayuda de inteligencia artificial; revisada por un lector nativo",
            "Todos los derechos reservados. Queda prohibida, salvo excepción prevista en la ley, cualquier forma de reproducción, distribución, comunicación pública o transformación de esta obra sin contar con la autorización escrita del titular de los derechos.",
            "Primera edición: 2026",
            "Edición del autor: Eric Cordero Hernandez, c/o Autorenglück #41443, Albert-Einstein-Str. 47, 02977 Hoyerswerda, Alemania",
            "Contacto: hola@eulernest.com",
            "Impresión bajo demanda: Amazon",
            "",
            "© 2026 Eric Cordero, Text und Illustrationen",
            "Übersetzung ins Deutsche: Eric Cordero mit Unterstützung künstlicher Intelligenz; von einem Muttersprachler durchgesehen",
            "Alle Rechte vorbehalten. Dieses Werk darf ohne schriftliche Zustimmung des Rechteinhabers weder ganz noch in Teilen vervielfältigt, verbreitet, öffentlich zugänglich gemacht oder bearbeitet werden, soweit das Gesetz es nicht ausdrücklich erlaubt.",
            "1. Auflage 2026",
            "Selbstverlag: Eric Cordero Hernandez, c/o Autorenglück #41443, Albert-Einstein-Str. 47, 02977 Hoyerswerda, Deutschland",
            "Kontakt: hola@eulernest.com",
            "Druck: Print-on-Demand durch Amazon",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            imagen = Path(tmp) / "ilustracion.png"
            imagen.write_bytes(PNG_10X10)
            salida = Path(tmp) / "con-creditos.pdf"
            libro = libro_sintetico()
            libro["creditos"] = creditos
            maquetar(libro, tmp, str(salida))
            texto = PdfReader(str(salida)).pages[1].extract_text()
        self.assertIn("Hoyerswerda", texto)
        self.assertIn("Todos los derechos reservados", texto)
        self.assertIn("Alle Rechte vorbehalten", texto)

    def test_creditos_que_no_caben(self):
        with tempfile.TemporaryDirectory() as tmp:
            imagen = Path(tmp) / "ilustracion.png"
            imagen.write_bytes(PNG_10X10)
            salida = Path(tmp) / "con-creditos.pdf"
            libro = libro_sintetico()
            libro["creditos"] = ["línea"] * 80
            with self.assertRaisesRegex(ValueError, "no caben"):
                maquetar(libro, tmp, str(salida))


    def test_creditos_vacios_que_no_caben(self):
        with tempfile.TemporaryDirectory() as tmp:
            imagen = Path(tmp) / "ilustracion.png"
            imagen.write_bytes(PNG_10X10)
            salida = Path(tmp) / "con-creditos-vacios.pdf"
            libro = libro_sintetico()
            libro["creditos"] = [""] * 51
            with self.assertRaisesRegex(ValueError, "no caben"):
                maquetar(libro, tmp, str(salida))

if __name__ == "__main__":
    unittest.main()
