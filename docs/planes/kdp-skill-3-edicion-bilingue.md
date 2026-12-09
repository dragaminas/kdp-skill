# Edición bilingüe español-alemán de «El rompedor de burbujas» (kdp-skill#3)

> **Para agentes:** se ejecuta tarea a tarea (Luna implementa, Terra revisa, el controlador hace commit). Pasos con casillas `- [ ]`.

**Objetivo:** con el texto publicado y su traducción alemana alineada por párrafos, generar el interior de tapa blanda con páginas enfrentadas, el ebook con párrafos alternos, el glosario de cubanismos, el archivo de lectura para el nativo, la cubierta bilingüe y la hoja de KDP.

**Arquitectura:** un JSON congelado con el texto español (`fuente-es.json`, con su sha256) es la única entrada de todo. La traducción se guarda en un JSON por capítulo con los mismos ids. `combinar.py` une las dos cosas y el glosario en `bilingue.json`, del que salen el PDF, el EPUB y el DOCX. Cada salida tiene su comprobador automático.

**Herramientas:** Python 3.12, reportlab (PDF), pypdf (comprobación), python-docx, biblioteca estándar para el EPUB. Pruebas con `unittest`.

**Investigación:** `docs/investigacion/ediciones-bilingues.md`.

## Historias (del ticket) y qué tarea las demuestra

| Historia | Tarea | Demostración automática |
|---|---|---|
| 1. Página enfrentada en tapa blanda | T2 | `comprobar_enfrentada.py`: cada párrafo español está en página par y su alemán en la impar siguiente, a la misma altura (destinos con nombre del PDF) |
| 2. Ebook con párrafos alternos | T3 | `test_ebook_alterno.py`: cada párrafo `es` va seguido de su `de`; sin tamaños de letra fijos en el CSS |
| 3. Glosario marcado | T1, T2, T3 | `test_combinar.py`: cada término del glosario que sale en el texto lleva marca; el PDF y el EPUB acaban en «Glossar» |
| 4. Voz de Eric | proceso (traducción) | guía de estilo + informe de revisión de Terra, en `docs/bilingue-de/` |
| 5. Lectura del nativo | T4 | `test_docx_lectura.py`: el DOCX tiene una fila por párrafo |
| 6. Cubierta bilingüe | T5 | `test_cubierta_bilingue.py`: el SVG lleva los dos títulos y la franja; lomo según páginas |
| 7. Precio y competencia | hoja KDP | lista de rivales con enlaces de Amazon.de |
| 8. Publicar | hoja KDP | `hoja-kdp.md` con todos los campos |

## Restricciones globales

- Datos del libro (texto, traducción, maquetas) en `C:/Users/Eric/Documents/Repos/kdp-skill/obras/El rompedor de burbujas/bilingue-de/` (carpeta `obras/` ignorada por git). En el repo solo van scripts, pruebas y documentos.
- Nunca tocar el manuscrito original ni los ficheros de la edición publicada.
- Scripts en `kdp-skill/scripts/bilingue/`; pruebas al lado (`test_*.py`); comando: `cd kdp-skill/scripts/bilingue && python -m unittest -v`.
- Ficheros UTF-8, saltos `\n`. Las pruebas usan datos sintéticos y directorios temporales (`tempfile`), nunca los datos reales.
- Tamaño de página de la tapa blanda: 5,5 × 8,5 in (396 × 612 pt), sin sangrado. Márgenes: interior 54 pt, exterior 40 pt, superior 50 pt, inferior 56 pt. Letra Linux Libertine G (`C:/Windows/Fonts/LinLibertine_R_G.ttf`, cursiva `LinLibertine_RI_G.ttf`, negrita `LinLibertine_RB_G.ttf`), 10,5 pt, interlínea 13,5 pt. Fuentes incrustadas.
- Marca del glosario en el texto español: el token `{{g:N}}` (N = índice 1..n del término en el glosario) justo detrás de la palabra. El PDF la pinta como «°» volado; el EPUB, como `<sup><a href="glosario.xhtml#g-N">°</a></sup>`; el DOCX, como «°».

## Formato de `bilingue.json` (lo produce T1, lo consumen T2–T4)

