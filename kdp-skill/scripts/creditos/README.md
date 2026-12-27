# Créditos y lomo para el libro ya maquetado

Requiere `pypdf` y `reportlab` (los mismos que `bilingue/`). Pruebas: `python -m pytest kdp-skill/scripts/creditos -q`.

Decisiones:
- PDF 106 -> 108: créditos tras la página 1 y una página en blanco tras los créditos; el capítulo I pasa de la p. 2 a la p. 4 y mantiene su paridad. Con `--paginas-extra 1` solo se añaden los créditos (107).
- EPUB: `creditos.xhtml` va al manifiesto y al spine tras la página de título; no se toca el nav ni el NCX (los créditos no suelen ir en el índice).
- SVG: contraportada fija, lomo +0,005 in, portada +0,005 in; ancho 11,515 -> 11,52 in. Nunca se escribe el SVG de entrada.
- Dirección postal: solo con `--direccion "..."`; sin ella no se escribe ninguna.

Desde `kdp-skill/scripts/creditos/`, en el PC (rutas relativas a la raíz del repo; ajusta `--fuente` a un TTF con ©/ü/ß, p. ej. Linux Libertine):

```
cd "kdp-skill/scripts/creditos"
K="../../../obras/El rompedor de burbujas/KDP-preparacion"
mkdir -p "$K/creditos-2026-12"

python pdf_creditos.py "$K/Interior-impreso-XIX-final.pdf" "$K/creditos-2026-12/Interior-impreso-XIX-creditos.pdf" --idiomas es --fuente C:/Windows/Fonts/LinLibertine_R_G.ttf
python epub_creditos.py "$K/Libro-Kindle-capitulos-revisados-XIX.epub" "$K/creditos-2026-12/Libro-Kindle-XIX-creditos.epub" --idiomas es
python cubierta_lomo.py "$K/../cubierta-106-300ppp.svg" "$K/creditos-2026-12/cubierta-108-300ppp.svg" --paginas 108 --paginas-antes 106
```

Edición bilingüe (`bilingue-de/`; ajusta los nombres reales de los ficheros). La bilingüe tiene ISBN propio: pásalo con `--isbn` al generarla (el valor por defecto, 9798149232673, es el de la edición en español). También hay `--edicion`, `--sello` y `--anio`.

```
python pdf_creditos.py "$K/bilingue-de/<interior>.pdf" "$K/creditos-2026-12/<interior>-creditos.pdf" --idiomas es,de --isbn <ISBN-bilingue> --fuente C:/Windows/Fonts/LinLibertine_R_G.ttf
python epub_creditos.py "$K/bilingue-de/<libro>.epub" "$K/creditos-2026-12/<libro>-creditos.epub" --idiomas es,de --isbn <ISBN-bilingue>
```

Si el EPUB no detecta bien la página de título (se prefiere `epub:type="titlepage"`, luego el título en el texto del `<body>`), añade `--tras-idref <id del spine>`. Comprueba siempre el resultado en Kindle Previewer y el PDF en el Previewer de KDP antes de subirlo.
