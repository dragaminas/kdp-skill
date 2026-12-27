# Página de créditos de «El rompedor de burbujas»: plan de implementación

> **Para agentes:** se ejecuta tarea a tarea (superpowers:subagent-driven-development). Luna implementa, Terra revisa, el controlador hace los commits. Los pasos llevan casilla (`- [ ]`).

**Objetivo:** añadir la página de créditos al ebook, a la tapa blanda (108 páginas, con su cubierta) y a la edición bilingüe, sin cambiar nada más del libro.

**Arquitectura:** un módulo por formato en `kdp-skill/scripts/creditos/`, todos alimentados por la misma lista de párrafos, que se lee de un JSON guardado junto a la obra (fuera de git, porque puede llevar la dirección de Eric). Cada módulo trae su comprobador contra el fichero publicado. Las pruebas usan ficheros sintéticos: `obras/` no está en el repositorio.

**Herramientas:** Python 3.10 (`python`), PyMuPDF 1.28 (`import pymupdf as fitz`), `zipfile`, `unittest`, Inkscape 1.4, ReportLab y pypdf (ya usados en `bilingue/`).

**Especificación:** el ticket dragaminas/kdp-skill#14. Investigación: `docs/planes/investigacion/kdp-skill-14.md`.

## Historias

1. **Eric sabe qué debe llevar la página según la ley que le aplica.** Se demuestra: `docs/investigacion/pagina-de-creditos-ley.md`, con fuentes. (Controlador.)
2. **Quien abre el ebook ve la página de créditos después del título.** Tareas 1 y 2.
3. **Quien compra la tapa blanda la ve en el reverso del título.** Tarea 3.
4. **La cubierta cuadra con 108 páginas.** Tarea 4.
5. **La edición bilingüe lleva lo mismo en los dos idiomas.** Tarea 5.
6. **Eric solo tiene que subir los ficheros.** Tarea 6.

## Reglas globales

- No se toca ningún fichero existente de `obras/`. Las salidas van a `obras/El rompedor de burbujas/KDP-preparacion/creditos-2026-12/` (carpeta nueva del clon principal `C:/Users/Eric/Documents/Repos/kdp-skill/obras/`).
- La dirección, el correo y el texto de los créditos no se escriben en el repositorio: solo en `creditos.json`, dentro de esa carpeta.
- El texto de la novela no sale del PC: ninguna herramienta en línea.
- ISBN de la tapa blanda: `9798149232673`. Sello: `Independently published`. Papel crema: lomo = páginas × 0,0025 in.
- Ficheros en UTF-8. El código de las pruebas se copia tal cual.
- Pruebas: `cd kdp-skill/scripts/creditos && python -m unittest -v` (y `cd kdp-skill/scripts/bilingue && python -m unittest` en la tarea 5).
- El implementador no hace commit ni push, no toca el plan ni ficheros fuera de su tarea, y ante una duda la escribe en su informe y para.
- Informe obligatorio en `%TEMP%/kdp14/informe-tarea-<N>.md`: hora de inicio y fin, salida de las pruebas en rojo y en verde, ficheros cambiados, dudas.

## En qué fijarse al revisar

1. Un párrafo de créditos con `&`, `<` o comillas: debe salir escapado en el EPUB y literal en el PDF.
2. Un texto de créditos que no cabe en la página impresa: debe fallar con un error claro, no salirse del margen ni cortarse.
3. Un EPUB cuya ancla no aparece o aparece dos veces: error, sin escribir el destino.
4. Un `creditos.json` con un hueco sin rellenar (`[dirección]`, `PENDIENTE`): error, para que nada con huecos llegue a KDP.
5. El destino ya existe: no se sobrescribe en silencio un fichero fuera de la carpeta de entrega.

## Ficha de hechos (verificar en el código y en los ficheros)

