# El rompedor de burbujas: entrega a la Biblioteca Nacional alemana

Preparado el 28-12-2026 (kdp-skill#15). La biblioteca es la Deutsche Nationalbibliothek, en adelante «la biblioteca». Nada se ha enviado ni se ha creado ninguna cuenta: el registro y el envío los haces tú.

Cada dato sale de las páginas de la propia biblioteca (en alemán), del texto oficial de la ley o, para los ejemplares de autor, de la ayuda de KDP, leídos el 28-12-2026. Las referencias C1, C2… remiten a la cita literal, con su enlace, al final de este documento. Lo que es recomendación mía y no de la biblioteca lo digo en cada sitio.

## Lo primero: hoy no se puede enviar

La biblioteca tiene cerrados el registro y los formularios de entrega desde el 16-12-2026 hasta, previsiblemente, el 4-1-2027 (C3, C4). Prueba a partir del 5-1-2027. La fecha es la que da la biblioteca como prevista; puede moverse.

Mientras tanto puedes hacer el paso 0.

## Qué hay que entregar y qué no

Está obligado quien tiene derecho a distribuir la obra y vive en Alemania, también quien se autopublica (C1, C5). Da igual el idioma y da igual que no haya editorial o ISBN (C6, C7). Si un libro sale en papel y en digital, se entregan las dos formas (C8).

| Libro y formato | ¿Hay que entregarlo? | Cómo | En qué formato | ¿Piden ejemplares en papel? |
|---|---|---|---|---|
| *El rompedor de burbujas*, ebook (publicado el 5-12-2026) | Sí. Los ebooks de KDP entran (C2) | Formulario web, tipo «Monografie» (paso 2) | EPUB sin protección. El fichero de Kindle no vale; un PDF hecho solo para la biblioteca, tampoco (C2, C9, C10) | No: es digital y se entrega un solo ejemplar (C11) |
| *El rompedor de burbujas*, tapa blanda (publicada el 6-12-2026, ISBN 9798149232673, impresión bajo demanda) | Sí (C12) | El mismo formulario, tipo «Print-on-Demand-Veröffentlichung» (paso 3) | PDF del interior, el mismo que tiene KDP | Ahora no. Solo cuando se hayan distribuido 25 ejemplares impresos o más: entonces, dos ejemplares por correo (paso 4) (C12, C13, C14) |
| Edición bilingüe español-alemán (sin publicar) | Sí, cuando salga: el ebook y la tapa blanda, cada uno con su entrega. La biblioteca no habla de este caso: lo deduzco de que es otra publicación, con otro contenido y otro ISBN (C8) | Igual que arriba | EPUB y PDF del interior | Igual que la tapa blanda |
| *En el fondo*, de Juan Manuel Cordero (sin publicar) | Solo si lo publicas tú desde tu cuenta, porque entonces eres tú quien lo distribuye desde Alemania. Si lo publica Juan y no tiene sede, establecimiento ni domicilio principal en Alemania, no (C1). Hoy la página de créditos solo nombra a Juan | Igual que arriba | Igual que arriba | Igual que la tapa blanda |

## Qué hay en esta carpeta

| Fichero | Para qué |
|---|---|
| `El-rompedor-de-burbujas-ebook.epub` | El ebook, con la página de créditos (el de kdp-skill#14). Es el que subes en el paso 2. |
| `El-rompedor-de-burbujas-tapa-blanda-interior.pdf` | El interior de la tapa blanda, 108 páginas, con la página de créditos. Es el que subes en el paso 3. |
| `comprobacion.txt` | Comprobación de que los dos ficheros son iguales a los de la carpeta de créditos y no llevan protección. Termina en `RESULTADO: OK`. No se sube. |
| `fuentes/` | Copia de las páginas y de los dos manuales de la biblioteca (con capturas de cada pantalla). No se sube. |

## Paso 0. Que lo publicado sea igual a lo que entregas

La biblioteca solo admite lo que está publicado de verdad, y tiene que ser igual en contenido y formato (C15).

1. Los dos ficheros de esta carpeta llevan la página de créditos. Súbelos antes a KDP con los pasos de `..\creditos-2026-12\LEEME.md` y espera a que estén a la venta (KDP tarda hasta 72 horas).
2. Comprueba en «Leer muestra» de Amazon que la página de créditos sale detrás del título.
3. Si cuando abra el formulario no los has subido a KDP, entrega los que están a la venta ahora: `..\publicacion-ebook\Libro-Kindle-XIX-final.epub` y `..\publicacion-tapa-blanda\Interior-impreso-XIX-final.pdf`.

## Paso 1. Registrarte (una sola vez)

Hace falta registrarse antes (C16). Calculo unos 10 minutos de formulario (la estimación es mía) y, según la biblioteca, un día laborable de espera.

1. Abre https://portal.dnb.de/myAccount/register.htm. Elige «Anrede» (tratamiento: «Herr»), escribe tu nombre y tu correo, acepta la «Datenschutzerklärung» (protección de datos) y pulsa «Weiter».
2. Te llega enseguida un correo con una contraseña (C17). Pulsa el enlace del correo, escribe la contraseña y pulsa «Weiter». Llegas a «Mein Konto» (mi cuenta).
3. A la derecha, bajo «Freischaltung beantragen für», pulsa «Ablieferung von Netzpublikationen». Sale un formulario de tres páginas.
4. Primera página, bloque «(Haupt)Sitz des Verlags, der verlegenden Stelle oder des Vertriebs». Aquí va el editor con la dirección del Impressum (la misma de tus webs y de la página de créditos):

   | Campo | Qué poner |
   |---|---|
   | Name und ggf. c/o (*) | `Eric Cordero Hernandez c/o Autorenglück #41443`, en una sola línea. Como particular, el nombre de la organización es tu nombre (C18). Este campo no admite saltos de línea ni signos especiales (C19): si rechaza el `#`, quita solo ese signo |
   | Bundesland (*) | `Sachsen` (es el de esa dirección) |
   | Straße | `Albert-Einstein-Str.` |
   | Hausnummer | `47` |
   | PLZ | `02977` |
   | Ort (*) | `Hoyerswerda` |
   | E-Mail-Adresse (zentral) | `hola@eulernest.com` |
   | Telefonnummer (zentral) | Vacío (es opcional) |

   La dirección completa es: Eric Cordero Hernandez, c/o Autorenglück #41443, Albert-Einstein-Str. 47, 02977 Hoyerswerda, Deutschland.
5. Bloque «(Erster) Ansprechpartner» (persona de contacto). El tratamiento, el nombre y el correo ya vienen puestos. En «Funktion (*)» escribe `Selbstverleger` (autoeditor; la palabra la elijo yo, la biblioteca solo da ejemplos). El teléfono personal es obligatorio (C20): «Ländervorwahl» `0049` (C21), «Vorwahl» el prefijo de tu número y «Rufnummer» el resto, solo con cifras, sin espacios ni signos (C22).
6. Deja vacíos «Abweichende Kontaktadresse» y «Weiterer Ansprechpartner». Pulsa «Weiter».
7. Segunda página: marca «Wir liefern selbst ab» y, en «Art der Ablieferung», marca solo «Ablieferung über Webformular». Si aparece el campo «Was möchten Sie uns liefern? Nennen Sie ggf. URLs» (qué vas a entregar), escribe `Roman „El rompedor de burbujas“ als E-Book und als Print-on-Demand-Taschenbuch (Selbstverlag)` y, debajo, las direcciones de las dos páginas del libro en Amazon.es. Lo demás, vacío. Pulsa «Weiter».
8. Tercera página, «Daten bestätigen»: repasa los datos y pulsa «Senden», abajo del todo.
9. Espera el correo que avisa de que la cuenta está activada (C23). La biblioteca contesta en un día laborable (C24).

## Paso 2. Entregar el ebook

Calculo unos 15 minutos. El formulario sirve para pocas publicaciones, como este caso (C25).

1. Entra en https://portal.dnb.de/npdelivery/delivery.htm con tu correo y tu contraseña. Elige el formulario «Monografie / Hochschulprüfungsarbeit / Noten». Tiene seis pasos (C26); los campos obligatorios llevan (*).
2. Paso «Ablieferung für»: elige tu nombre en la lista.
3. Paso «Hochladen der Netzpublikation»: usa «Datei vom Laufwerk hochladen», pulsa «Datei auswählen» y elige `El-rompedor-de-burbujas-ebook.epub` (pesa 4 MB; el máximo es 100 MB, C27). No toques el navegador mientras sube. Pulsa «Weiter».
4. Paso «Angaben zur Netzpublikation»:

   | Campo | Qué poner |
   |---|---|
   | Art des abgelieferten Dokuments (*) | «Monografie» (C28) |
   | Titel (*) | `El rompedor de burbujas` |
   | Untertitel | Vacío |
   | Auflagenbezeichnung, Stand, Version | `Primera edición` (opcional) |
   | Erscheinungsjahr online (*) | `2026` (se publicó el 5-12-2026; el formulario solo pide el año, C29) |
   | Erscheinungsjahr der gedruckten Publikation | Vacío |
   | Internetadresse der Netzpublikation (*) | La dirección de la página del ebook en Amazon.es. Ábrela, copia la dirección y déjala así: `https://www.amazon.es/dp/` seguido del código de diez caracteres que va detrás de `/dp/`. Tiene que llevar solo a este libro (C30) |
   | Dateiformat der Netzpublikation | «EPUB» |
   | Sprachen | «spanisch» (la lista va en minúsculas) |
   | Angaben zur freiwilligen Selbstkontrolle | Vacío (opcional) |
   | Hochschulschriftenvermerk y Schriftenreihe | Vacío |
   | Standardnummer oder individuelle Angabe (*) | El ebook no tiene ISBN: el 9798149232673 es solo de la tapa blanda. Marca «keine Standardnummer vorhanden, stattdessen individuelle Angabe (Freitext)» y escribe en «Nummer/individuelle Angabe» el mismo código de diez caracteres de Amazon (C31) |
   | Zugriff (*), primera pregunta: «Die originale Netzpublikation ist:» | «kostenpflichtig oder nur durch Passwort, Registrierung etc. zugänglich» (es de pago) |
   | Zugriff (*), segunda pregunta: «Das Archivexemplar der Deutschen Nationalbibliothek soll:» | «nur an speziellen Rechnern in den Lesesälen der Deutschen Nationalbibliothek verfügbar sein». Así solo se lee en sus salas y nadie puede descargarlo (C32) |

5. Paso «Angaben über Personen, Organisationen und Inhalt»: en «Autorin/Autor, beteiligte Person» pon «Nachname» `Cordero`, «Vorname» `Eric` y «Funktion» «Autorin/Autor». «Beteiligte Organisation», vacío. En «Sachgruppe der Deutschen Nationalbibliografie (*)» elige «860 Spanische und portugiesische Literatur». «B Belletristik» (narrativa) no va sola: según la lista de la biblioteca solo se añade a los grupos 800 a 890 (C33), así que márcala además solo si el formulario deja elegir un segundo grupo. Como el libro es juvenil, la lista tiene también «K Kinder- und Jugendliteratur». Elegir entre ellas es cosa mía: la biblioteca clasifica luego por su cuenta. Lo demás, vacío.
6. Paso «Angaben zur Startdatei»: es un solo fichero, así que pulsa «Weiter».
7. Paso «Daten bestätigen»: repasa. Para corregir, «Daten ändern». Deja marcado «Ja, ich bitte um die Zusendung meiner Angaben per E-Mail.» y pulsa «Senden».
8. Sale el aviso de que ha llegado (C34) y recibes un correo que lo confirma, con el enlace a la ficha del libro en el catálogo (C35). Guarda ese correo: es tu justificante.

En este formulario no se vuelve a escribir la dirección del editor: sale de tu registro (paso 1).

## Paso 3. Entregar la tapa blanda como fichero

Calculo unos 10 minutos, en la misma sesión. Vale mientras se hayan distribuido menos de 25 ejemplares impresos, contando los vendidos (KDP, pestaña «Informes») y los ejemplares de autor que hayas repartido.

Vuelve a la lista de formularios, elige otra vez «Monografie / Hochschulprüfungsarbeit / Noten» y haz lo mismo que en el paso 2, con estas diferencias:

| Campo | Qué poner |
|---|---|
| Fichero que subes | `El-rompedor-de-burbujas-tapa-blanda-interior.pdf` (pesa 4 MB) |
| Art des abgelieferten Dokuments (*) | «Print-on-Demand-Veröffentlichung (Ablieferung eines digitalen Exemplars bei weniger als 25 verbreiteten Printexemplaren)» (C13) |
| Erscheinungsjahr online (*) | `2026` (se publicó el 6-12-2026) |
| Erscheinungsjahr der gedruckten Publikation | Vacío: la biblioteca lo pide solo para copias digitales de un libro impreso antes, como un escaneado (C36). Si el formulario lo exige para este tipo, `2026` |
| Internetadresse der Netzpublikation (*) | La dirección de la página de la tapa blanda en Amazon.es, igual que antes |
| Dateiformat der Netzpublikation | «PDF» |
| Standardnummer oder individuelle Angabe (*) | Tipo «ISBN», número `9798149232673` |

## Paso 4. Ejemplares en papel de la tapa blanda

**Ahora la biblioteca no pide ejemplares impresos de este libro.** Lo que se imprime bajo demanda lo recoge, por regla general, en digital, y espera dos ejemplares físicos solo a partir de 25 (C12). La norma dice lo mismo: no hay que entregar en papel lo impreso bajo demanda con menos de 25 ejemplares distribuidos, si se ha entregado en digital (C14). Por eso el paso 3 es necesario.

Cuando llegues a 25 ejemplares distribuidos:

1. Son dos ejemplares, gratis para la biblioteca y con el envío a tu cargo (C37, C38).
2. Pídelos en KDP como copias para el autor. Solo se puede con el libro «En línea» o «En línea - Con cambios sin publicar» (C39). En la Biblioteca de KDP, busca la tapa blanda y pulsa el botón de pedir copias para el autor (si el estado es «En línea - Con cambios sin publicar», está en el menú «…»). Escribe cantidad 2, elige la tienda Amazon.de y pulsa «Tramitar pedido»: te lleva a la cesta de Amazon para pagar. El envío no es gratis (C40).
3. Recomendación mía: recíbelos en casa y reenvíalos tú con una nota con el título, el ISBN, tu nombre y tu dirección de editor, para que la biblioteca sepa de quién son. La biblioteca pide que lleguen completos, en buen estado, sin usar y en la edición que se vende (C38, C41).
4. La dirección depende del estado federado de la publicación:

   | Estados | Dirección |
   |---|---|
   | Berlín, Brandeburgo, Mecklemburgo-Pomerania Occidental, Renania del Norte-Westfalia, Sajonia, Sajonia-Anhalt y Turingia (C42) | Deutsche Nationalbibliothek, Deutscher Platz 1, 04103 Leipzig (C43) |
   | Baden-Wurtemberg, Baviera, Bremen, Hamburgo, Hesse, Baja Sajonia, Renania-Palatinado, Sarre y Schleswig-Holstein (C44) | Deutsche Nationalbibliothek, Adickesallee 1, 60322 Frankfurt am Main (C45) |

   Tu dirección de editor en el libro es de Hoyerswerda (Sajonia), que corresponde a Leipzig. La biblioteca no aclara qué estado cuenta cuando el editor vive en otro: si dudas, pregúntalo a erwerbmedien@dnb.de, que es el contacto que da en esa página.

## Plazos y qué pasa si no se entrega

- El plazo legal es de una semana desde que el libro se pone a la venta (C46). Ya ha pasado y el formulario está cerrado, así que toca entregar en cuanto abra.
- Si no se entrega, la biblioteca reclama; tres semanas después puede conseguir el libro por su cuenta y cobrártelo (C47, C48). La multa máxima es de 10.000 euros (C49).
- Dudas sobre la entrega digital: np-info@dnb.de, teléfono +49 341 2271-282. Sobre el papel: erwerbmedien@dnb.de, teléfono +49 341 2271-511.

## Lo que la biblioteca no dice

- Si la edición bilingüe cuenta como publicación aparte (lo doy por hecho, ver la tabla).
- Qué estado federado cuenta para el papel cuando la dirección del editor es la de un servicio.
- Qué grupo temático prefiere para una novela juvenil en español.
- El día exacto en que vuelve a abrir el formulario.

## Citas de la biblioteca

Copiadas de las páginas originales el 28-12-2026 y comprobadas con un programa contra las copias de `fuentes/`. Las que enlazan a gesetze-im-internet.de son de la ley y las que enlazan a kdp.amazon.com, de la ayuda de KDP.

> **C1** «Ablieferungspflichtig sind alle Unternehmen, Institutionen oder Personen, die das Recht haben, das Medienwerk zu verbreiten oder öffentlich zugänglich zu machen, also Verlage, herausgebende Stellen oder Selbstverleger, und die ihren Sitz, eine Betriebsstätte oder ihren Hauptwohnsitz in Deutschland haben.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/sammeln_node.html))

