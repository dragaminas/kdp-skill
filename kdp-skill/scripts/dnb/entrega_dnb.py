from datetime import datetime, timezone
import hashlib
import os
import shutil
import sys
import zipfile

import pymupdf


LIMITE_SUBIDA = 100 * 1024 * 1024
OBLIGATORIOS = (
    "El rompedor de burbujas",
    "9798149232673",
    "Eric Cordero Hernandez",
    "c/o Autorenglück #41443",
    "Albert-Einstein-Str. 47",
    "02977 Hoyerswerda",
    "hola@eulernest.com",
    "2026",
    "https://portal.dnb.de/myAccount/register.htm",
    "https://portal.dnb.de/npdelivery",
    "Deutscher Platz 1",
    "04103 Leipzig",
    "Adickesallee 1",
    "60322 Frankfurt am Main",
)
HUECOS = ("PENDIENTE", "TODO", "XXX", "[dirección]")


def sha256(ruta: str) -> str:
    digest = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(bloque)
    return digest.hexdigest()


def comprobar_epub(ruta: str, limite: int = LIMITE_SUBIDA) -> list[str]:
    try:
        with zipfile.ZipFile(ruta) as archivo:
            entradas = archivo.infolist()
            fallos = []
            if not entradas:
                fallos.append("mimetype incorrecto")
            else:
                mimetype = entradas[0]
                if (
                    sum(entrada.filename == "mimetype" for entrada in entradas) != 1
                    or mimetype.filename != "mimetype"
                    or mimetype.compress_type != zipfile.ZIP_STORED
                    or archivo.read(mimetype) != b"application/epub+zip"
                ):
                    fallos.append("mimetype incorrecto")
            nombres = {entrada.filename for entrada in entradas}
            if "META-INF/container.xml" not in nombres:
                fallos.append("falta META-INF/container.xml")
            for entrada in ("META-INF/encryption.xml", "META-INF/rights.xml"):
                if entrada in nombres:
                    fallos.append(f"lleva protección ({entrada})")
    except (OSError, zipfile.BadZipFile, zipfile.LargeZipFile):
        return ["no es un EPUB (ZIP) válido"]

    if os.path.getsize(ruta) > limite:
        fallos.append(f"pesa {os.path.getsize(ruta)} bytes; el formulario admite {limite}")
    return fallos


def comprobar_pdf(ruta: str, limite: int = LIMITE_SUBIDA) -> list[str]:
    try:
        documento = pymupdf.open(ruta)
    except (OSError, RuntimeError, pymupdf.FileDataError):
        return ["no es un PDF válido"]

    try:
        fallos = []
        if documento.is_encrypted or documento.needs_pass:
            fallos.append("lleva contraseña o protección")
        if documento.page_count == 0:
            fallos.append("no tiene páginas")
        if os.path.getsize(ruta) > limite:
            fallos.append(f"pesa {os.path.getsize(ruta)} bytes; el formulario admite {limite}")
        return fallos
    finally:
        documento.close()


def comprobar_leeme(ruta_md: str, obligatorios: tuple = OBLIGATORIOS, huecos: tuple = HUECOS) -> list[str]:
    with open(ruta_md, encoding="utf-8") as f:
        texto = " ".join(f.read().split())
    fallos = []
    for obligatorio in obligatorios:
        if obligatorio not in texto:
            fallos.append(f"falta en el LEEME: {obligatorio}")
    for hueco in huecos:
        if hueco in texto:
            fallos.append(f"hueco sin rellenar: {hueco}")
    return fallos


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def preparar(ficheros: dict[str, str], leeme: str, destino: str, ahora: str | None = None) -> tuple[bool, str]:
    os.makedirs(destino, exist_ok=True)
    fecha = ahora if ahora is not None else _ahora()
    ruta_comprobacion = os.path.join(destino, "comprobacion.txt")
    with open(ruta_comprobacion, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"FECHA: {fecha}\nRESULTADO: FALLO\n")

    fallos = []
    lineas = [f"FECHA: {fecha}"]

    for nombre, origen in ficheros.items():
        if "/" in nombre or "\\" in nombre or ":" in nombre or ".." in nombre:
            fallos.append(f"FALLO {nombre}: nombre no válido")
            continue
        if not os.path.isfile(origen):
            fallos.append(f"FALLO {nombre}: no existe el origen")
            continue

        destino_fichero = os.path.join(destino, nombre)
        try:
            shutil.copyfile(origen, destino_fichero)
        except OSError as error:
            fallos.append(f"FALLO {nombre}: no se pudo copiar ({type(error).__name__})")
            continue
        hash_origen = sha256(origen)
        hash_copia = sha256(destino_fichero)
        igual = hash_origen == hash_copia
        lineas.append(f"{nombre}: sha256={hash_copia} origen={origen} igual={'SI' if igual else 'NO'}")
        if not igual:
            fallos.append(f"FALLO {nombre}: copia distinta al origen")

        extension = os.path.splitext(nombre)[1].lower()
        try:
            if extension == ".epub":
                comprobaciones = comprobar_epub(destino_fichero)
            elif extension == ".pdf":
                comprobaciones = comprobar_pdf(destino_fichero)
            else:
                comprobaciones = ["tipo de fichero no previsto"]
        except Exception as error:
            fallos.append(f"FALLO {nombre}: error al comprobar ({type(error).__name__})")
            continue
        for comprobacion in comprobaciones:
            fallos.append(f"FALLO {nombre}: {comprobacion}")

    destino_leeme = os.path.join(destino, "LEEME.md")
    if not os.path.isfile(leeme):
        fallos.append("FALLO LEEME.md: no existe el origen")
    else:
        try:
            shutil.copyfile(leeme, destino_leeme)
        except OSError as error:
            fallos.append(f"FALLO LEEME.md: no se pudo copiar ({type(error).__name__})")
        else:
            lineas.append(f"LEEME.md: sha256={sha256(destino_leeme)}")
            try:
                comprobaciones = comprobar_leeme(destino_leeme)
            except Exception as error:
                fallos.append(f"FALLO LEEME.md: error al comprobar ({type(error).__name__})")
            else:
                for comprobacion in comprobaciones:
                    fallos.append(f"FALLO LEEME.md: {comprobacion}")

    lineas.extend(fallos)
    lineas.append(f"RESULTADO: {'FALLO' if fallos else 'OK'}")
    texto = "\n".join(lineas) + "\n"
    with open(ruta_comprobacion, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    return not fallos, texto


def main(argv=None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")
    if len(argv) < 3:
        print("uso: entrega_dnb.py <destino> <LEEME.md> <nombre>=<origen> [<nombre>=<origen> ...]")
        return 1
    ficheros = {}
    for especificacion in argv[2:]:
        if "=" not in especificacion:
            print(f"FALLO {especificacion}: debe ser nombre=origen")
            return 1
        nombre, origen = especificacion.split("=", 1)
        if nombre in ficheros:
            print(f"FALLO {nombre}: nombre repetido")
            return 1
        ficheros[nombre] = origen
    bien, texto = preparar(ficheros, argv[1], argv[0])
    print(texto, end="")
    return 0 if bien else 1


if __name__ == "__main__":
    raise SystemExit(main())