- Interior publicado: `KDP-preparacion/publicacion-tapa-blanda/Interior-impreso-XIX-final.pdf`, 106 páginas de 396 × 612 pt. Página 1: título; página 2: capítulo I. Texto entre x=54 y x=345 en todas las páginas. Cuerpo Arial 11 pt. Folio: Arial 9 pt, centrado, línea base y=555, en todas las páginas (también la 1 y las ilustraciones).
- Lo monta `publicacion-tapa-blanda/montar-final.py` desde `publicacion-tapa-blanda/Interior-capitulos-parrafo-XIX-final.pdf` (98 páginas, con su folio propio, que se tapa con el rectángulo (180,545,220,559)) más 8 ilustraciones en las páginas 5, 8, 18, 51, 57, 64, 74 y 88: la 51 es `revision-capitulos/iglesia-gris.png`; las demás, `recursos/<k>-gris.png` con k = 1, 2, 3, 5, 6, 7, 8 por orden. Cada ilustración ocupa el rectángulo (36,36,360,540) con `keep_proportion=True`.
- EPUB publicado: `KDP-preparacion/publicacion-ebook/Libro-Kindle-XIX-final.epub`. Una sola sección, `OEBPS/sections/section0001.xhtml`. Título: `<p class="para0"><span class="span0">EL ROMPEDOR DE BURBUJAS</span></p>`, seguido de `<p class="para0 capitulo" id="cap-i">`. CSS en `OEBPS/styles/stylesheet.css`; `.capitulo` ya lleva `page-break-before: always`. `OEBPS/content.opf` tiene `<meta property="dcterms:modified">…</meta>`.
- Cubierta: `cubierta-106-300ppp.svg`, `viewBox="0 0 11.515 8.75"` en pulgadas. Máscara del lomo `rect3`; fondo del lomo `image1-0`; texto del lomo `text11-6` con `transform="rotate(-90)"`, cuyo `y` (5.8025384, igual en su `tspan`) es centro del lomo + 0,045; imagen del frente `image1` (x=5.8900061); elementos del frente: `_COVER_IDS` de `bilingue/cubierta_bilingue.py`.
- Bilingüe: `bilingue-de/bilingue.json` → `maqueta_enfrentada.maquetar` (209 páginas; créditos en la 2, cortesía en la 3, capítulo I en la 4) y `ebook_alterno.generar_epub` (`c00.xhtml` es el título).

---

### Tarea 1: texto de los créditos (historias 2, 3 y 5)

**Ficheros:** crear `kdp-skill/scripts/creditos/texto_creditos.py` y `kdp-skill/scripts/creditos/test_texto_creditos.py`.

**Interfaces:**
- Produce: `cargar_creditos(ruta: str, variante: str) -> list[str]`. El JSON es `{"<variante>": ["párrafo", "", "párrafo", ...]}`; la cadena vacía es una línea en blanco. Variantes que se usarán: `rompedor-impreso`, `rompedor-ebook`, `bilingue-impreso`, `bilingue-ebook`.
- Produce: `HUECOS = ("[", "]", "PENDIENTE", "TODO")`.
- Errores (`ValueError`, con el nombre de la variante en el mensaje): la variante no está; no es una lista de cadenas; no tiene ningún párrafo con texto; algún párrafo contiene una cadena de `HUECOS`; empieza o acaba en cadena vacía.

- [ ] **Paso 1: pruebas que fallan** (`test_texto_creditos.py`, clase `CargarCreditos`, JSON escrito en `tempfile.TemporaryDirectory()`):

```python
def test_devuelve_los_parrafos_de_la_variante(self):
    ruta = self._json({"rompedor-impreso": ["© 2026 Eric Cordero", "", "ISBN: 9798149232673"]})
    self.assertEqual(cargar_creditos(ruta, "rompedor-impreso"),
                     ["© 2026 Eric Cordero", "", "ISBN: 9798149232673"])

def test_variante_que_no_esta(self):
    ruta = self._json({"rompedor-impreso": ["a"]})
    with self.assertRaisesRegex(ValueError, "rompedor-ebook"):
        cargar_creditos(ruta, "rompedor-ebook")

def test_hueco_sin_rellenar(self):
    for texto in ("Edita: [dirección]", "PENDIENTE de Eric", "TODO"):
        ruta = self._json({"v": ["© 2026", texto]})
        with self.assertRaisesRegex(ValueError, "hueco"):
            cargar_creditos(ruta, "v")

def test_no_es_lista_de_cadenas(self):
    for valor in ("texto", ["a", 3], []):
        with self.assertRaises(ValueError):
            cargar_creditos(self._json({"v": valor}), "v")

def test_solo_lineas_en_blanco_o_blanco_en_los_extremos(self):
    for valor in (["", ""], ["", "a"], ["a", ""]):
        with self.assertRaises(ValueError):
            cargar_creditos(self._json({"v": valor}), "v")
```

- [ ] **Paso 2:** `cd kdp-skill/scripts/creditos && python -m unittest test_texto_creditos -v` → falla con `ModuleNotFoundError`.
- [ ] **Paso 3:** implementar `cargar_creditos` (lee con `encoding="utf-8"`).
- [ ] **Paso 4:** el mismo comando → `OK`, 5 pruebas.