> **C2** «Grundsätzlich gehören auch die über Amazon Kindle Direct Publishing vertriebenen E-Books zum Sammelauftrag der Deutschen Nationalbibliothek. Das herstellerspezifische Dateiformat eignet sich nach derzeitiger Einschätzung allerdings nicht für die Langzeitarchivierung und kann daher nicht abgeliefert werden. Selbstverleger haben stattdessen die Möglichkeit, eine Version Ihres E-Books als PDF oder im EPUB-Format über unser Webformular zu übermitteln.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C3** «Vom 16.12.2026 bis voraussichtlich 04.01.2027 steht das Formular zur Registrierung als Ablieferer von Netzpublikationen nicht zur Verfügung.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C4** «Vom 16.12.2026 bis voraussichtlich 04.01.2027 stehen die Webformulare zur Ablieferung von Netzpublikationen nicht zur Verfügung.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C5** «Ablieferungspflichtig ist, wer berechtigt ist, das Medienwerk zu verbreiten oder öffentlich zugänglich zu machen und den Sitz, eine Betriebsstätte oder den Hauptwohnsitz in Deutschland hat.» ([fuente](https://www.gesetze-im-internet.de/dnbg/__15.html))

> **C6** «alle in Deutschland erscheinenden Veröffentlichungen, unabhängig von der Sprache» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Koerperliche_Medienwerke/koerperliche_medienwerke_node.html))

