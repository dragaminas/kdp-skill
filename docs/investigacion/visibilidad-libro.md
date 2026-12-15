# Visibilidad de *El rompedor de burbujas* en Amazon, Google y los buscadores con IA

**Ticket:** dragaminas/kdp-skill#1 · **Fecha de consulta de todas las fuentes:** 2026-12-04 · **Estado del libro:** sin publicar en KDP.

**Clasificación decidida por Eric (2026-12-01):** principal juvenil, a partir de 12 años, realismo mágico; secundaria ficción literaria para adultos, novela de iniciación con realismo mágico.

**Cómo leer este informe.** Cada dato lleva su fuente. «Sin verificar» quiere decir que no se pudo confirmar en una fuente abierta desde aquí. Amazon.es devuelve 503 a las consultas automáticas, así que los recuentos de competencia son de la Tienda Kindle de Amazon.com. Allí se venden los mismos ebooks en español, pero la búsqueda es más amplia. Valen como comparación entre opciones, no como cifra absoluta. Los datos en bruto y los scripts que los midieron están en `docs/investigacion/datos/`.

---

## Lo que solo puede hacer Eric

| # | Qué | Cuándo | Dónde está lo que necesita |
|---|---|---|---|
| 1 | Aprobar en la sala las categorías y las 7 palabras clave | Ahora | §1.2 y §1.3 |
| 2 | Aprobar en la sala la lista de reseñadores | Ahora | §4 |
| 3 | Mirar en Kindle Previewer el EPUB ya corregido (capítulo XIX) | Antes de subir a KDP | §7 |
| 4 | Rellenar en KDP: edad de lectura, categorías, palabras clave y descripción | Al crear el título | §1 |
| 5 | Elegir una sola forma del título (la web pone «El Rompedor de Burbujas»; el ticket, «El rompedor de burbujas») y usarla igual en KDP, Goodreads, Wikidata y la web | Antes de publicar | §2 |
| 6 | Alta en Author Central (Amazon.com), Goodreads Author Program y, tras publicar, Wikidata | Al publicar | §2 |
| 7 | Enviar los mensajes a reseñadores (borradores en su Gmail) y revisar a mano las bios de los creadores de vídeo | Cuando haya ejemplar | §4 |
| 8 | Preguntar a KDP por escrito por la vista previa en Google Books y por el extracto de la web (borrador en su Gmail) | Antes de inscribir el ebook en KDP Select | §6 |

---

## 1. Amazon: categorías, palabras clave y descripción (historia 1)

### 1.1 Edad de lectura: la regla que decide en qué estantería cae

