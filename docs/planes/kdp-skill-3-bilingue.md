# Edición bilingüe español-alemán de «El rompedor de burbujas»: plan de implementación

> **Sustituido** (2026-12-09, en el PC) por `kdp-skill-3-edicion-bilingue.md`: el texto fuente es el ebook publicado (`Libro-Kindle-XIX-final.epub`) y la maqueta enfrentada se hace con reportlab (en el PC no hay LaTeX). Se conserva como referencia.

> **Para agentes:** usar superpowers:subagent-driven-development o superpowers:executing-plans, tarea a tarea. **Se ejecuta en el PC de Eric** (`necesita:pc`): allí están el texto fuente y las herramientas. Este VPS no tiene ni lo uno ni lo otro (ver «Por qué en el PC»).

**Objetivo:** interior enfrentado (PDF), ebook con párrafos alternos (EPUB), glosario, cubierta bilingüe y hoja de campos de KDP, a partir de una traducción revisada y leída por un nativo.

**Arquitectura:** un único fichero alineado `bilingue/alineado.json` (lista de párrafos `{id, cap, es, de}`) es la fuente de todo. Se construye una vez desde el texto publicado, se congela con su sha256 y de él salen el PDF (LaTeX `reledpar`), el EPUB y el DOCX para el lector. La traducción se hace por capítulos y se escribe solo en el campo `de`.

**Herramientas:** Python 3 (biblioteca estándar + `pytest`), LuaLaTeX con `reledmac`/`reledpar`, poppler (`pdftotext`, `pdfinfo`), LibreOffice (`soffice`), Kindle Previewer.

**Especificación:** el ticket kdp-skill#3 (historias 1–8) e investigación `docs/investigacion/ediciones-bilingues.md` (resumen en `docs/planes/investigacion/kdp-skill-3.md`).

## Por qué en el PC

| Necesidad | VPS eulernest | PC de Eric |
|---|---|---|
| Texto publicado (`obras/El rompedor de burbujas/maqueta`, `obras/Versiones_md/El rompedor de burbujas - revision.md`) | no está (ni en Drive) | sí |
| Ilustración de la cubierta | no | sí |
| LuaLaTeX + reledpar, LibreOffice, pandoc | no instalados, sin sudo | instalables (MiKTeX/TeX Live) |
| Kindle Previewer (historia 2) | no existe para Linux | sí |

## Restricciones globales

- Nunca tocar `Repos/RompedorDeBurbujas/Rompedor_de_Burbujas_Castillo_Puche_final.odt`. Fuente: la edición publicada (maqueta / `revision.md`).
- Título alemán provisional: «Der Blasenbrecher» (lo confirma el lector nativo). Franja: «Edición bilingüe Español–Deutsch».
- Formato papel: 5,5 × 8,5 in (13,97 × 21,59 cm), sin sangrado; español en página par (izquierda), alemán en impar (derecha).
- Traducción: por un modelo con la guía de estilo; revisión por un modelo distinto; el humano manda. Todo el texto alemán vive en `alineado.json`; ningún otro fichero lo copia a mano.
- Misma entrada para el traductor y el revisor: `alineado.json` congelado + `guia-estilo.md`, con su sha256 en el informe.
- El código va en `kdp-skill/scripts/bilingue/`; las pruebas en `tests/bilingue/`; los productos (texto, PDF, EPUB) en `obras/El rompedor de burbujas/bilingue-de/` del PC (fuera de este repo, son obra de Eric).

## Foco de revisión

1. Un párrafo español muy largo frente a uno alemán más largo aún: la página no debe desbordar ni descolocar las parejas siguientes (prueba `test_parejas_alineadas` con el capítulo más largo).
2. Diálogos con raya (—) y comillas latinas «»: se conservan en ambos idiomas y en los tres formatos.
3. Párrafo vacío o de solo separador (`* * *`): se trata como separador en los dos lados, nunca se desemparejan.
4. Término del glosario dentro de otra palabra (p. ej. «botella» en «botellas» sí, «coño» no en «coñac»): la marca respeta los límites de palabra.
5. Ilustraciones de los capítulos: aparecen una vez, en la página española, y no en el alemán duplicadas.

