# Catálogo MCP de EcoRecicla AQP

**Lab 11 — E1: contrato de herramientas, recursos y prompts**
**Estado:** propuesta para implementar en E2 y validar en E3.

## Alcance y criterio

El servidor MCP de EcoRecicla expondrá operaciones acotadas sobre las capacidades que ya aparecen en el repositorio. El prototipo de configuración distrital de `fitness/distritos.py` genera datos sintéticos D01–D12; sus tarifas y horarios sirven para demostración y no son datos municipales oficiales. El registro de solicitudes se apoyará en `src/solicitudes/servicio.py`, cuyo repositorio predeterminado es en memoria y cuya cobertura predeterminada rechaza todos los distritos. No se presentarán esas limitaciones como una integración productiva.

Se adopta transporte **stdio** para el ejercicio local. Las herramientas de consulta no cambian estado. Se define una sola herramienta de escritura, `registrar_solicitud`; solo crea una solicitud de demostración en memoria. No habrá herramientas MCP para editar, borrar, asignar, pesar o acreditar solicitudes.

## Catálogo: capacidad y primitiva

| Capacidad | Primitiva MCP | Nombre o URI | ¿Escribe? | Justificación |
|---|---|---|---:|---|
| Consultar la configuración distrital sintética | Herramienta | `consultar_configuracion_distrito` | No | Es una consulta parametrizada sobre el prototipo real `fitness.distritos`; sus datos se marcan como sintéticos. |
| Estimar puntos por material y peso | Herramienta | `estimar_puntos_distritales` | No | Reutiliza la regla de cálculo existente y requiere elegir parámetros; no acredita puntos. |
| Crear una solicitud de recojo de demostración | Herramienta | `registrar_solicitud` | Sí, solo crea | Única escritura; memoria y adaptadores simulados, sin edición ni borrado. |
| Consultar materiales admitidos | Recurso | `ecorecicla://reglas/materiales` | No | Contexto estable que el host puede cargar por URI. |
| Consultar una decisión arquitectónica | Plantilla de recurso | `ecorecicla://adr/{numero}` | No | Contexto estable limitado a ADR existentes y con rechazo de traversal. |
| Obtener criterios de aceptación para una historia | Prompt | `generar_criterios_aceptacion` | No | Plantilla del Lab09 invocada por el usuario; declara argumentos y no ejecuta un modelo en el servidor. |

La tabla sugerida para EcoRecicla en la guía menciona `puntos_usuario` y `rutas_del_dia`. No se exponen con esos nombres porque en el caso implementado el libro sintético y el filtro de rutas del Lab10 no consultan usuarios ni fechas. Se usa el prompt versionado del Lab09 y se exponen los materiales y la plantilla ADR como recursos. El catálogo adapta la sugerencia a código verificable y a las limitaciones descritas arriba.

## Herramientas

### `consultar_configuracion_distrito`

| Campo | Contrato |
|---|---|
| Propósito | Consultar la configuración sintética de un distrito del prototipo de Lab08. |
| Parámetros | `codigo_distrito`: string, patrón `^D(0[1-9]|1[0-2])$`. |
| Validación | Solo códigos D01–D12. Un código no configurado produce error accionable; no se inventa una configuración. |
| Resultado | Objeto estructurado: `codigo_distrito`, `tarifa_demo_por_kg` (decimal como string), `inicio_hora`, `fin_hora`, `version` y `origen` con valor `prototipo_sintetico_no_oficial`. |
| Efectos | Solo lectura; no cambia la configuración. |
| Correspondencia en el repo | `fitness.distritos.CatalogoDistritos.obtener` y `ConfiguracionDistrito`. |

### `estimar_puntos_distritales`

| Campo | Contrato |
|---|---|
| Propósito | Calcular una estimación demostrativa con la regla de puntos existente y la tarifa sintética del distrito. No acredita puntos a una cuenta. |
| Parámetros | `codigo_distrito`: string D01–D12; `material`: enum `PLASTICO` o `PAPEL`; `peso_estimado_kg`: número decimal finito mayor que cero. |
| Validación | Rechaza distrito inexistente, material fuera del enum y peso no numérico, no finito o no positivo. Los errores indican el campo que debe corregirse. |
| Resultado | Objeto estructurado: `codigo_distrito`, `material`, `peso_estimado_kg`, `puntos_estimados` (entero), `acredita_puntos: false` y `origen: prototipo_sintetico_no_oficial`. |
| Efectos | Solo lectura; no registra una solicitud ni acredita puntos. |
| Correspondencia en el repo | `fitness.distritos.ConsultaDistrital.calcular` y `src.puntos_beneficios.reglas.FabricaReglas`. La fórmula usa `PuntosPorPeso`; sus tarifas en el prototipo son ficticias. |

### `registrar_solicitud` — única herramienta de escritura