Ayuda de KDP «Categorías» (https://kdp.amazon.com/es_ES/help/topic/G200652170), cita literal:

> Si quiere que su libro aparezca en las categorías Infantil y juvenil, establezca la edad de lectura en uno de estos rangos: 0-2 3-5 6-8 9-12. Si quiere que su libro aparezca en las categorías Adolescentes y jóvenes, establezca la edad de lectura entre 13 y 17 años. Notas: Amazon.de: las categorías de Adolescentes y jóvenes van desde los 12 hasta los 15 años. Amazon.com y Amazon.co.uk: los libros juveniles que indiquen una edad mínima de lectura de 12 años pueden clasificarse en Infantil o Adolescentes.

**Recomendación:** edad de lectura **de 12 a 17** (KDP pide mínima y máxima para las búsquedas por edad: https://kdp.amazon.com/en_US/help/topic/G201506310). Con mínima 12, Amazon.de lo pone en «Adolescentes y jóvenes», pero Amazon.com y Amazon.co.uk **pueden** ponerlo en Infantil o en Adolescentes según el resto de datos; no está garantizado. Si Eric quiere asegurar las categorías juveniles 1 y 2, la mínima tiene que ser 13. Es una decisión suya: 12 respeta su clasificación «a partir de 12»; 13 asegura la estantería de adolescentes. La categoría 3 es de adultos y no depende de la edad (sin verificar). Responder «No» a «título o imágenes sexualmente explícitos». Si se responde «Sí», se pierde lo juvenil.

### 1.2 Categorías (KDP deja elegir 3)

**Hallazgo:** en el árbol de categorías de Amazon.com **no existe un nodo «Realismo mágico»**. Ni en Ficción literaria, ni en Ficción de género, ni en Juvenil, ni en Fantasía (árbol recorrido en `/gp/bestsellers/digital-text/…`; nodos en `datos/nodos.json`). Por eso el realismo mágico va en las **palabras clave** (§1.3). Si el selector de KDP ofreciera una categoría de realismo mágico, conviene que sustituya a la 3.

Competencia: «novela» y «realismo mágico» cuentan los ebooks de la categoría que coinciden con esas palabras (casi todos en español). «En español en el top» es una aproximación: cuántos de los ~60 primeros más vendidos tienen «Spanish Edition» o tildes/eñes en el título (el script no lee el idioma real). La ruta «Genre Fiction › Death, Grief & Bereavement» es la que muestra la página de Genre Fiction; en `nodos.json` aparece bajo «Biographical & Autofiction» porque la barra lateral lista categorías hermanas. Comprobar en el selector de KDP. Fuente: `datos/competencia-categorias.json`.

| # | Categoría (nombre en Amazon.com; el selector de KDP en español la traduce) | Por qué | Competencia: «novela» / «realismo mágico» | En español en el top | Propuesta |
|---|---|---|---|---|---|
| **1** | Teen & Young Adult › Literature & Fiction › **Coming of Age** (Juvenil › Literatura y ficción › Iniciación) | Es la clasificación principal: novela de iniciación juvenil | 97 / 6 | 0 de 60 | **Sí** |
| **2** | Teen & Young Adult › Social Issues › **Death** (Juvenil › Temas sociales › Muerte y duelo) | El duelo por la abuela es el centro del libro | 3 / 1 232 (medida incoherente: la búsqueda dentro de esta categoría no filtra bien) | 2 de 58 | **Sí** |
| **3** | Literature & Fiction › Genre Fiction › **Death, Grief & Bereavement** (Literatura y ficción › Muerte, duelo y pérdida) | La clasificación secundaria para adultos, con poca competencia | 129 / 13 | 1 de 60 | **Sí** |
| alt. | Literature & Fiction › Genre Fiction › Coming of Age | Secundaria para adultos, «novela de iniciación» | 530 / 21 | 0 de 60 | Si se prefiere el lado «iniciación» al lado «duelo» |
| alt. | Teen & Young Adult › Literature & Fiction › Loners & Outcasts | La amistad con Lucio, el marginado | 5 / 1 | 0 de 59 | Muy poca competencia, pero encaja menos |
| alt. | Literature & Fiction › Small Town & Rural | El pueblo rural cubano | 2 169 / 62 | 2 de 60 | Mucha competencia |
| no | Literature & Fiction › Foreign Language Fiction › Spanish | Amazon.com ya agrupa así los libros en español | 53 503 / 4 110 | 32 de 59 | No: es enorme y es la de Isabel Allende |

**Por qué así:** en las tres propuestas los más vendidos son libros en inglés, y en español apenas hay competencia. Hipótesis (sin fuente ni medición del ranking): en listas con poca competencia en español es más fácil subir puestos con pocas ventas. Las de duelo y las de iniciación juvenil tienen menos de 130 títulos que coincidan con «novela».

### 1.3 Siete palabras clave

Reglas de KDP (https://kdp.amazon.com/en_US/help/topic/G201298500): hasta 7 casillas, una palabra o frase corta en cada una. No repetir título ni autor. No usar opiniones de calidad («el mejor»), términos temporales («nuevo»), marcas ni nombres de otros autores, ni nombres de programas de Amazon. Se pueden encadenar varias palabras en una casilla.

Competencia = resultados en la Tienda Kindle de Amazon.com con esa búsqueda (`datos/palabras.json`). Menos resultados significa menos libros con los que competir por esa búsqueda; la posición final también depende de las ventas y otros factores (ayuda de KDP). «Amazon.es autocompleta» = lo que devuelve el autocompletado de Amazon.es para **una parte** de la frase (la frase completa no devuelve nada en ninguna de las siete): señal de que la gente escribe esa parte. Datos en `datos/autocompletado-amazon-es.txt`. Solo da una sugerencia por consulta, así que que no salga no prueba que nadie la busque.

| # | Palabra clave | Competencia (resultados Kindle) | Amazon.es autocompleta | Demanda fuera de Amazon | Por qué |
|---|---|---|---|---|---|
| 1 | **realismo mágico juvenil** | 79 | «realismo mágico» sí (8 192 resultados solo) | Google sugiere «libros de realismo mágico para niños» | Nombra el género, que no tiene categoría propia |
| 2 | **novela corta juvenil** | 1 230 | «novela corta» sí | Google: «novelas cortas para adolescentes de secundaria», «libros cortos para leer en un día» | Dice que es corta, que es justo lo que buscan los profesores |
| 3 | **novela juvenil duelo** | 60 | «libros sobre el duelo» sí (266) | Google: «libros sobre duelo para adolescentes» | El tema central; competencia muy baja |
| 4 | **muerte de la abuela novela** | 129 | no | Google: «libros sobre el duelo de un abuelo» | Lo que solo este libro tiene: duelo por una abuela, para 12+ |
| 5 | **literatura cubana juvenil** | 277 | «literatura cubana» sí | Google: «libros cubanos para adolescentes» | Diáspora, profesores y lectores de Cuba |
| 6 | **padre e hijo novela** | 268 | no | Google: «libros sobre padres e hijos» | El padre que no llora |
| 7 | **realismo mágico cubano** | 2 | no | Google sugiere «realismo magico cubano» | Hueco casi vacío: quien lo busque lo encuentra |

Suplentes medidas: «pueblo cubano infancia» (84), «novela de iniciación» (370), «novela juvenil cuba» (226), «amistad intergeneracional» (2, sin señal de demanda), «novela cubana» (788, Amazon.es la sugiere).

### 1.4 Descripción del libro (dice que es novela corta)

Ayuda de KDP (https://kdp.amazon.com/en_US/help/topic/G201189630): hasta 4 000 caracteres contando el HTML. Admite `<p>`, `<b>`, `<i>`, `<br>`, `<ul>`/`<li>` y `<h4>` a `<h6>`. No admite enlaces, contacto, reseñas ni citas, precios, información temporal ni spoilers. KDP recomienda unas 150 palabras con una primera frase fuerte. Esta tiene unas 170. No adelanta el final y se basa en la sinopsis publicada en la web.

```html
<p><b>Una novela corta sobre el duelo, la amistad y las grietas por donde a veces se cuela lo imposible.</b></p>
<p>Ismael tiene trece años y necesita a su abuela. Nota su ausencia en los rincones de la casa y en el silencio de su padre, que tampoco sabe llorar. Una tarde, en su pueblo del campo cubano, conoce a Lucio, un hombre al que todos miran de lado y que, al parecer, sabe cómo atravesar el tiempo y el espacio para encontrarla de vuelta.</p>
<p>Juntos buscarán la grieta por donde pasar. El problema es que esa grieta puede aparecer en el lugar más insólito.</p>
<p><i>El rompedor de burbujas</i> es una novela corta juvenil de realismo mágico, para lectores a partir de 12 años y para los adultos que todavía recuerdan cómo se mira el mundo a esa edad. La cuenta Ismael, ya adulto, recordando el tiempo en que quiso traer a su abuela de vuelta. Se lee de una sentada.</p>
```

Comprobar con Eric: la web la llama «novela ilustrada»: si la edición de KDP lleva ilustraciones, añadir «con ilustraciones del autor» en el último párrafo.

---

## 2. La misma identidad en todas partes (historia 2)

**Datos comunes (iguales en todos los sitios):**

| Campo | Valor |
|---|---|
| Nombre | **Eric Cordero** (forma alternativa: Eric Cordero Hernández, como en el Impressum de eulernest.com) |
| Foto | La de la web: `https://ericcordero.art/eric.jpg` (el mismo fichero en todos los sitios) |
| Web oficial | https://ericcordero.art |
| Instagram | https://www.instagram.com/ericcorderohernandez/ |
| Título del libro | Una sola forma en todas partes. Recomiendo «El rompedor de burbujas», según la norma de la RAE para títulos, salvo que la portada diga otra cosa. La web hoy usa «El Rompedor de Burbujas» |

**Biografía corta** (tercera persona, unos 480 caracteres; vale para Goodreads, Author Central y la contraportada):

> Eric Cordero nació en Quivicán, en la provincia de La Habana, Cuba. Escribe y dibuja, y casi nunca por separado: sus dibujos son escenas de historias. Se graduó de Arquitectura en 2005 y se formó como narrador en el curso de narrativa del Centro Onelio Jorge Cardoso, en La Habana. Desde 2022 vive en Alemania y escribe en español, el idioma en el que piensa. *El rompedor de burbujas* es su novela. Sus láminas y haikus ilustrados están en ericcordero.art.

**Biografía de una línea** (descripción en Wikidata, en redes y en los datos para buscadores de la web): «escritor e ilustrador cubano».

Las dos salen del texto «Sobre mí» que ya está publicado en ericcordero.art, sin añadir datos nuevos.

| Sitio | Requisito | Qué hace Eric | Fuente |
|---|---|---|---|
| **Amazon Author Central** | Cuenta KDP y el libro ya en Amazon. Se reclama buscando el libro por ISBN, ASIN o nombre. En Amazon.es la página de autor se crea sola si hay libros allí, pero toma los datos de Amazon.com y «cannot currently be edited»: hay que rellenarla en **Amazon.com** (en español) | Tras publicar: author.amazon.com → reclamar el libro → pegar la biografía corta y subir la foto | https://kdp.amazon.com/en_US/help/topic/G200644310 |
| **Goodreads (autor)** | Programa gratuito para cualquier autor. Se busca el libro por ISBN, ASIN o título y se pide el perfil. Responden por correo en unos 2 días hábiles. Límite de biografía: sin verificar | Tras publicar (o con el ISBN ya asignado): pedir el perfil, pegar la biografía corta, la foto y la web | https://www.goodreads.com/author/program |
| **Goodreads (libro)** | El libro aparece solo cuando Amazon lo publica. Si no, se añade a mano (vía de alta manual sin verificar) | Comprobar título, autor, ISBN, portada y descripción (§1.4). **Comprobado el 2026-12-11:** ya está, importado de Amazon, con portada, descripción y 106 págs.; título «El rompedor de burbujas (Spanish Edition)» y autor «Eric Cordero Hernandez» (sin tilde), aún sin perfil de autor reclamado. **2026-12-15:** Eric envió la solicitud del programa de autores (Goodreads confirmó en pantalla: «We will send you an email when you're approved within 2 business days»); ese día la ficha seguía sin autor verificado. La edición Kindle es otra obra (https://www.goodreads.com/book/show/268625897): unirlas tras la aprobación (kdp-skill#11) | https://www.goodreads.com/book/show/268712060 · autor: https://www.goodreads.com/author/show/74595955 |
| **Wikidata** | Ítem admitido si es «una entidad identificable con referencias públicas serias» o por necesidad estructural (criterios 2 y 3). Para un autor novel conviene esperar a tener referencias externas: el libro publicado con ISBN y, mejor aún, una reseña o una nota de prensa | Tras publicar y con una referencia externa: crear los dos ítems con las declaraciones de abajo | https://www.wikidata.org/wiki/Wikidata:Notability |
| **Web** | La página «Sobre mí» ya lleva el mismo texto | En `persona()` de la web: añadir `image`, `description` y `sameAs` con Goodreads, Author Central y Wikidata cuando existan (lo recoge ericcorderoArt#9) | ericcorderoArt `docs/investigacion/seo.md` §2 |

**Declaraciones para Wikidata** (códigos comprobados el 2026-12-04 en la API de Wikidata, salvo el ítem de Quivicán, que hay que buscar):

| Ítem | Propiedad | Valor |
|---|---|---|
| Eric Cordero | etiqueta es/en/de | Eric Cordero · alias: Eric Cordero Hernández · descripción: escritor e ilustrador cubano |
| | instancia de (P31) | ser humano (Q5) |
| | ocupación (P106) | escritor (Q36180); ilustrador (Q644687) |
| | lugar de nacimiento (P19) | Quivicán (buscar el ítem) |
| | lenguas habladas, escritas o signadas (P1412) | español (Q1321) |
| | sitio web oficial (P856) | https://ericcordero.art |
| | nombre de usuario en Instagram (P2003) | ericcorderohernandez |
| | ID de autor en Goodreads (P2963) / ID de autor en Amazon (P4862) | cuando existan |
| | imagen (P18) | solo si Eric sube la foto a Wikimedia Commons con licencia libre |
| El rompedor de burbujas | instancia de (P31) | obra literaria (Q7725634) |
| | autor (P50) | Eric Cordero |
| | idioma de la obra (P407) | español (Q1321) |
| | género (P136) | realismo mágico (Q147516) |
| | forma artística (P7937) | novela corta (Q149537) |
| | fecha de publicación (P577) | la de KDP |
| | ISBN-13 (P212) | va en un ítem aparte, de la edición impresa |

---

## 3. Ficha del libro en ericcordero.art (historia 3)

La página ya existe (`/escritura/el-rompedor-de-burbujas`) y la rehace el ticket **ericcorderoArt#6**. Este informe le da la edad, el género y los datos para buscadores. Hoy su `grafoLibro()` solo lleva `name`, `inLanguage` y `author`, y la descripción para buscadores es «Novela y cuentos de Eric Cordero».

**Texto visible que debe añadirse** (debajo de la sinopsis): «Novela corta juvenil de realismo mágico · A partir de 12 años · También para adultos».

**Descripción para buscadores** (≤ 160 caracteres): «Ismael, 13 años, busca a su abuela muerta con Lucio, que sabe atravesar el tiempo. Novela corta juvenil de realismo mágico de Eric Cordero.»

**Datos estructurados** (sustituyen al nodo Book actual; `workExample` y `offers` solo cuando el libro esté a la venta):

```json
{
  "@type": "Book",
  "@id": "https://ericcordero.art/escritura/el-rompedor-de-burbujas#libro",
  "name": "El rompedor de burbujas",
  "author": { "@id": "https://ericcordero.art/#eric" },
  "inLanguage": "es",
  "image": "https://ericcordero.art/libros/el-rompedor-de-burbujas.jpg",
  "description": "<la sinopsis publicada>",
  "genre": ["Novela juvenil", "Realismo mágico", "Novela de iniciación"],
  "bookFormat": "https://schema.org/EBook",
  "typicalAgeRange": "12-",
  "audience": { "@type": "PeopleAudience", "suggestedMinAge": 12 },
  "about": ["duelo", "abuela", "relación padre e hijo", "amistad", "Cuba rural"],
  "workExample": [
    { "@type": "Book", "bookFormat": "https://schema.org/EBook", "identifier": { "@type": "PropertyValue", "propertyID": "ASIN", "value": "<ASIN del ebook>" }, "url": "<enlace de Amazon>" },
    { "@type": "Book", "bookFormat": "https://schema.org/Paperback", "isbn": "<ISBN de la tapa blanda>", "numberOfPages": "<n.º>", "url": "<enlace de Amazon>" }
  ]
}
```

`typicalAgeRange` y `audience` son de schema.org (https://schema.org/typicalAgeRange, https://schema.org/PeopleAudience). Google no saca de ahí un resultado enriquecido para autores sueltos: las «Book actions» son solo para grandes proveedores (https://developers.google.com/search/docs/appearance/structured-data/book). Aun así, deja escritos en la página la edad y el género de forma que una máquina los pueda leer; que cada IA los use no está documentado. Para salir en AI Overviews basta con estar indexado y tener texto útil (https://developers.google.com/search/docs/appearance/ai-features). El robots.txt de la web ya deja pasar a Googlebot, OAI-SearchBot y PerplexityBot (informe SEO de ericcorderoArt §3).

---

## 4. Reseñadores y listas (historia 4)

**Regla de oro:** se ofrece el ejemplar sin exigir reseña ni condicionarla, y se avisa de que la reseña es libre. Amazon prohíbe reseñas pagadas o a cambio de algo (https://www.amazon.com/gp/help/customer/display.html?nodeId=GLHXEX85MENUE4XF). Nadie envía nada sin Eric: los borradores están en su Gmail.

**Lista aprobada por Eric en la sala el 2026-12-08.**

### 4.1 Blogs con condiciones publicadas (se pueden contactar ya)

| Blog | Enlace | Acepta autopublicados | Formato | Contacto | Encaje |
|---|---|---|---|---|---|
| El Club de los Libros | https://www.elclubdeloslibros.es/ | Sí, «sea del género que sea» | No indicado | Formulario «¿Quieres que reseñe tu libro?» | Medio |
| Humilde Lector | https://humildelector.com/contacto/ | Sí, sección «Escribo la reseña de tu libro» | No indicado | Formulario en /contacto | Medio |
| Antía's Readings | https://www.antiasreadings.com/2017/01/contacto.html | Sí, editoriales, autores y autopublicados. Infantil, juvenil y adulta. Publica en blog, Goodreads e Instagram | No indicado | Correo en esa página | **Alto** (juvenil) |
| Adicción Literaria | https://adiccion-literaria.blogspot.com/p/sobre-mi.html | Defiende a autores noveles. Novela juvenil como tema principal | Papel preferido, digital como segunda opción | Correo en «Sobre mí». Puede estar inactivo (último comentario de 2019) | Alto, si sigue activo |
| Anika entre libros | https://anikaentrelibros.com/publicidad | No menciona autopublicados. Solo libros ya a la venta y de los dos últimos años | **Solo papel** | Punto 5 de la página. Solo contesta si va a reseñar | Para la tapa blanda |
| Entre lectores y libros | https://entrelectoresylibros.blogspot.com/p/colaboraciones-de-editoriales-y-autores.html | Sí, sección de autores independientes | No indicado | «Habla conmigo» en esa página | Medio |
| Aeterna Lecturas | https://aeternalecturas.com/novela-juvenil/resenas | Reseña juvenil, algún autopublicado. Sin política escrita | — | https://aeternalecturas.com/contacto/ | Medio |

### 4.2 Booktubers, booktokers y bookstagrammers en español

YouTube, TikTok e Instagram no dejan leer las bios desde aquí, así que **ninguno tiene confirmado que acepte propuestas**. Antes de escribirles, Eric mira la bio o el «Acerca de»: si hay correo de negocios, lo usa; si dice «no acepto libros», lo descarta. Los tamaños vienen de listas de terceros, mayoritariamente de 2022-2023 (fuente en cada fila).

| Creador | Plataforma | País | Tamaño (fuente) | Temática | Encaje |
|---|---|---|---|---|---|
| El Estante Literario (Luis Miguel Mesa) | [YouTube](https://www.youtube.com/@elestanteliterario) | Colombia | 30,7 k ([Writing Tips Oasis](https://writingtipsoasis.com/es/los-mejores-booktubers/)) | Literatura latinoamericana contemporánea | **Alto** |
| Cartas de un lector (Rodrigo Unda) | [YouTube](https://www.youtube.com/@cartasdeunlector) | México | 28,5 k (ídem) | Literatura contemporánea | Medio |
| Nube de Palabras (Sara Cantador) | [YouTube](https://www.youtube.com/@Nubedepalabras) | España | 81,7 k (ídem) | Fantasía y juvenil | Medio |
| Little Red Read (Patricia García) | [YouTube](https://www.youtube.com/@LittleRedRead) | España | 53 k (ídem) | Juvenil y romántica | Medio |
| My Own Little Bookshelf (Fer Bañuelos) | [YouTube](https://www.youtube.com/@MyOwnLittleBookshelf) | México | 13 k (ídem) | Juvenil y romance | Medio |
| Arcade's Books (Ángela Arcade) | [TikTok](https://www.tiktok.com/@arcadesbooks) | Colombia | 26,1 k ([Writing Tips Oasis](https://writingtipsoasis.com/es/mejores-booktokers/)) | Sagas juveniles; también consejos para escritores | Medio |
| Agustina de Diego | [Instagram](https://www.instagram.com/agusrecomienda/) | Argentina | 38,2 k ([Writing Tips Oasis](https://writingtipsoasis.com/es/los-mejores-bookstagrammers/)) | Literatura contemporánea: novela y cuento | **Alto** |
| Vanessa Migliore | [Instagram](https://www.instagram.com/vanessarmigliore/) | España | 69,5 k (ídem) | Fantasía, **realismo mágico**, clásicos | **Alto** |
| Paula Riveros (@lectorademetro) | plataforma por confirmar | Chile | — ([La Tercera, 2026-06-21](https://www.latercera.com/culto/noticia/bookfluencers-chilenos-el-triunfo-de-la-literatura-en-las-redes-sociales/)) | Ediciones independientes | Alto |
| Victor «Real y Mágico» | YouTube | Cuba | ~600 (2018-19; [Diario de Cuba](https://diariodecuba.com/cultura/1656243746_40415.html), sin verificar) | Booktuber cubano | Alto por tema, muy pequeño |
| Hansel Pérez («Cita de autor») | YouTube | Cubano en Miami | 260 (2021; ídem, sin verificar) | Literatura cubana | Alto por tema, muy pequeño |
| *Referencia, improbable:* Abriendo Libros (Alberto Villarreal) | [YouTube](https://www.youtube.com/@AbriendoLibros) | México | 243 k | Literatura latina contemporánea | Grande |
| *Referencia, improbable:* El Coleccionista de Mundos | [YouTube](https://www.youtube.com/@ElcoleccionistadeMundos) | España | 270 k | Infantil y juvenil | Grande |

### 4.3 Servicios de ejemplares anticipados

| Servicio | Español | Precio | Veredicto | Fuente |
|---|---|---|---|---|
| NetGalley (paquete para independientes) | No cita España ni el español entre sus mercados | Tarifa bajo petición | No | https://www.netgalley.com/tour |
| Booksprout | Sin verificar que haya lectores en español; domina el romance | 9 a 59 USD al mes | No por ahora | https://booksprout.co/pricing |
| Voracious Readers Only | Sin verificar | Fuentes contradictorias | No | — |

**Conclusión:** en español rinde más el contacto uno a uno (blogs de §4.1 y creadores de §4.2) que las plataformas de pago.

### 4.4 Borradores de mensaje (en el Gmail de Eric, sin destinatario)

1. **«Propuesta de reseña: El rompedor de burbujas (novela corta juvenil)»**, para los formularios y correos de los blogs.
2. **«Para tu canal: novela corta juvenil de realismo mágico cubano»**, para el correo de negocios o el mensaje directo de los creadores.

**Decidido por Eric (2026-12-08):** el ejemplar se ofrece descargándolo gratis en Amazon durante los días de promoción gratuita de KDP Select, no enviando el EPUB; el Manager adapta los borradores. Los dos dicen que la reseña es libre y que no se espera nada a cambio. En la primera línea dicen dónde mandarlos. El hueco «[nombre]» y una frase sobre un vídeo o una reseña concreta suyos los rellena Eric en cada envío.

### 4.5 Listas temáticas y de Goodreads

**Regla:** desde 2015 Goodreads no deja al autor añadir ni votar sus propios libros en Listopia (https://www.goodreads.com/topic/show/17887359-update-to-listopia-voting). Las listas son para que las propongan lectores, reseñadores o amigos, nunca Eric ni a cambio de nada.

| Tema | Lista | Libros / votantes |
|---|---|---|
| Realismo mágico juvenil | [YA Magical Realism](https://www.goodreads.com/list/show/102612.YA_Magical_Realism) | 91 / 102 |
| Realismo mágico | [Favorite Magical Realism Novels](https://www.goodreads.com/list/show/143.Favorite_Magical_Realism_Novels) | 1 397 / 4 737 |
| Duelo juvenil | [YA Death & Dying Books](https://www.goodreads.com/list/show/2182.YA_Death_Dying_Books) | 249 / 322 |
| Duelo juvenil | [Losing Someone – Grief-themed Books in YA Fiction](https://www.goodreads.com/list/show/36108.Losing_Someone_Grief_themed_Books_in_Young_Adult_Fiction) | 147 / 175 |
| Cuba | [Books About Cuba/Cubans](https://www.goodreads.com/list/show/228.Books_About_Cuba_Cubans) | 333 / 166 |
| Cuba | [Cuban Literature](https://www.goodreads.com/list/show/190250.Cuban_Literature) | 2 / 2 (la más fácil de destacar) |
| Latinoamérica | [Latin American Fiction](https://www.goodreads.com/list/show/186.Latin_American_Fiction) | 906 / 1 230 |
| Iniciación | [Best Coming of Age Stories](https://www.goodreads.com/list/show/194.Best_Coming_of_Age_Stories) | 1 435 / 1 565 |
| Novela corta | [Best Current YA Reads Under 300 Pages](https://www.goodreads.com/list/show/72381.Best_Current_YA_Reads_Under_300_Pages) | 125 / 35 |

No existe en Goodreads una lista de «novelas cortas juveniles en español» ni de «realismo mágico juvenil en español». Si un lector la crea, el libro tiene pocos rivales.

---

## 5. Preguntas que solo este libro responde, convertidas en propuestas (historia 5)

Evidencia = sugerencias del autocompletado de Google o YouTube en español (consultadas el 2026-12-04) y qué ocupa hoy los primeros resultados. No hubo acceso a volúmenes de búsqueda: el orden es por encaje, no por número de búsquedas.

| # | Pregunta real | Evidencia | Qué hay hoy arriba | Propuesta | Formato y sitio |
|---|---|---|---|---|---|
| 1 | ¿Qué novela juvenil trata el duelo por una abuela? | Google: «libros sobre duelo para adolescentes», «libros sobre el duelo de un abuelo» | Ensayos para adultos ([Planeta](https://www.planetadelibros.com/blog/listas-y-tops-literarios/articulo-libros-para-superar-el-duelo)) y álbumes infantiles | «Cuando se muere la abuela: una novela para leer a los 12 años». Eric cuenta por qué escribió el duelo de Ismael, con un fragmento breve y una guía de conversación para familias | Página en ericcordero.art (§ escritura), enlazada desde la ficha |
| 2 | ¿Hay realismo mágico para jóvenes, y corto? | Google: «libros de realismo magico cortos», «libros de realismo mágico para niños»; YouTube: «libros realismo magico» | Listas de García Márquez y *Aura* ([Educación 3.0](https://www.educaciontrespuntocero.com/libros/libros-del-realismo-magico/)) | «Realismo mágico juvenil: qué es y por dónde empezar», con su libro como ejemplo contemporáneo y breve | Página en la web + vídeo corto de 60 s (lámina animada + voz) |
| 3 | ¿Qué es el realismo mágico cubano? | Google sugiere «realismo magico cubano» | Casi nada contemporáneo | «Lo mágico en un pueblo cubano»: de dónde salen Lucio y la grieta, con dibujos del autor | Vídeo largo en YouTube + texto en la web |
| 4 | Libros cubanos para adolescentes | Google: «libros cubanos para adolescentes», «…para niños» | [Crecer siendo cubano](https://clubs.scholastic.com/crecer-siendo-cubano/9781338830866-rco-us.html) (en inglés en origen) y un artículo de Cubanet | Lista comentada «Libros cubanos para leer a los 12-15 años», con su novela y otras que Eric recomiende (honesta, no solo la suya) | Página en la web; mandarla a profesores y bibliotecas de la diáspora |
| 5 | Padres e hijos que no expresan lo que sienten | Google: «libros sobre padres e hijos» | Listas para adultos: *El olvido que seremos*, *La carretera* | «Un padre que no llora»: la relación de Ismael con su padre, para el Día del Padre | Post y reel en Instagram (19 de marzo en España, tercer domingo de junio en Latinoamérica) |
| 6 | Amistad con alguien diferente | Google: «libros sobre amistad para adolescentes» | Sin un top claro (sin verificar) | «Lucio, el hombre al que nadie miraba»: amistad entre un niño y un marginado | Vídeo corto + texto en la ficha del libro |
| 7 | Novela corta para plan lector de secundaria | Google: «novelas cortas para adolescentes de secundaria», «libros para plan lector secundaria», «libros cortos para leer en un día»; YouTube: «novelas cortas en español» | Listas en PDF de plan lector | **Guía de lectura para profesores** (temas, preguntas por capítulo, actividad de escritura). Con ~17 700 palabras se lee en 3 o 4 sesiones | PDF descargable en la web, junto al dossier de prensa |
| 8 | Libros como *Cien años de soledad* para adolescentes | Google: «libros como cien años de soledad» | Listas generalistas ([Planeta](https://www.planetadelibros.com/blog/listas-y-tops-literarios/articulo-cien-anos-de-soledad-libros-similares)) | «Antes de *Cien años de soledad*: realismo mágico para empezar», sin decir que se le parece (nada de usar el nombre del autor como gancho en Amazon) | Vídeo en YouTube + página en la web |

**Prioridad recomendada:** 7 (guía para profesores: la que más lectores trae por ejemplar), 1 y 2 (las búsquedas con más señal), y 5 para la fecha del Día del Padre.

---

## 6. ¿Google Books con vista previa rompe KDP Select? (historia 6)

| Fuente | Qué dice |
|---|---|
| Ayuda de KDP Select (https://kdp.amazon.com/en_US/help/topic/GD9PMU58BV24QFZ7) | «Your Kindle eBook must also be exclusive to the Kindle Store for the KDP Select enrollment period» y «the Kindle eBook can only be distributed through KDP and public libraries». También: «you can continue to distribute print, video, or other formats of your title elsewhere» |
| Google Books Partner Center (https://support.google.com/books/partner/answer/3291443) | Estado «Live on Google Books»: el libro «is available for preview on Google Books but isn't available for sale in the Google Play Store» |
| Google, programa de vista previa (https://support.google.com/books/partner/answer/3324395) | Se puede dar vista previa «even if the book isn't on Google Play» |
| BookFunnel (tercero) (https://authors.bookfunnel.com/help/kdp-select-kindle-unlimited-books-in-group-promos) | Antes Select permitía «up to a 10% sample»; «Amazon removed this language» |

**Conclusión:**

| Caso | ¿Rompe la exclusividad de KDP Select? |
|---|---|
| Subir el **ebook** a Google Play Libros, en venta o solo con vista previa | **Sí, la rompe.** Una vista previa en Google Books es distribuir la versión digital fuera de KDP, y la regla dice que el ebook «can only be distributed through KDP». La regla del 10 % ya no está en la ayuda, así que no hay muestra «permitida» en la que apoyarse |
| Que Google Books tenga una ficha **sin vista previa**, creada a partir del ISBN | No: es solo información del libro, no distribución |
| Vista previa de la **tapa blanda** subiendo su PDF a Partner Center | La regla de Select deja vender el impreso en otros sitios, pero Google enseñaría páginas en digital. **Riesgo: no está aclarado en ninguna fuente.** No hacerlo sin respuesta escrita de KDP |
| Libro **fuera** de KDP Select | No hay problema: se puede subir a Google Play Libros con vista previa |

**Recomendación:** mientras el ebook esté en Select, nada de vista previa en Google Books. Para que Google y las IA tengan texto del libro, ya sirven la ficha de la web (§3) y el «Leer muestra» de Amazon. Antes de inscribirse en Select, Eric pregunta a KDP por escrito (Contact Us › KDP Select). El borrador «Pregunta a KDP Select: vista previa en Google Books y extracto en mi web» está en su Gmail y cubre también la duda del extracto de ericcorderoArt#6. Esto se revisa al terminar los primeros 90 días de Select: si Kindle Unlimited no aporta lecturas, salir de Select y abrir Google Play Libros.

---

## 7. Capítulo mal numerado «XX» → «XIX» (historia 7)

**Hecho en el PC el 2026-12-04** (el Manager pasó el script por los ficheros de maqueta, que solo están allí). Los originales no se tocan; las versiones corregidas llevan `-XIX` en el nombre:

| Fichero corregido (en `obras/El rompedor de burbujas/KDP-preparacion/`) | Qué cambió | Comprobado |
|---|---|---|
| `Libro-Kindle-capitulos-revisados-XIX.epub` | el número del capítulo en el texto y la tabla de navegación de Kindle (`toc.xhtml` y `toc.ncx`) | la secuencia queda XVI, XVII, XVIII, XIX en los tres sitios; ningún «XX» suelto; zip íntegro con `mimetype` primero |
| `revision-capitulos/Interior-capitulos-parrafo-XIX.odt` | el número del capítulo (párrafo con estilo P5); este ODT no tiene índice | la secuencia queda XVI, XVII, XVIII, XIX; ningún «XX» suelto; zip íntegro |

- **Script:** `kdp-skill/scripts/renumerar_capitulo.py ENTRADA SALIDA --de XX --a XIX`. Funciona con EPUB y ODT y solo usa Python estándar.
- **Dónde cambia el número:**
  - en los títulos de capítulo (h1-h6 en el EPUB, `text:h` en el ODT);
  - en los **párrafos sueltos cuyo texto entero es el número** (`<p class="capitulo">` en el EPUB, `<text:p>` con estilo en el ODT): así está maquetado este libro, y la primera versión del script no los veía;
  - en el índice de LibreOffice (`text:index-body`);
  - en la **tabla de navegación del ebook de Kindle** (`nav.xhtml`/`toc.xhtml` y `toc.ncx`) y en las páginas de índice del EPUB.
- **Dónde no lo cambia:** ids, enlaces, el texto corrido (un párrafo «XX años después» no se toca), ni «XXI» o «XXX».
- **Cuándo se niega:** si «XIX» ya existe como título o como párrafo suelto, o si la salida es la misma que la entrada (nunca sobrescribe).
- **Pruebas:** `python -m unittest kdp-skill/scripts/test_renumerar_capitulo.py -v` → `Ran 16 tests … OK`. Las tres nuevas (párrafo de capítulo en EPUB y en ODT, negativa si «XIX» ya es un párrafo) fallan con la versión anterior del script.
- **Lo que queda:** el PDF del interior impreso de 106 páginas (`Interior-impreso-capitulos-revisados.pdf`) se montó insertando las ilustraciones en un PDF de 98 páginas con scripts propios (`recursos/`); exportar el ODT corregido da 98 páginas sin ilustraciones. Rehacerlo es un ticket aparte del PC. Antes de subir a KDP, abrir el EPUB corregido en Kindle Previewer.

---

## Fuentes principales

- KDP, categorías y edad de lectura: https://kdp.amazon.com/es_ES/help/topic/G200652170
- KDP, palabras clave: https://kdp.amazon.com/en_US/help/topic/G201298500
- KDP, descripción: https://kdp.amazon.com/en_US/help/topic/G201189630
- KDP Select: https://kdp.amazon.com/en_US/help/topic/GD9PMU58BV24QFZ7
- Author Central: https://kdp.amazon.com/en_US/help/topic/G200644310
- Goodreads Author Program: https://www.goodreads.com/author/program · Listopia: https://www.goodreads.com/topic/show/17887359-update-to-listopia-voting
- Wikidata, notabilidad: https://www.wikidata.org/wiki/Wikidata:Notability · libros: https://www.wikidata.org/wiki/Wikidata:WikiProject_Books
- Google Books Partner Center: https://support.google.com/books/partner/answer/3291443 · https://support.google.com/books/partner/answer/3324395
- Google, datos estructurados de libros: https://developers.google.com/search/docs/appearance/structured-data/book · funciones de IA: https://developers.google.com/search/docs/appearance/ai-features
- Amazon.com, árbol de más vendidos de la Tienda Kindle y búsqueda: medido con `datos/medir_categorias.py` y `datos/medir_palabras.py`
- Informe SEO de ericcordero.art (dragaminas/ericcorderoArt, `docs/investigacion/seo.md`)