> **C7** «Dabei ist es unerheblich, ob das Medienwerk in einem Verlag erscheint, privat verlegt wird oder ob es eine ISBN/ISSN besitzt.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Koerperliche_Medienwerke/koerperliche_medienwerke_node.html))

> **C8** «Erscheint eine Publikation sowohl als physische Ausgabe als auch als Netzpublikation, sind grundsätzlich beide Erscheinungsformen ablieferungspflichtig.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/sammeln_node.html))

> **C9** «Es können PDF-Dokumente, E-Books im EPUB-Format und ZIP-Dateien (als Containerdateien) übertragen werden. Liegt Ihre Publikation sowohl im EPUB- als auch im PDF-Format vor, müssen beide Dateien abgeliefert werden. Ausnahme: Haben beide Formate die gleiche ISBN, ist technisch bedingt nur die Ablieferung einer Datei möglich. Bitte liefern Sie uns keine unveröffentlichten, extra für uns hergestellten PDF-Versionen.» ([fuente](https://www.dnb.de/DE/Service/Hilfe/HilfeNP/hilfeNp_node.html))

> **C10** «Um die Langzeitarchivierung zu gewährleisten, dürfen abgelieferte Netzpublikationen nicht mit einem Kennwort- und/oder Kopierschutz versehen sein.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C11** «Netzpublikationen sammeln wir in einfacher Ausfertigung.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/sammeln_node.html))

