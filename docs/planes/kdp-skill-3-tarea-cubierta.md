# Tarea 5: cubierta bilingüe a partir de la cubierta publicada (kdp-skill#3, historia 6)

**Historia:** La cubierta dice que es bilingüe. Se demuestra: la cubierta (misma ilustración) lleva «El rompedor de burbujas / Der Blasenbrecher» y la franja «Edición bilingüe Español–Deutsch».

## Archivos

- Crear `kdp-skill/scripts/bilingue/cubierta_bilingue.py` y `kdp-skill/scripts/bilingue/test_cubierta_bilingue.py`.
- No tocar nada más. No editar este enunciado ni el plan.

## Ficha de hechos (verifícalos en el SVG; si algo no cuadra, para y pregunta en el informe)

SVG de partida: `C:/Users/Eric/Documents/Repos/kdp-skill/obras/El rompedor de burbujas/cubierta-106-300ppp.svg` (9 MB, imágenes en base64; **solo se lee, nunca se escribe**). Unidades: pulgadas (`viewBox="0 0 11.515 8.75"`, `width="11.515in"`). Todo el contenido está en la capa `id="guias"`, plano (sin grupos anidados).

| id | qué es | posición |
|---|---|---|
| `image1-3` | fondo de la contraportada (espejado con `transform="scale(-1,1)"`) | x −5.625…0 espejado → 0…5.625 |
| `text2` | texto de contraportada (muchos `tspan`, con `transform=matrix(0.01041667,…)`) | contraportada |
| `text2-8` | biografía del autor | contraportada, abajo |
| `image1-5` | foto del autor | x 1.095, y 6.005 |
| `path9-1-9` | mapa dibujado de la contraportada | contraportada |
| `image1-0` + máscara `mask2` (`rect3`: x 5.6246, ancho 0.26539) | fondo del lomo | lomo |
| `text11-6` | texto del lomo, girado `rotate(-90)` | lomo |
| `image1` | fondo de la portada | x 5.8900 |
| `path1`, `path9`, `path9-1`, `path10` | ilustración de la portada (niño con paraguas, mapa) | portada |
| `text11`, `text11-4`, `text11-4-3` | «Eric Cordero», «EL ROMPEDOR», «DE BURBUJAS» | portada, arriba |

Geometría KDP: sangrado 0,125 in; portada y contraportada 5,5 in; lomo = páginas × 0,0025 in (papel crema). Ancho total = 0,125 + 5,5 + lomo + 5,5 + 0,125. Lomo de partida = 106 × 0,0025 = 0,265 in (empieza en x = 5,625).

## Interfaz exacta

```python
LOMO_POR_PAGINA = 0.0025  # papel crema, pulgadas

def lomo_pulgadas(paginas: int) -> float: ...   # paginas * 0.0025

def generar_svg(svg_origen: str, paginas: int, textos: dict) -> str:
    """Devuelve el SVG nuevo como texto. textos = {
      "titulo_de": "Der Blasenbrecher",
      "franja": "Edición bilingüe Español–Deutsch",
      "lomo": "EL ROMPEDOR DE BURBUJAS · DER BLASENBRECHER",
      "autor": "Eric Cordero",
      "contra": [str, ...],      # párrafos de la contraportada (se maquetan con saltos de línea propios)
      "bio": str }"""

def exportar(svg_texto: str, dir_salida: str, inkscape: str = "C:/Program Files/Inkscape/bin/inkscape.exe") -> dict:
    """Escribe <dir_salida>/cubierta-bilingue.svg, cubierta-bilingue.pdf (Inkscape, --export-type=pdf,
    texto convertido a trazos con --export-text-to-path) y portada-ebook.jpg (solo la portada, 2560 px de alto,
    Inkscape --export-area=x0:0:x1:8.75 en unidades de usuario --export-type=png y luego Pillow a JPG calidad 92).
    Devuelve {"svg": ruta, "pdf": ruta, "jpg": ruta}."""
```

CLI: `python cubierta_bilingue.py <svg_origen> <paginas> <dir_salida>` con los `textos` por defecto de la constante `TEXTOS_DE` (abajo).

## Qué hace `generar_svg` (decisiones del controlador)

Manipulación como texto/XML con `xml.etree.ElementTree` (registra los espacios de nombres `svg`, `xlink`, `inkscape`, `sodipodi` para que el resultado los conserve) o con sustituciones dirigidas por `id`. Las imágenes base64 se copian tal cual.

