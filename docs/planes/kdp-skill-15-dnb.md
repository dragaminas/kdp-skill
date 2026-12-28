# Entrega de «El rompedor de burbujas» a la Biblioteca Nacional alemana: plan de implementación

> **Para agentes:** se ejecuta tarea a tarea (superpowers:subagent-driven-development). Luna implementa las tareas 1 y 2, Terra revisa, el controlador hace los commits y las tareas 3 y 4. Los pasos llevan casilla (`- [ ]`).

**Objetivo:** dejar a Eric una carpeta con los ficheros que entrega a la Deutsche Nationalbibliothek (DNB) y un `LEEME.md` con los pasos del formulario, con cada dato comprobado contra las páginas de la propia biblioteca.

**Arquitectura:** el `LEEME` y las citas viven en el repositorio (`docs/dnb/`), para que tengan enlace. Dos programas pequeños en `kdp-skill/scripts/dnb/`: uno comprueba que cada cita está literal en la copia en texto de la página original; el otro copia los ficheros a la carpeta de la obra y comprueba que son iguales al origen, que no llevan protección y que el `LEEME` trae todos los datos. Las pruebas usan ficheros sintéticos: `obras/` no está en el repositorio.

**Herramientas:** Python 3.10 (`python`), `zipfile`, `hashlib`, `unittest` (lo recoge pytest), PyMuPDF (`import pymupdf`).

**Especificación:** el ticket dragaminas/kdp-skill#15. Investigación: `docs/planes/investigacion/kdp-skill-15.md`.

## Historias

1. **Eric sabe exactamente qué tiene que entregar y qué no.** Se demuestra: la tabla del `LEEME`, con sus citas comprobadas por `citas_dnb.py` contra las páginas guardadas. Tareas 1 y 3.
2. **El ebook está listo para entregar.** Se demuestra: el EPUB en `KDP-preparacion/dnb-2026-12/`, igual byte a byte al de kdp-skill#14 y sin protección (`comprobacion.txt`). Tareas 2 y 4.
3. **Eric solo tiene que rellenar y enviar el formulario.** Se demuestra: el `LEEME`, que `entrega_dnb.py` comprueba que trae título, ISBN, editor con dirección, año y las direcciones del registro y del formulario. Tareas 2, 3 y 4.
4. **Si la tapa blanda pide papel, Eric sabe cómo mandarla.** Se demuestra: la sección de papel del `LEEME`, con la cita de la biblioteca y las dos direcciones postales. Tareas 3 y 4.

## Reglas globales

- No se toca ningún fichero existente de `obras/`. Las salidas van a `obras/El rompedor de burbujas/KDP-preparacion/dnb-2026-12/` del clon principal (`C:/Users/Eric/Documents/Repos/kdp-skill/obras/`), carpeta nueva.
- El texto de la novela no sale del PC. Nadie envía nada a la biblioteca ni crea cuentas: eso lo hace Eric.
- Ficheros en UTF-8, finales de línea `\n`. Mensajes y nombres en español, como en `kdp-skill/scripts/creditos/`.
- Sin dependencias nuevas. Sin red en los programas ni en las pruebas.
- Pruebas: `cd kdp-skill/scripts/dnb && python -m pytest -q`. Las pruebas son clases `unittest.TestCase` y escriben solo en `tempfile.TemporaryDirectory()`.
- El implementador no hace commit ni push, no toca el plan ni ficheros fuera de su tarea, y ante una duda la escribe en su informe y para.
- Informe obligatorio en `C:/Users/Eric/AppData/Local/Temp/kdp15/informe-luna.md`: hora de inicio y fin, salida de las pruebas en rojo y en verde, ficheros cambiados, dudas.

## En qué fijarse al revisar

1. Una cita con un guion blando (U+00AD), un espacio duro o un salto de línea en medio: debe darse por literal. Una cita con una palabra cambiada: no.
2. Un `fichero` de cita que apunta fuera de la carpeta de fuentes (`../x`): fallo, sin leerlo.
3. Una cita del `LEEME` que no está en `citas.json`: fallo. Así no entra en el `LEEME` nada que no se haya leído en el original.
4. Un EPUB con protección o un PDF con contraseña: fallo. La biblioteca no los admite.
5. Un origen que falta: `RESULTADO: FALLO`, sin dejar una carpeta a medias que parezca buena. Ficheros ajenos que ya estén en el destino: no se tocan.

