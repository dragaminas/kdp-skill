# Ediciones bilingües en KDP (español enfrentado al alemán o al inglés)

Investigación del 2026-12-09 (inicio 21:32, fin ver informe). Marcas: **verificado** = leído en la página original durante esta investigación; **no verificado** = sale de un resumen de buscador o de memoria, hay que comprobarlo antes de decidir con ello.

## Pregunta y decisiones que dependen de ella

**Pregunta.** ¿Merece la pena publicar en Amazon KDP ediciones bilingües de obras de Eric (español a una página, alemán o inglés enfrente) para quien aprende español, sobre todo alemanes que viajan a España? ¿Qué obra y qué formato?

**Decisiones:**

1. Si se hace o no.
2. Par de idiomas primero: es-de o es-en.
3. Texto: cuentos cortos o novela («El rompedor de burbujas»).
4. Nivel (A2, B1...) y si hay que adaptar el texto.
5. Formato: página enfrentada, párrafos alternos, glosario, audio.
6. Precio y canal: Amazon.de, Amazon.com.

## Estado del arte

### Nivel 1. Mercado y demanda

| Hallazgo | Dato | Certeza | Fuente |
|---|---|---|---|
| Estudiantes de español en Alemania | 554.423 (informe Cervantes 2017, citado en una infografía de 2018); 5.º país del mundo tras EE. UU., Brasil, Francia e Italia. Es una cifra vieja | no verificado (resumen de buscador) | https://www.educacionfpydeportes.gob.es/mexico/gl/dam/jcr:de366b26-2840-417b-b006-5b4723ad3551/2018--infografia---el-espanol-en-el-mundo.pdf |
| Estudio de Cervantes sobre el español en Alemania (escuela, universidad, enseñanza no reglada) | Existe; el PDF no se pudo leer como texto, no se extrajeron cifras | no verificado | https://cvc.cervantes.es/LENGUA/espanol_europa/espanol_alemania/demolinguistica_espanol_alemania.pdf |
| Español global 2025 | ~635 millones de hablantes; estudiantes +1,5 % entre 2024 y 2025 | no verificado (prensa) | https://es.euronews.com/2025/10/28/el-espanol-suma-30-millones-de-hablantes-y-alcanza-los-635-millones-en-el-mundo |
| Turismo a España 2025 | 96,8 millones de turistas (máximo); Alemania es tercer país emisor, +0,6 % sobre 2024. Cifra absoluta de alemanes no confirmada (una ficha de Turespaña da 11,9 M, probablemente de 2024) | no verificado (resumen de buscador) | https://ine.es/dyngs/Prensa/FRONTUR1225.htm?print=1 |
| Alemanes con español conversacional | 2 % en 2012, 3 % en 2024 | no verificado | https://languageknowledge.eu/countries/germany/languages/spanish |
| Cifras de Volkshochschule (VHS) y de escuelas actuales | No encontradas | sin dato | — |
| Quién compra paralelos | Estudiantes autodidactas y de curso. Los alumnos de nivel muy bajo se cansan con el texto paralelo; los libros bilingües funcionan mejor desde nivel intermedio, cuando se entiende ya la mitad del texto (guía de la Open University) | no verificado | https://www.open.edu/openlearncreate/mod/page/view.php?id=240227 |
| Evidencia de aprendizaje | Zhang y Webb (2019): leer texto bilingüe produce más retención de vocabulario que leer solo la lengua meta. Casi toda la evidencia es de vocabulario, no de comprensión de adultos; no hay ensayos grandes | no verificado | https://scholarspace.manoa.hawaii.edu/items/ec13292c-a15e-4c6f-b591-ee63fd0c9cee |

**Lectura.** Hay demanda estable de lecturas para quien aprende español y Alemania es un mercado grande, pero no se encontró ninguna cifra de ventas del nicho «bilingüe es-de» ni de cuánto compran los turistas. La hipótesis «alemanes que viajan a España» es de marketing, no un dato: el turista no es el comprador natural, el que estudia sí.

### Nivel 2. Herramientas, reglas y derechos

