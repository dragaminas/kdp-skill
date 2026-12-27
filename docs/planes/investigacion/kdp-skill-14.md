# Investigación de kdp-skill#14 (página de créditos)

Fecha: 2026-12-27. Dos agentes Sonnet en paralelo, con fuentes web; el reconocimiento de los ficheros lo hizo el controlador.

## Pregunta y decisiones que dependen de ella

¿Qué debe llevar la página de créditos de *El rompedor de burbujas* (autor residente en Alemania, KDP, mercado principal amazon.es) y cómo se añade sin tocar el resto del libro?

Decisiones que dependen: qué datos son obligatorios (¿dirección?), dónde va la página, cuántas páginas gana el interior, si cambia la cubierta y si la edición bilingüe cambia de número de páginas.

## Estado del arte

| Nivel | Hallazgo | Certeza | Fuente |
|---|---|---|---|
| General | Rige el país del editor (Alemania, ley de prensa del Land), no la tienda | razonado sobre norma verificada | `datos-kdp-skill-14/alemania-ue.md` §5 |
| General | Impreso: nombre y dirección del autor-editor y de la imprenta son obligatorios (§ 8 LPG NRW y equivalentes) | verificado en NRW, BW, Baviera, Brandeburgo | `alemania-ue.md` §1 |
| General | GPSR (UE 2023/988, art. 9.6): dirección postal y correo del fabricante en el producto | verificado el texto; quién es fabricante en KDP, no | `alemania-ue.md` §4 |
| General | España: nada obligatorio para un editor no domiciliado en España (Ley 23/2011, art. 6) | verificado el texto; la conclusión es razonada | `datos-kdp-skill-14/espana-kdp.md` §1, §6 |
| Herramientas | KDP no exige página de créditos; si lleva ISBN, debe coincidir; va en la primera página izquierda tras la portada, sin folio | verificado | `espana-kdp.md` §4 |
| Métodos | Lomo crema = páginas × 0,0025 in; sangrado 0,125 in; cambio de páginas ≤ 10 % no exige ISBN nuevo | verificado | `espana-kdp.md` §4 |
| Caso particular | Interior: 106 págs. de 396 × 612 pt, márgenes iguales en pares e impares (54 pt izquierda), Arial 11 pt, folio Arial 9 pt en y=555 | medido con PyMuPDF | abajo |
| Caso particular | El EPUB publicado es `publicacion-ebook/Libro-Kindle-XIX-final.epub` (con las erratas), no `Libro-Kindle-capitulos-revisados-XIX.epub` que cita el ticket | comprobado («la sien con el dedo» solo está en el final) | abajo |
| Caso particular | La bilingüe ya tiene una página de créditos corta (pág. 2) y una de cortesía (pág. 3): ampliar el texto no cambia sus 209 páginas ni su cubierta | medido | abajo |

## Lo que probamos

- PyMuPDF 1.28.2 (Python 3.10) abre el interior: 106 páginas; título en la 1 y capítulo I en la 2; texto entre x=54 y x=345 en pares e impares (no hay márgenes en espejo), así que insertar una sola página no rompe el medianil.
- `montar-final.py` monta las 106 páginas desde `Interior-capitulos-parrafo-XIX-final.pdf` (98 págs.) más 8 ilustraciones en 5, 8, 18, 51, 57, 64, 74 y 88, y estampa el folio. El mismo montaje sirve con la página nueva.
- El EPUB español es una sola sección; el título es un párrafo y el capítulo I salta de página por CSS. Insertar un bloque entre ambos basta.
- `cubierta_bilingue.generar_svg` ya recalcula el lomo desde `cubierta-106-300ppp.svg`; la parte geométrica se reutiliza. Inkscape está en `C:/Program Files/Inkscape/bin/inkscape.exe`.
- Las 31 pruebas de `kdp-skill/scripts/bilingue` pasan en este PC.

## Qué implica para la especificación

1. Interior: título (1), créditos (2, sin folio), capítulo I en la 3 (impar), ilustraciones una página más allá, página 108 en blanco. Total 108.
2. Cubierta de 108: lomo 0,270 in, ancho 11,520 in; el frente se desplaza 0,005 in.
3. EPUB: se parte del publicado (`Libro-Kindle-XIX-final.epub`). El ISBN se rotula como el de la tapa blanda: un ebook de KDP no tiene ISBN.
4. Bilingüe: mismo número de páginas (209) y misma cubierta; cambia el texto de la página 2 y el EPUB gana una página de créditos. Todavía no tiene ISBN (no está publicada): el texto no lo lleva hasta que KDP lo asigne.
5. La dirección y el correo no se guardan en el repositorio: van en un JSON dentro de `obras/` (fuera de git).

No se puede decidir aún: qué dirección postal y qué correo se imprimen (dato de Eric), y en qué Land vive.

## Dudas / no verificado

- Validez de una dirección «c/o» de un servicio de Impressum.
- Quién es el fabricante según Amazon a efectos del GPSR, y qué dice exactamente la línea de imprenta de la última página.
- Que subir un interior nuevo conserve ASIN y reseñas (es lo esperable; no se leyó en la ayuda oficial).
- El informe de España usó 5 × 8 in en un cálculo; el libro mide 5,5 × 8,5 in y la cubierta de 108 páginas, 11,52 × 8,75 in.
