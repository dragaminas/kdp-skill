"""Congela el texto de un EPUB publicado en un JSON de bloques (capítulos, párrafos, imágenes).

Uso: python extraer_fuente.py <libro.epub> <salida.json>
Escribe también <salida.json>.sha256. Solo biblioteca estándar.
"""
import hashlib
import html
import json
import re
import sys
import zipfile

ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII",
           "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI", "XXII"]

PATRON = re.compile(r'<p(?P<attrs>[^>]*)>(?P<cuerpo>.*?)</p>', re.S)


def _texto(fragmento: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", fragmento)).strip()


def extraer_bloques(xhtml: str) -> list:
    """Devuelve [{id, tipo, texto|src|alt}] en orden. tipo: titulo, capitulo, parrafo, imagen."""
    bloques, cap, n = [], 0, 0
    for m in PATRON.finditer(xhtml):
        attrs, cuerpo = m.group("attrs"), m.group("cuerpo")
        img = re.search(r'<img[^>]*src="([^"]+)"[^>]*alt="([^"]*)"', cuerpo)
        if img:
            n += 1
            bloques.append({"id": f"c{cap:02d}-{n:03d}", "tipo": "imagen",
                            "src": img.group(1).rsplit("/", 1)[-1], "alt": html.unescape(img.group(2))})
            continue
        texto = _texto(cuerpo)
        if not texto or texto == "�":
            continue
        if "capitulo" in attrs:
            cap += 1
            n = 0
            bloques.append({"id": f"c{cap:02d}-000", "tipo": "capitulo", "texto": texto})
        elif cap == 0:
            n += 1
            bloques.append({"id": f"c00-{n:03d}", "tipo": "titulo", "texto": texto})
        else:
            n += 1
            bloques.append({"id": f"c{cap:02d}-{n:03d}", "tipo": "parrafo", "texto": texto})
    return bloques


def extraer_epub(ruta: str) -> dict:
    with open(ruta, "rb") as f:
        crudo = f.read()
    with zipfile.ZipFile(ruta) as z:
        nombres = sorted(n for n in z.namelist() if n.endswith(".xhtml") and "/sections/" in n)
        bloques = []
        for nombre in nombres:
            bloques += extraer_bloques(z.read(nombre).decode("utf-8"))
    return {"origen": ruta.replace("\\", "/").rsplit("/", 1)[-1],
            "sha256_origen": hashlib.sha256(crudo).hexdigest(), "bloques": bloques}


def main(argv):
    datos = extraer_epub(argv[1])
    texto = json.dumps(datos, ensure_ascii=False, indent=1)
    with open(argv[2], "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    digest = hashlib.sha256(texto.encode("utf-8")).hexdigest()
    with open(argv[2] + ".sha256", "w", encoding="utf-8") as f:
        f.write(digest + "\n")
    tipos = {}
    for b in datos["bloques"]:
        tipos[b["tipo"]] = tipos.get(b["tipo"], 0) + 1
    print(json.dumps({"bloques": len(datos["bloques"]), "tipos": tipos, "sha256": digest}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv)