> **C12** «Auch Medienwerke, die einzeln auf Anforderung („on demand") gedruckt werden, unterliegen der Ablieferungspflicht. Wir sammeln sie in der Regel in digitaler Form als Netzpublikation, bei höheren Auflagen, ab 25 Stück, wird auch die Ablieferung von zwei physischen Exemplaren erwartet.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/sammeln_node.html))

> **C13** «Print-on-Demand-Veröffentlichung (Ablieferung eines digitalen Exemplars bei weniger als 25 verbreiteten Printexemplaren)» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npMonoNotenHssAusf.pdf?__blob=publicationFile&v=12))

> **C14** «Dissertationen, Habilitationsschriften und einzeln auf Anforderung hergestellte Medienwerke, die mit weniger als 25 Exemplaren in körperlicher Form verbreitet werden, wenn diese nach Maßgabe der Bibliothek in einer zur Archivierung und Bereitstellung geeigneten unkörperlichen Form abgeliefert wurden» ([fuente](https://www.gesetze-im-internet.de/pflav/BJNR201300008.html))

> **C15** «Die Deutsche Nationalbibliothek nimmt nur tatsächlich veröffentlichte Medienwerke in ihre Sammlungen auf. Diese müssen sowohl inhaltlich als auch im Format mit der Original-Publikation übereinstimmen.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C16** «Auch für die Ablieferung von digitalen Publikationen müssen Sie bei uns registriert sein.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C17** «Unmittelbar nach der Registrierung erhalten Sie eine E-Mail mit dem Passwort. Klicken Sie auf den darin enthaltenen Link, um den Registrierungsvorgang abzuschließen.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C18** «Wenn Sie keinen Organisationsnamen haben, weil Sie ein privater Ablieferer sind, geben Sie Ihren Namen bitte erneut ein.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npRegAusf.pdf?__blob=publicationFile&v=10))