```json
{"titulo_es": "El rompedor de burbujas", "titulo_de": "Der Blasenbrecher", "autor": "Eric Cordero",
 "bloques": [
  {"id": "c00-001", "tipo": "titulo", "es": "EL ROMPEDOR DE BURBUJAS", "de": "DER BLASENBRECHER"},
  {"id": "c01-000", "tipo": "capitulo", "es": "I", "de": "I"},
  {"id": "c01-001", "tipo": "parrafo", "es": "Papá no lloraba…", "de": "Papa weinte nicht…"},
  {"id": "c01-030", "tipo": "imagen", "src": "ilustracion-1.png", "alt": "El sillón junto a la ventana"}],
 "glosario": [{"n": 1, "termino": "botella", "de": "Mitfahrgelegenheit …"}]}
```

## Foco de revisión

- Párrafo largo que no cabe en lo que queda de página: se parte en los dos lados y la continuación empieza arriba en las dos páginas siguientes.
- Párrafo alemán bastante más largo que el español: el siguiente par empieza debajo del más largo de los dos.
- Capítulo nuevo: empieza siempre en una pareja de páginas nueva (español en par).
- Texto con `&`, `<` o `>`: se escapa en el PDF (reportlab usa marcado) y en el EPUB.
- Un id de la traducción que falta o sobra: `combinar.py` falla con el id en el mensaje, no genera nada.

---

### Tarea 1: `combinar.py` (une fuente, traducción y glosario)

**Archivos:** crear `kdp-skill/scripts/bilingue/combinar.py` y `kdp-skill/scripts/bilingue/test_combinar.py`.

**Interfaces:**
- Consume: `fuente-es.json` (de `extraer_fuente.py`: `{"bloques":[{"id","tipo","texto"| "src","alt"}]}`), `de/cNN.json` (lista `[{"id","es","de"}]`), `glosario.json` (lista `[{"termino","patron","ids","de"}]`).
- Produce:
  - `class ErrorAlineacion(Exception)`
  - `def combinar(fuente: dict, traducciones: list[dict], glosario: list[dict], titulo_de: str, autor: str) -> dict` → `bilingue.json` como arriba.
  - `def marcar_glosario(bloques: list[dict], glosario: list[dict]) -> list[dict]` (modifica copias; añade `{{g:N}}` tras la primera coincidencia de `patron` (re.IGNORECASE) en el primer id de `ids` de cada capítulo (prefijo `cNN`) y devuelve los bloques).
  - CLI: `python combinar.py <dir_libro>` lee `fuente-es.json`, `de/*.json`, `glosario.json` y escribe `bilingue.json`; imprime `{"bloques": n, "marcas": m}`.

- [ ] **Paso 1: pruebas que fallan** en `test_combinar.py`:
  - `test_une_por_id`: fuente con c01-000 (capitulo «I»), c01-001 (parrafo «Hola.»), c01-002 (imagen) y traducción `[{"id":"c01-000","de":"I"},{"id":"c01-001","de":"Hallo."}]` → `bloques[1] == {"id":"c01-001","tipo":"parrafo","es":"Hola.","de":"Hallo."}` y la imagen pasa sin `de`.
  - `test_falta_id`: sin c01-001 en la traducción → `ErrorAlineacion` cuyo mensaje contiene `c01-001`.
  - `test_sobra_id`: traducción con `c09-999` → `ErrorAlineacion` con `c09-999`.
  - `test_de_vacio`: `"de": "  "` → `ErrorAlineacion`.
  - `test_marca_primera_por_capitulo`: glosario `[{"termino":"botella","patron":"botellas?","ids":["c01-001","c01-003","c02-001"],"de":"X"}]`, textos «Pidió botella. Otra botella.», «sin», «botella», y c02-001 «Las botellas» → c01-001 es `Pidió botella{{g:1}}. Otra botella.`; c01-003 sin marca; c02-001 `Las botellas{{g:1}}`.
  - `test_glosario_ordenado_y_numerado`: el `glosario` de salida va con `n` 1..k en el orden de entrada y sin `patron`/`ids`.
- [ ] **Paso 2:** `python -m unittest test_combinar -v` → falla (no existe el módulo).
- [ ] **Paso 3:** implementar.
- [ ] **Paso 4:** `python -m unittest -v` → todo OK.
- [ ] **Paso 5 (controlador):** commit `feat(bilingue): combinar fuente, traducción y glosario en bilingue.json (kdp-skill#3)`.

### Tarea 2: `maqueta_enfrentada.py` y `comprobar_enfrentada.py` (historia 1)

**Archivos:** crear `maqueta_enfrentada.py`, `comprobar_enfrentada.py`, `test_maqueta_enfrentada.py` en `kdp-skill/scripts/bilingue/`.

