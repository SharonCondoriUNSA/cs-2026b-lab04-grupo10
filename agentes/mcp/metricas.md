# E6. Protocolo MCP y costo de contexto

## Fuente y reproducción

El análisis usa la traza JSON-RPC de la sesión E4, [`trazas/e4-mcp-trafico.jsonl`](trazas/e4-mcp-trafico.jsonl). El script [`cliente/traza_mcp.py`](cliente/traza_mcp.py) empareja solicitudes y respuestas por `id`, genera [`metricas/e6-secuencia.mmd`](metricas/e6-secuencia.mmd) y guarda los datos en [`metricas/e6-protocolo.json`](metricas/e6-protocolo.json). Desde la raíz del repositorio:

```powershell
python -m agentes.mcp.cliente.traza_mcp
```

Para incluir la repetición de E4 tras optimizar el catálogo, pasar `--repeticion RUTA_DEL_DIRECTORIO_E4` a ese comando. La repetición generada para esta revisión se resume en el JSON sin guardar IDs aleatorios ni rutas locales.

## Diagrama de secuencia

El diagrama representa únicamente los mensajes que aparecen en la traza JSON-RPC. La aprobación del registro ocurrió en la política del agente, fuera del protocolo, y consta en [`trazas/e4-aprobaciones.jsonl`](trazas/e4-aprobaciones.jsonl).

```mermaid
sequenceDiagram
    autonumber
    participant C as Cliente MCP
    participant S as Servidor MCP
    C->>S: server/discover
    S-->>C: Respuesta a server/discover
    C->>S: tools/list
    S-->>C: Respuesta a tools/list
    C->>S: tools/call: consultar_configuracion_distrito
    S-->>C: Respuesta a consultar_configuracion_distrito
    C->>S: tools/call: estimar_puntos_distritales (0 kg)
    S-->>C: Error: peso debe ser mayor que cero
    C->>S: tools/call: estimar_puntos_distritales (2 kg)
    S-->>C: Respuesta: 2 puntos estimados
    C->>S: tools/call: registrar_solicitud
    S-->>C: Respuesta: PENDIENTE
```

## Mensajes, bytes y latencia de E4

| Medida | Resultado |
|---|---:|
| Mensajes cliente → servidor | 6 |
| Mensajes servidor → cliente | 6 |
| Mensajes totales | 12 |
| Bytes JSON-RPC reconstruidos, cliente → servidor | 1946 |
| Bytes JSON-RPC reconstruidos, servidor → cliente | 7443 |
| Bytes JSON-RPC reconstruidos, total | 9389 |

| Método | Muestras | Latencia observada en ms | Media en ms |
|---|---:|---|---:|
| `server/discover` | 1 | 2343 | 2343 |
| `tools/list` | 1 | 10 | 10 |
| `tools/call:consultar_configuracion_distrito` | 1 | 8 | 8 |
| `tools/call:estimar_puntos_distritales` | 2 | 31, 33 | 32 |
| `tools/call:registrar_solicitud` | 1 | 12 | 12 |

El espía conserva cada objeto JSON y la marca temporal, pero no los bytes exactos que viajaron por stdio. Los bytes de la tabla se reconstruyen como JSON UTF-8 compacto más un salto de línea por mensaje. La latencia es la diferencia entre las marcas de captura de cada solicitud y respuesta. Incluye el arranque en `server/discover`; no representa latencia de red ni un percentil de producción.

## Optimización del catálogo

Se abreviaron las descripciones de las tres herramientas y sus parámetros en [`servidor_mcp/ecorecicla_mcp.py`](servidor_mcp/ecorecicla_mcp.py). Se conservaron nombres, tipos, esquemas, anotaciones y validaciones. Se mantuvieron las tres herramientas porque cubren consultas y la única escritura con propósitos distintos.

| Catálogo `tools` de `tools/list` | Antes, traza E4 | Después, servidor E6 | Reducción |
|---|---:|---:|---:|
| JSON compacto UTF-8 | 4088 bytes | 3799 bytes | 289 bytes (7,07 %) |
| Tokens aproximados, bytes ÷ 4 | 1022 | 950 | 72 (aprox. 7,05 %) |

Los tokens son una **aproximación**, no un conteo de un tokenizador del modelo usado por Copilot. La comparación mide solo el arreglo `tools`, sin la envoltura JSON-RPC ni el resto del prompt. Por ello, el 7,07 % no equivale a una reducción medida del contexto total o del costo monetario.

## Elección de herramientas tras el cambio

Se repitió la trayectoria E4 con el servidor optimizado y las decisiones JSON previas alimentadas al cliente interactivo. La secuencia observada fue `consultar_configuracion_distrito` → `estimar_puntos_distritales` con peso inválido → la misma estimación corregida → `registrar_solicitud`. El error siguió siendo accionable, la estimación no acreditó saldo y la solicitud terminó `PENDIENTE`. Las 16 pruebas del servidor e integración pasaron, además de 8 subpruebas.

La repetición demuestra que el **cliente y el servidor siguen ejecutando correctamente esa elección** con el catálogo abreviado. Como las decisiones se suministraron al cliente y la aprobación `s` se pasó por la entrada de la prueba, no demuestra una nueva elección autónoma del modelo ni una nueva aprobación humana. Para afirmar eso se necesitaría repetir el diálogo con el asistente y conservar su traza posterior a E6.
