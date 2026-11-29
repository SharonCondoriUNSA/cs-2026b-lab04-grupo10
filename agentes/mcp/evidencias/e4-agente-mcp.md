# E4 — Agente del Lab10 usando MCP

## Consulta y alcance

El agente consultó la configuración sintética del distrito D01, estimó puntos para plástico y propuso registrar una solicitud de recojo de demostración. La consulta usó dos herramientas de lectura (`consultar_configuracion_distrito` y `estimar_puntos_distritales`) y una herramienta de escritura (`registrar_solicitud`). La solicitud usa datos sintéticos y el servidor local conserva el registro solo en memoria durante la ejecución.

## Ejecución observada

| Paso | Herramienta | Entrada/resultado observado |
| --- | --- | --- |
| 1 | `consultar_configuracion_distrito` | D01 devolvió tarifa sintética de 1 punto/kg y horario de 08:00 a 10:00. |
| 2 | `estimar_puntos_distritales` | El intento con `peso_estimado_kg = 0` devolvió el error accionable «peso_estimado_kg debe ser mayor que cero». |
| 3 | `estimar_puntos_distritales` | El agente corrigió el peso a 2 kg de PLASTICO; el servidor estimó 2 puntos y declaró `acredita_puntos = false`. |
| 4 | `registrar_solicitud` | La política solicitó aprobación humana antes de invocar la herramienta. La aprobación se concedió en consola; el servidor devolvió el registro `demo-baa65482ed48400f9f244ad573505aaf`, estado `PENDIENTE`, ubicación validada y aún sin revisión. |

Las coordenadas `(-16.4, -71.5)` son datos de demostración. `MAPA` usa el adaptador sintético del prototipo; no se llamó a un servicio de mapas externo. La solicitud no acredita puntos ni persiste fuera del proceso del servidor.

## Adaptador, política y trazabilidad

- `agentes/mcp/agente/herramientas_mcp.py` descubre el catálogo MCP y adapta llamadas síncronas del agente a `Client` del SDK oficial.
- `agentes/mcp/agente/politica_mcp.py` permite únicamente herramientas descubiertas y deriva la escritura de las anotaciones MCP. `registrar_solicitud` requiere aprobación humana.
- `agentes/mcp/agente/aprobacion_mcp.py` muestra la herramienta y sus argumentos y falla de forma segura ante una respuesta ausente o inválida.
- `agentes/mcp/cliente/espia.py` reenvía stdio y conserva los mensajes JSON-RPC sin escribir diagnósticos en stdout.
- El núcleo `agentes/agente/nucleo.py` se reutilizó sin cambios.

La ejecución usó `ModeloInteractivo`; GPT apoyó las decisiones JSON ingresadas en la consola interactiva. No se configuró ni invocó un proveedor LLM desde el programa.

## Evidencias generadas

- `agentes/mcp/trayectorias/e4-consulta-distrito.json`: cinco decisiones, incluida la respuesta final.
- `agentes/mcp/trazas/e4-agente-mcp.jsonl`: objetivo, cuatro acciones y respuesta final del agente.
- `agentes/mcp/trazas/e4-mcp-trafico.jsonl`: mensajes JSON-RPC cliente-servidor y servidor-cliente, incluida la llamada fallida y su corrección.
- `agentes/mcp/trazas/e4-aprobaciones.jsonl`: argumentos y decisión humana para la escritura.

La guía no pide una imagen para E4. La traza de protocolo queda disponible para generar el diagrama de secuencia del E6.

## Reproducción

Desde la raíz del repositorio, con las dependencias de Lab11 instaladas:

```powershell
python -m agentes.mcp.ejecutar_e4_mcp
```

Cada ejecución guarda sus cuatro registros en un directorio temporal nuevo cuya ruta se imprime en consola. Para conservarlos en otra ubicación, añade `--salida ruta/nueva`. Las evidencias de la sesión original se conservan arriba.

La ejecución es interactiva: copiar cada objetivo/observación al asistente, pegar una decisión JSON de una línea y responder `s` o `n` a la solicitud de aprobación humana.
