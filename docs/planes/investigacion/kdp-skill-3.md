# Investigación de kdp-skill#3 (ediciones bilingües)

La investigación de este ticket es `docs/investigacion/ediciones-bilingues.md` (2026-12-09): mercado, reglas de KDP, competencia, legibilidad de los textos y recomendación de formato. Las decisiones de Eric del 2026-12-09 cambian solo una recomendación: es la novela y no la antología de cuentos.

Herramientas de maquetación (lo que falta comprobar en el PC, tarea 0 del plan):

| Necesidad | Herramienta | Licencia | Notas |
|---|---|---|---|
| Página enfrentada alineada por párrafo | LaTeX `reledmac` + `reledpar` (`\Pages`, `\pstart…\pend`) con LuaLaTeX | LPPL 1.3 | Alinea cada `\pstart` izquierdo con su gemelo derecho; con párrafos de largo distinto deja hueco en la página más corta |
| Ebook reflowable con párrafos alternos | EPUB 3 a mano (Python estándar: `zipfile`) | — | KDP acepta EPUB; Kindle Previewer (Windows/Mac) para comprobarlo |
| Archivo para el lector nativo | DOCX generado con LibreOffice (`soffice --convert-to docx`) desde HTML | MPL | o PDF |
| Comprobar las parejas de páginas | `pdftotext -layout` página a página (poppler) | GPL | la prueba de la historia 1 |
