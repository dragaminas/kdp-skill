import hashlib
from xml.etree import ElementTree as ET

import pytest

from cubierta_lomo import ajustar_svg, ancho_cubierta

SVG_NS = "http://www.w3.org/2000/svg"
NS = {"s": SVG_NS}

SVG = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="{SVG_NS}" xmlns:xlink="http://www.w3.org/1999/xlink"
     width="11.515in" height="8.75in" viewBox="0 0 11.515 8.75">
  <defs><mask id="mask2"><rect id="rect3" x="5.625" width="0.265" height="8.75" /></mask></defs>
  <g id="guias">
    <image id="image1-0" x="5.275" y="0" width="0.965" mask="url(#mask2)" xlink:href="data:image/png;base64,AA==" />
    <text id="text11-6" transform="rotate(-90)"><tspan>Lomo</tspan></text>
    <image id="image1" x="5.89" y="0" xlink:href="data:image/png;base64,AA==" />
    <path id="path1" d="M 0,0" /><path id="path9" d="M 0,0" /><path id="path9-1" d="M 0,0" />
    <path id="path10" d="M 0,0" />
    <text id="text11"><tspan>EL ROMPEDOR</tspan></text>
    <text id="text11-4"><tspan>DE</tspan></text><text id="text11-4-3"><tspan>BURBUJAS</tspan></text>
  </g>
</svg>'''


def test_ancho_cubierta():
    assert ancho_cubierta(106) == 11.515
    assert ancho_cubierta(108) == 11.52
    assert ancho_cubierta(100, papel="blanco") == pytest.approx(11.25 + 0.2252 + 0.0, abs=1e-4)
    with pytest.raises(ValueError):
        ancho_cubierta(100, papel="rosa")


@pytest.fixture
def svg106(tmp_path):
    ruta = tmp_path / "c106.svg"
    ruta.write_text(SVG, encoding="utf-8")
    return ruta


def test_ajustar_a_108(svg106, tmp_path):
    out = tmp_path / "c108.svg"
    assert ajustar_svg(str(svg106), str(out), 108) == 11.52
    raiz = ET.parse(out).getroot()
    assert raiz.get("width") == "11.52in"
    assert raiz.get("viewBox") == "0 0 11.52 8.75"
    assert float(raiz.find(".//s:image[@id='image1']", NS).get("x")) == pytest.approx(5.895)
    assert float(raiz.find(".//s:rect[@id='rect3']", NS).get("width")) == pytest.approx(0.27)
    assert float(raiz.find(".//s:image[@id='image1-0']", NS).get("width")) == pytest.approx(0.97)
    # contraportada intacta: el fondo del lomo no se mueve
    assert raiz.find(".//s:image[@id='image1-0']", NS).get("x") == "5.275"
    grupos = [g.get("transform") for g in raiz.iter(f"{{{SVG_NS}}}g") if g.get("transform")]
    assert "translate(0.005,0)" in grupos       # portada
    assert "translate(0.0025,0)" in grupos      # texto del lomo


def test_entrada_no_se_escribe(svg106, tmp_path):
    antes = hashlib.sha256(svg106.read_bytes()).hexdigest()
    ajustar_svg(str(svg106), str(tmp_path / "o.svg"), 108)
    assert hashlib.sha256(svg106.read_bytes()).hexdigest() == antes
    with pytest.raises(ValueError):
        ajustar_svg(str(svg106), str(svg106), 108)


def test_svg_que_no_es_de_106(svg106, tmp_path):
    otro = tmp_path / "otro.svg"
    otro.write_text(SVG.replace("11.515", "11.9"), encoding="utf-8")
    with pytest.raises(ValueError):
        ajustar_svg(str(otro), str(tmp_path / "o.svg"), 108)