> **C19** «Bitte beachten Sie bei der Eingabe, dass im Feld „Name und ggf. c/o“ weder Zeilenumbrüche noch Sonderzeichen eingegeben werden dürfen.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npRegAusf.pdf?__blob=publicationFile&v=10))

> **C20** «Die Angabe einer persönlichen Telefonnummer des Ansprechpartners ist zwingend notwendig.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npRegAusf.pdf?__blob=publicationFile&v=10))

> **C21** «Die Landesvorwahl für Deutschland lautet „0049“.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npRegAusf.pdf?__blob=publicationFile&v=10))

> **C22** «In allen Feldern zur Telefonnummer dürfen nur Zahlen eingetragen werden, also zum Beispiel keine Sonder- oder Leerzeichen.» ([fuente](https://www.dnb.de/DE/Service/Hilfe/HilfeNP/hilfeNp_node.html))

> **C23** «Sie werden per E-Mail benachrichtigt, sobald Ihr Konto freigeschaltet ist.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npRegAusf.pdf?__blob=publicationFile&v=10))

> **C24** «Ihr Ablieferungskonto schalten wir auf Antrag frei. Klicken Sie dafür bitte nach dem Login auf „Mein Konto“/„Freischaltung beantragen für“/„Ablieferung von Netzpublikationen“. Nachdem Ihr Antrag bei uns eingegangen ist, senden wir Ihnen innerhalb eines Arbeitstages eine Nachricht per E-Mail.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C25** «Die Webformulare eignen sich für kleinere Mengen von Netzpublikationen. Sie können damit Monografien, Hochschulprüfungsarbeiten und Noten sowie Zeitschriften abliefern.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C26** «1. Ablieferung für 2. Hochladen der Netzpublikation 3. Angaben zur Netzpublikation 4. Angaben über Personen, Organisationen und Inhalt 5. Angaben zur Startdatei 6. Daten bestätigen» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npMonoNotenHssAusf.pdf?__blob=publicationFile&v=12))

