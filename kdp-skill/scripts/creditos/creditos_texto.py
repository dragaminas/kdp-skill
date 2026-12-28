"""Texto de la página de créditos (copyright) por idioma."""

from __future__ import annotations

_DERECHOS = {
    "es": (
        "Todos los derechos reservados. Queda prohibida la reproducción total o parcial "
        "de esta obra, por cualquier medio o procedimiento, sin el permiso escrito del autor."
    ),
    "de": (
        "Alle Rechte vorbehalten. Kein Teil dieses Werkes darf ohne schriftliche "
        "Genehmigung des Autors in irgendeiner Form vervielfältigt oder verbreitet werden."
    ),
}

_EDICION_POR_DEFECTO = "Primera edición"
_EDICION_DE = "Erste Auflage"


def texto_creditos(
    idioma: str,
    anio: int = 2026,
    autor: str = "Eric Cordero",
    isbn: str = "9798149232673",
    edicion: str = "Primera edición",
    sello: str = "Independently published",
    direccion: str | None = None,
) -> list[str]:
    """Devuelve las líneas de créditos. La dirección solo aparece si se da."""
    if idioma not in _DERECHOS:
        raise ValueError(f"Idioma no soportado: {idioma!r} (usa 'es' o 'de')")
    if idioma == "de" and edicion == _EDICION_POR_DEFECTO:
        edicion = _EDICION_DE
    lineas = [
        f"© {anio} {autor}",
        _DERECHOS[idioma],
        edicion,
        f"ISBN: {isbn}",
        sello,
    ]
    if direccion:
        lineas.append(direccion)
    return lineas


def anadir_argumentos(parser) -> None:
    """Opciones comunes de las CLI (EPUB y PDF); por defecto, los de texto_creditos."""
    parser.add_argument("--isbn", default="9798149232673")
    parser.add_argument("--edicion", default="Primera edición")
    parser.add_argument("--sello", default="Independently published")
    parser.add_argument("--anio", type=int, default=2026)
    parser.add_argument("--direccion", default=None)


def lineas_desde_args(idioma: str, a) -> list[str]:
    return texto_creditos(
        idioma, anio=a.anio, isbn=a.isbn, edicion=a.edicion, sello=a.sello, direccion=a.direccion
    )
HUECOS = ("[", "]", "PENDIENTE", "TODO")


def cargar_creditos(ruta: str, variante: str) -> list[str]:
    """Carga y valida los párrafos de créditos de una variante JSON."""
    import json

    with open(ruta, encoding="utf-8") as f:
        creditos = json.load(f)

    if not isinstance(creditos, dict) or variante not in creditos:
        raise ValueError(f"Variante de créditos no encontrada: {variante}")

    parrafos = creditos[variante]
    if not isinstance(parrafos, list) or not parrafos or not all(
        isinstance(parrafo, str) for parrafo in parrafos
    ):
        raise ValueError(f"La variante {variante} no es una lista de cadenas válida")
    parrafos = [parrafo if parrafo.strip() else "" for parrafo in parrafos]
    if not any(parrafo for parrafo in parrafos):
        raise ValueError(f"La variante {variante} no tiene ningún párrafo con texto")
    if parrafos[0] == "" or parrafos[-1] == "":
        raise ValueError(f"La variante {variante} no puede empezar ni acabar en blanco")
    for parrafo in parrafos:
        if "\u00ad" in parrafo:
            raise ValueError("los créditos no pueden llevar guion blando")
        if any(hueco in parrafo for hueco in HUECOS):
            raise ValueError(f"La variante {variante} contiene un hueco sin rellenar")
    return parrafos
