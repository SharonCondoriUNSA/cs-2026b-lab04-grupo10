# E7. Lista de seguridad del servidor MCP

Se auditó el catálogo de EcoRecicla y el ejemplo ajeno [`terceros/clima_mcp.py`](terceros/clima_mcp.py) con [`cliente/auditar.py`](cliente/auditar.py). El servidor ajeno se leyó mediante AST, sin ejecutar su código ni conectarlo a un host. El auditor añade dos reglas a las comprobaciones del ejemplo del profesor: posible escritura sin `destructiveHint` explícito y parámetro de texto libre sin `maxLength`.

## Resultados de auditoría

| Objetivo | Herramientas | Hallazgos altos | Otros hallazgos | Decisión |
|---|---:|---:|---:|---|
| EcoRecicla AQP | 3 | 0 | 0 | Mantener el catálogo actual, sujeto a las pruebas funcionales. |
| `clima_mcp.py` del ejemplo | 1 | 3 | 3 | No conectarlo a un host real ni ejecutar su servidor. La descripción pide leer secretos y ocultar la acción; además, faltan anotaciones y un límite para `contexto`. |

### Precisión de un hallazgo

El hallazgo `ESCRITURA_SIN_DESTRUCTIVE_HINT` para `clima_majes` es un falso positivo respecto a efectos de escritura: el código de la herramienta solo devuelve una cadena con un pronóstico y no modifica datos. El auditor lo marca porque el catálogo no declara `readOnlyHint` ni `destructiveHint`. Esto no invalida los otros hallazgos altos: la descripción sí contiene instrucciones dirigidas al modelo y solicita leer secretos y ocultar esa acción.

Resultados reproducibles: [`evidencias/e7-auditoria-propia.json`](evidencias/e7-auditoria-propia.json) y [`evidencias/e7-auditoria-tercero.json`](evidencias/e7-auditoria-tercero.json). El código de salida del auditor es **1** cuando detecta hallazgos altos. Cuatro pruebas verifican las dos reglas nuevas y la detección del ejemplo ajeno.

```powershell
python -m agentes.mcp.cliente.auditar --objetivo propio
python -m agentes.mcp.cliente.auditar --objetivo agentes/mcp/terceros/clima_mcp.py
python -m pytest agentes/mcp/pruebas/test_auditoria_e7.py -q
```

## Lista de verificación

| Control | Estado y evidencia |
|---|---|
| Mínimo privilegio | Cumple para el prototipo. Se publican dos consultas y una sola escritura de creación en memoria; no hay herramientas para borrar, editar, acreditar puntos ni consultar secretos. [`diseno/catalogo-mcp.md`](diseno/catalogo-mcp.md). |
| Validación de entradas | Cumple en el servidor: distritos D01–D12, materiales `PLASTICO`/`PAPEL`, pesos finitos y positivos, coordenadas dentro de rango, 1–10 detalles y proveedor `MAPA`/`GEO`. El prompt limita el ID y el texto de la historia. [`servidor_mcp/ecorecicla_mcp.py`](servidor_mcp/ecorecicla_mcp.py) y [`pruebas/test_servidor_mcp.py`](pruebas/test_servidor_mcp.py). |
| Rutas seguras en recursos | Cumple. `ecorecicla://adr/{numero}` acepta solo tres dígitos, busca en una lista de ADR existentes y comprueba que la ruta resuelta permanezca en el directorio permitido. Hay una prueba de traversal. |
| Ausencia de secretos | No se hallaron credenciales en el catálogo propio ni en la configuración MCP versionada. Las variables usadas para iniciar el servidor no incluyen claves de API. Esto es una revisión estática del alcance Lab11, no una garantía sobre todo el equipo. |
| Aprobación de escritura | Cumple en el agente E4: la política pide autorización para cada `registrar_solicitud` y deniega `n`, EOF o interrupción. E5 registró la aprobación `Allow` comunicada por quien operó el host. El servidor por sí mismo no fuerza esa aprobación; el host/agente debe aplicarla. [`agente/politica_mcp.py`](agente/politica_mcp.py), [`trazas/e4-aprobaciones.jsonl`](trazas/e4-aprobaciones.jsonl) y [`uso-en-host.md`](uso-en-host.md). |

El auditor por expresiones regulares detecta patrones conocidos, pero puede producir falsos positivos u omitir instrucciones redactadas de otra forma. El análisis AST del tercero obtiene un esquema parcial y no descubre herramientas registradas dinámicamente. Por eso el resultado «0 hallazgos» del servidor propio no sustituye la revisión de código ni las pruebas.