> **C27** «Die Publikation darf eine Größe von 100 MB nicht überschreiten.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npMonoNotenHssAusf.pdf?__blob=publicationFile&v=12))

> **C28** «Monografie (zum Beispiel: E-Book, Band einer Reihe, Roman)» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npMonoNotenHssAusf.pdf?__blob=publicationFile&v=12))

> **C29** «Geben Sie an, in welchem Jahr die Publikation online veröffentlicht wurde. Tragen Sie das Jahr in vierstelliger Form ein.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npMonoNotenHssAusf.pdf?__blob=publicationFile&v=12))

> **C30** «Hier muss eine URL angegeben werden, die entweder direkt zur Publikation führt oder zu einer Einstiegsseite, die der Publikation unmittelbar vorgeschaltet ist. Wichtig ist, dass die angegebene URL nicht mehrdeutig ist, sondern eindeutig nur diese Netzpublikation adressiert.» ([fuente](https://www.dnb.de/DE/Service/Hilfe/HilfeNP/hilfeNp_node.html))

> **C31** «Hat Ihre Publikation keinen der auswählbaren Identifier, ist die Angabe einer von Ihnen intern vergebenen Identifikation zur Dublettenkontrolle obligatorisch.» ([fuente](https://www.dnb.de/DE/Service/Hilfe/HilfeNP/hilfeNp_node.html))

> **C32** «Soll für das Archivexemplar keine Möglichkeit zum Herunterladen, Speichern, Versenden oder Verändern der Datei gegeben sein, wählen Sie „nur an speziellen Rechnern in den Lesesälen der Deutschen Nationalbibliothek“ aus.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npMonoNotenHssAusf.pdf?__blob=publicationFile&v=12))

> **C33** «Wird nur als zusätzliche Sachgruppe zusätzlich zu den Hauptsachgruppen 800-890 vergeben» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Erschliessen/ddcSachgruppenDNBAb2013.pdf?__blob=publicationFile&v=2))