### Tarea 2: créditos en el EPUB español (historia 2)

**Ficheros:** crear `kdp-skill/scripts/creditos/creditos_epub.py` y `kdp-skill/scripts/creditos/test_creditos_epub.py`.

**Interfaces:**
- Consume: `parrafos: list[str]` de la tarea 1.
- Produce: `ANCLA_ROMPEDOR = '<p class="para0"><span class="span0">EL ROMPEDOR DE BURBUJAS</span></p>'`, `SECCION = "OEBPS/sections/section0001.xhtml"`, `CSS = "OEBPS/styles/stylesheet.css"`, `OPF = "OEBPS/content.opf"`.
- Produce: `bloque_xhtml(parrafos: list[str]) -> str`: `<div class="creditos">` + un `<p class="creditos-p">texto</p>` por párrafo (texto con `html.escape(texto, quote=False)`); la cadena vacía da `<p class="creditos-p">&#160;</p>`; cierra con `</div>`. Sin saltos de línea entre etiquetas.
- Produce: `CSS_CREDITOS = "\n.creditos { page-break-before: always; break-before: page; margin-top: 3em; }\n.creditos-p { font-size: 0.85em; line-height: 1.3; margin: 0 0 0.5em 0; text-align: start; }\n"`.
- Produce: `insertar_creditos(epub_origen: str, epub_destino: str, parrafos: list[str], ancla: str = ANCLA_ROMPEDOR, modificado: str | None = None) -> None`. Inserta `bloque_xhtml(parrafos)` justo detrás de `ancla` en `SECCION`; añade `CSS_CREDITOS` al final de `CSS`; pone `modificado` (por defecto, ahora en UTC, formato `2026-12-27T16:00:00Z`) en `dcterms:modified` de `OPF`. Las demás entradas del ZIP salen byte a byte iguales y en el mismo orden; `mimetype` va primero y sin comprimir; el resto con `ZIP_DEFLATED`.
- Errores `ValueError`: el ancla no aparece exactamente una vez; `SECCION` ya contiene `class="creditos"`; `epub_destino` ya existe (`FileExistsError`). Si hay error, no se escribe el destino.
- Produce: `texto_plano(epub: str, sin_creditos: bool = False) -> str`: texto de `SECCION` sin etiquetas (`re.sub(r"<[^>]+>", "\n", …)`, `html.unescape`, líneas sin espacios sobrantes y sin líneas vacías, unidas con `\n`); con `sin_creditos=True` quita antes el `<div class="creditos">…</div>`.
- Produce: `comprobar(epub_nuevo: str, epub_viejo: str, parrafos: list[str]) -> list[str]`: lista de fallos, vacía si todo cuadra. Comprueba: mismas entradas y mismo orden; todas iguales byte a byte salvo `SECCION`, `CSS` y `OPF`; `texto_plano(nuevo, sin_creditos=True) == texto_plano(viejo)`; en `texto_plano(nuevo)` los párrafos con texto aparecen seguidos, en orden, justo después de la línea del título y antes de la línea `I`; `SECCION` nuevo es XML bien formado (`xml.etree.ElementTree.fromstring`).
- CLI: `python creditos_epub.py <origen.epub> <destino.epub> <creditos.json> <variante>` inserta, ejecuta `comprobar` e imprime `OK creditos_epub` o los fallos (y sale con código 1).

- [ ] **Paso 1: pruebas que fallan** (`test_creditos_epub.py`). Un ayudante `_epub_sintetico(ruta)` escribe un EPUB con `mimetype`, `META-INF/container.xml`, `OPF` (con `<meta property="dcterms:modified">2026-12-05T16:31:57Z</meta>`), `CSS` (`.capitulo { page-break-before: always; }`), `SECCION` (`<html xmlns="http://www.w3.org/1999/xhtml"><head><title>t</title></head><body>` + ancla + `<p class="para0 capitulo" id="cap-i"><span>I</span></p><p class="para1"><span>Papá no lloraba.</span></p></body></html>`) y `OEBPS/images/a.png` (bytes `b"\x89PNG-falso"`). `PARRAFOS = ["© 2026 Eric Cordero", "Todos los derechos reservados.", "", "ISBN (tapa blanda): 9798149232673", "Tom & Jerry <prueba>"]`.

