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
