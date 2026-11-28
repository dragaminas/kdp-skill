# KDP Skill

Skill para instalar en agentes como OpenCode, OMP, Codex, Claude, Antigravity, etc.

La primera versión de las instrucciones está en [kdp-skill/SKILL.md](kdp-skill/SKILL.md), con referencias cargadas según la tarea. Para instalarla, incorpora la carpeta `kdp-skill` al directorio de skills reconocido por tu agente siguiendo sus instrucciones. El formato es portable, pero la instalación y el comportamiento aún no se han probado en todos los agentes mencionados.

Esta versión guía al agente para componer el EPUB y el PDF impreso, incorporar ilustraciones y preparar las cubiertas con las herramientas disponibles en su entorno. Incluye scripts para estimar las dimensiones de la cubierta y crear plantillas SVG editables. Todavía no incorpora un conversor propio, automatización de navegador ni integraciones con Amazon; la composición y las acciones externas dependen de las herramientas y accesos reales del agente. Las medidas definitivas y los archivos deben comprobarse en los previsualizadores de KDP y Kindle.

El alcance previsto permite tomar un texto que se desea publicar en Amazon KDP y trabajar en lo siguiente:

- Formatear el texto en EPUB para Kindle y en PDF para la edición impresa.
- Generar portada, contraportada y lomo para las versiones Kindle e impresa.
- Investigar género y nicho de mercado, y sugerir palabras clave y metadatos que aumenten las probabilidades de conversión.
- Analizar referentes de mercado y adaptar el plan editorial y promocional a cada obra.
- Publicar el libro mediante un navegador autenticado con la cuenta.
- Optimizar la ficha en Amazon para el descubrimiento y la conversión.
- Generar contenido A+.
- Gestionar Amazon Author Central.
- Investigar lectores beta y reseñistas, preparar ejemplares anticipados y dossiers, personalizar borradores de contacto y dar seguimiento a las reseñas (ARC).
- Gestionar Free Book Promotion, con hasta cinco días a 0,00.
- Gestionar Kindle Countdown Deals.
- Gestionar KDP Select y el acceso a Kindle Unlimited.
- Gestionar Amazon Ads.
- Ampliar el flujo para cubrir otras necesidades del ciclo editorial.

La visión y los requisitos están en [la especificación](docs/especificacion.md). Consulta también el [plan editorial y de promoción](docs/plan-editorial-y-promocion.md) y la [investigación de marketing](docs/investigacion-marketing.md). Los documentos están en evolución.