```python
def test_los_creditos_van_justo_detras_del_titulo(self):
    insertar_creditos(self.origen, self.destino, PARRAFOS, modificado="2026-12-27T16:00:00Z")
    lineas = texto_plano(self.destino).split("\n")
    i = lineas.index("EL ROMPEDOR DE BURBUJAS")
    self.assertEqual(lineas[i + 1:i + 5], [p for p in PARRAFOS if p])
    self.assertEqual(lineas[i + 5], "I")

def test_el_resto_queda_igual(self):
    insertar_creditos(self.origen, self.destino, PARRAFOS, modificado="2026-12-27T16:00:00Z")
    self.assertEqual(texto_plano(self.destino, sin_creditos=True), texto_plano(self.origen))
    self.assertEqual(comprobar(self.destino, self.origen, PARRAFOS), [])
    with zipfile.ZipFile(self.origen) as a, zipfile.ZipFile(self.destino) as b:
        self.assertEqual(a.namelist(), b.namelist())
        self.assertEqual(a.read("OEBPS/images/a.png"), b.read("OEBPS/images/a.png"))
        self.assertEqual(b.infolist()[0].filename, "mimetype")
        self.assertEqual(b.infolist()[0].compress_type, zipfile.ZIP_STORED)
        self.assertIn("2026-12-27T16:00:00Z", b.read(OPF).decode("utf-8"))
        self.assertIn(".creditos {", b.read(CSS).decode("utf-8"))

def test_escapa_los_caracteres_especiales(self):
    self.assertIn("Tom &amp; Jerry &lt;prueba&gt;", bloque_xhtml(PARRAFOS))
    self.assertIn('<p class="creditos-p">&#160;</p>', bloque_xhtml(PARRAFOS))

def test_ancla_ausente_o_repetida_no_escribe_el_destino(self):
    with self.assertRaises(ValueError):
        insertar_creditos(self.origen, self.destino, PARRAFOS, ancla="<p>no está</p>")
    with self.assertRaises(ValueError):
        insertar_creditos(self.origen, self.destino, PARRAFOS, ancla="<span>")
    self.assertFalse(os.path.exists(self.destino))

def test_no_inserta_dos_veces_ni_sobrescribe(self):
    insertar_creditos(self.origen, self.destino, PARRAFOS)
    with self.assertRaises(FileExistsError):
        insertar_creditos(self.origen, self.destino, PARRAFOS)
    with self.assertRaises(ValueError):
        insertar_creditos(self.destino, self.destino + ".2", PARRAFOS)

def test_comprobar_detecta_un_cambio_en_el_texto(self):
    insertar_creditos(self.origen, self.destino, PARRAFOS)
    # copia con una palabra cambiada en el capítulo
    ...  # reescribir SECCION del destino cambiando "Papá" por "Mamá" en otro fichero
    self.assertNotEqual(comprobar(alterado, self.origen, PARRAFOS), [])
```

- [ ] **Paso 2:** `cd kdp-skill/scripts/creditos && python -m unittest test_creditos_epub -v` → falla con `ModuleNotFoundError`.
- [ ] **Paso 3:** implementar. El orden de entradas sale de `ZipFile.namelist()` del origen.
- [ ] **Paso 4:** el mismo comando → `OK`, 6 pruebas.

### Tarea 3: interior de 108 páginas (historia 3)

**Ficheros:** crear `kdp-skill/scripts/creditos/creditos_interior.py` y `kdp-skill/scripts/creditos/test_creditos_interior.py`.

**Interfaces:**
- Consume: `parrafos: list[str]` de la tarea 1.
- Constantes: `ANCHO, ALTO = 396, 612`; `X_TEXTO, X_FIN = 54, 345`; `Y_TOPE, Y_BASE = 51, 530`; `CUERPO, INTERLINEA = 9, 12`; `HUECO_FOLIO = (180, 545, 220, 559)`; `FOLIO_Y, FOLIO_CUERPO = 555, 9`; `CAJA_IMAGEN = (36, 36, 360, 540)`.
- Produce: `partir_lineas(parrafos: list[str], fuente: "fitz.Font", cuerpo: float = CUERPO, ancho: float = X_FIN - X_TEXTO) -> list[str]`: parte cada párrafo en líneas que caben en `ancho` (por palabras, con `fuente.text_length`); la cadena vacía da una línea vacía. Una palabra más ancha que `ancho` → `ValueError`.
- Produce: `montar_interior(base_pdf: str, ilustraciones_106: dict[int, str], salida: str, parrafos: list[str], fuente: str = "C:/Windows/Fonts/arial.ttf") -> int`. `ilustraciones_106` da, para cada página del interior de 106, la imagen de esa página. Devuelve el número de páginas. Resultado, con N = páginas de `base_pdf` + ilustraciones + 2:
  - página 1: la primera de `base_pdf`, con su folio tapado y el «1» estampado, igual que en `montar-final.py`;
  - página 2: los créditos, sin folio. Texto en `fuente` a 9 pt, alineado a la izquierda en x=54, con la última línea en la línea base y=530 y las anteriores cada 12 pt hacia arriba. Si la primera línea queda por encima de y=51+9 → `ValueError("los créditos no caben")`;
  - páginas 3 a N−1: las de antes (página p del interior de 106 → página p+1), con el folio nuevo; las ilustraciones, en `CAJA_IMAGEN` con `keep_proportion=True`, también con folio;
  - página N: en blanco, sin folio.
  - `salida` ya existe → `FileExistsError`. Se guarda con `garbage=4, deflate=True`.