---

### Tarea 1: citas literales (historia 1)

**Ficheros:** crear `kdp-skill/scripts/dnb/citas_dnb.py` y `kdp-skill/scripts/dnb/test_citas_dnb.py` (`from citas_dnb import ...`).

**Interfaces (produce):**
- `normalizar(texto: str) -> str`: quita `\u00ad`, cambia `\xa0` por espacio, deja cada racha de blancos en un solo espacio y quita los de los extremos.
- `cargar_citas(ruta: str) -> list[dict]`: lee el JSON (UTF-8), una lista de objetos con las claves `id`, `fichero`, `url` y `cita`, todas cadenas no vacías. `ValueError` (con el `id` en el mensaje cuando lo hay) si no es una lista, falta una clave, hay una vacía o se repite un `id`.
- `comprobar_citas(citas: list[dict], carpeta_fuentes: str) -> list[str]`: lista de fallos, vacía si todo cuadra. Por cada cita, en este orden: si `fichero` contiene `/`, `\` o `..` → `"<id>: nombre de fuente no válido"`; si no existe `carpeta_fuentes/<fichero>` → `"<id>: falta la fuente <fichero>"`; si `normalizar(cita)` no está dentro de `normalizar(texto de la fuente)` → `"<id>: la cita no está literal en <fichero>"`.
- `citas_del_documento(ruta_md: str) -> list[str]`: de cada línea que empieza por `>`, el texto entre el primer `«` y el último `»` de esa línea (si tiene los dos).
- `comprobar_documento(citas: list[dict], ruta_md: str) -> list[str]`: cada cita del documento, normalizada, debe ser igual a la `cita` normalizada de alguna entrada; si no → `"<nombre del fichero>: cita sin fuente: <primeros 60 caracteres>"`. Si el documento no tiene ninguna → `"<nombre del fichero>: no tiene ninguna cita"`.
- CLI: `python citas_dnb.py <citas.json> <carpeta_fuentes> [documento.md ...]`. Si no hay fallos imprime `OK citas_dnb: <N> citas literales, <M> citas en documentos` y sale con 0; si los hay, imprime uno por línea y sale con 1.

- [ ] **Paso 1: pruebas que fallan** (`test_citas_dnb.py`, clase `CitasDnb`). `CITA = "Wir sammeln sie in der Regel in digitaler Form als Netzpublikation, bei höheren Auflagen, ab 25 Stück"`. `FUENTE = "Titel\nWir sammeln sie in der Regel in digitaler Form\nals Netz\u00adpublikation, bei höheren Auflagen,\xa0ab 25 Stück, wird\n"`. Ayudantes: `_fuentes({"a.txt": FUENTE})` escribe la carpeta y devuelve su ruta; `_cita(**cambios)` devuelve `{"id": "bod", "fichero": "a.txt", "url": "https://www.dnb.de/x", "cita": CITA}` con los cambios.

```python
def test_normalizar(self):
    self.assertEqual(normalizar("  un\u00adkör\u00adper\u00adlich\xa0e\n\n Medien  werke "), "unkörperlich e Medien werke")

def test_cita_literal_aunque_cambien_saltos_y_guiones_blandos(self):
    self.assertEqual(comprobar_citas([self._cita()], self._fuentes({"a.txt": FUENTE})), [])

def test_cita_con_una_palabra_cambiada(self):
    cita = self._cita(cita=CITA.replace("25", "20"))
    self.assertEqual(comprobar_citas([cita], self._fuentes({"a.txt": FUENTE})), ["bod: la cita no está literal en a.txt"])

def test_falta_la_fuente(self):
    self.assertEqual(comprobar_citas([self._cita(fichero="b.txt")], self._fuentes({"a.txt": FUENTE})), ["bod: falta la fuente b.txt"])

def test_fuente_fuera_de_la_carpeta(self):
    for nombre in ("../a.txt", "sub/a.txt", "sub\\a.txt"):
        self.assertEqual(comprobar_citas([self._cita(fichero=nombre)], self._fuentes({"a.txt": FUENTE})), ["bod: nombre de fuente no válido"])

