# Investigación de kdp-skill#15: entrega a la Deutsche Nationalbibliothek

Fecha: 2026-12-28. Parte del apartado 4 de `docs/investigacion/pagina-creditos-ley.md` (kdp-skill#14) y verifica cada dato en las páginas de la propia biblioteca (dnb.de) y en el texto oficial de la ley. No es asesoría jurídica.

## Pregunta y decisiones que dependen de ella

¿Qué tiene que entregar Eric a la biblioteca por cada libro y formato, cómo, en qué formato y cuándo pide papel? De ahí salen: qué ficheros van en la carpeta de entrega, qué tipo de documento se elige en el formulario, qué se escribe en cada campo y si hay que pedir ejemplares impresos.

## Estado del arte

Todo «verificado» está leído en la página original el 2026-12-28; la cita literal está en `docs/dnb/citas.json` (50 citas) y la lista de páginas, con su sha256, en `datos-kdp-skill-15/fuentes.md`.

**General (la obligación).**

| Punto | Qué dice la fuente | Certeza | Cita |
|---|---|---|---|
| Quién | Quien tiene derecho a distribuir la obra y sede o residencia principal en Alemania; incluye a quien se autopublica | verificado (dnb.de y § 15 DNBG) | `obligados`, `ley-obligados` |
| Qué | Todo lo publicado en Alemania, en cualquier idioma, con o sin editorial e ISBN; si sale en papel y en digital, las dos formas | verificado | `cualquier-idioma`, `sin-editorial-ni-isbn`, `papel-y-digital` |
| Cuánto | Papel: dos ejemplares. Digital: uno | verificado | `dos-ejemplares`, `digital-un-ejemplar` |
| Plazo y sanción | Una semana desde la puesta a la venta; reclamación y compra a costa del obligado tras tres semanas más; multa de hasta 10.000 euros | verificado (§§ 14, 16 y 19 DNBG) | `ley-plazo`, `ley-retraso`, `ley-multa` |

**Herramientas (el formulario).**

| Punto | Qué dice la fuente | Certeza | Cita |
|---|---|---|---|
| Vía para pocas obras | Formulario web «Monografie / Hochschulprüfungsarbeit / Noten», seis pasos | verificado (página y manual de 5-9-2025) | `formulario-para-pocos`, `seis-pasos` |
| Registro previo | Obligatorio: alta en el portal, correo con contraseña al momento, solicitud de activación y respuesta en un día laborable | verificado | `registro-obligatorio`, `registro-correo`, `registro-activacion` |
| Cierre por fin de año | Registro y formularios cerrados del 16-12-2026 al 4-1-2027 (previsto) | verificado | `cierre-registro`, `cierre-formularios` |
| Formatos | PDF, EPUB o ZIP; sin contraseña ni protección; hasta 100 MB por subida; igual a lo publicado; nada de PDF hechos solo para la biblioteca | verificado | `formatos`, `sin-proteccion`, `limite-100-mb`, `igual-al-publicado`, `epub-y-pdf` |
| Ebooks de KDP | Entran; el fichero de Kindle no vale; se entrega EPUB o PDF | verificado | `kindle` |
| Nombres de campos y opciones | Leídos en los dos manuales (texto y capturas de pantalla) | verificado | — |

**Métodos (impresión bajo demanda).**

| Punto | Qué dice la fuente | Certeza | Cita |
|---|---|---|---|
| Regla | Se recoge en digital; dos ejemplares físicos a partir de 25 | verificado (dnb.de) | `bajo-demanda` |
| Norma | No se entrega en papel lo impreso bajo demanda con menos de 25 ejemplares distribuidos, si se entregó en digital | verificado (§ 4 n.º 2 PflAV) | `norma-menos-de-25` |
| En el formulario | Tipo «Print-on-Demand-Veröffentlichung (… weniger als 25 verbreiteten Printexemplaren)» | verificado (manual) | `tipo-bajo-demanda` |
| Papel, adónde | Leipzig o Fráncfort según el estado federado; direcciones postales | verificado | `papel-leipzig`, `papel-frankfurt`, `direccion-leipzig`, `direccion-frankfurt` |
| Copias para el autor en KDP | Solo con el libro en línea; botón en la Biblioteca; envío de pago | verificado (ayuda de KDP en español) | `kdp-copias-estado`, `kdp-copias-envio` |

**Caso particular (los libros de Eric).**

| Libro y formato | Hecho | De dónde sale |
|---|---|---|
| Ebook del *Rompedor* | Publicado el 5-12-2026, sin ISBN propio, sin DRM | `estado.md` de la obra |
| Tapa blanda del *Rompedor* | Publicada el 6-12-2026, ISBN 9798149232673, bajo demanda | `estado.md` |
| Ficheros con créditos | Listos y comprobados el 28-12-2026, sin subir todavía a KDP | `creditos-2026-12/LEEME.md` y `comprobacion.txt` |
| Edición bilingüe | Sin publicar | `creditos-2026-12/LEEME.md` |
| *En el fondo* | Sin publicar; la página de créditos solo nombra a Juan Manuel Cordero | `obras/Juan/ElFondo/Entrega-KDP-2026-12-27/LEEME-subida-KDP.md` |

## Lo que probamos

- Las 50 citas se sacaron con un programa de las copias en texto de las páginas, no a mano. `citas_dnb.py` las vuelve a comprobar y comprueba que el `LEEME` no cita nada que no esté en ellas.
- El EPUB con créditos de kdp-skill#14 no lleva `META-INF/encryption.xml` y pesa 4 MB: cabe en el formulario. Se comprueba con `entrega_dnb.py`.

## Qué implica para la especificación

1. Se entregan dos cosas del *Rompedor*: el ebook (EPUB, tipo «Monografie») y la tapa blanda como PDF del interior (tipo «Print-on-Demand-Veröffentlichung»). Por eso la carpeta lleva los dos ficheros y no solo el EPUB que pedía el ticket.
2. Papel: no se pide hasta los 25 ejemplares impresos distribuidos. El `LEEME` lo dice con la cita y deja las direcciones y los pasos de KDP para entonces.
3. Eric no puede registrarse ni enviar antes del 5-1-2027 (fecha prevista por la biblioteca). El `LEEME` lo avisa lo primero.
4. Antes de entregar conviene subir a KDP los ficheros con créditos: la biblioteca exige que lo entregado sea igual a lo publicado.
5. En el ebook no se pone el ISBN 9798149232673: es de la tapa blanda. Se identifica con el código de Amazon.
6. La dirección del editor (la del Impressum) va en el registro, no en el formulario de cada libro.

Decisiones que no se pueden tomar aún: ninguna bloquea la entrega.

## Dudas / no verificado

- Si la edición bilingüe cuenta como publicación aparte: no lo dice la biblioteca; se deduce.
- Qué estado federado cuenta para el envío en papel cuando la dirección del editor es la de un servicio en Sajonia y el editor vive en otro.
- Qué grupo temático prefiere la biblioteca para una novela juvenil en español (se recomienda «B Belletristik»).
- La «Dateiformat-Policy» no se pudo leer (ver `fuentes.md`).
- Si la biblioteca aceptará como contacto la dirección de un servicio; es la del Impressum, decidida por Eric en kdp-skill#14.
- Corrección al informe de kdp-skill#14: el formulario admite 100 MB por subida según el manual de 5-9-2025 y la página de ayuda; el manual de registro, más antiguo, dice 50 MB.
