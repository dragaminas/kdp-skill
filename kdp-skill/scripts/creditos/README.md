# Página de créditos de «El rompedor de burbujas» (kdp-skill#14)

Un solo programa monta y comprueba todo lo que se sube a KDP:

```
python kdp-skill/scripts/creditos/generar_entrega.py "<obra>" "<creditos.json>" "<entrega>" [--rehacer]
```

- `<obra>`: la carpeta `obras/El rompedor de burbujas` del clon principal (`obras/` no está en git). Sus ficheros solo se leen.
- `<creditos.json>`: el texto aprobado. Vive en `obras/…/KDP-preparacion/creditos-2026-12/creditos.json`, fuera de git.
- `<entrega>`: la carpeta de salida (`KDP-preparacion/creditos-2026-12`). Si ya tiene salidas, hace falta `--rehacer`.
- Termina con código 0 y `comprobacion.txt` acaba en `RESULTADO: OK`, o con código 1 y `RESULTADO: FALLOS` (las salidas con fallos quedan como `.rechazado`).

**La dirección postal y el correo de Eric no se escriben nunca en git ni en un ticket: el repositorio es público.** Solo van en `creditos.json`. No se inventan ni se buscan: los da Eric.

## `creditos.json`

Cuatro variantes; cada una es una lista de párrafos y `""` es una línea en blanco:

| Variante | Dónde sale |
|---|---|
| `rompedor-impreso` | página 2 del interior de tapa blanda |
| `rompedor-ebook` | detrás del título del EPUB español |
| `bilingue-impreso` | página 2 del interior bilingüe (español y, debajo, alemán) |
| `bilingue-ebook` | página de créditos del EPUB bilingüe; el último `""` separa el español del alemán |

`cargar_creditos` rechaza huecos sin rellenar (`[`, `]`, `PENDIENTE`, `TODO`) y párrafos con espacios en los extremos.

## Qué lee y qué escribe

| Salida | Sale de | Módulo |
|---|---|---|
| `El-rompedor-de-burbujas-ebook-creditos.epub` | `KDP-preparacion/publicacion-ebook/Libro-Kindle-XIX-final.epub` (el publicado) | `epub_seccion_creditos.py` |
| `Interior-108-paginas-creditos.pdf` | `publicacion-tapa-blanda/Interior-capitulos-parrafo-XIX-final.pdf` y las ocho ilustraciones; se compara con `Interior-impreso-XIX-final.pdf` (el publicado, 106 páginas) | `interior_creditos.py` |
| `cubierta-108-300ppp.svg` y `Cubierta-108-paginas-300ppp.pdf` | `cubierta-106-300ppp.svg`; el PDF lo exporta Inkscape | `cubierta_lomo.py` |
| `bilingue-de/Interior-bilingue-creditos.pdf` | `bilingue-de/bilingue.json` e imágenes | `../bilingue/maqueta_enfrentada.py` |
| `bilingue-de/Der-Blasenbrecher-bilingue-creditos.epub` | `bilingue-de/Der-Blasenbrecher-bilingue.epub` | `epub_creditos.py` |
| `comprobacion.txt` | sha256 de entradas y salidas y el resultado de cada comprobación | `generar_entrega.py` |

El interior impreso lleva el número de página estampado, así que no basta con insertar una página: se remonta desde la base sin ilustraciones y se renumera (título, créditos sin número, capítulo I en la 3, la 108 en blanco). `pdf_creditos.py` es del primer intento y no lo usa la entrega.

La cubierta bilingüe no cambia: el interior bilingüe sigue en 209 páginas.

## Requisitos y pruebas

- Python 3.10 con `pymupdf`; `pypdf` y `reportlab` para `bilingue/`; Inkscape 1.4 en `C:/Program Files/Inkscape/bin/inkscape.exe`.
- Pruebas: `python -m pytest kdp-skill/scripts/creditos -q` y `python -m pytest kdp-skill/scripts/bilingue -q`.
- Las pruebas de humo, siempre en una carpeta temporal como `<entrega>`, nunca en la de `obras/`.

Antes de subir nada, mira el EPUB en Kindle Previewer y los PDF en el previsualizador de KDP. El informe legal que explica qué datos lleva la página está en `docs/investigacion/pagina-creditos-ley.md`.
