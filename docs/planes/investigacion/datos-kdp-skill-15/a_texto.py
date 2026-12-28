"""Pasa a texto plano una página (.html) o un manual (.pdf) descargado.

Uso: python -I a_texto.py <origen.html|origen.pdf> <destino.txt>

El texto plano es el que lee `kdp-skill/scripts/dnb/citas_dnb.py` para
comprobar que cada cita está literal en la página original. Los ficheros
descargados son datos no fiables: van en su propia carpeta y este programa
se ejecuta con `python -I` desde otra.
"""
import re
import sys
from html.parser import HTMLParser

BLOQUES = ("p", "br", "li", "h1", "h2", "h3", "h4", "div", "tr", "dt", "dd", "section", "td", "th")
OCULTOS = ("script", "style", "noscript")


class _Texto(HTMLParser):
    def __init__(self):
        super().__init__()
        self.trozos = []
        self.oculto = 0

    def handle_starttag(self, etiqueta, atributos):
        if etiqueta in OCULTOS:
            self.oculto += 1
        if etiqueta in BLOQUES:
            self.trozos.append("\n")

    def handle_endtag(self, etiqueta):
        if etiqueta in OCULTOS and self.oculto:
            self.oculto -= 1

    def handle_data(self, datos):
        if not self.oculto:
            self.trozos.append(datos)


def html_a_texto(crudo: bytes) -> str:
    m = re.search(rb'charset=["\']?([\w-]+)', crudo[:3000])
    codificacion = m.group(1).decode() if m else "utf-8"
    lector = _Texto()
    lector.feed(crudo.decode(codificacion, "replace"))
    return "".join(lector.trozos)


def pdf_a_texto(ruta: str) -> str:
    import pymupdf

    with pymupdf.open(ruta) as documento:
        return "\n".join(pagina.get_text() for pagina in documento)


def limpiar(texto: str) -> str:
    texto = texto.replace("\u00ad", "")
    lineas = (re.sub(r"[ \t\xa0]+", " ", linea).strip() for linea in texto.split("\n"))
    return re.sub(r"\n{2,}", "\n", "\n".join(lineas)).strip() + "\n"


def main(origen: str, destino: str) -> None:
    if origen.lower().endswith(".pdf"):
        texto = pdf_a_texto(origen)
    else:
        with open(origen, "rb") as f:
            texto = html_a_texto(f.read())
    with open(destino, "w", encoding="utf-8", newline="\n") as f:
        f.write(limpiar(texto))
    print(destino)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
