import pytest

from creditos_texto import texto_creditos


def test_es():
    assert texto_creditos("es") == [
        "© 2026 Eric Cordero",
        "Todos los derechos reservados. Queda prohibida la reproducción total o parcial "
        "de esta obra, por cualquier medio o procedimiento, sin el permiso escrito del autor.",
        "Primera edición",
        "ISBN: 9798149232673",
        "Independently published",
    ]


def test_de():
    lineas = texto_creditos("de")
    assert lineas[0] == "© 2026 Eric Cordero"
    assert lineas[1].startswith("Alle Rechte vorbehalten")
    assert lineas[2] == "Erste Auflage"
    assert lineas[3] == "ISBN: 9798149232673"


def test_direccion_solo_si_se_da():
    assert len(texto_creditos("es")) == 5
    assert texto_creditos("es", direccion="Calle X 1")[-1] == "Calle X 1"


def test_parametros():
    assert texto_creditos("es", anio=2027, autor="A B", isbn="1", edicion="Segunda edición", sello="S")[0] == "© 2027 A B"


def test_idioma_desconocido():
    with pytest.raises(ValueError):
        texto_creditos("fr")