| Tema | Hallazgo | Certeza | Fuente |
|---|---|---|---|
| Traducciones en KDP | El traductor y el autor original se acreditan en el campo de colaboradores. Una traducción hecha con IA **hay que declararla** aunque se edite después; si Eric traduce él y solo usa IA para revisar, no hace falta declararlo | verificado | https://kdp.amazon.com/en_US/help/topic/G200672390 |
| Derechos | Son obras de Eric: no hace falta permiso. Para una traducción de un tercero (o de la novela ya publicada con sello «Independently published») habría que ser el titular de los derechos de traducción | verificado (reglas generales de KDP) | misma fuente |
| Márgenes de tapa blanda | Interior 24–150 págs.: 0,375 in; 151–300: 0,5 in; 301–500: 0,625 in. Exterior mínimo 0,25 in (0,375 con sangrado) | verificado | https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6 |
| Costes de impresión (tinta negra, tamaño normal) | Amazon.de: 24–110 págs. 2,05 € fijos; 110–828 págs. 0,75 € + 0,012 €/pág. Amazon.com: 1,00 $ + 0,012 $/pág. Precio mínimo al 60 % de regalía: coste de impresión ÷ 0,60 | verificado | https://kdp.amazon.com/en_US/help/topic/G201834340 |
| Ebook reflowable y dos columnas | Kindle reduce a una columna el texto de dos columnas en horizontal cuando se agranda la letra; KDP pide una sola columna en reflowable. Las tablas con texto largo ajustado dan problemas de conversión | no verificado (resumen de buscador de páginas de KDP) | https://kdp.amazon.com/en_US/help/topic/GNY87A6WM6EK6YEE |
| Ebook de maquetación fija | Todo el libro es fijo o todo es reflowable; la letra no se puede agrandar. «Facing pages» es un ajuste de la herramienta de cómics y libros infantiles de Kindle Create, pensada para imágenes. Existe una vía manual con EPUB propio y texto vivo | no verificado (resumen de buscador) | https://kdp.amazon.com/en_US/help/topic/G201217150 |
| LaTeX `reledpar` | Maqueta texto paralelo en columnas o en páginas enfrentadas; licencia LPPL 1.3; versión 2.25.10 del 2025-05-13. Está pensado para ediciones críticas, curva de aprendizaje alta | verificado | https://ctan.org/pkg/reledpar |
| Vellum, Atticus, Pandoc | No se investigó si admiten páginas enfrentadas. Hasta donde sé, ninguno tiene una función de texto paralelo | no verificado | — |

**Lectura.** El ebook es el punto débil: en reflowable no se pueden enfrentar páginas. Lo realista es **párrafos alternos** (español, alemán, español, alemán), o un EPUB de maquetación fija hecho a mano, que renuncia a cambiar el tamaño de letra. La tapa blanda sí admite página enfrentada. Eric ya trabaja con ODT a PDF; una tabla de dos columnas por párrafo (o dos flujos de texto en un PDF) vale sin aprender LaTeX.

### Nivel 3. Competencia

No se pudo ver Amazon (bloqueado, 503): **no hay rangos de ventas ni recuentos de reseñas actuales**. Lo que sigue sale de páginas de editoriales y librerías.

