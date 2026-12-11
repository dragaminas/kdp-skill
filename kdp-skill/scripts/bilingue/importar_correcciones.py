"""Importa del Word de lectura las correcciones del lector nativo."""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_NS = {"w": _W}
_T = f"{{{_W}}}t"
_SKIP = {f"{{{_W}}}del", f"{{{_W}}}moveFrom"}
_SEPARADORES = {
    f"{{{_W}}}tab": " ",
    f"{{{_W}}}br": " ",
    f"{{{_W}}}cr": " ",
    f"{{{_W}}}noBreakHyphen": "-",
}


def _texto_parrafo(parrafo: ET.Element, *, saltar_cambios: bool = True) -> str:
    partes: list[str] = []

    def visitar(elemento: ET.Element, excluido: bool = False) -> None:
        ahora_excluido = excluido or (saltar_cambios and elemento.tag in _SKIP)
        if not ahora_excluido:
            if elemento.tag == _T and elemento.text:
                partes.append(elemento.text)
            elif elemento.tag in _SEPARADORES:
                partes.append(_SEPARADORES[elemento.tag])
        for hijo in elemento:
            visitar(hijo, ahora_excluido)

    for hijo in parrafo:
        visitar(hijo)
    return "".join(partes)


def _texto_celda(celda: ET.Element, *, saltar_cambios: bool = True) -> str:
    parrafos = celda.findall("w:p", _NS)
    return " ".join(
        _texto_parrafo(parrafo, saltar_cambios=saltar_cambios) for parrafo in parrafos
    )


def _filas_tabla(documento: ET.Element) -> list[ET.Element]:
    tabla = documento.find(".//w:tbl", _NS)
    if tabla is None:
        raise ValueError("el Word no contiene una tabla de lectura")
    return [
        fila
        for fila in tabla.findall("w:tr", _NS)
        if fila.find("w:trPr/w:del", _NS) is None
    ]


def _comentarios(comments_xml: bytes | None) -> dict[str, tuple[str, str]]:
    if comments_xml is None:
        return {}
    raiz = ET.fromstring(comments_xml)
    resultado: dict[str, tuple[str, str]] = {}
    for comentario in raiz.findall("w:comment", _NS):
        identificador = comentario.get(f"{{{_W}}}id")
        if identificador is None:
            continue
        autor = comentario.get(f"{{{_W}}}author", "")
        texto = " ".join(
            _texto_parrafo(parrafo, saltar_cambios=False)
            for parrafo in comentario.findall(".//w:p", _NS)
        )
        resultado[identificador] = (autor, texto)
    return resultado


def leer_docx(ruta: str) -> tuple[dict[str, str], list[dict]]:
    """Devuelve el texto alemán aceptado y los comentarios asociados a cada fila."""
    with zipfile.ZipFile(ruta) as archivo:
        documento = ET.fromstring(archivo.read("word/document.xml"))
        comments_xml = archivo.read("word/comments.xml") if "word/comments.xml" in archivo.namelist() else None

    filas = _filas_tabla(documento)
    corregido: dict[str, str] = {}
    referencias: list[tuple[int, int, str, str]] = []
    for posicion, fila in enumerate(filas[1:]):
        celdas = fila.findall("w:tc", _NS)
        if len(celdas) < 3:
            continue
        identificador = _texto_celda(celdas[0], saltar_cambios=False)
        if identificador in corregido:
            raise ValueError(f"id repetido en Word: {identificador}")
        corregido[identificador] = _texto_celda(celdas[2])
        for orden, elemento in enumerate(fila.iter()):
            if elemento.tag not in {
                f"{{{_W}}}commentRangeStart",
                f"{{{_W}}}commentReference",
            }:
                continue
            comentario_id = elemento.get(f"{{{_W}}}id")
            if comentario_id is not None:
                referencias.append((posicion, orden, identificador, comentario_id))

    datos_comentarios = _comentarios(comments_xml)
    comentarios: list[dict] = []
    vistos: set[tuple[str, str]] = set()
    for _, _, identificador, comentario_id in sorted(referencias):
        clave = (identificador, comentario_id)
        if clave in vistos or comentario_id not in datos_comentarios:
            continue
        vistos.add(clave)
        autor, texto = datos_comentarios[comentario_id]
        comentarios.append({"id": identificador, "autor": autor, "texto": texto})
    return corregido, comentarios


def _normalizar(texto: str) -> str:
    return " ".join(texto.split())


def diferencias(libro: dict, corregido: dict[str, str]) -> list[dict]:
    """Devuelve las correcciones que cambian el alemán, en orden de libro."""
    bloques = libro.get("bloques", [])
    esperados = [bloque["id"] for bloque in bloques if "de" in bloque]
    esperados_set = set(esperados)
    corregidos_set = set(corregido)
    faltan = [identificador for identificador in esperados if identificador not in corregidos_set]
    sobran = [identificador for identificador in corregido if identificador not in esperados_set]
    if faltan or sobran:
        partes = []
        if faltan:
            partes.append("faltan en Word: " + ", ".join(faltan))
        if sobran:
            partes.append("sobran en Word: " + ", ".join(sobran))
        raise ValueError("; ".join(partes))

    cambios = []
    for bloque in bloques:
        if "de" not in bloque:
            continue
        nuevo = _normalizar(corregido[bloque["id"]])
        if not nuevo:
            raise ValueError(f"alemán vacío en Word para id: {bloque['id']}")
        if _normalizar(str(bloque["de"])) == nuevo:
            continue
        cambios.append({
            "id": bloque["id"],
            "gravedad": "nativo",
            "motivo": "corrección del lector nativo",
            "de_nuevo": nuevo,
        })
    return cambios


def _celda_markdown(texto: str) -> str:
    return texto.replace("|", "\\|").replace("\r", "").replace("\n", "<br>")


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv if argv is None else argv
    if len(argv) != 4:
        raise SystemExit(
            f"Uso: {Path(argv[0]).name} <bilingue.json> <corregido.docx> <salida.md>"
        )
    with open(argv[1], encoding="utf-8") as archivo:
        libro = json.load(archivo)
    corregido, comentarios = leer_docx(argv[2])
    cambios = diferencias(libro, corregido)
    lineas = [
        "# Correcciones del lector nativo",
        "",
        "```json",
        json.dumps(cambios, ensure_ascii=False, indent=2),
        "```",
        "",
        "| Id | Autor | Comentario |",
        "|---|---|---|",
    ]
    lineas.extend(
        f"| {_celda_markdown(comentario['id'])} | "
        f"{_celda_markdown(comentario['autor'])} | "
        f"{_celda_markdown(comentario['texto'])} |"
        for comentario in comentarios
    )
    with open(argv[3], "w", encoding="utf-8", newline="\n") as archivo:
        archivo.write("\n".join(lineas) + "\n")
    print(json.dumps({"cambios": len(cambios), "comentarios": len(comentarios)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