**Interfaces:**
- Consume: `bilingue.json` (T1).
- Produce:
  - `def maquetar(libro: dict, dir_imagenes: str, salida_pdf: str, dir_fuentes: str = "C:/Windows/Fonts") -> dict` → devuelve `{"paginas": int}`.
  - `def comprobar(pdf: str) -> list[str]` (en `comprobar_enfrentada.py`) → lista de errores; vacía = bien. CLI: `python comprobar_enfrentada.py <pdf>` imprime `OK <n> parejas` y sale con 0, o los errores y sale con 1.
  - CLI: `python maqueta_enfrentada.py <bilingue.json> <dir_imagenes> <salida.pdf>`.

**Diseño (decisiones del controlador):**
- reportlab `canvas` + `Paragraph.wrap/split` (no `SimpleDocTemplate`): se dibujan a mano las dos páginas de cada pareja. Página 1 = portadilla (recto): título español y alemán, autor. Página 2 = créditos (verso): «© 2026 Eric Cordero», «Traducción al alemán: Eric Cordero con ayuda de inteligencia artificial; revisada por un lector nativo», «Edición bilingüe español–alemán». Página 3 en blanco si hace falta para que el primer capítulo empiece en par… regla: **el texto español siempre en página par (verso, izquierda) y el alemán en la impar siguiente (recto, derecha)**.
- Bucle por pares de bloques: alto `h = max(h_es, h_de)`; si cabe, se dibujan los dos a la misma `y` y `y -= h + 4 pt`. Si no cabe y quedan ≥ 2 líneas, se parte cada lado con `Paragraph.split(ancho, alto_restante)`; la parte que cabe va abajo y el resto arriba de la pareja siguiente. Si un lado no se puede partir en ese alto, los dos pasan enteros a la pareja siguiente.
- `capitulo` empieza pareja nueva, número romano centrado a 18 pt en los dos lados, 40 pt de aire debajo.
- `imagen`: misma imagen en las dos páginas, a lo ancho de la caja de texto como máximo y 45 % del alto de caja como máximo, proporción conservada.
- Marca `{{g:N}}` → `<super>°</super>`; el resto del texto se escapa (`&`, `<`, `>`).
- Glosario al final: «Glossar» (en las dos páginas de la pareja, a una columna corrida, sin enfrentamiento), entradas «**término** — explicación».
- Número de página centrado abajo (no en portadilla ni créditos).
- Cada inicio de trozo dibujado registra un destino con nombre: `canvas.bookmarkHorizontalAbsolute(f"{id}-es-{k}", y_top)` y el mismo con `-de-` (k = 0 para el primer trozo, 1 para la continuación, …). No se crean marcadores visibles.
- `comprobar`: lee los destinos con pypdf (`reader.named_destinations`), y para cada `X-es-k` exige `X-de-k`, página española par (1-based), página alemana = española + 1, y `|top_es - top_de| < 0.5`. También exige que ningún destino falte en un lado.

- [ ] **Paso 1: pruebas que fallan** (`test_maqueta_enfrentada.py`, libro sintético de 2 capítulos con 60 párrafos cortos, un párrafo español de 900 palabras con su alemán de 1100, un párrafo con «A & B <c>», una marca `{{g:1}}`, una imagen PNG de 10×10 creada en la prueba, glosario de 1 entrada):
  - `test_pdf_enfrentado_sin_errores`: `maquetar` + `comprobar` → `[]`.
  - `test_parrafo_largo_partido`: existen los destinos `<id-largo>-es-1` y `<id-largo>-de-1`.
  - `test_capitulo_en_pareja_nueva`: el destino `c02-000-es-0` está en página par y es el primer destino de esa página.
  - `test_comprobar_detecta_desalineado`: un PDF hecho a mano con reportlab con `x-es-0` en la página 2 y `x-de-0` en la 3 a otra altura → `comprobar` devuelve 1 error.
  - `test_fuentes_incrustadas`: todas las fuentes del PDF tienen `/FontFile2` (pypdf).
- [ ] **Paso 2:** `python -m unittest test_maqueta_enfrentada -v` → falla.
- [ ] **Paso 3:** implementar.
- [ ] **Paso 4:** `python -m unittest -v` → todo OK.
- [ ] **Paso 5 (controlador):** commit `feat(bilingue): interior con páginas enfrentadas y su comprobador (kdp-skill#3)`.

### Tarea 3: `ebook_alterno.py` (historia 2)

**Archivos:** crear `ebook_alterno.py` y `test_ebook_alterno.py` en `kdp-skill/scripts/bilingue/`.