def test_cargar_citas(self):
    self.assertEqual(cargar_citas(self._json([self._cita()])), [self._cita()])
    for malo in ({"id": "x"}, [self._cita(cita="")], [self._cita(), self._cita()], [{"id": "x", "fichero": "a.txt", "url": "u"}]):
        with self.assertRaises(ValueError):
            cargar_citas(self._json(malo))

def test_documento_con_cita_sin_fuente(self):
    md = self._md("# T\n\n> **C1** «" + CITA + "» ([fuente](https://www.dnb.de/x))\n\n> «Esto no lo dice la biblioteca.»\n")
    self.assertEqual(citas_del_documento(md), [CITA, "Esto no lo dice la biblioteca."])
    fallos = comprobar_documento([self._cita()], md)
    self.assertEqual(len(fallos), 1)
    self.assertIn("cita sin fuente: Esto no lo dice la biblioteca.", fallos[0])

def test_documento_sin_citas(self):
    md = self._md("# T\n\nSin citas.\n")
    self.assertEqual(comprobar_documento([self._cita()], md), [os.path.basename(md) + ": no tiene ninguna cita"])

def test_cli(self):
    # subprocess.run([sys.executable, "citas_dnb.py", json, fuentes, md], cwd=carpeta de este fichero, capture_output=True, text=True, encoding="utf-8")
    # bien: returncode 0 y la salida empieza por "OK citas_dnb: 1 citas literales, 1 citas en documentos"
    # con la cita cambiada en el JSON: returncode 1 y "bod: la cita no está literal en a.txt" en la salida
```

- [ ] **Paso 2:** `cd kdp-skill/scripts/dnb && python -m pytest -q test_citas_dnb.py` → falla con `ModuleNotFoundError`.
- [ ] **Paso 3:** implementar `citas_dnb.py`. En la CLI, `sys.stdout.reconfigure(encoding="utf-8")`.
- [ ] **Paso 4:** el mismo comando → 9 pruebas en verde.

### Tarea 2: carpeta de entrega (historias 2 y 3)

**Ficheros:** crear `kdp-skill/scripts/dnb/entrega_dnb.py` y `kdp-skill/scripts/dnb/test_entrega_dnb.py`. No importa nada de la tarea 1.

**Interfaces (produce):**
- `LIMITE_SUBIDA = 100 * 1024 * 1024` (el formulario admite 100 MB por fichero).
- `OBLIGATORIOS = ("El rompedor de burbujas", "9798149232673", "Eric Cordero Hernandez", "c/o Autorenglück #41443", "Albert-Einstein-Str. 47", "02977 Hoyerswerda", "hola@eulernest.com", "2026", "https://portal.dnb.de/myAccount/register.htm", "https://portal.dnb.de/npdelivery", "Deutscher Platz 1", "04103 Leipzig", "Adickesallee 1", "60322 Frankfurt am Main")`.
- `HUECOS = ("PENDIENTE", "TODO", "XXX", "[dirección]")`.
- `sha256(ruta: str) -> str` (hexadecimal en minúsculas).
- `comprobar_epub(ruta: str, limite: int = LIMITE_SUBIDA) -> list[str]`. Fallos posibles, con este texto: `"no es un EPUB (ZIP) válido"` (y no sigue); `"mimetype incorrecto"` si la primera entrada no es `mimetype`, no va sin comprimir o su contenido no es `application/epub+zip`; `"falta META-INF/container.xml"`; `"lleva protección (<entrada>)"` si existe `META-INF/encryption.xml` o `META-INF/rights.xml`; `"pesa <tamaño> bytes; el formulario admite <limite>"`.
- `comprobar_pdf(ruta: str, limite: int = LIMITE_SUBIDA) -> list[str]`. Fallos: `"no es un PDF válido"` (y no sigue); `"lleva contraseña o protección"` si `documento.is_encrypted` o `documento.needs_pass`; `"no tiene páginas"`; el mismo de tamaño. Cierra el documento siempre.
- `comprobar_leeme(ruta_md: str, obligatorios: tuple = OBLIGATORIOS, huecos: tuple = HUECOS) -> list[str]`: `"falta en el LEEME: <texto>"` por cada obligatorio que no esté y `"hueco sin rellenar: <hueco>"` por cada hueco que esté. Compara sobre el texto con los blancos reducidos a un espacio.
- `preparar(ficheros: dict[str, str], leeme: str, destino: str, ahora: str | None = None) -> tuple[bool, str]`. `ficheros` es `{nombre en el destino: ruta de origen}`. Crea `destino` si falta. Por cada fichero, en el orden del diccionario: si el nombre lleva `/`, `\` o `..` → `FALLO <nombre>: nombre no válido`; si el origen no existe → `FALLO <nombre>: no existe el origen`; si no, lo copia y comprueba que el sha256 de la copia es el del origen y, según la extensión, `comprobar_epub` (`.epub`) o `comprobar_pdf` (`.pdf`); otra extensión → `FALLO <nombre>: tipo de fichero no previsto`. Copia `leeme` como `LEEME.md` y le pasa `comprobar_leeme`. Escribe `destino/comprobacion.txt` y devuelve `(todo bien, ese texto)`. No borra ni cambia ningún otro fichero del destino.
- Texto de `comprobacion.txt`: primera línea `FECHA: <ahora>` (por defecto, ahora en UTC como `2026-12-28T17:30:00Z`); una línea por fichero copiado, `<nombre>: sha256=<hash> origen=<ruta de origen> igual=SI` (o `igual=NO`); una línea `LEEME.md: sha256=<hash>`; una línea `FALLO <nombre>: <mensaje>` por cada fallo; última línea `RESULTADO: OK` o `RESULTADO: FALLO`, con salto de línea final.
- CLI: `python entrega_dnb.py <destino> <LEEME.md> <nombre>=<origen> [<nombre>=<origen> ...]` imprime el texto y sale con 0 si está bien y con 1 si no.

- [ ] **Paso 1: pruebas que fallan** (`test_entrega_dnb.py`, clase `EntregaDnb`). Ayudantes: `_epub(nombre, extra=None, mimetype=b"application/epub+zip", comprimido=False)` escribe un ZIP con `mimetype` primero (sin comprimir salvo `comprimido=True`), `META-INF/container.xml` (`b"<container/>"`), `OEBPS/a.xhtml` y las entradas de `extra`, y devuelve su ruta; `_pdf(nombre, clave=None)` crea con PyMuPDF un PDF de una página (con `encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw=clave, owner_pw=clave` si hay clave); `_leeme(texto=None)` escribe un `.md` que por defecto contiene todos los `OBLIGATORIOS`, uno por línea.

```python
def test_epub_bueno(self):
    self.assertEqual(comprobar_epub(self._epub("a.epub")), [])