1. `delta = lomo_pulgadas(paginas) - 0.265`. Ancho nuevo `W = 11.25 + lomo`. Cambia `width="{W}in"` y `viewBox="0 0 {W} 8.75"` (redondeo a 4 decimales).
2. Portada: suma `delta` al `x` de `image1`; envuelve `path1`, `path9`, `path9-1`, `path10`, `text11`, `text11-4`, `text11-4-3` en un `<g transform="translate({delta},0)">` (o añade el `translate` delante de su `transform`). La contraportada no se mueve.
3. Lomo: `rect3` → `x=5.625`, `width=lomo`; `image1-0` → `x = 5.625 - 0.35`, `width = lomo + 0.7` (cubre el lomo entero; la máscara recorta). Sustituye `text11-6` por dos textos girados `rotate(-90)` centrados en el eje del lomo (`x_lomo = 5.625 + lomo/2`): título (`textos["lomo"]`, 0,15 in, centrado en la mitad vertical) y autor (0,13 in, cerca del pie: a 0,6 in del borde inferior). En coordenadas giradas: `y = x_lomo + 0.045` (línea base), `x = -y_página`. Fuente `Liberation Serif`, relleno negro.
4. Título alemán en la portada: nuevo `<text>` «Der Blasenbrecher» en cursiva, 0,26 in, centrado bajo «DE BURBUJAS»: `x = (5.625 + lomo) + 2.875` (centro de la portada sin sangrado), `y = 2.62`, `text-anchor:middle`, `font-family:'Liberation Serif'`, `font-style:italic`, color `#000000`.
5. Franja: `<rect>` a lo ancho de la portada (desde `x = 5.625 + lomo` hasta `W`), `y = 7.62`, alto `0.42`, relleno `#3b2a1a` opacidad 0.88; encima, `<text>` con `textos["franja"]`, 0,19 in, `#f4e9d8`, centrado en el centro de la portada, `y = 7.90`.
6. Contraportada: elimina `text2` y `text2-8`. Escribe `textos["contra"]` como un `<text>` con un `tspan` por línea: caja de x 0,55 a 5,05 in, empieza en y 0,95, letra 0,135 in `Liberation Serif`, interlínea 0,195 in, línea en blanco entre párrafos; corta las líneas por palabras a 68 caracteres como máximo. El primer párrafo va en cursiva. `textos["bio"]` igual, en la caja x 2,10 a 5,05, desde y 6,10, letra 0,115 in, 45 caracteres por línea. No escribir nada en x > 3,2 e y > 7,0 (hueco del código de barras de KDP).

## Textos por defecto (`TEXTOS_DE`, cópialos exactos)

```python
TEXTOS_DE = {
    "titulo_de": "Der Blasenbrecher",
    "franja": "Edición bilingüe Español–Deutsch",
    "lomo": "EL ROMPEDOR DE BURBUJAS · DER BLASENBRECHER",
    "autor": "Eric Cordero",
    "contra": [
        "¿Y si el mundo estuviera lleno de cosas que no sabemos ver? – Und wenn die Welt voller Dinge wäre, die wir nicht sehen können?",
        "Seit dem Tod seiner Großmutter spürt Ismael, dass in seinem Haus und in seinem Leben etwas fehlt. Sein Vater schweigt lieber. Dann taucht Lucio auf: ein seltsamer Mann mit einem Sack voller Bücher, einer Landkarte voller Zeichen und einem Regenschirm ohne Stoff. Lucio ist überzeugt, dass die Welt von unsichtbaren Blasen umgeben ist – und dass man einen Weg finden kann, sie zu durchqueren.",
        "Ein kurzer Roman aus einem Dorf auf Kuba, über Freundschaft, Verlust und das Außergewöhnliche im Alltag.",
        "Zweisprachige Ausgabe: links der spanische Originaltext, rechts die deutsche Übersetzung, Absatz für Absatz auf gleicher Höhe. Mit einem Glossar der kubanischen Ausdrücke. Für Spanischlernende ab Niveau B1.",
    ],
    "bio": "Eric Cordero schreibt und illustriert seine eigenen Geschichten. In „Der Blasenbrecher“ erzählt er von Freundschaft, Verlust und davon, wie man die Welt anders sehen kann.",
}
```

## Pruebas (escribirlas primero; `unittest`; SVG sintético pequeño creado en la prueba con los mismos `id`, una imagen base64 de 1×1 px, nunca el SVG real)

- `test_lomo`: `lomo_pulgadas(240) == 0.6` (con `assertAlmostEqual`, 6 decimales).
- `test_ancho_y_viewbox`: con 240 páginas, `width="11.85in"` y `viewBox="0 0 11.85 8.75"`.
- `test_portada_desplazada`: el `x` de `image1` pasa de 5.89 a 5.89 + 0.335 = 6.225 (4 decimales) y `text11` queda dentro de un grupo o transform con `translate(0.335`.
- `test_textos_nuevos`: el SVG contiene «Der Blasenbrecher», «Edición bilingüe Español–Deutsch», «EL ROMPEDOR DE BURBUJAS · DER BLASENBRECHER» y la palabra «Großmutter».
- `test_contra_sin_texto_viejo`: no quedan `id="text2"` ni `id="text2-8"`.
- `test_hueco_codigo_barras`: ningún `tspan` de la contraportada con x > 3.2 e y > 7.0.
- `test_lomo_mascara`: `rect3` tiene `width` 0.6 y `x` 5.625.

Comando: `cd kdp-skill/scripts/bilingue && python -m unittest test_cubierta_bilingue -v`. `exportar` no se prueba en la suite (necesita Inkscape); el controlador lo ejecuta a mano.

## Reglas

No hacer commit, push, merge ni reset (el commit lo hace el controlador con el mensaje `feat(bilingue): cubierta bilingüe a partir de la publicada (kdp-skill#3)`). Ficheros UTF-8, copiando exactos «–», «ß», «„“», «·». Si dudas, escribe la pregunta en el informe y para. Informe: hora de inicio y fin, salida de las pruebas en rojo y en verde, archivos cambiados.
