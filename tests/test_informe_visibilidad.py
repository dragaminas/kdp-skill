"""Demostraciones automáticas de las historias 1-6 de kdp-skill#1 sobre el informe."""
import json
import pathlib
import re
import unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
INFORME = RAIZ / "docs/investigacion/visibilidad-libro.md"


def seccion(texto, numero):
    m = re.search(rf"^## {numero}\. .*?(?=^## |\Z)", texto, re.M | re.S)
    assert m, f"falta la sección {numero}"
    return m.group(0)


class InformeVisibilidad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = INFORME.read_text(encoding="utf-8")

    def test_h1_categorias_y_siete_palabras_con_competencia(self):
        s = seccion(self.t, 1)
        filas_cat = re.findall(r"^\| \*\*[123]\*\* \|.*\| \*\*Sí\*\* \|$", s, re.M)
        self.assertEqual(len(filas_cat), 3)
        palabras = re.findall(r"^\| [1-7] \| \*\*([^*]+)\*\* \| ([\d ]+) \|", s, re.M)
        self.assertEqual(len(palabras), 7)
        datos = {d["palabra"]: d["amazon_com_kindle_resultados"]
                 for d in json.loads((RAIZ / "docs/investigacion/datos/palabras.json").read_text(encoding="utf-8"))["datos"]}
        for palabra, n in palabras:
            self.assertEqual(int(n.replace(" ", "")), datos[palabra], palabra)
        descripcion = re.search(r"```html\n(.*?)```", s, re.S).group(1)
        self.assertIn("novela corta", descripcion)
        self.assertLess(len(descripcion), 4000)

    def test_h2_identidad_misma_en_todas_partes(self):
        s = seccion(self.t, 2)
        for sitio in ("Amazon Author Central", "Goodreads (autor)", "Goodreads (libro)", "Wikidata", "Web"):
            self.assertIn(f"**{sitio}**", s)
        self.assertIn("https://ericcordero.art/eric.jpg", s)
        self.assertIn("**Biografía corta**", s)

    def test_h3_ficha_web_con_edad_y_genero(self):
        s = seccion(self.t, 3)
        jsonld = json.loads(re.sub(r'"<[^"]*>"', '"x"', re.search(r"```json\n(.*?)```", s, re.S).group(1)))
        self.assertEqual(jsonld["@type"], "Book")
        self.assertEqual(jsonld["audience"]["suggestedMinAge"], 12)
        self.assertIn("Realismo mágico", jsonld["genre"])
        self.assertIn("ericcorderoArt#6", s)

    def test_h4_resenadores_por_plataforma_y_listas(self):
        s = seccion(self.t, 4)
        for plataforma in ("YouTube", "TikTok", "Instagram"):
            self.assertGreaterEqual(s.count(f"[{plataforma}]("), 1, plataforma)
        self.assertGreaterEqual(len(re.findall(r"^\| [^|]+ \| https?://", s, re.M)), 5)
        self.assertIn("goodreads.com/list/show", s)
        self.assertIn("Borradores de mensaje", s)

    def test_h5_propuestas_desde_busquedas(self):
        s = seccion(self.t, 5)
        filas = re.findall(r"^\| [1-9] \| ", s, re.M)
        self.assertGreaterEqual(len(filas), 5)
        for tema in ("abuela", "realismo mágico cubano", "padre", "amistad", "Novela corta"):
            self.assertIn(tema, s)

    def test_h6_google_books_y_select(self):
        s = seccion(self.t, 6)
        self.assertIn("**Sí, la rompe.**", s)
        self.assertIn("GD9PMU58BV24QFZ7", s)


if __name__ == "__main__":
    unittest.main()
