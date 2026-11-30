# ADR-011: Exposición de EcoRecicla AQP mediante MCP

**Estado:** Propuesto para revisión del equipo

**Fecha:** 2026-11-29

**Decisores:** Equipo de desarrollo Grupo 10

## Contexto

El Lab11 requiere que el agente del Lab10 y un host real consulten el mismo prototipo de EcoRecicla AQP mediante herramientas, recursos y prompts MCP. Los distritos D01–D12, sus tarifas y horarios son datos sintéticos del Lab08. La creación de solicitudes usa un repositorio en memoria y adaptadores locales; no equivale a un servicio municipal desplegado. Exponer capacidades adicionales como saldo real, rutas por fecha o borrado daría a los clientes operaciones que el repositorio no respalda o que tienen mayor riesgo.

## Decisión

Usaremos un servidor MCP local con transporte **stdio** y el SDK Python 2.x. El cliente y el servidor de las trazas E3–E4 negociaron la versión de protocolo **`2026-07-28`**; la configuración no fija una versión por código, por lo que otros hosts deben comprobar cuál negocian. El servidor ofrece:

| Primitiva | Contrato publicado | Efecto |
|---|---|---|
| Herramienta `consultar_configuracion_distrito` | Tarifa y horario sintéticos de D01–D12 | Lectura |
| Herramienta `estimar_puntos_distritales` | Estimación por distrito, material y peso | Lectura; no acredita saldo |
| Herramienta `registrar_solicitud` | Solicitud de demostración con coordenadas y detalles | Única escritura; creación en memoria |
| Recurso `ecorecicla://reglas/materiales` | Materiales admitidos y alcance de la estimación | Lectura |
| Plantilla `ecorecicla://adr/{numero}` | ADR existente de tres dígitos | Lectura |
| Prompt `generar_criterios_aceptacion` | Mensajes para la historia y el esquema del Lab09 | Prepara mensajes; no invoca un modelo |

No se publican saldos de usuario, rutas reales por fecha, credenciales, recursos de archivo arbitrarios, ni herramientas de edición, cancelación, borrado o acreditación. La herramienta de escritura es no idempotente: repetirla crea otra solicitud de prueba.

## Controles de seguridad

1. El catálogo declara `readOnlyHint`, `destructiveHint`, `idempotentHint` y `openWorldHint` para las tres herramientas. Las dos consultas se marcan como de solo lectura; la creación se marca como escritura no destructiva y no idempotente.
2. El servidor valida código de distrito, materiales, pesos finitos y positivos, coordenadas, cantidad de detalles y proveedor. El prompt limita el tamaño de la historia y serializa su texto como dato.
3. La plantilla ADR acepta solo tres dígitos, selecciona un archivo de la lista permitida y comprueba que la ruta resuelta permanezca dentro de `docs/architecture/adr/`.
4. El agente E4 restringe las herramientas a las descubiertas y solicita aprobación para cada escritura. En E5, la operadora confirmó que Copilot pidió permiso antes del registro. **El servidor no impone esta autorización por sí mismo**: cualquier host que lo conecte debe exigir aprobación para `registrar_solicitud`.
5. El auditor E7 comprueba descripciones sospechosas, anotaciones de escritura y parámetros de texto libre sin longitud máxima. El servidor ajeno de muestra se analiza estáticamente y no se ejecuta.

Estas medidas protegen el prototipo local. Antes de usar persistencia, red o datos reales harían falta autenticación, autorización, gestión de secretos, límites operativos y una nueva evaluación de amenazas.

## Alternativas consideradas

| Alternativa | Motivo para no adoptarla en Lab11 |
|---|---|
| API REST directa para el agente y el host | Permitiría clientes HTTP convencionales, pero exigiría implementar otro adaptador, contratos y controles de acceso para una demostración local. No ofrecería de forma directa el catálogo de herramientas, recursos y prompts que la guía solicita probar. |
| Function calling definido dentro del agente | Ya permite acciones en el prototipo Lab10, pero acopla los contratos a ese agente. Un host externo no puede descubrir ni reutilizar el mismo catálogo sin duplicarlo. |
| MCP mediante Streamable HTTP | Facilitaría conexión remota, pero amplía la superficie de exposición y requiere autenticación, transporte seguro y operación de red. Se reserva para una evaluación posterior; no se afirma que esté implementado. |

## Consecuencias y evidencia

El mismo catálogo funciona en el agente E4 y en Copilot E5. La traza E4 registró 12 mensajes JSON-RPC; el análisis E6 produjo el [diagrama de secuencia y las métricas](../../../agentes/mcp/metricas.md). Tras acortar descripciones, el arreglo `tools` pasó de 4088 a 3799 bytes UTF-8 compactos, una reducción del 7,07 %; los tokens publicados son aproximados. Las decisiones de la repetición E6 se alimentaron manualmente, por lo que no prueban una nueva selección autónoma del modelo.

La [auditoría y lista de seguridad](../../../agentes/mcp/seguridad.md) documentan cero hallazgos altos en el catálogo propio y tres en el ejemplo ajeno, con las limitaciones del análisis. La [sesión de host](../../../agentes/mcp/uso-en-host.md) registra cinco consultas y distingue los resultados visibles de las llamadas no expandidas en las capturas. La integración y la etiqueta final se realizarán tras revisar los PR del laboratorio.