def test_epub_con_proteccion(self):
    ruta = self._epub("a.epub", extra={"META-INF/encryption.xml": b"<e/>"})
    self.assertEqual(comprobar_epub(ruta), ["lleva protección (META-INF/encryption.xml)"])

def test_epub_con_mimetype_malo(self):
    self.assertIn("mimetype incorrecto", comprobar_epub(self._epub("a.epub", mimetype=b"text/plain")))
    self.assertIn("mimetype incorrecto", comprobar_epub(self._epub("b.epub", comprimido=True)))

def test_epub_que_no_es_zip(self):
    # un fichero con b"hola"
    self.assertEqual(comprobar_epub(ruta), ["no es un EPUB (ZIP) válido"])

def test_epub_demasiado_grande(self):
    fallos = comprobar_epub(self._epub("a.epub"), limite=10)
    self.assertEqual(len(fallos), 1)
    self.assertTrue(fallos[0].endswith("el formulario admite 10"))

def test_pdf_bueno_con_clave_y_no_valido(self):
    self.assertEqual(comprobar_pdf(self._pdf("a.pdf")), [])
    self.assertIn("lleva contraseña o protección", comprobar_pdf(self._pdf("b.pdf", clave="x")))
    # un fichero con b"hola" → ["no es un PDF válido"]

def test_leeme(self):
    self.assertEqual(comprobar_leeme(self._leeme()), [])
    sin_isbn = self._leeme("\n".join(o for o in OBLIGATORIOS if o != "9798149232673"))
    self.assertEqual(comprobar_leeme(sin_isbn), ["falta en el LEEME: 9798149232673"])
    con_hueco = self._leeme("\n".join(OBLIGATORIOS) + "\nTeléfono: PENDIENTE\n")
    self.assertEqual(comprobar_leeme(con_hueco), ["hueco sin rellenar: PENDIENTE"])