- Produce: `texto_sin_folio(pagina: "fitz.Page") -> str`: `pagina.get_text()` sin la última línea si esa línea es solo dígitos, con `strip()`.
- Produce: `comprobar(nuevo_pdf: str, viejo_pdf: str, parrafos: list[str]) -> list[str]`: fallos, vacía si cuadra. Comprueba: páginas del nuevo = páginas del viejo + 2; todas de 396 × 612 pt; `texto_sin_folio` de la página 1 igual; para p de 2 a la última del viejo, `texto_sin_folio(nuevo[p+1]) == texto_sin_folio(viejo[p])` y el folio del nuevo es `str(p+1)`; en la página 2 del nuevo aparece cada párrafo con texto (comparando sin saltos de línea ni espacios repetidos) y no hay folio; la última página no tiene texto ni imágenes; las páginas del viejo sin texto (ilustraciones) tienen una imagen en el nuevo en p+1; todas las fuentes del nuevo están incrustadas (ninguna con extensión `n/a` en `get_fonts()`).
- CLI: `python creditos_interior.py <KDP-preparacion> <salida.pdf> <creditos.json> <variante>`: usa `publicacion-tapa-blanda/Interior-capitulos-parrafo-XIX-final.pdf`, las ilustraciones de la ficha de hechos y compara con `publicacion-tapa-blanda/Interior-impreso-XIX-final.pdf`; imprime `PAGINAS 108` y `OK creditos_interior`, o los fallos (código 1).

- [ ] **Paso 1: pruebas que fallan** (`test_creditos_interior.py`). Ayudantes: `_base(ruta, n=6)` crea con PyMuPDF un PDF de n páginas de 396 × 612 con el texto `Página base k` en (54, 80) y su folio `k` en (196, 555), ambos con `C:/Windows/Fonts/arial.ttf`; `_png(ruta)` guarda un `fitz.Pixmap(fitz.csGRAY, fitz.IRect(0, 0, 40, 60))` con `clear_with(128)`; `_viejo(base, ilustraciones, ruta)` monta el «interior de antes» (sin créditos) con el mismo bucle de `montar-final.py`. Con base de 6 páginas e ilustración en la página 3 del interior de antes (7 páginas), el nuevo tiene 9.

