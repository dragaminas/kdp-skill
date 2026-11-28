# Especificación inicial: KDP Skill

**Estado:** alcance en evolución, 6 de noviembre de 2026. Existe una primera versión de instrucciones y referencias en `kdp-skill/`; los conversores propios, las integraciones con Amazon y las pruebas de compatibilidad entre agentes siguen pendientes.

**Alcance:** skill general para obras y autores diversos. Los libros incluidos en el repositorio son material privado de prueba, no requisitos, contenido ni configuración fija de la skill. Las decisiones concretas de esos proyectos se recogen en el [plan editorial](plan-editorial-y-promocion.md).

**Salidas previstas:** EPUB para Kindle y PDF para las ediciones impresas que se decidan. El diseño debe contemplar manuscritos Markdown, ODT y DOC binario, entre otros; los formatos efectivamente admitidos y su fidelidad se verificarán durante la implementación.

## Visión

Convertir un manuscrito en un libro publicable y ayudar a gestionar su lanzamiento y evolución comercial en Amazon KDP. La skill debe poder preparar activos, investigar oportunidades, operar en un navegador autenticado cuando el agente disponga de él, medir resultados y recomendar mejoras. Debe admitir intervenciones del autor en cualquier etapa y poder retomar una obra sin repetir pasos terminados.

## Análisis y decisiones adaptativas

La skill recibe uno o varios manuscritos y el objetivo del usuario. Identifica lo observable —estructura, idioma, extensión, elementos gráficos y estado aportado— y propone, como hipótesis revisables, género, público, tono, contenidos sensibles, necesidades editoriales y posibilidades de presentación. Distingue el contenido comprobado de inferencias y registra la evidencia, la confianza y las cuestiones por resolver. La opinión del autor y sus restricciones prevalecen sobre las inferencias.

A partir del análisis, los objetivos y los recursos disponibles, elabora un plan por obra y edición, explica la razón de cada acción y permite ejecutar una tarea concreta o el flujo completo. Ejemplos de decisiones condicionales:

- Varios relatos pueden motivar una colección o publicaciones individuales; comparar alternativas sin imponer ninguna.
- Un libro con imágenes requiere verificar su procedencia, preparar variantes y escoger una maquetación apropiada; un libro sin imágenes no necesita ese flujo.
- Una obra técnica o de no ficción puede requerir comprobación de fuentes, tablas, citas e índice; una novela exige otros criterios editoriales y comerciales. No inventar referencias ni tratar las afirmaciones del manuscrito como verificadas.
- El mercado, idioma y audiencia orientan la investigación de competidores, categorías, canales y precios; no presuponer España, español, ficción o un presupuesto.
- Las promociones, Select y Ads dependen de elegibilidad, objetivos, presupuesto y autorización; no se activan por el mero análisis de la obra.

Guardar decisiones y estado por proyecto, sin incorporarlos a las instrucciones reutilizables de la skill. Si faltan datos, formular preguntas que realmente cambien la decisión y continuar con las tareas independientes.

## Capacidades previstas