| Título | Par | Formato y nivel | Precio visto | Certeza | Fuente |
|---|---|---|---|---|---|
| Olly Richards, «Short Stories in Spanish for Beginners» (+ vol. 2 e «Intermediate Learners») | es-en; hay edición alemana («Kurzgeschichten auf Spanisch für Anfänger») | 8 cuentos escritos para el curso, A2–B1; edición con traducción | 10,99 £ (Hachette UK); 14,99 $; unos 19,99 € en un minorista neerlandés | no verificado | https://www.hachette.co.uk/titles/olly-richards/short-stories-in-spanish-for-beginners/9781473683259/ |
| Lingo Mastery, «Spanish Short Stories for Beginners» (20 cuentos) | es-en | 210 págs.; resumen en español e inglés tras cada cuento de 4 págs.; algún comprador lo juzga de nivel intermedio. ~2.600 reseñas en Amazon según Fakespot (abril de 2024) | — | no verificado | https://www.goodreads.com/book/show/39009475 |
| María Gonzales, «Spanisch lernen mit Kurzgeschichten» (Eulogia) | es-de | 30 cuentos A1, 200 págs., con vocabulario; ebook 9,99 € y papel 14,90 € | 9,99 € / 14,90 € | verificado | https://www.hugendubel.de/de/ebook_epub/maria_gonzales-spanisch_lernen_mit_kurzgeschichten-50735822-produkt-details.html |
| PONS, «Spanisch lernen mit Kurzgeschichten» | es-de | 216 págs., principiantes | — | no verificado | https://www.ebay.de/p/28054820053 |
| dtv zweisprachig, «Cuentos brevísimos» y «Minificciones» | es-de, paralelo línea a línea | 74 y 89 microtextos de autores reales (Borges, Cortázar...); «para avanzados» | 12,00 € (D) | no verificado | https://dtv.de/product/15f3eccb96cb411d858874ab8a7c4a91/pdf-download |
| dtv zweisprachig, «Primeras lecturas» | es-de paralelo | textos cortos para principiantes | — | no verificado | https://www.ebay.de/p/4242976 |
| Compact Sprachwelten, «Sonrisa con prisa» y otros | es-de | cuentos de autores nativos escritos para A2 | — | no verificado | https://www.hugendubel.de/de/taschenbuch/alexander_grimm_ana_lopez_toribio_ana_de_santiago_moro_manuel_vila_baleato-las_gallinas_de_mi_tia_yolanda-42303704-produkt-details.html |
| Hueber, «Literatura hispánica de Fácil Lectura», Colección Andar.es | monolingüe, A2 | clásicos simplificados, no bilingües | 9–20 € | no verificado | https://shop.hueber.de/en/sprache-lernen/spanisch/lekture/levels/a2.html |
| Penguin Parallel Text, «Short Stories in Spanish» (J. R. King); Dover Dual Language | es-en | autores reales (Borges, García Márquez...); intermedio–avanzado | — | no verificado | https://www.penguinrandomhouse.com/books/332930/short-stories-in-spanish-by-edited-by-john-r-king/9780140265415/ |

**Hueco (hipótesis a validar):**

- es-de con autor latinoamericano real y literatura de verdad a nivel A2–B1: lo que aparece son cuentos escritos para el curso (Richards, Gonzales, Compact) o literatura real pero para avanzados y en microtextos (dtv). No encontré un cuento largo literario de un autor cubano o latinoamericano contemporáneo en paralelo es-de a nivel intermedio.
- Voz cubana: no aparece nadie. Pero también es un riesgo: el español cubano (cubanismos, «mijo») es una variedad que no todos los profesores recomiendan a principiantes, y no se sabe si el comprador lo valora.
- es-en: nicho saturado, con reseñas por miles; entrar con un autor desconocido es mucho más difícil que en es-de.

## Lo que probamos

Se convirtieron los textos de `obras/Eric/` con LibreOffice a UTF-8 en una carpeta temporal y se midieron con un script propio (fuera del repositorio). Métodos: **Fernández Huerta** (206,84 − 0,60·P − 1,02·F; P = sílabas por 100 palabras, F = frases por 100 palabras) y **Szigriszt-Pazos** (206,835 − 62,3·S/W − W/F), con la escala **INFLESZ** (<40 muy difícil; 40–55 algo difícil; 55–65 normal; 65–80 bastante fácil; >80 muy fácil). Fórmulas: https://es.wikipedia.org/wiki/Escala_INFLESZ (no verificado, de memoria; sin leer la página).

**Limitaciones importantes:** (1) son índices para lectores nativos, no un nivel MCER: los cuentos salen «muy fáciles» porque las frases son cortas y hay mucho diálogo, no porque el español sea de nivel A2; (2) el contador de sílabas es un heurístico casero que no se validó contra un texto publicado; (3) la estimación del MCER sale de los tiempos verbales y la sintaxis, no de una lista de frecuencias de vocabulario (no se hizo); (4) se contaron tiempos con expresiones regulares, son aproximados; (5) se cuentan palabras del documento entero, con título.