**Interfaces:**
- Consume: `bilingue.json`.
- Produce: `def generar_epub(libro: dict, dir_imagenes: str, portada: str | None, salida: str) -> None`; CLI `python ebook_alterno.py <bilingue.json> <dir_imagenes> <portada.jpg|-> <salida.epub>`.

**Diseño:** EPUB 3 con `zipfile` (biblioteca estándar): `mimetype` primero y sin comprimir; `content.opf` con `dc:language` `es` y `de`, `dc:title` «El rompedor de burbujas / Der Blasenbrecher», `dc:creator` el autor, `dc:identifier` uuid5 fijo del título; `nav.xhtml` y `toc.ncx` con los 19 capítulos y «Glossar»; un `cNN.xhtml` por capítulo; `glosario.xhtml`. Cada párrafo: `<p class="es" lang="es" id="<id>">…</p>` seguido de `<p class="de" lang="de">…</p>`. CSS: `.de` en cursiva, color `#444`, `margin-bottom: 0.9em`, sin `font-size` en `px` ni `pt` (solo `em`) para que el lector pueda cambiar el tamaño. Imágenes en `images/`, portada con `properties="cover-image"`. Marcas como en las restricciones; en el glosario cada entrada tiene `id="g-N"`.

- [ ] **Paso 1: pruebas que fallan:**
  - `test_alterna_es_de`: en cada `cNN.xhtml`, cada `p.es` va seguido inmediatamente de un `p.de` con el texto alemán de ese id (parseo con `xml.etree`).
  - `test_mimetype_primero_sin_comprimir`.
  - `test_css_sin_tamanos_fijos`: el CSS no contiene `px` ni `pt` en `font-size`.
  - `test_enlaces_glosario`: la marca de `{{g:1}}` es un `<a href="glosario.xhtml#g-1">` y `glosario.xhtml` contiene `id="g-1"`.
  - `test_xml_bien_formado`: todos los `.xhtml`, `.opf` y `.ncx` se parsean, con un texto que lleva `&` y `<`.
- [ ] **Pasos 2–4** como en T1.
- [ ] **Paso 5 (controlador):** commit `feat(bilingue): ebook con párrafos alternos español-alemán (kdp-skill#3)`.

### Tarea 4: `docx_lectura.py` (historia 5)

**Archivos:** crear `docx_lectura.py` y `test_docx_lectura.py` en `kdp-skill/scripts/bilingue/`.

**Interfaces:** `def generar_docx(libro: dict, salida: str) -> int` (devuelve filas de texto); CLI `python docx_lectura.py <bilingue.json> <salida.docx>`.

**Diseño:** python-docx. Primera página con instrucciones en alemán: «Bitte lesen Sie nur die rechte Spalte (Deutsch). Korrekturen bitte direkt im Text mit „Änderungen nachverfolgen“ oder als Kommentar. Die linke Spalte ist das spanische Original und bleibt unverändert.» Después una tabla de 3 columnas (`Nr.` con el id, `Español`, `Deutsch`), una fila por bloque `titulo`/`capitulo`/`parrafo` (las imágenes no van). Capítulos en negrita. Marcas `{{g:N}}` → «°». Página A4 apaisada, letra 10 pt.

- [ ] **Paso 1: pruebas que fallan:** `test_una_fila_por_parrafo` (3 bloques de texto + 1 imagen → tabla con 1 + 3 filas, y la celda `Deutsch` de la fila 2 es el texto alemán), `test_marca_como_grado` (sin `{{g:` en ninguna celda; `°` presente).
- [ ] **Pasos 2–4** como en T1.
- [ ] **Paso 5 (controlador):** commit `feat(bilingue): documento de lectura para el revisor nativo (kdp-skill#3)`.

### Tarea 5: `cubierta_bilingue.py` (historia 6)

Se especifica aparte (`docs/planes/kdp-skill-3-tarea-cubierta.md`) cuando se conozca el número de páginas del interior, porque el lomo depende de él.

### Proceso de traducción (historia 4, no es código)

1. Guía de estilo y glosario sacados del original (agente Sonnet) → `guia-estilo.md`, `glosario.json`.
2. Traducción por capítulos (agentes Sonnet, con la guía): `de/cNN.json` con los mismos ids.
3. Revisión de la traducción contra el original por otro modelo (Terra, GPT): informe con cada corrección (id, texto actual, propuesta, motivo).
4. El controlador aplica lo que acepta y deja en el informe qué corrigió y qué no.
5. `docs/bilingue-de/guia-estilo.md` e `docs/bilingue-de/informe-revision.md` al repo y enlazados en el ticket.