```python
def test_paginas_y_orden(self):
    n = montar_interior(self.base, {3: self.png}, self.salida, PARRAFOS)
    self.assertEqual(n, 9)
    d = fitz.open(self.salida)
    self.assertEqual(texto_sin_folio(d[0]), "Página base 1")
    self.assertIn("© 2026 Eric Cordero", d[1].get_text())
    self.assertEqual(texto_sin_folio(d[2]), "Página base 2")
    self.assertEqual(d[2].get_text().strip().split("\n")[-1], "3")
    self.assertEqual(texto_sin_folio(d[3]), "")          # ilustración, ahora en la 4
    self.assertEqual(len(d[3].get_images()), 1)
    self.assertEqual(d[8].get_text().strip(), "")        # última, en blanco
    self.assertEqual(len(d[8].get_images()), 0)

def test_creditos_sin_folio_y_dentro_de_la_caja(self):
    montar_interior(self.base, {3: self.png}, self.salida, PARRAFOS)
    pagina = fitz.open(self.salida)[1]
    lineas = pagina.get_text().strip().split("\n")
    self.assertFalse(lineas[-1].isdigit())
    for x0, y0, x1, y1, *_ in pagina.get_text("blocks"):
        self.assertGreaterEqual(x0, 53.5); self.assertLessEqual(x1, 345.5)
        self.assertGreaterEqual(y0, 51); self.assertLessEqual(y1, 536)

def test_comprobar_contra_el_interior_de_antes(self):
    _viejo(self.base, {3: self.png}, self.viejo)
    montar_interior(self.base, {3: self.png}, self.salida, PARRAFOS)
    self.assertEqual(comprobar(self.salida, self.viejo, PARRAFOS), [])

def test_comprobar_detecta_una_pagina_cambiada(self):
    # se monta el nuevo desde otra base con «Página base 4» cambiada por «Otra cosa»
    self.assertNotEqual(comprobar(salida_alterada, self.viejo, PARRAFOS), [])

def test_creditos_que_no_caben(self):
    with self.assertRaisesRegex(ValueError, "no caben"):
        montar_interior(self.base, {3: self.png}, self.salida, ["línea"] * 60)
    self.assertFalse(os.path.exists(self.salida))

def test_parrafo_largo_se_parte_y_el_vacio_deja_hueco(self):
    fuente = fitz.Font(fontfile="C:/Windows/Fonts/arial.ttf")
    lineas = partir_lineas(["palabra " * 30, "", "fin"], fuente)
    self.assertGreater(len(lineas), 3)
    self.assertEqual(lineas[-2:], ["", "fin"])
    self.assertTrue(all(fuente.text_length(l, fontsize=9) <= 291 for l in lineas))

def test_no_sobrescribe(self):
    montar_interior(self.base, {3: self.png}, self.salida, PARRAFOS)
    with self.assertRaises(FileExistsError):
        montar_interior(self.base, {3: self.png}, self.salida, PARRAFOS)
```

`PARRAFOS = ["© 2026 Eric Cordero", "Todos los derechos reservados. Queda prohibida, salvo excepción prevista en la ley, cualquier forma de reproducción, distribución, comunicación pública o transformación de esta obra sin contar con la autorización escrita del titular de los derechos.", "", "ISBN: 9798149232673"]`.

- [ ] **Paso 2:** `cd kdp-skill/scripts/creditos && python -m unittest test_creditos_interior -v` → falla con `ModuleNotFoundError`.
- [ ] **Paso 3:** implementar siguiendo el bucle de `montar-final.py` (está en la ficha de hechos; el fichero real, en `C:/Users/Eric/Documents/Repos/kdp-skill/obras/El rompedor de burbujas/KDP-preparacion/publicacion-tapa-blanda/montar-final.py`, solo lectura).
- [ ] **Paso 4:** el mismo comando → `OK`, 7 pruebas.

### Tarea 4: cubierta para otro número de páginas (historia 4)

**Ficheros:** crear `kdp-skill/scripts/creditos/cubierta_paginas.py` y `kdp-skill/scripts/creditos/test_cubierta_paginas.py`.

**Interfaces:**
- Consume de `kdp-skill/scripts/bilingue/cubierta_bilingue.py` (se importa añadiendo esa carpeta a `sys.path`): `lomo_pulgadas(paginas: int) -> float`, `_buscar_id`, `_envolver_portada(raiz, delta)`, `_numero(valor) -> str`.
- Produce: `generar_svg_paginas(svg_origen: str, paginas: int) -> str`. Solo geometría, sin cambiar textos: `width` = `<11.25 + lomo>in` y `viewBox` `0 0 <ancho> 8.75`; `image1.x += delta` con `delta = lomo - 0.265`; `rect3`: `x=5.625`, `width=lomo`; `image1-0`: `x=5.275`, `width=lomo+0.7`; `_envolver_portada(raiz, delta)`; `text11-6` y sus `tspan`: `y = 5.625 + lomo/2 + 0.045`. Falta alguno de esos `id` → `ValueError` con el `id`. `paginas < 79` → `ValueError` (KDP no admite texto en el lomo).
- Produce: `exportar_pdf(svg_texto: str, svg_salida: str, pdf_salida: str, inkscape: str = "C:/Program Files/Inkscape/bin/inkscape.exe") -> None`: escribe el SVG (UTF-8, `newline="\n"`) y llama a Inkscape con `--export-type=pdf --export-text-to-path --export-filename=<pdf>`, `check=True`, `timeout=600`. Si algún destino existe → `FileExistsError`.
- Produce: `comprobar(pdf: str, paginas: int, ppp_minimo: float = 300.0) -> list[str]`: una página; ancho = (11.25 + paginas × 0.0025) × 72 pt y alto 630 pt, con tolerancia 0,05 pt; cada imagen de `get_image_info(xrefs=True)` con `xref != 0` tiene al menos `ppp_minimo` en los dos ejes (píxeles / pulgadas que ocupa); no hay texto extraíble.
- CLI: `python cubierta_paginas.py <svg_origen> <paginas> <svg_salida> <pdf_salida>` → imprime `LOMO 0.27 ANCHO 11.52` y `OK cubierta_paginas`, o los fallos (código 1).