| Texto | Palabras | Pal./frase | Síl./pal. | Fernández Huerta | Szigriszt-Pazos (INFLESZ) | Palabras de 4+ sílabas | Subj. imperf. (‰) | Plusc. (‰) | Cubanismos | Nivel MCER estimado |
|---|---|---|---|---|---|---|---|---|---|---|
| El acertijo del diablo | 2.071 | 6,8 | 1,87 | 80,0 | 83,8 (muy fácil) | 6,2 % | 1,0 | 8,7 | ninguno | B1 (pasado simple e imperfecto, pocos subjuntivos) |
| La casa | 1.752 | 7,6 | 1,85 | 82,2 | 83,7 (muy fácil) | 5,9 % | 2,9 | 2,3 | «tremendo» | B1 |
| El fin de la inocencia | 1.962 | 9,7 | 1,87 | 84,1 | 80,7 (muy fácil) | 6,1 % | 3,6 | 7,1 | «mijo», «Habana» | B1 |
| Un milagro | 1.694 | 9,5 | 2,00 | 76,0 | 72,6 (bastante fácil) | 10,2 % | 3,0 | 5,9 | «guagua» | B1–B2 (léxico más rico, giros como «se me antojaron») |
| El infierno | 2.489 | 8,9 | 1,99 | 75,8 | 73,8 (bastante fácil) | 9,5 % | 5,6 | 5,6 | ninguno | B1–B2 |
| Marginal | 3.334 | 9,2 | 1,85 | 84,8 | 82,4 (muy fácil) | 6,9 % | 2,4 | 0,9 | «bodega», «carajo», «Habana» | B1 (presente histórico, casi sin pasados; léxico cotidiano) |
| La verdad revelada | 2.047 | 17,2 | 1,96 | 83,1 | 67,3 (bastante fácil) | 9,7 % | 3,9 | 2,9 | ninguno | B2 (frases largas, tono ensayístico, cita de Cortázar) |
| La ciudad en dos tiempos | 218 | 16,8 | 1,96 | 83,2 | 68,0 (bastante fácil) | 7,8 % | 0 | 0 | referencias a «blancos, negros y mulatos» | B2–C1 (prosa poética, 218 palabras; léxico denso, TTR 0,67) |
| El Histómetro (reescritura) | 11.693 | 7,2 | 2,15 | 63,8 | 66,0 (bastante fácil) | 13,6 % | 1,9 | 4,3 | ninguno | B2 (léxico técnico y científico, 11,7 mil palabras: es una novela corta, no un cuento) |
| El rompedor de burbujas (maqueta) | 17.650 | 7,0 | 1,92 | 77,0 | 80,0 (muy fácil) | 6,7 % | 2,9 | 6,5 | «carajo», «coño», «botella» | B1 (frases cortas, narrador niño; el relato mezcla tiempos y reflexiones filosóficas) |

Observaciones:

- Los autores de dos textos no coinciden con Eric: «La ciudad en dos tiempos» lleva el nombre Juan Manuel Cordero Hernández y «La verdad revelada» está firmado «HORÁN». No sé si son pseudónimos o textos de otra persona. **Hay que confirmarlo con Eric** antes de contarlos como suyos.
- Los cuatro más cortos y simples (El acertijo del diablo, La casa, El fin de la inocencia, Marginal) suman unas 9.100 palabras: caben en un libro de unas 180–230 páginas enfrentado, con 4 cuentos de 2.000–3.300 palabras. Con Un milagro y El infierno son ~13.300 palabras.
- Cubanismos: muy pocos (guagua, mijo, bodega, tremendo, carajo, coño). Un glosario corto de 10–15 entradas bastaría; también es un valor diferencial («español cubano real») y no un obstáculo.
- La novela («El rompedor de burbujas», 17.650 palabras, 19 capítulos) **no es demasiado difícil de lengua** (B1). Los problemas son otros: ya está publicada en español, enfrentarla con una traducción dobla el volumen (106 págs. → unas 210–230 págs. a tamaño 5,5×8,5; con precio de impresión de unos 3,3 € en Amazon.de) y, según la Open University, los textos largos pierden la alineación frase a frase.

## Qué implica para la especificación

Recomendación, con la salvedad de que **no se ha visto ni un rango de ventas ni una reseña de Amazon**:

