import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from cubierta_bilingue import TEXTOS_DE, generar_svg, lomo_pulgadas


SVG_NS = "http://www.w3.org/2000/svg"
NS = {"svg": SVG_NS}


SVG_SINTETICO = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="{SVG_NS}" xmlns:xlink="http://www.w3.org/1999/xlink"
     width="11.515in" height="8.75in" viewBox="0 0 11.515 8.75">
  <defs>
    <mask id="mask2"><rect id="rect3" x="5.6246147" width="0.26538718" height="8.75" /></mask>
  </defs>
  <g id="guias">
    <image id="image1-3" x="-5.6250725" y="0" transform="scale(-1,1)"
           xlink:href="data:image/png;base64,AA==" />
    <text id="text2"><tspan x="0.5" y="1">Texto viejo</tspan></text>
    <text id="text2-8"><tspan x="2.1" y="6.1">Bio vieja</tspan></text>
    <image id="image1-5" x="1.0947576" y="6.0050716"
           xlink:href="data:image/png;base64,AA==" />
    <path id="path9-1-9" d="M 0,0" />
    <image id="image1-0" x="5.2618923" y="0" mask="url(#mask2)"
           xlink:href="data:image/png;base64,AA==" />
    <text id="text11-6" transform="rotate(-90)"><tspan>Texto del lomo</tspan></text>
    <image id="image1" x="5.8900061" y="0"
           xlink:href="data:image/png;base64,AA==" />
    <path id="path1" d="M 0,0" />
    <path id="path9" d="M 0,0" />
    <path id="path9-1" d="M 0,0" />
    <path id="path10" d="M 0,0" />
    <text id="text11"><tspan>EL ROMPEDOR</tspan></text>
    <text id="text11-4"><tspan>DE</tspan></text>
    <text id="text11-4-3"><tspan>BURBUJAS</tspan></text>
  </g>
</svg>
'''


class CubiertaBilingueTests(unittest.TestCase):
    def _svg_origen(self):
        temporal = tempfile.TemporaryDirectory()
        ruta = Path(temporal.name) / "origen.svg"
        ruta.write_text(SVG_SINTETICO, encoding="utf-8", newline="\n")
        self.addCleanup(temporal.cleanup)
        return str(ruta)

    def test_lomo(self):
        self.assertAlmostEqual(lomo_pulgadas(240), 0.6, places=6)

    def test_ancho_y_viewbox(self):
        resultado = generar_svg(self._svg_origen(), 240, TEXTOS_DE)
        raiz = ET.fromstring(resultado)
        self.assertEqual(raiz.get("width"), "11.85in")
        self.assertEqual(raiz.get("viewBox"), "0 0 11.85 8.75")

    def test_portada_desplazada(self):
        resultado = generar_svg(self._svg_origen(), 240, TEXTOS_DE)
        raiz = ET.fromstring(resultado)
        imagen = raiz.find(".//svg:image[@id='image1']", NS)
        self.assertAlmostEqual(float(imagen.get("x")), 6.225, places=4)
        self.assertIn("translate(0.335", resultado)

    def test_textos_nuevos(self):
        resultado = generar_svg(self._svg_origen(), 240, TEXTOS_DE)
        for texto in (
            "Der Blasenbrecher",
            "Edición bilingüe Español–Deutsch",
            "EL ROMPEDOR DE BURBUJAS · DER BLASENBRECHER",
            "Großmutter",
        ):
            self.assertIn(texto, resultado)

    def test_textos_nuevos_sin_trazo_heredado(self):
        raiz = ET.fromstring(generar_svg(self._svg_origen(), 240, TEXTOS_DE))
        nuevos = [e for e in raiz.iter("{%s}text" % SVG_NS)
                  if e.get("id") not in ("text11", "text11-4", "text11-4-3")]
        self.assertTrue(nuevos)
        for e in nuevos:
            self.assertEqual(e.get("stroke"), "none", e.get("id"))

    def test_contra_sin_texto_viejo(self):
        resultado = generar_svg(self._svg_origen(), 240, TEXTOS_DE)
        self.assertNotIn('id="text2"', resultado)
        self.assertNotIn('id="text2-8"', resultado)

    def test_hueco_codigo_barras(self):
        resultado = generar_svg(self._svg_origen(), 240, TEXTOS_DE)
        raiz = ET.fromstring(resultado)
        for tspan in raiz.findall(".//svg:tspan", NS):
            x = float(tspan.get("x", "0"))
            y = float(tspan.get("y", "0"))
            self.assertFalse(x > 3.2 and y > 7.0)

    def test_lomo_mascara(self):
        resultado = generar_svg(self._svg_origen(), 240, TEXTOS_DE)
        raiz = ET.fromstring(resultado)
        recto = raiz.find(".//svg:rect[@id='rect3']", NS)
        self.assertAlmostEqual(float(recto.get("width")), 0.6, places=6)
        self.assertAlmostEqual(float(recto.get("x")), 5.625, places=6)


if __name__ == "__main__":
    unittest.main()
