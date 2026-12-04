# Tarea: script que corrige la numeración de un capítulo en EPUB y ODT

**Historia que avanza (kdp-skill#1, historia 7):** El capítulo mal numerado está corregido en los ficheros de maqueta. Se demuestra: se abren el ebook, el interior y el índice → el capítulo «XX» figura como «XIX» (en el título, en el índice donde lo haya y en la tabla de navegación del ebook de Kindle).

Los ficheros reales están en el PC de Eric, no aquí. Esta tarea entrega el script y sus pruebas con ficheros sintéticos; Eric (o un agente en el PC) lo ejecuta sobre los reales.

## Archivos

- Crear `kdp-skill/scripts/renumerar_capitulo.py` (solo biblioteca estándar de Python 3.8+; nada de lxml ni ebooklib).
- Crear `kdp-skill/scripts/test_renumerar_capitulo.py` (unittest de la biblioteca estándar).
- No tocar ningún otro archivo. No editar este enunciado.

## Interfaz exacta

```python
def renumerar_texto_xml(xml: str, tipo: str, de: str, a: str) -> tuple[str, int]:
    """Devuelve (xml_nuevo, n_cambios). tipo es uno de:
    'xhtml'  -> cambia `de` por `a` solo en el texto de <h1>..<h6> (no en atributos ni en otras etiquetas).
    'nav'    -> cambia solo en el texto de los <a ...>...</a> (nav.xhtml de EPUB 3).
    'ncx'    -> cambia solo en el texto de <text>...</text> (toc.ncx de EPUB 2).
    'odt'    -> cambia solo en el texto de <text:h ...>...</text:h> y de los <text:p ...>...</text:p>
                que estén dentro de <text:index-body>...</text:index-body> (índice de LibreOffice).
    La sustitución es por palabra completa: regex rf'(?<![A-Za-z]){de}(?![A-Za-z])', así «XX» no toca «XXI» ni «XXX».
    Solo se sustituye en el texto entre etiquetas, nunca dentro de una etiqueta <...> (ids, href, clases quedan igual).
    El resto del fichero queda byte a byte igual."""

def renumerar_fichero(entrada: str, salida: str, de: str, a: str) -> dict[str, int]:
    """Abre un .epub o .odt (zip), aplica renumerar_texto_xml a cada miembro según su nombre y escribe `salida`.
    - .epub: miembros que acaban en .xhtml/.html/.htm -> 'xhtml'; además, si el miembro es el documento de
      navegación (nombre que contiene 'nav' y acaba en .xhtml) se aplica también 'nav'; los que acaban en .ncx -> 'ncx'.
    - .odt: 'content.xml' -> 'odt'.
    - Copia los demás miembros sin cambios, en el mismo orden, con el mismo método de compresión; 'mimetype'
      sigue siendo el primero y sin comprimir (ZIP_STORED).
    - Devuelve {nombre_miembro: n_cambios} solo con los miembros que cambiaron.
    - Si `a` ya aparece como palabra completa en algún título (h1-h6 / text:h) de la entrada, lanza ValueError
      con un mensaje que contenga 'ya existe' y no escribe nada.
    - Si salida == entrada lanza ValueError ('no sobrescribo').
    - Extensión distinta de .epub/.odt -> ValueError."""

def main(argv=None) -> int:
    """CLI: python3 renumerar_capitulo.py ENTRADA SALIDA [--de XX] [--a XIX]
    Por defecto --de XX --a XIX. Imprime una línea por miembro cambiado: '<miembro>: <n> cambio(s)'
    y al final 'Total: <n>'. Si el total es 0 imprime 'Sin cambios: no aparece <de>' y devuelve 1.
    Errores (ValueError, fichero inexistente) -> mensaje en stderr y devuelve 2. Éxito -> 0."""
```

## Pruebas exactas (`kdp-skill/scripts/test_renumerar_capitulo.py`)

Construye los ficheros sintéticos en un `tempfile.TemporaryDirectory()` con `zipfile`.

1. `test_xhtml_titulo`: `renumerar_texto_xml('<h2 id="XX">Capítulo XX</h2><p>XX años</p>', 'xhtml', 'XX', 'XIX')` == `('<h2 id="XX">Capítulo XIX</h2><p>XX años</p>', 1)`.
2. `test_no_toca_xxi`: `renumerar_texto_xml('<h1>XXI</h1><h1>XXX</h1>', 'xhtml', 'XX', 'XIX')` == `('<h1>XXI</h1><h1>XXX</h1>', 0)`.
3. `test_nav`: `renumerar_texto_xml('<li><a href="c20.xhtml#XX">XX</a></li>', 'nav', 'XX', 'XIX')` == `('<li><a href="c20.xhtml#XX">XIX</a></li>', 1)`.
4. `test_ncx`: `renumerar_texto_xml('<navLabel><text>XX</text></navLabel><content src="XX.xhtml"/>', 'ncx', 'XX', 'XIX')` == `('<navLabel><text>XIX</text></navLabel><content src="XX.xhtml"/>', 1)`.
5. `test_odt_titulo_e_indice`: con
   `'<text:index-body><text:p text:style-name="C1">XX<text:tab/>87</text:p></text:index-body><text:h text:outline-level="1">XX</text:h><text:p>XX</text:p>'`
   el resultado es el mismo texto con los dos primeros «XX» cambiados a «XIX» y el último `<text:p>XX</text:p>` intacto, y n == 2.
6. `test_epub_completo`: un EPUB con miembros `mimetype` (contenido `application/epub+zip`, ZIP_STORED), `OEBPS/nav.xhtml` (`<nav><ol><li><a href="c19.xhtml">XVIII</a></li><li><a href="c20.xhtml">XX</a></li></ol></nav>`), `OEBPS/toc.ncx` (`<navPoint><navLabel><text>XX</text></navLabel></navPoint>`), `OEBPS/c20.xhtml` (`<h2>XX</h2><p>texto</p>`) y `OEBPS/cover.jpg` (bytes `b'\xff\xd8\xff'`). Tras `renumerar_fichero`: devuelve `{'OEBPS/nav.xhtml': 1, 'OEBPS/toc.ncx': 1, 'OEBPS/c20.xhtml': 1}`; en la salida el primer miembro es `mimetype` con `compress_type == zipfile.ZIP_STORED`; `cover.jpg` igual byte a byte; nav contiene `>XIX</a>` y `>XVIII</a>`.
7. `test_odt_completo`: un ODT con `mimetype` (`application/vnd.oasis.opendocument.text`, ZIP_STORED) y `content.xml` con el XML de la prueba 5 → devuelve `{'content.xml': 2}`.
8. `test_ya_existe`: EPUB cuyo `c19.xhtml` tiene `<h2>XIX</h2>` y `c20.xhtml` `<h2>XX</h2>` → `ValueError` con 'ya existe' y el fichero de salida no existe.
9. `test_no_sobrescribo`: `renumerar_fichero(p, p, 'XX', 'XIX')` → `ValueError`.
10. `test_cli_sin_cambios`: `main([epub_sin_XX, salida])` devuelve 1.
11. `test_cli_ok`: `main([epub, salida])` devuelve 0 y la salida existe.

## Comando de prueba (debe pasar en verde)

```bash
cd /home/ubuntu/repos/kdp-skill-ciclo-1 && python3 -m unittest kdp-skill/scripts/test_renumerar_capitulo.py -v
```

Escribe primero las pruebas y ejecútalas en rojo; después el código, y en verde.

## Reglas

- Ficheros en UTF-8 (lee y escribe XML como UTF-8). Copia los textos de las pruebas exactamente.
- No hagas commit, push, merge ni reset. El controlador hace el commit con el mensaje:
  `feat(scripts): renumerar_capitulo corrige un número de capítulo en EPUB y ODT (kdp-skill#1)`
- Ante una duda, escribe la pregunta en el informe y para.
- Informe obligatorio en `/tmp/kdp1/informe-luna.md`: hora de inicio y fin, salida de las pruebas en rojo y en verde, archivos cambiados.