---

### Tarea 0: Entorno del PC (historia: todas)

- [ ] Comprobar y anotar las versiones: `lualatex --version`, `kpsewhich reledpar.sty`, `pdftotext -v`, `soffice --version`, `python -m pytest --version`. Si falta algo, instalarlo (MiKTeX con instalación de paquetes al vuelo vale).
- [ ] Commit: `docs(bilingue): versiones de herramientas en el PC (kdp-skill#3)` con `docs/planes/investigacion/kdp-skill-3.md` ampliado.

### Tarea 1: Extraer el texto alineable (historia 1)

**Archivos:** crear `kdp-skill/scripts/bilingue/extraer.py`, `tests/bilingue/test_extraer.py`.

**Interfaz producida:** `extraer(md: str) -> list[dict]` con claves `id` (`"c01-p001"`), `cap` (int, 1–19), `tipo` (`"titulo" | "parrafo" | "separador" | "imagen"`), `es` (str), `de` (str, vacía). CLI: `python extraer.py ENTRADA.md SALIDA.json` escribe la lista y `SALIDA.json.sha256`.

- [ ] Pruebas: `test_capitulos_numerados` (un md con `# I` y `# II` y dos párrafos cada uno → 6 elementos, `cap` 1 y 2, ids `c01-p000`…); `test_separador` (`* * *` → `tipo == "separador"`); `test_imagen` (`![x](img.png)` → `tipo == "imagen"`, `es == "img.png"`); `test_no_pierde_texto` (unir los `es` de tipo párrafo da el texto de los párrafos del md, sin espacios sobrantes).
- [ ] Ejecutar `python -m pytest tests/bilingue/test_extraer.py -v`: rojo, implementar, verde.
- [ ] Ejecutar sobre `revision.md` y comprobar con un script: 19 capítulos, primer y último párrafo iguales a los del md, ~17.650 palabras en español.
- [ ] Commit: `feat(bilingue): extraer el texto publicado a párrafos alineables (kdp-skill#3)`.

### Tarea 2: Guía de estilo (historia 4)

- [ ] Un subagente lee los capítulos I, X y XIX y escribe `bilingue-de/guia-estilo.md`: narrador niño en primera persona, frases cortas (media 7 palabras), registro oral cubano, tacos («carajo», «coño») sin suavizar, cubanismos que **no** se traducen (van al glosario), «tú» → «du», raya de diálogo → comillas alemanas „…“ o raya (decidir una y escribirla), nombres propios sin traducir. Con 10 pares de ejemplo es→de.
- [ ] Copiar la guía al ticket (comentario). Commit de la guía en `docs/planes/kdp-skill-3-guia-estilo.md`.

### Tarea 3: Traducir por capítulos (historia 4)

**Archivos:** crear `kdp-skill/scripts/bilingue/rellenar.py` (`rellenar(alineado: list[dict], cap: int, traduccion: dict[str, str]) -> list[dict]`, falla si sobra o falta un id del capítulo).

- [ ] Prueba `test_rellenar_ids_exactos`: con un id de más o de menos lanza `ValueError` con el id en el mensaje.
- [ ] El traductor (un modelo) recibe por capítulo: guía + JSON `{id: es}` del capítulo; devuelve `{id: de}`. 19 llamadas, una por capítulo, cada una con su commit `chore(bilingue): traducción del capítulo N`.

### Tarea 4: Revisión por un segundo modelo (historia 4)

- [ ] Otro modelo (distinto del traductor) recibe el mismo `alineado.json` congelado (sha256 en el informe) y la guía; devuelve por capítulo una lista `{id, problema, propuesta}`. Se aplican las propuestas aceptadas con `rellenar`.
- [ ] Informe `docs/planes/kdp-skill-3-revision-traduccion.md`: sha256 de la entrada, modelos, número de cambios, tabla de ejemplos (original, traducción, corrección). Copiarlo al ticket.

### Tarea 5: Glosario y marcas (historia 3)

**Archivos:** `kdp-skill/scripts/bilingue/glosario.py`, `tests/bilingue/test_glosario.py`, datos `bilingue-de/glosario.json` (`[{termino, explicacion_de}]`, 10–20 entradas: guagua, mijo, bodega, tremendo, carajo, coño, botella… sacadas del texto).

