# Meter las correcciones del lector nativo (kdp-skill#3, historia 5)

Carpeta del libro: `obras/El rompedor de burbujas/bilingue-de/` (en el repo principal del PC). Scripts: `kdp-skill/scripts/bilingue/`.

1. Eric deja el Word corregido en la carpeta como `Der-Blasenbrecher-korrigiert.docx` (control de cambios sin aceptar, cambios aceptados o comentarios: todo vale).
2. `python importar_correcciones.py "<carpeta>/bilingue.json" "<carpeta>/Der-Blasenbrecher-korrigiert.docx" "<carpeta>/correcciones-nativo.md"` → imprime `{"cambios": n, "comentarios": m}`. Falla con el id si el lector borró, duplicó o vació una fila: entonces se mira esa fila con Eric.
3. Leer los comentarios de la tabla de `correcciones-nativo.md`; los que pidan un cambio se añaden a mano al bloque json (mismo formato).
4. `python aplicar_revision.py "<carpeta>" "<carpeta>/correcciones-nativo.md"` → reescribe `de/*.json` y `revision-aplicada.json` (copia antes `revision-aplicada.json` del revisor como `revision-aplicada-terra.json`).
5. `python construir.py "<carpeta>" "<carpeta>/../cubierta-106-300ppp.svg" [--titulo-de "…"]` → rehace `bilingue.json`, el interior (y lo comprueba), el ebook, el Word y la cubierta. Si el nativo cambia el título alemán, va en `--titulo-de` y en `de/c00.json`.
6. Kindle Previewer: `"%LOCALAPPDATA%/Amazon/Kindle Previewer 3/Kindle Previewer 3.exe" <epub> -convert -output <carpeta>/kindle-previewer` → 0 errores.
7. Añadir al informe de revisión una sección «Lector nativo» con el número de cambios y la tabla de `revision-aplicada.json`.
