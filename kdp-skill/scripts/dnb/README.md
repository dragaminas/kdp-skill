# Entrega a la Biblioteca Nacional alemana (Deutsche Nationalbibliothek)

Quien publica desde Alemania debe entregar cada libro a la biblioteca. Aquí están los dos programas que preparan y comprueban esa entrega. La guía para Eric está en [docs/dnb/LEEME-rompedor.md](../../../docs/dnb/LEEME-rompedor.md); la investigación, en [docs/planes/investigacion/kdp-skill-15.md](../../../docs/planes/investigacion/kdp-skill-15.md).

Ninguno envía nada a la biblioteca ni usa la red.

## `citas_dnb.py`: lo que dice la guía está en las páginas originales

```
python citas_dnb.py <citas.json> <carpeta de fuentes> [documento.md ...]
```

- `citas.json` ([docs/dnb/citas.json](../../../docs/dnb/citas.json)) guarda cada cita con su dirección y el fichero de texto donde se leyó.
- La carpeta de fuentes tiene la copia en texto de cada página (se hace con `docs/planes/investigacion/datos-kdp-skill-15/a_texto.py`). Está fuera de git, junto a la obra.
- Falla si una cita no está literal en su fuente, o si un documento trae una cita (línea que empieza por `>`, entre « y ») que no está en `citas.json`.

## `entrega_dnb.py`: la carpeta que Eric usa para entregar

```
python entrega_dnb.py <carpeta de destino> <LEEME.md> <nombre>=<origen> [<nombre>=<origen> ...]
```

- Copia cada fichero y la guía a la carpeta, y escribe `comprobacion.txt`, que termina en `RESULTADO: OK` o `RESULTADO: FALLO`.
- Comprueba que cada copia es igual a su origen (sha256), que el EPUB y el PDF no llevan protección ni pasan de 100 MB (el máximo del formulario) y que la guía trae el título, el ISBN, la dirección del editor y las direcciones del registro y del formulario.

## Pruebas

```
cd kdp-skill/scripts/dnb && python -m pytest -q
```

Usan ficheros sintéticos: `obras/` no está en el repositorio.
