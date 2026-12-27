import json
from pathlib import Path

import pytest

from generar_entrega import (
    SALIDAS,
    _ilustraciones,
    _rutas,
    generar,
    limpiar_salidas,
    partir_bilingue,
)


def test_salidas():
    assert SALIDAS == (
        "El-rompedor-de-burbujas-ebook-creditos.epub",
        "Interior-108-paginas-creditos.pdf",
        "Cubierta-108-paginas-300ppp.pdf",
        "cubierta-108-300ppp.svg",
        "bilingue-de/Interior-bilingue-creditos.pdf",
        "bilingue-de/Der-Blasenbrecher-bilingue-creditos.epub",
        "comprobacion.txt",
    )


def test_entrega_con_una_salida_falla_sin_rehacer(tmp_path, monkeypatch):
    entrega = tmp_path / "entrega"
    entrega.mkdir()
    (entrega / SALIDAS[0]).write_bytes(b"ya existe")
    creditos = tmp_path / "creditos.json"
    creditos.write_text("no debe leerse", encoding="utf-8")
    monkeypatch.setattr("generar_entrega.cargar_creditos", lambda *args: (_ for _ in ()).throw(AssertionError("se leyó una entrada")))
    with pytest.raises(FileExistsError):
        generar(str(tmp_path / "obra-no-leida"), str(creditos), str(entrega))


def test_rehacer_borra_solo_las_salidas(tmp_path):
    entrega = tmp_path / "entrega"
    (entrega / "bilingue-de").mkdir(parents=True)
    ajeno = entrega / "no-borrar.txt"
    ajeno.write_text("conservar", encoding="utf-8")
    for nombre in SALIDAS[:-1]:
        ruta = entrega / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(b"salida")
        (Path(f"{ruta}.rechazado")).write_bytes(b"rechazado")
    limpiar_salidas(str(entrega))
    assert ajeno.read_text(encoding="utf-8") == "conservar"
    assert all(not (entrega / nombre).exists() for nombre in SALIDAS[:-1])
    assert all(not Path(f"{entrega / nombre}.rechazado").exists() for nombre in SALIDAS[:-1])


def test_partir_bilingue():
    es, de = partir_bilingue(["Título", "", "©", "", "Titel", "Rechte"])
    assert es == ["Título", "©"]
    assert de == ["Titel", "Rechte"]

def test_ilustraciones_usa_recursos_de_kdp_preparacion(tmp_path):
    recursos = tmp_path / "KDP-preparacion" / "recursos"
    recursos.mkdir(parents=True)
    ruta = recursos / "1-gris.png"
    ruta.write_bytes(b"png")
    assert _ilustraciones(tmp_path)[5] == str(ruta)

def test_ilustracion_51_usa_revision_de_kdp_preparacion(tmp_path):
    revision = tmp_path / "KDP-preparacion" / "revision-capitulos"
    revision.mkdir(parents=True)
    ruta = revision / "iglesia-gris.png"
    ruta.write_bytes(b"png")
    assert _ilustraciones(tmp_path)[51] == str(ruta)

def test_rutas_de_salida_se_resuelven_en_la_entrega(tmp_path):
    rutas = _rutas(tmp_path / "obra", tmp_path / "entrega")
    assert rutas[SALIDAS[0]] == tmp_path / "entrega" / SALIDAS[0]

