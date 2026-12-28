import io

import pytest
from pypdf import PdfReader
from reportlab.pdfgen import canvas

from creditos_texto import texto_creditos
from pdf_creditos import insertar_creditos_pdf

import os
FUENTE = next(f for f in ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", "C:/Windows/Fonts/LinLibertine_R_G.ttf", "C:/Windows/Fonts/arial.ttf") if os.path.isfile(f))


@pytest.fixture
def pdf106(tmp_path):
    ruta = tmp_path / "in.pdf"
    c = canvas.Canvas(str(ruta), pagesize=(396, 612))  # 5.5 x 8.5 in
    for i in range(1, 107):
        c.drawString(100, 300, f"Pagina original {i}")
        c.showPage()
    c.save()
    return ruta


def _textos(ruta):
    return [p.extract_text() for p in PdfReader(str(ruta)).pages]


def test_106_a_108(pdf106, tmp_path):
    out = tmp_path / "out.pdf"
    assert insertar_creditos_pdf(str(pdf106), str(out), texto_creditos("es"), fuente=FUENTE) == 108
    assert len(PdfReader(str(out)).pages) == 108


def test_orden_y_texto_original_identico(pdf106, tmp_path):
    out = tmp_path / "out.pdf"
    insertar_creditos_pdf(str(pdf106), str(out), texto_creditos("es"), fuente=FUENTE)
    orig, nuevo = _textos(pdf106), _textos(out)
    assert nuevo[0] == orig[0]
    assert "© 2026 Eric Cordero" in nuevo[1]
    assert "ISBN: 9798149232673" in nuevo[1]
    assert nuevo[2].strip() == ""
    assert nuevo[3:] == orig[1:]  # cap. I (orig p2) queda en p4, par como antes


def test_alemán_con_u_y_eszett(pdf106, tmp_path):
    out = tmp_path / "out.pdf"
    insertar_creditos_pdf(str(pdf106), str(out), ["Größe: Weiß Müller ©"], fuente=FUENTE)
    assert "Größe: Weiß Müller ©" in _textos(out)[1]


def test_mismo_tamano_y_fuente_incrustada(pdf106, tmp_path):
    out = tmp_path / "out.pdf"
    insertar_creditos_pdf(str(pdf106), str(out), texto_creditos("de"), fuente=FUENTE)
    paginas = PdfReader(str(out)).pages
    for i in (0, 1, 2, 3):
        assert (float(paginas[i].mediabox.width), float(paginas[i].mediabox.height)) == (396, 612)
    fuentes = paginas[1]["/Resources"]["/Font"]
    descriptor = [f.get_object()["/FontDescriptor"].get_object() for f in fuentes.values()]
    assert descriptor and all("/FontFile2" in d for d in descriptor)


def test_una_sola_pagina_extra(pdf106, tmp_path):
    out = tmp_path / "out.pdf"
    assert insertar_creditos_pdf(str(pdf106), str(out), ["x"], paginas_extra=1, fuente=FUENTE) == 107
    assert _textos(out)[2:] == _textos(pdf106)[1:]


def test_errores(pdf106, tmp_path):
    with pytest.raises(ValueError):
        insertar_creditos_pdf(str(pdf106), str(tmp_path / "o.pdf"), ["x"], tras_pagina=500, fuente=FUENTE)
    with pytest.raises(FileNotFoundError):
        insertar_creditos_pdf(str(pdf106), str(tmp_path / "o.pdf"), ["x"], fuente="/no/existe.ttf")


def test_dos_idiomas_en_la_misma_pagina(pdf106, tmp_path):
    from pdf_creditos import main

    out = tmp_path / "o.pdf"
    main([str(pdf106), str(out), "--idiomas", "es,de", "--isbn", "111", "--anio", "2027", "--fuente", FUENTE])
    t = _textos(out)[1]
    assert "© 2027 Eric Cordero" in t and "ISBN: 111" in t
    assert "Todos los derechos reservados" in t and "Alle Rechte vorbehalten" in t
    assert len(PdfReader(str(out)).pages) == 108
