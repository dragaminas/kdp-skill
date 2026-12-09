"""Une el texto español, la traducción alemana y el glosario."""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path


TITULO_DE_POR_DEFECTO = "Der Blasenbrecher"
AUTOR_POR_DEFECTO = "Eric Cordero"


class ErrorAlineacion(Exception):
    """La traducción no coincide con los bloques de texto de la fuente."""


def _ids_de_texto(bloques: list[dict]) -> list[str]:
    return [b["id"] for b in bloques if b.get("tipo") != "imagen"]


def _titulo_es(fuente: dict) -> str:
    if fuente.get("titulo_es"):
        return fuente["titulo_es"]
    for bloque in fuente.get("bloques", []):
        if bloque.get("tipo") == "titulo":
            return bloque.get("texto", "")
    return ""


def _capitulo(id_bloque: str) -> str:
    return id_bloque.split("-", 1)[0]


def marcar_glosario(bloques: list[dict], glosario: list[dict]) -> list[dict]:
    """Marca la primera coincidencia de cada entrada en cada capítulo indicado."""
    resultado = copy.deepcopy(bloques)
    por_id = {bloque.get("id"): bloque for bloque in resultado}

    for n, entrada in enumerate(glosario, 1):
        patron = entrada.get("patron")
        if not patron:
            continue
        expresion = re.compile(patron, re.IGNORECASE)
        ids_por_capitulo: dict[str, list[str]] = {}
        for id_bloque in entrada.get("ids", []):
            ids_por_capitulo.setdefault(_capitulo(id_bloque), []).append(id_bloque)

        for ids in ids_por_capitulo.values():
            for id_bloque in ids:
                bloque = por_id.get(id_bloque)
                if bloque is None:
                    continue
                clave = "es" if "es" in bloque else "texto"
                texto = bloque.get(clave)
                if not isinstance(texto, str):
                    continue
                coincidencia = expresion.search(texto)
                if coincidencia is None:
                    continue
                fin = coincidencia.end()
                bloque[clave] = texto[:fin] + f"{{{{g:{n}}}}}" + texto[fin:]
                break

    return resultado


def combinar(
    fuente: dict,
    traducciones: list[dict],
    glosario: list[dict],
    titulo_de: str,
    autor: str,
) -> dict:
    """Combina bloques alineados y devuelve el documento bilingüe."""
    bloques_fuente = fuente.get("bloques", [])
    ids_esperados = _ids_de_texto(bloques_fuente)
    esperados = set(ids_esperados)
    traducciones_por_id: dict[str, dict] = {}

    for traduccion in traducciones:
        id_bloque = traduccion.get("id")
        if id_bloque in traducciones_por_id:
            raise ErrorAlineacion(f"ID de traducción duplicado: {id_bloque}")
        traducciones_por_id[id_bloque] = traduccion

    for id_bloque in ids_esperados:
        if id_bloque not in traducciones_por_id:
            raise ErrorAlineacion(f"Falta traducción para {id_bloque}")

    for id_bloque in traducciones_por_id:
        if id_bloque not in esperados:
            raise ErrorAlineacion(f"Sobra ID de traducción {id_bloque}")

    bloques = []
    for fuente_bloque in bloques_fuente:
        id_bloque = fuente_bloque["id"]
        tipo = fuente_bloque["tipo"]
        if tipo == "imagen":
            bloque = {
                "id": id_bloque,
                "tipo": tipo,
                "src": fuente_bloque["src"],
                "alt": fuente_bloque.get("alt", ""),
            }
        else:
            traduccion = traducciones_por_id[id_bloque]
            de = traduccion.get("de")
            if not isinstance(de, str) or not de.strip():
                raise ErrorAlineacion(f"Traducción vacía para {id_bloque}")
            bloque = {
                "id": id_bloque,
                "tipo": tipo,
                "es": fuente_bloque["texto"],
                "de": de,
            }
        bloques.append(bloque)

    bloques = marcar_glosario(bloques, glosario)
    glosario_salida = [
        {"n": n, "termino": entrada.get("termino", ""), "de": entrada.get("de", "")}
        for n, entrada in enumerate(glosario, 1)
    ]
    return {
        "titulo_es": _titulo_es(fuente),
        "titulo_de": titulo_de,
        "autor": autor,
        "bloques": bloques,
        "glosario": glosario_salida,
    }


def _cargar_json(ruta: Path):
    with ruta.open("r", encoding="utf-8") as archivo:
        return json.load(archivo)


def _numero_marcas(libro: dict) -> int:
    return sum(
        bloque.get("es", "").count("{{g:")
        for bloque in libro.get("bloques", [])
        if isinstance(bloque.get("es"), str)
    )


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv if argv is None else argv
    if len(argv) != 2:
        raise SystemExit(f"Uso: {Path(argv[0]).name} <dir_libro>")

    dir_libro = Path(argv[1])
    fuente = _cargar_json(dir_libro / "fuente-es.json")
    traducciones = []
    for ruta in sorted((dir_libro / "de").glob("*.json")):
        datos = _cargar_json(ruta)
        if not isinstance(datos, list):
            raise ValueError(f"La traducción no es una lista: {ruta}")
        traducciones.extend(datos)
    glosario = _cargar_json(dir_libro / "glosario.json")
    libro = combinar(
        fuente,
        traducciones,
        glosario,
        fuente.get("titulo_de", TITULO_DE_POR_DEFECTO),
        fuente.get("autor", AUTOR_POR_DEFECTO),
    )
    salida = dir_libro / "bilingue.json"
    with salida.open("w", encoding="utf-8", newline="\n") as archivo:
        json.dump(libro, archivo, ensure_ascii=False, indent=1)
        archivo.write("\n")
    print(json.dumps(
        {"bloques": len(libro["bloques"]), "marcas": _numero_marcas(libro)},
        ensure_ascii=False,
    ))


if __name__ == "__main__":
    main()