def test_preparar_copia_y_comprueba(self):
    epub, pdf = self._epub("origen.epub"), self._pdf("origen.pdf")
    # en destino hay antes un "notas.txt" con b"mias"
    bien, texto = preparar({"libro.epub": epub, "interior.pdf": pdf}, self._leeme(), destino, ahora="2026-12-28T17:30:00Z")
    self.assertTrue(bien)
    self.assertEqual(sha256(os.path.join(destino, "libro.epub")), sha256(epub))
    self.assertTrue(texto.startswith("FECHA: 2026-12-28T17:30:00Z\n"))
    self.assertIn("libro.epub: sha256=" + sha256(epub) + " origen=" + epub + " igual=SI", texto)
    self.assertTrue(texto.endswith("RESULTADO: OK\n"))
    # destino/comprobacion.txt tiene ese mismo texto; destino/LEEME.md existe; notas.txt sigue con b"mias"

def test_preparar_con_fallos(self):
    bien, texto = preparar({"libro.epub": "no-existe.epub", "../fuera.pdf": self._pdf("o.pdf"), "nota.txt": self._leeme()}, self._leeme(), destino)
    self.assertFalse(bien)
    self.assertIn("FALLO libro.epub: no existe el origen", texto)
    self.assertIn("FALLO ../fuera.pdf: nombre no válido", texto)
    self.assertIn("FALLO nota.txt: tipo de fichero no previsto", texto)
    self.assertTrue(texto.endswith("RESULTADO: FALLO\n"))
    # no existe fuera.pdf en la carpeta de arriba del destino

def test_cli(self):
    # subprocess.run([sys.executable, "entrega_dnb.py", destino, leeme, "libro.epub=" + epub], ...) → returncode 0 y "RESULTADO: OK" en la salida
    # con "libro.epub=no-existe.epub" → returncode 1
```

- [ ] **Paso 2:** `cd kdp-skill/scripts/dnb && python -m pytest -q test_entrega_dnb.py` → falla con `ModuleNotFoundError`.
- [ ] **Paso 3:** implementar `entrega_dnb.py`. En la CLI, `sys.stdout.reconfigure(encoding="utf-8")`.
- [ ] **Paso 4:** `cd kdp-skill/scripts/dnb && python -m pytest -q` → las dos suites en verde (9 + 10 pruebas).

### Tarea 3 (controlador): investigación, citas y `LEEME` (historias 1, 3 y 4)

**Ficheros:** `docs/planes/investigacion/kdp-skill-15.md`, `docs/planes/investigacion/datos-kdp-skill-15/a_texto.py` y `fuentes.md`, `docs/dnb/citas.json`, `docs/dnb/LEEME-rompedor.md`.

- [ ] Las páginas de la biblioteca y sus dos manuales se descargan, se pasan a texto con `a_texto.py` y se apunta su sha256 en `fuentes.md`. Las copias se quedan fuera de git, en `dnb-2026-12/fuentes/`.
- [ ] `citas.json` se saca de esas copias con un programa, no a mano.
- [ ] `LEEME-rompedor.md`: tabla de qué se entrega (una fila por libro y formato), pasos del registro y del formulario campo a campo, sección de papel y lista de citas (líneas `> **Cn** «…» ([fuente](url))`).

### Tarea 4 (controlador): entrega real y comprobación (historias 1 a 4)

- [ ] `python kdp-skill/scripts/dnb/citas_dnb.py docs/dnb/citas.json <dnb-2026-12/fuentes> docs/dnb/LEEME-rompedor.md` → `OK citas_dnb: …`.
- [ ] `python kdp-skill/scripts/dnb/entrega_dnb.py <dnb-2026-12> docs/dnb/LEEME-rompedor.md El-rompedor-de-burbujas-ebook.epub=<creditos-2026-12/El-rompedor-de-burbujas-ebook-creditos.epub> El-rompedor-de-burbujas-tapa-blanda-interior.pdf=<creditos-2026-12/Interior-108-paginas-creditos.pdf>` → `RESULTADO: OK`.
- [ ] `estado.md` de la obra: una entrada «Entrega a la Biblioteca Nacional alemana (kdp-skill#15)».
- [ ] README de `kdp-skill/scripts/dnb/` con los dos comandos.