> **C34** «Nach dem Absenden des Formulars erhalten Sie eine Bestätigung der erfolgreichen Datenübermittlung.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Unkoerperliche_Medienwerke/unkoerperliche_medienwerke_node.html))

> **C35** «Diese E-Mail bestätigt Ihnen die erfolgreiche Ablieferung. Sie enthält alle erfassten Daten und zusätzlich den Link zum neuen Eintrag im Online-Katalog der Deutschen Nationalbibliothek.» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npMonoNotenHssAusf.pdf?__blob=publicationFile&v=12))

> **C36** «Füllen Sie dieses Feld nur aus, wenn Sie die digitale Kopie einer zuvor gedruckten Publikation abliefern möchten (beispielsweise ein gescanntes Buch).» ([fuente](https://www.dnb.de/SharedDocs/Downloads/DE/Professionell/Netzpublikationen/npMonoNotenHssAusf.pdf?__blob=publicationFile&v=12))

> **C37** «Veröffentlichen Sie ein Medienwerk auf einem körperlichen Träger in Deutschland, dann sind Sie dazu verpflichtet, zwei Exemplare an die Deutsche Nationalbibliothek zu senden: unaufgefordert und unentgeltlich.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/sammeln_node.html))

> **C38** «Bitte senden Sie die Pflichtexemplare körperlicher Medienwerke vollständig und in einwandfreiem Zustand an uns. Die Ablieferung erfolgt unentgeltlich und auf eigene Kosten. Innerhalb einer Woche nach Beginn der Verbreitung oder öffentlichen Zugänglichmachung muss das Medienwerk bei uns eintreffen.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Koerperliche_Medienwerke/koerperliche_medienwerke_node.html))

