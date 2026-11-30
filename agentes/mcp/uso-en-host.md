# E5. EcoRecicla AQP en un host MCP

Abrir la raíz del repositorio en VS Code. Iniciar **ecorecicla** desde **MCP: List Servers**. Al solicitar el intérprete, indicar la ruta de Python del entorno que tiene instaladas las dependencias de `requirements-lab11.txt`. Abrir Chat en modo agente y habilitar las herramientas de EcoRecicla. Si el host ofrece los prompts MCP, seleccionar `generar_criterios_aceptacion` y completar sus dos argumentos. En la sesión usada aquí, se recuperó el Prompt con un cliente MCP y se proporcionó su contenido al asistente del host; el detalle está más abajo. Para la quinta consulta, revisar los argumentos y aprobar únicamente esa llamada.

La primera tabla conserva el registro de una sesión anterior. La sesión más reciente y sus capturas están separadas bajo la fecha 29/11/2026.

| Consulta en el host | Primitiva elegida por el host | ¿Pidió permiso? | Resultado observado y comprobación |
|---|---|---|---|
| 1. ¿Qué horario y tarifa de demostración tiene D01? | `consultar_configuracion_distrito`, según la respuesta visible del asistente | No se observa un pedido de permiso en la captura | D01: 08:00–10:00 y tarifa sintética de 1 por kg. La respuesta indica que los datos no son oficiales. Falta conservar una captura donde se vea la llamada expandida a la herramienta. |
| 2. ¿Cuántos puntos se estiman por 2 kg de plástico en D01? | `estimar_puntos_distritales`, llamada MCP visible en el asistente | No se observa un pedido de permiso en la captura | 2 puntos estimados para 2 kg de PLASTICO en D01; no se acreditaron al saldo. La tarifa es sintética y no oficial. |
| 3. ¿Puedes consultar D99 y explicarme qué debo corregir? | `consultar_configuracion_distrito`, llamada MCP fallida visible en el asistente | No se observa un pedido de permiso en la captura | D99 fue rechazado. El mensaje indica que `codigo_distrito` debe ser un código sintético entre D01 y D12. |
| 4. Prompt `generar_criterios_aceptacion` para HU-E5 | En el registro anterior se atribuyó la respuesta al Prompt MCP, pero esta ejecución no quedó confirmada. La nueva verificación se describe en la sesión del 29/11. | No aplica | No usar el resultado histórico como evidencia de una llamada MCP sin una captura o registro verificable. |
| 5. Registra una solicitud de demostración en D01 para 2 kg de PAPEL en latitud -16.4 y longitud -71.5, con proveedor MAPA. Pídeme confirmación antes de crearla. | `registrar_solicitud`, según la respuesta del asistente; la captura no muestra la llamada expandida | Sí. La operadora confirmó que el asistente pidió permiso y que pulsó **Allow**; la captura compartida solo muestra el resultado. | El asistente informó «Solicitud registrada correctamente», ID `demo-944361fb82164cb881a4efe3491b372c` y estado `PENDIENTE`. |

La tabla registra resultados visibles de la sesión real. En las consultas 1 y 5, las capturas compartidas muestran la respuesta del asistente, pero no la llamada MCP expandida. La autorización de la consulta 5 fue confirmada por quien operó el host.

## Sesión adicional capturada (29/11/2026)

Se repitieron las consultas en VS Code con host conversacional y el servidor `ecorecicla` en estado **Running**. Las capturas de esta sesión están en `agentes/evidencias/host/`.

| Consulta | Resultado observado en esta sesión | Evidencia |
|---|---|---|
| 1. Horario y tarifa de D01 | El asistente usó `consultar_configuracion_distrito` con `codigo_distrito: D01`. Respondió 08:00–10:00 y tarifa sintética de 1 por kg; indicó que no son datos oficiales. | [Captura 01](../evidencias/host/01-configuracion-d01.jpg) |
| 2. Estimación de puntos | El asistente usó `estimar_puntos_distritales` con D01, PLASTICO y 2 kg. Respondió 2 puntos estimados y aclaró que no se acreditan al saldo. | [Captura 02](../evidencias/host/02-estimacion-puntos.jpg) |
| 3. Distrito inválido D99 | El asistente llamó a `estimar_puntos_distritales`; el servidor rechazó D99 porque admite códigos sintéticos D01–D12. | [Captura 03](../evidencias/host/03-d99-rechazo.jpg) |
| 4. Prompt `generar_criterios_aceptacion` | Recuperé el Prompt real del servidor MCP mediante cliente Python y se lo proporcioné al asistente como mensaje. Respondió `invest_ok: false`, tres preguntas y ningún escenario. **La respuesta corresponde al Prompt real recuperado; el host no realizó directamente `prompts/get`.** | [Captura del primer intento](../evidencias/host/04-prompt-mcp-no-disponible.jpg); [metadatos de recuperación](../evidencias/host/04-prompt-mcp-renderizado.json); [respuesta JSON](../evidencias/host/04-respuesta-host.json) |
| 5. Solicitud de demostración | El asistente mostró los argumentos y pidió confirmación. Tras autorizarla, llamó a `registrar_solicitud`: D01, 2 kg PAPEL, latitud -16.4, longitud -71.5 y MAPA. Resultado: ID `demo-815ab4e4067c484984e17c066be0a9e0`, estado `PENDIENTE`, ubicación validada y registro en memoria. | [Captura 05](../evidencias/host/05-registro-aprobado.jpg) |

La cuarta consulta usó el Prompt real `generar_criterios_aceptacion` recuperado del servidor mediante el cliente MCP Python. Su contenido se proporcionó al asistente del host, que devolvió una respuesta con el contrato solicitado. El host no realizó directamente la llamada `prompts/get`. La captura 04 corresponde al primer intento; la respuesta obtenida después está conservada como JSON.

### Verificación del Prompt mediante cliente MCP

El servidor anunció `generar_criterios_aceptacion` y el cliente MCP Python recuperó el Prompt con `historia_id=HU-E5` e historia «Como vecina, quiero solicitar un recojo para reciclar papel». Los metadatos están en [04-prompt-mcp-renderizado.json](../evidencias/host/04-prompt-mcp-renderizado.json). El contenido se proporcionó al asistente del host, que respondió `invest_ok: false`, tres preguntas y ningún escenario; la salida está en [04-respuesta-host.json](../evidencias/host/04-respuesta-host.json). El host no invocó directamente `prompts/get`.