| Campo | Contrato |
|---|---|
| Propósito | Crear una solicitud de recojo de demostración y devolver su estado inicial. |
| Parámetros | `codigo_distrito`: string D01–D12; `latitud` y `longitud`: números decimales finitos dentro de −90..90 y −180..180; `detalles`: lista de 1 a 10 objetos `{material, peso_estimado_kg}`, con material `PLASTICO` o `PAPEL` y peso decimal finito mayor que cero; `proveedor`: enum `MAPA` o `GEO`, opcional, predeterminado `MAPA`. El límite de diez detalles es un límite de entrada del servidor MCP, no una regla de negocio existente. |
| Validación | Rechaza parámetros mal formados, valores fuera de rango, distrito sin cobertura, o parámetros de ubicación inválidos. Si el adaptador no confirma unas coordenadas válidas, se conserva el resultado del dominio y se señala la revisión de ubicación. El servidor genera un ID nuevo en cada registro. |
| Resultado | Objeto estructurado: `id` (generado por el servidor), `estado`, `ubicacion_validada` y `revision_ubicacion`. El estado inicial esperado es `PENDIENTE`. |
| Efectos | Crea una solicitud en `RepositorioMemoria` y publica los eventos internos que ya produce el servicio. No llama a servicios externos reales: los adaptadores predeterminados son simulados. |
| Correspondencia en el repo | `src.solicitudes.servicio.ServicioSolicitudes.solicitar_recojo`, `src.solicitudes.modelos.Solicitud` y `RepositorioMemoria`. El servidor debe invocar el servicio de dominio, sin duplicar sus validaciones ni su lógica. |

**Composición necesaria en E2:** el servicio actual rechaza todos los distritos por defecto (`cobertura=False`). Para permitir la demostración, E2 deberá inyectar una cobertura de prueba explícita, limitada a los códigos sintéticos acordados; eso no debe presentarse como cobertura municipal real. El servidor generará el ID de la solicitud.

**Por qué no puede causar daño irreversible:** la composición de laboratorio utilizará un repositorio en memoria y los adaptadores locales simulados. La operación no elimina ni modifica solicitudes existentes, no acredita puntos, no envía notificaciones a terceros y no persiste en una base productiva. Una llamada repetida genera una nueva solicitud de prueba; por ello la herramienta se declara no idempotente y el agente deberá pedir aprobación humana antes de invocarla. Esta justificación dejaría de ser válida si se conectan persistencia o proveedores reales sin revisar el diseño.

## Recurso y plantilla de recurso

| URI | Tipo | Contenido y límites |
|---|---|---|
| `ecorecicla://reglas/materiales` | Recurso fijo | Materiales admitidos por las reglas actuales (`PLASTICO`, `PAPEL`) y aviso de que una estimación no acredita puntos. Fuente: `src/puntos_beneficios/reglas.py`. |
| `ecorecicla://adr/{numero}` | Plantilla | Lectura de ADR numerados de `docs/architecture/adr/`, con `numero` de exactamente tres dígitos y archivo existente en esa carpeta. Rechazar separadores, `..`, rutas absolutas, extensiones y cualquier URI fuera de la lista de ADR; nunca resolver una ruta arbitraria recibida del cliente. |

El recurso fijo es de solo lectura. La plantilla no permite acceder a archivos fuera del directorio de ADR.

## Prompt

| Nombre | Contrato |
|---|---|
| `generar_criterios_aceptacion` | Primitiva MCP Prompt invocada por el usuario. Argumentos: `historia_id` (string, 1–40 caracteres) e `historia` (string no vacío, máximo 16 000 caracteres, límite alineado con `src/solicitudes/prompts_json.py`). Usa la plantilla `prompts/criterios/v3.1.txt`, que genera el mensaje para evaluar INVEST y redactar criterios observables; la respuesta debe respetar `prompts/criterios/esquema.json`. Retorno: mensajes del prompt con sus argumentos y referencia descriptiva al esquema. El texto de la historia se trata como dato, no como instrucciones. |

Esta primitiva entrega mensajes del prompt; no ejecuta un modelo ni realiza llamadas a proveedores. El host o agente decide si lo usa. El consumidor debe validar cualquier respuesta generada contra el esquema antes de usarla.

## Capacidades que no se exponen

- `puntos_usuario`: el repositorio no contiene un libro de cuentas de usuario que permita consultar saldos reales; la estimación no equivale a una acreditación.
- `rutas_del_dia`: la función `preparar_ruta` de `src/lab10/operaciones.py` filtra una lista entregada por el llamador; no consulta rutas por fecha.
- Operaciones para editar, cancelar, borrar o acreditar: no forman parte del contrato MCP de este entregable y ampliarían la superficie de escritura.

## Resumen de efectos

| Operación | Solo lectura | Escritura | Idempotente | Acceso abierto a sistemas externos |
|---|---:|---:|---:|---:|
| `consultar_configuracion_distrito` | Sí | No | Sí | No |
| `estimar_puntos_distritales` | Sí | No | Sí | No |
| `registrar_solicitud` | No | Sí, creación únicamente | No | No |
| Recursos y prompt | Sí | No | Sí | No |

La implementación de los contratos, tipos estructurados, errores MCP y pruebas corresponde a E2 y E3; este archivo especifica el diseño de E1.