> **C39** «Solo puede realizar pedidos de copias para el autor de libros que estén en el estado En línea o En línea - Con cambios sin publicar.» ([fuente](https://kdp.amazon.com/es_ES/help/topic/GVEG4YA9G2T7N6DR))

> **C40** «Los pedidos de prueba y de copias para el autor no incluyen envío gratuito ni envío con Prime.» ([fuente](https://kdp.amazon.com/es_ES/help/topic/GVEG4YA9G2T7N6DR))

> **C41** «Die Medienwerke sind in unbenutztem Zustand und in marktüblicher Ausführung abzuliefern.» ([fuente](https://www.gesetze-im-internet.de/pflav/BJNR201300008.html))

> **C42** «Nach Leipzig abgeliefert werden: In zweifacher Ausfertigung Veröffentlichungen aus Berlin, Brandenburg, Mecklenburg-Vorpommern, Nordrhein-Westfalen, Sachsen, Sachsen-Anhalt oder Thüringen» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Koerperliche_Medienwerke/koerperliche_medienwerke_node.html))

> **C43** «Deutsche Nationalbibliothek Deutscher Platz 1 04103 Leipzig» ([fuente](https://www.dnb.de/DE/Service/AdresseAnfahrt/anfahrt_node.html))

> **C44** «Nach Frankfurt am Main abgeliefert werden: In zweifacher Ausfertigung Veröffentlichungen aus Baden-Württemberg, Bayern, Bremen, Hamburg, Hessen, Niedersachsen, Rheinland-Pfalz, Saarland oder Schleswig-Holstein» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Koerperliche_Medienwerke/koerperliche_medienwerke_node.html))

> **C45** «Deutsche Nationalbibliothek Adickesallee 1 60322 Frankfurt am Main» ([fuente](https://www.dnb.de/DE/Service/AdresseAnfahrt/anfahrt_node.html))

> **C46** «Die Ablieferungspflichtigen haben die Medienwerke vollständig, in einwandfreiem, nicht befristet benutzbarem Zustand und zur dauerhaften Archivierung durch die Bibliothek geeignet unentgeltlich und auf eigene Kosten binnen einer Woche seit Beginn der Verbreitung oder der öffentlichen Zugänglichmachung an die Bibliothek oder der von dieser benannten Stelle abzuliefern.» ([fuente](https://www.gesetze-im-internet.de/dnbg/__16.html))

> **C47** «Wird die Ablieferungspflicht nicht binnen einer Woche seit Beginn der Verbreitung oder der öffentlichen Zugänglichmachung des Medienwerkes erfüllt, ist die Bibliothek nach Mahnung und fruchtlosem Ablauf von weiteren drei Wochen berechtigt, die Medienwerke auf Kosten der Ablieferungspflichtigen anderweitig zu beschaffen.» ([fuente](https://www.gesetze-im-internet.de/dnbg/__14.html))

> **C48** «Wird der Ablieferungspflicht nicht nachgekommen, sind wir zur Mahnung berechtigt. Bleibt das Mahnverfahren erfolglos, kann die Deutsche Nationalbibliothek das Medienwerk auf anderem Weg erwerben und dem Ablieferungspflichtigen die Kosten dafür in Rechnung stellen.» ([fuente](https://www.dnb.de/DE/Professionell/Sammeln/Koerperliche_Medienwerke/koerperliche_medienwerke_node.html))

> **C49** «Die Ordnungswidrigkeit kann mit einer Geldbuße bis zu zehntausend Euro geahndet werden.» ([fuente](https://www.gesetze-im-internet.de/dnbg/__19.html))
