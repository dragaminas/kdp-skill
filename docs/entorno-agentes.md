# Entorno de los agentes: correo de Eric

Los agentes del ciclo **no pueden leer el Gmail de Eric**. No es un fallo del entorno: Eric lo decidió el
2026-12-02 («¿Se quita la lectura de Gmail también a los demás agentes del ciclo? — Sí, a todos; se conserva
solo dejar borradores donde haga falta», `estado-mayor/decisiones.md`). Por eso el conector de Gmail no ofrece
`search_threads`, `get_thread`, `list_drafts`, `search_messages` ni `list_labels`, y no hay que pedir que se
repongan ni abrir tickets de entorno por su falta.

## Qué sí se puede hacer

| Necesidad | Camino |
|---|---|
| Que Eric envíe un correo | Dejarle el borrador con `create_draft` (destinatario, asunto, cuerpo y firma) |
| Corregir un borrador propio de esta sesión | `update_draft` con el id que devolvió `create_draft` |
| Saber si Eric envió un correo | Nadie más puede comprobarlo: pedido con instrucciones paso a paso y un único botón «Hecho»; vale la respuesta de Eric en la sala |
| Leer un correo recibido | Pedírselo a Eric en el pedido, diciendo qué correo y para qué |

Lo que sí se puede comprobar sin leer el correo se comprueba (por ejemplo, que el libro sale a 0,00 € en Amazon
antes de pedir el envío).

## kdp-skill#4: respuesta a El Club de los Libros

El 2026-12-18 Eric contestó «Enviado» en la sala al recordatorio de enviar la respuesta a El Club de los Libros.
El envío no lo puede comprobar ningún agente (no hay lectura de Gmail), así que esa respuesta de Eric en la sala
es la prueba del envío: el siguiente intento de #4 no busca herramientas de lectura de Gmail ni abre el hilo, cita
esa respuesta y cierra con ella.