| Decisión | Recomendación | Motivo |
|---|---|---|
| ¿Se hace? | **Sí, como prueba pequeña y barata**: el texto de partida existe, el coste de maquetar es bajo y no hay riesgo de derechos | Ver abajo |
| Par de idiomas | **es-de primero**; es-en después si funciona | Eric vive en Alemania y puede revisar el alemán; es-en está saturado de títulos con miles de reseñas y la visibilidad de un autor nuevo sería mínima |
| Texto | **Una antología de 4 cuentos cortos** (El acertijo del diablo, La casa, El fin de la inocencia, Marginal; opcional Un milagro) con **glosario**. Dejar la novela para más tarde (o usar un capítulo como muestra) | Cuentos cortos de 2.000–3.300 palabras permiten alineación por párrafo, vocabulario por cuento y varias pausas; la novela dobla páginas y alinea mal |
| Nivel | **B1 declarado como «B1 (intermedio)»**, sin adaptar el texto: es literatura real, ese es el valor diferencial frente a los textos escritos para el curso. No adaptar; si se declara un nivel, que sea el de la medida (B1) y un tono honesto («para quien ya lee A2 y quiere literatura de verdad») | Los textos usan pasado simple/imperfecto con pocos subjuntivos; no hay base para llamarlos A2 |
| Formato | **Tapa blanda con página enfrentada por párrafos** (español a la izquierda, alemán a la derecha) en 6×9 in o 5,5×8,5 in, y glosario al final de cada cuento. **Ebook:** reflowable con párrafos alternos (ES/DE); no hacer maquetación fija. Audio: no ahora (QR a una lectura grabada más adelante si hay ventas) | KDP no admite páginas enfrentadas en reflowable; la página enfrentada solo funciona en el PDF de la tapa blanda |
| Quién traduce | Eric (o traductor con crédito). Si interviene la IA, **declararlo en KDP**; Eric revisa | Regla verificada de KDP |
| Precio y canal | **Amazon.de, 12,90 € tapa blanda** (rango de la competencia 9,99–14,90 €; dtv 12,00 €) y **4,99 € el ebook**. A unas 200 págs., coste de impresión ≈ 0,75 + 0,012 × 200 = 3,15 €; el mínimo al 60 % es ≈ 5,25 €. Amazon.com solo después, para la versión es-en | Los costes son verificados; los precios de venta son una estimación basada en la competencia, y no verificada la deducción del IVA en la regalía |

Lo que **no** se puede decidir aún (hay que comprobarlo antes de redactar la especificación):

1. Cuánto vende el nicho es-de: Eric debe mirar en Amazon.de (con su navegador, no el mío) rango de ventas y reseñas de los 5–10 títulos de la tabla y de la lista «Spanisch Lernen». Hasta entonces, la recomendación es una apuesta pequeña, no un plan de ventas.
2. Si compra el turista: no hay datos. Probar con una descripción dirigida a quien aprende español, no a viajeros, y comprobar después.
3. Quién escribió realmente «La ciudad» y «La verdad revelada».
4. Cuánto pesa que el español sea cubano para el comprador alemán.

## Dudas / no verificado

- Rangos de ventas y reseñas actuales de Amazon.de y Amazon.com: no vistos (Amazon devuelve 503 y está bloqueado).
- Cifras actuales de estudiantes de español en Alemania (escuelas, universidades, VHS): solo una cifra de 2017 (554.423) leída en un resumen; el PDF de Cervantes no se pudo extraer.
- Número exacto de turistas alemanes en 2025.
- Si Vellum, Atticus o Pandoc admiten texto paralelo.
- Comportamiento actual de Kindle con dos columnas y con maquetación fija para libros de texto (resúmenes de buscador de páginas de KDP).
- Si la regalía de KDP en Amazon.de se calcula sobre el precio sin IVA.
- La corrección del contador de sílabas y la escala INFLESZ (no validadas contra textos publicados).
- La estimación MCER es una opinión sobre tiempos y sintaxis, sin lista de frecuencias de vocabulario ni revisión de un profesor.
- Zhang y Webb (2019): leído en resumen, no el artículo.
