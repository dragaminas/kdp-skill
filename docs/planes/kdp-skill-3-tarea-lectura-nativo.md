# Tarea 6: importar las correcciones del lector nativo y rehacer todo (kdp-skill#3, historia 5)

**Historia:** El lector nativo de Eric lee la traducción antes de maquetarla como definitiva. Se demuestra: Eric dice «ya la leyó, con estos cambios» → las correcciones entran en el texto.

El lector recibe `Der-Blasenbrecher-zum-Lesen.docx` (lo genera `docx_lectura.generar_docx`: una tabla de 3 columnas `Nr.` | `Español` | `Deutsch`, una fila de cabecera y una fila por bloque de texto). Corrige solo la columna `Deutsch`, con control de cambios de Word o con comentarios. Esta tarea lee ese Word de vuelta y rehace los productos.

## Archivos

- Crear `kdp-skill/scripts/bilingue/importar_correcciones.py` y `kdp-skill/scripts/bilingue/test_importar_correcciones.py`.
- Crear `kdp-skill/scripts/bilingue/construir.py` y `kdp-skill/scripts/bilingue/test_construir.py`.
- No tocar nada más. No editar este enunciado ni el plan.

## Interfaces existentes (léelas en el código; no las cambies)

- `combinar.combinar(fuente: dict, traducciones: list[dict], glosario: list[dict], titulo_de: str, autor: str) -> dict`; su `main` muestra cómo se cargan `fuente-es.json`, `de/*.json` y `glosario.json` de `<dir_libro>`.
- `aplicar_revision.aplicar(traducciones: dict[str, list], correcciones: list) -> list` y `aplicar_revision.main([_, dir_libro, informe.md, ...])`: el informe lleva un bloque ```json con `[{"id","gravedad","motivo","de_nuevo"}]`; escribe `de/*.json` y `revision-aplicada.json`.
- `maqueta_enfrentada.maquetar(libro, dir_imagenes, salida_pdf) -> {"paginas": int}`; `comprobar_enfrentada.comprobar(pdf) -> list[str]` (vacía = bien).
- `ebook_alterno.generar_epub(libro, dir_imagenes, portada, salida)`; `docx_lectura.generar_docx(libro, salida) -> int`.
- `cubierta_bilingue.generar_svg(svg_origen, paginas, textos) -> str`, `cubierta_bilingue.exportar(svg_texto, dir_salida) -> dict`, `cubierta_bilingue.TEXTOS_DE`.

## `importar_correcciones.py`

```python
def leer_docx(ruta: str) -> tuple[dict[str, str], list[dict]]:
    """Devuelve ({id: texto de la columna Deutsch con los cambios aceptados}, comentarios).
    comentarios = [{"id": id de la fila, "autor": str, "texto": str}] (los de cualquier celda de la fila)."""

def diferencias(libro: dict, corregido: dict[str, str]) -> list[dict]:
    """Compara con el campo "de" de libro["bloques"] (espacios normalizados: split/join).
    Devuelve [{"id", "gravedad": "nativo", "motivo": "corrección del lector nativo", "de_nuevo"}] solo de lo que cambió,
    en el orden del libro. Si falta en el Word algún id con "de", o sobra alguno, lanza ValueError con los ids."""
```

CLI: `python importar_correcciones.py <bilingue.json> <corregido.docx> <salida.md>` escribe un Markdown con el bloque ```json de `diferencias` (formato que entiende `aplicar_revision`) y debajo una tabla `| Id | Autor | Comentario |` con los comentarios; imprime `{"cambios": n, "comentarios": m}`.

Decisiones:
- Leer el XML con `zipfile` + `xml.etree.ElementTree` (no con el texto de python-docx, que no acepta bien los cambios).
- **Cambios aceptados:** texto de una celda = concatenar los `w:t` de sus párrafos, **saltando** todo lo que esté dentro de `w:del` y de `w:moveFrom` (las inserciones `w:ins` y `w:moveTo` sí cuentan). Los `w:delText` nunca cuentan. Si la celda tiene varios párrafos, se unen con un espacio.
- La primera fila (cabecera) se salta. El id es el texto de la primera celda.
- Comentarios: `word/comments.xml` (`w:comment` con `w:id`, `w:author` y sus `w:t`); se asignan a la fila que contiene su `w:commentRangeStart` o `w:commentReference` con ese `w:id`. Si el Word no tiene `comments.xml`, lista vacía.

## `construir.py`

```python
def construir(dir_libro: str, svg_cubierta: str | None, titulo_de: str = "Der Blasenbrecher") -> dict:
    """Rehace desde fuente-es.json + de/*.json + glosario.json:
    bilingue.json (+ bilingue.json.sha256), Interior-bilingue-5.5x8.5.pdf, Der-Blasenbrecher-bilingue.epub,
    Der-Blasenbrecher-zum-Lesen.docx y, si svg_cubierta no es None, cubierta/ (con el número de páginas del PDF).
    Las imágenes están en <dir_libro>/imagenes; la portada del ebook es cubierta/portada-ebook.jpg si existe, si no None.
    Si comprobar() devuelve errores, lanza RuntimeError con ellos y no genera el EPUB ni la cubierta.
    Devuelve {"paginas": int, "bloques": int, "sha256": str}."""
```

- `titulo_de` entra en `combinar(...)` y en la cubierta: en una copia de `TEXTOS_DE` sustituye «Der Blasenbrecher» por `titulo_de` y «DER BLASENBRECHER» por `titulo_de.upper()` en todos los textos.
- Orden: cubierta antes que el EPUB (el EPUB usa su `portada-ebook.jpg`).
- CLI: `python construir.py <dir_libro> [<svg_cubierta>|-] [--titulo-de "…"]`; imprime el dict.

## Pruebas (escríbelas primero; `unittest`; datos sintéticos en `tempfile`)

`test_importar_correcciones.py` (crea el Word con `docx_lectura.generar_docx` sobre un libro de 3 párrafos y lo modifica con python-docx 1.2 / `OxmlElement`):
- `test_sin_cambios`: `diferencias(libro, leer_docx(docx)[0]) == []`.
- `test_texto_editado`: se cambia el texto de la celda Deutsch de la fila 2 a «Neu.» → una diferencia con `id` del segundo párrafo y `de_nuevo == "Neu."`.
- `test_cambios_controlados`: en la celda Deutsch de la fila 1 se añade un `w:del` con `w:r/w:delText` « alt» y un `w:ins` con `w:r/w:t` « neu» → el texto leído termina en « neu» y no contiene «alt».
- `test_comentario`: `document.add_comment(runs, text="Besser: Eimer", author="Lektor")` sobre un run de la fila 3 → `comentarios == [{"id": <id fila 3>, "autor": "Lektor", "texto": "Besser: Eimer"}]`.
- `test_fila_borrada`: borrar la fila 2 de la tabla → `diferencias` lanza `ValueError` cuyo mensaje contiene su id.
- `test_cli_formato_aplicar_revision`: la salida .md se lee con `aplicar_revision.leer_correcciones` y da la misma lista.

`test_construir.py` (libro sintético mínimo en un directorio temporal: `fuente-es.json` con 1 capítulo y 3 párrafos, `de/c01.json`, `glosario.json` con 1 término, `imagenes/` vacío):
- `test_construye_sin_cubierta`: `construir(dir, None)` crea el PDF, el EPUB, el DOCX y `bilingue.json`; devuelve `paginas >= 2` y `sha256` igual al de `bilingue.json` en disco.
- `test_titulo_de`: con `titulo_de="Der Seifenblasenbrecher"`, `bilingue.json` tiene `titulo_de == "Der Seifenblasenbrecher"`.

Comando: `cd kdp-skill/scripts/bilingue && python -m unittest -v` (todo en verde, también las 31 pruebas que ya existen).

## Reglas

No hacer commit, push, merge ni reset (el commit lo hace el controlador: `feat(bilingue): importar las correcciones del lector nativo y rehacer todos los archivos (kdp-skill#3)`). Pruebas con datos sintéticos; los datos reales de `obras/` no se tocan. Ficheros UTF-8. Si dudas, escribe la pregunta en el informe y para. Informe en `C:/Users/Eric/AppData/Local/Temp/luna/t6.md`: hora de inicio y fin, salida de las pruebas en rojo y en verde, archivos cambiados.