| Área | Función esperada | Resultado o condición verificable |
| --- | --- | --- |
| Manuscrito | Analizar y convertir textos admitidos a EPUB; preservar estructura, capítulos, notas e imágenes según proceda. | EPUB validado, informe de conversión y vista previa; especificar formatos admitidos al diseñar el módulo. |
| Impresión | Maquetar el interior para impresión con tamaño, márgenes y paginación acordes con la edición. | PDF de interior preparado para previsualización; el número final de páginas alimenta la cubierta. |
| Ilustraciones | Planificar imágenes interiores, dirección artística, derechos, ubicación y variantes para digital e impresión. | Propuesta revisable; EPUB adaptable cuando sea adecuado, PDF según tinta elegida y control de legibilidad, accesibilidad y coste. |
| Cubiertas | Crear portada digital y cubierta completa impresa, incluida contraportada y lomo, usando recursos propios o generados cuando la herramienta esté disponible. | Archivos separados por edición; dimensiones calculadas para tamaño, papel y páginas finales, con informe de derechos y procedencia. |
| Investigación | Estudiar género, audiencia, competidores, tienda, categorías, palabras clave y precios. | Informe con enlaces, fecha, observaciones e hipótesis; propuestas de metadatos coherentes con la obra. |
| Publicación | Preparar y cargar el libro en KDP desde una sesión autenticada, completar metadatos y comprobar la previsualización. | Borrador o envío según la instrucción del usuario; registro de lo que KDP confirmó y de cualquier bloqueo. |
| Ficha y A+ | Optimizar descripción y activos; preparar y gestionar contenido A+ cuando el título y la tienda cumplan las condiciones. | Propuestas rastreables, recursos y estado real de revisión; no prometer mejoras de conversión sin datos. |
| Autor | Preparar perfil y gestionar obras en Author Central cuando la cuenta y el mercado lo permitan. | Perfil y títulos asociados o instrucciones para resolver impedimentos. |
| ARC y reseñas | Investigar destinatarios y sus condiciones; preparar dossier, muestras o ejemplares, borradores personalizados y seguimiento antes y después del lanzamiento. Enviar comunicaciones y archivos solo cuando esté autorizado y exista una herramienta adecuada. | Destinatarios y condiciones comprobados; borradores y adjuntos verificables; seguimiento del estado real; no exigir reseñas ni opiniones positivas a cambio de un ejemplar. |
| Select y promociones | Evaluar y gestionar Select, lectura por suscripción, promoción gratuita y Countdown Deals. | Estado y fechas confirmados; comprobar exclusividad, elegibilidad, mercado y renovación antes de actuar. |
| Publicidad | Preparar y gestionar campañas de Amazon Ads y revisar informes y rentabilidad. | Presupuesto y condiciones explícitas, registro de cambios, rendimiento y límites; utilizar acceso y herramientas disponibles. |
| Seguimiento | Reunir ventas, regalías, lecturas, publicidad y tareas por edición y mercado. | Informe con fuentes, periodos, monedas y estimaciones; evitar duplicar importes. |