**Interfaz:** `marcar(texto: str, terminos: list[str]) -> str` envuelve cada aparición (límite de palabra, sin distinguir mayúsculas, plural en -s/-es) en `\gl{…}` para LaTeX; `marcar_html` en `<span class="gl">…</span>`.

- [ ] Pruebas: `test_marca_plural` («botellas» → marcado), `test_no_marca_dentro` («coñac» no se marca), `test_cada_termino_aparece` (cada término del glosario aparece al menos una vez en algún `es`; si no, la prueba lo nombra).

### Tarea 6: Archivo para el lector nativo (historia 5)

- [ ] `kdp-skill/scripts/bilingue/docx_lector.py`: HTML con tabla de dos columnas (es | de) por capítulo → `soffice --headless --convert-to docx`. Salida `bilingue-de/Der-Blasenbrecher-para-revisar.docx`, con la pregunta del título alemán en la primera página.
- [ ] Pedido a Eric en la sala (historia 5): mandar el archivo; respuesta «ya la leyó, con estos cambios». Sus cambios entran con `rellenar` y un commit por tanda.

### Tarea 7: Interior enfrentado (historia 1)

**Archivos:** `kdp-skill/scripts/bilingue/latex.py` (`a_latex(alineado, glosario) -> str`), plantilla `kdp-skill/scripts/bilingue/plantilla.tex`, prueba `tests/bilingue/test_parejas.py`.

- [ ] Prueba automática `test_parejas_alineadas`: compila el PDF; para cada pareja de páginas (par, impar) con `pdftotext -f N -l N`, toma los números de párrafo que `latex.py` imprime en el margen interior (marcas `[c01-p003]` en gris 6 pt, o su número de línea de reledmac) y comprueba que el conjunto de la izquierda es igual al de la derecha. Además `pdfinfo`: tamaño 396 × 612 pt.
- [ ] Plantilla: `\documentclass{book}`, `geometry` 5,5×8,5 in, `reledmac`+`reledpar`, `\begin{pages}\begin{Leftside}\beginnumbering\pstart…\pend\endnumbering\end{Leftside}\begin{Rightside}…\end{Rightside}\end{pages}\Pages` por capítulo; ilustraciones solo en el lado izquierdo; glosario en alemán al final con `\gl` en cursiva y un asterisco.
- [ ] Mirar a ojo el capítulo más largo (foco de revisión 1).

### Tarea 8: Ebook con párrafos alternos (historia 2)

- [ ] `kdp-skill/scripts/bilingue/epub.py`: EPUB 3 reflowable, un XHTML por capítulo, cada párrafo `<p lang="es">` seguido de `<p lang="de" class="de">` (cursiva o sangría distinta), sin tamaños de letra fijos en px, glosario enlazado, nav por capítulos, portada.
- [ ] Prueba `test_epub_alterna`: abre el zip y comprueba que los `<p>` alternan es/de con los mismos ids y que no hay `font-size` en px en el CSS.
- [ ] Abrir en Kindle Previewer (PC): captura de un capítulo a dos tamaños de letra.

### Tarea 9: Cubierta bilingüe (historia 6)

- [ ] Con la ilustración de la cubierta publicada: título «El rompedor de burbujas / Der Blasenbrecher», franja «Edición bilingüe Español–Deutsch»; ancho del lomo con la calculadora de KDP para el número final de páginas (papel blanco). PDF de cubierta + JPG del ebook (1600×2560).

### Tarea 10: Hoja de KDP y entrega (historias 7 y 8)

- [ ] `docs/planes/kdp-skill-3-hoja-kdp.md`: idioma (español; mencionar alemán en descripción y palabras clave), título/subtítulo, autor, colaborador traductor, descripción en alemán, 7 palabras clave, categorías, ISBN gratuito de KDP, **declaración de contenido generado por IA: traducción con ayuda de IA**, precios elegidos por Eric con `docs/competencia-bilingue-de.md`.
- [ ] Pedido a Eric: interior, cubierta, ebook y hoja; publica él.