- [ ] **Paso 1: pruebas que fallan** (`test_cubierta_paginas.py`; el SVG sintético es `SVG_SINTETICO` de `bilingue/test_cubierta_bilingue.py`, copiado, con `x="-2.548" y="5.8025384"` en `text11-6` y en su `tspan`):

```python
def test_108_paginas(self):
    raiz = ET.fromstring(generar_svg_paginas(self.svg, 108))
    self.assertEqual(raiz.get("width"), "11.52in")
    self.assertEqual(raiz.get("viewBox"), "0 0 11.52 8.75")
    self.assertAlmostEqual(float(raiz.find(".//*[@id='rect3']").get("width")), 0.27)
    self.assertAlmostEqual(float(raiz.find(".//*[@id='image1']").get("x")), 5.8950061, places=4)
    lomo = raiz.find(".//*[@id='text11-6']")
    self.assertAlmostEqual(float(lomo.get("y")), 5.805, places=4)
    self.assertEqual(lomo[0].text, "Texto del lomo")           # el texto no cambia
    grupo = [g for g in raiz.iter(f"{{{SVG_NS}}}g") if g.get("transform") == "translate(0.005,0)"]
    self.assertEqual(len(grupo), 1)
    self.assertEqual(len(list(grupo[0])), 7)

def test_106_paginas_deja_la_geometria_como_estaba(self):
    raiz = ET.fromstring(generar_svg_paginas(self.svg, 106))
    self.assertEqual(raiz.get("viewBox"), "0 0 11.515 8.75")
    self.assertAlmostEqual(float(raiz.find(".//*[@id='image1']").get("x")), 5.8900061, places=4)

def test_falta_un_elemento(self):
    # SVG sin text11-6
    with self.assertRaisesRegex(ValueError, "text11-6"):
        generar_svg_paginas(sin_lomo, 108)

def test_menos_de_79_paginas(self):
    with self.assertRaises(ValueError):
        generar_svg_paginas(self.svg, 78)

def test_comprobar_mide_el_pdf(self):
    # PDF de una página de 829.44 x 630 pt hecho con PyMuPDF, sin imágenes
    self.assertEqual(comprobar(pdf_108, 108), [])
    self.assertNotEqual(comprobar(pdf_108, 106), [])
```

- [ ] **Paso 2:** `cd kdp-skill/scripts/creditos && python -m unittest test_cubierta_paginas -v` → falla con `ModuleNotFoundError`.
- [ ] **Paso 3:** implementar.
- [ ] **Paso 4:** el mismo comando → `OK`, 5 pruebas.

### Tarea 5: créditos en la edición bilingüe (historia 5)

**Ficheros:** modificar `kdp-skill/scripts/bilingue/maqueta_enfrentada.py` (`_creditos`), `kdp-skill/scripts/bilingue/ebook_alterno.py` (`generar_epub`, `_content_opf`) y sus pruebas `test_maqueta_enfrentada.py` y `test_ebook_alterno.py`.

**Interfaces:**
- `libro["creditos"]: list[str]` (opcional): párrafos de la página de créditos, español y alemán seguidos. Sin esa clave, todo sale como hoy.
- `maqueta_enfrentada._creditos(pdf, libro)`: con `libro["creditos"]`, dibuja esos párrafos con `CREDIT_STYLE` desde y=560 hacia abajo, con 6 pt entre párrafos y 12 pt por cada cadena vacía; si baja de `MARGIN_BOTTOM` → `ValueError("los créditos no caben")`. El número de páginas no cambia.
- `ebook_alterno.generar_epub`: con `libro["creditos"]`, añade `OEBPS/creditos.xhtml` (título `Créditos / Impressum`, un `<p class="creditos">` por párrafo, escapado; la cadena vacía da `<p class="creditos">&#160;</p>`), lo declara en el manifiesto con `id="creditos"` y lo pone en el `spine` justo detrás de `c00`. No entra en el índice.