El libro Kindle necesita una imagen de portada; la cubierta impresa es un archivo diferente que incorpora frente, lomo y contraportada. La cubierta de tapa blanda debe ser un único PDF y sus dimensiones dependen del libro final; KDP limita además el texto en el lomo según el número de páginas. [Cubierta digital](https://kdp.amazon.com/en_US/help/topic/G200645690), [cubierta de tapa blanda](https://kdp.amazon.com/en_US/help/topic/G201953020), [calculadora de cubiertas](https://kdp.amazon.com/en_GB/cover-calculator). A+ está sujeto a la elegibilidad del título y de la tienda y a sus propias normas. [A+ Content](https://kdp.amazon.com/en_US/help/topic/GHL7P99B7AA543CN).

## Portabilidad y arquitectura

- Usar como base el formato abierto [Agent Skills](https://agentskills.io/specification): una carpeta con `SKILL.md` y recursos relativos según se necesiten. La compatibilidad con cada agente es un objetivo que debe verificarse, no una propiedad garantizada por el formato.
- Mantener el núcleo independiente de un proveedor: tareas, requisitos, decisiones y comprobaciones. Adaptar instalación, herramientas de navegador, búsqueda, imágenes y ejecución a las capacidades reales de cada agente.
- Detectar las capacidades disponibles al iniciar cada flujo. Si no hay navegador, generador de imágenes o dependencia necesaria, ofrecer un resultado parcial útil e indicar el paso manual o la dependencia; nunca simular que se publicó o generó algo.
- Usar scripts para transformaciones repetibles y validación; referencias para normas y procedimientos que deban consultarse bajo demanda. No depender de un servicio permanente para que funcione la skill.
- Organizar las referencias de la skill por tema y cargarlas cuando el flujo las necesite: análisis editorial, producción, KDP, investigación y marketing, publicación en navegador y métricas son posibles módulos, no un esquema obligatorio. Distinguir estas instrucciones reutilizables de las fuentes bibliográficas de una obra y de los informes y fuentes de mercado específicos de cada proyecto. Citar fuentes oficiales y fechar las comprobaciones de reglas cambiantes.
- Guardar por proyecto el estado de las ediciones, decisiones, versiones y evidencias, separado de las credenciales y de los archivos propios de la skill. El formato y ubicación concretos se decidirán en la fase técnica.
- Identificar la obra y edición, registrar la versión de origen elegida y comparar variantes antes de convertir. No asumir que una revisión en Markdown sustituye al original ni que varios autores o seudónimos pueden agruparse sin autorización. Conservar los originales y señalar pérdidas de formato o extracción.
- Para ilustraciones, conservar los originales escaneados, archivos editables y capas disponibles; generar derivados para cada formato sin reemplazarlos. Registrar procedencia y derechos por elemento, incluidos fondos creados con IA, para ayudar a completar la declaración de KDP según las normas vigentes.
- Tratar la sesión autenticada como proporcionada por el entorno o el usuario; no almacenar contraseñas, cookies ni datos de pago en el repositorio. Si se requiere autenticación o verificación adicional, debe resolverla el usuario en el entorno correspondiente.
- Realizar acciones externas dentro de la instrucción y límites autorizados por el usuario. Antes de confirmar una publicación, gasto o cambio material, mostrar un resumen verificable cuando la autorización no cubra esos detalles. Registrar el resultado y evitar repetir una operación de resultado incierto sin comprobar su estado.

## Orden de especificación propuesto

1. **Contrato general:** entradas, salidas, estados de obra y edición, capacidades del agente y forma de retomar el trabajo.
2. **Producción editorial:** conversión EPUB, interior impreso, cubiertas, validación, revisiones y dependencias.
3. **Investigación y metadatos:** método de análisis de nicho, precios, categorías, SEO y criterios de evidencia; profundizar la [investigación de marketing](investigacion-marketing.md).
4. **Publicación en navegador:** flujos por formato, acceso, cargas, previsualización, resumen de publicación y recuperación ante fallos.
5. **Lanzamiento:** A+, Author Central, ARC, Select y promociones, con sus condiciones específicas.
6. **Publicidad y medición:** preparación de campañas, límites de gasto, importaciones, atribución y optimización.
7. **Compatibilidad y pruebas:** instalación y prueba por agente, dependencias, ejemplos y pruebas de extremo a extremo con datos controlados.

La secuencia es una propuesta de diseño: no reduce el alcance final ni implica que los módulos posteriores estén implementados.

## Criterios de aceptación generales

- Un manuscrito de ficción y uno de no ficción producen análisis y planes distintos, justificados por sus características; ningún libro o autor de ejemplo aparece como condición fija.
- La investigación de referentes identifica comparables y fuentes pertinentes para la obra y su mercado; conserva fecha y contexto, diferencia observaciones de estimaciones y funciona sin herramientas comerciales obligatorias.
- Una obra ilustrada y una sin imágenes reciben flujos de producción adecuados, sin generar ilustraciones no solicitadas.
- Una colección propuesta se trata como opción y se registra la decisión del usuario; no se agrupan obras o autores automáticamente.
- El plan distingue hechos, inferencias y datos faltantes; una fuente o cifra no disponible no se inventa.
- La publicidad y las promociones responden al objetivo, elegibilidad y límites establecidos; la ausencia de presupuesto permite continuar con la preparación y acciones orgánicas.
- Sin navegador, generador de imágenes o integración publicitaria, se identifican los pasos bloqueados y se entregan alternativas viables sin afirmar que se ejecutaron.
- El estado y los documentos de cada proyecto se mantienen separados de las referencias generales y de otros proyectos.

## Primeras decisiones para el paso 1

- ¿En qué formatos están los manuscritos de origen: texto plano, Markdown, DOCX u otros? Las salidas elegidas son EPUB para Kindle y PDF para impresión.
- ¿El primer objetivo incluye tapa blanda además de eBook? La impresión requiere maquetar el interior, no solo generar la cubierta.
- ¿Qué agente se usará primero para desarrollar y probar la integración de navegador? El diseño seguirá aspirando a portabilidad.
- ¿Dónde deben guardarse los proyectos de libros y sus archivos generados: dentro de cada repositorio del usuario o en un directorio externo?
- ¿Qué grado de autonomía se desea para una ejecución completa, especialmente al enviar la publicación y al activar campañas con coste?