- [ ] **Paso 1: pruebas que fallan**, añadidas a las clases existentes:

```python
# test_maqueta_enfrentada.py
def test_creditos_del_libro_van_en_la_pagina_2_sin_cambiar_el_total(self):
    sin = maquetar(libro, dir_imagenes, salida_a)["paginas"]
    libro["creditos"] = ["© 2026 Eric Cordero", "Todos los derechos reservados.", "", "Alle Rechte vorbehalten."]
    con = maquetar(libro, dir_imagenes, salida_b)["paginas"]
    self.assertEqual(sin, con)
    texto = PdfReader(salida_b).pages[1].extract_text()
    self.assertIn("Alle Rechte vorbehalten.", texto)
    self.assertNotIn("Traducción al alemán", texto)

def test_creditos_que_no_caben(self):
    libro["creditos"] = ["línea"] * 80
    with self.assertRaisesRegex(ValueError, "no caben"):
        maquetar(libro, dir_imagenes, salida)

# test_ebook_alterno.py
def test_creditos_detras_del_titulo(self):
    libro["creditos"] = ["© 2026 Eric Cordero", "", "Alle Rechte vorbehalten. <&>"]
    generar_epub(libro, dir_imagenes, None, salida)
    with zipfile.ZipFile(salida) as z:
        opf = z.read("OEBPS/content.opf").decode("utf-8")
        self.assertLess(opf.index('idref="c00"'), opf.index('idref="creditos"'))
        self.assertLess(opf.index('idref="creditos"'), opf.index('idref="c01"'))
        self.assertIn("Alle Rechte vorbehalten. &lt;&amp;&gt;", z.read("OEBPS/creditos.xhtml").decode("utf-8"))

def test_sin_creditos_no_hay_fichero(self):
    generar_epub(libro, dir_imagenes, None, salida)
    with zipfile.ZipFile(salida) as z:
        self.assertNotIn("OEBPS/creditos.xhtml", z.namelist())
```

- [ ] **Paso 2:** `cd kdp-skill/scripts/bilingue && python -m unittest -v` → fallan las 4 nuevas.
- [ ] **Paso 3:** implementar.
- [ ] **Paso 4:** el mismo comando → `OK`, 35 pruebas.

### Tarea 6: carpeta de entrega y LEEME (historia 6)

**Ficheros:** crear `kdp-skill/scripts/creditos/generar_entrega.py` y `kdp-skill/scripts/creditos/test_generar_entrega.py`; el `LEEME.md` va en la carpeta de entrega (fuera de git).

**Interfaces:**
- Consume: `cargar_creditos` (t1), `creditos_epub.insertar_creditos` y `comprobar` (t2), `creditos_interior.montar_interior` y `comprobar` (t3), `cubierta_paginas.generar_svg_paginas`, `exportar_pdf` y `comprobar` (t4), `maquetar` y `generar_epub` con `libro["creditos"]` (t5).
- Produce: `generar(obra: str, creditos_json: str, entrega: str) -> dict[str, list[str]]`: crea en `entrega` (debe estar vacía salvo `creditos.json` y `LEEME.md`) `El-rompedor-de-burbujas-ebook-creditos.epub`, `Interior-108-paginas-creditos.pdf`, `Cubierta-108-paginas-300ppp.pdf`, `cubierta-108-300ppp.svg`, `bilingue-de/Interior-bilingue-creditos.pdf`, `bilingue-de/Der-Blasenbrecher-bilingue-creditos.epub` y `comprobacion.txt`; devuelve los fallos por fichero. CLI: `python generar_entrega.py <obra> <creditos.json> <entrega>`, código 1 si hay algún fallo.
- La comprobación de la bilingüe: mismas páginas que `bilingue-de/Interior-bilingue-5.5x8.5.pdf` y mismo texto en todas menos la 2.

- [ ] **Paso 1:** prueba `test_entrega_no_vacia_falla` (una carpeta con un PDF dentro → `FileExistsError`) y `test_nombres_de_salida` (constante `SALIDAS` con los seis nombres de arriba).
- [ ] **Paso 2-4:** rojo, implementar, verde.
- [ ] **Paso 5:** `LEEME.md` con los pasos exactos en KDP (ebook, tapa blanda y, aparte, la bilingüe), para alguien que no da nada por sabido.

## Commits (los hace el controlador)

Uno por tarea: `feat(creditos): <qué> (kdp-skill#14)`, con los dos ficheros de la tarea.
