# EcoRecicla AQP — Grupo 10

## 1. Descripción del caso

EcoRecicla AQP es una propuesta de sistema orientada a apoyar la gestión del reciclaje en Arequipa. El sistema permite que los vecinos soliciten recojos de residuos reciclables, que los recicladores consulten sus rutas y registren las entregas realizadas, y que la municipalidad consulte reportes de toneladas recicladas.

El atributo de calidad crítico identificado es la **modificabilidad**, debido a que el sistema debe permitir incorporar nuevos distritos o nuevas reglas de canje de puntos en un máximo de 2 días-persona sin afectar los demás módulos.

---

## 2. Integrantes y roles

| Integrante | Rol / Responsabilidad |
|---|---|
| Paola Adamari Mayta Quispe | Diagramas arquitectónicos, despliegue y bitácora de IA |
| Joselin Sharon Condori Catunta | Drivers arquitectónicos, matriz de decisión y ADR |

## 3. Arquitectura seleccionada

Luego de evaluar las alternativas **Monolito en Capas**, **Microservicios** y **Monolito Modular**, se seleccionó **Monolito Modular**.

Esta alternativa permite mantener un único despliegue y una operación sencilla, pero separando las funcionalidades mediante módulos de dominio con límites explícitos.

Los módulos principales son:

- Solicitudes y Recojo
- Rutas y Cobertura
- Puntos y Beneficios
- Reportes de Toneladas

### Diagrama de arquitectura

![Arquitectura de EcoRecicla AQP](docs/architecture/diagramas/img/arquitectura.png)

---

## 4. Decisiones arquitectónicas

Las principales decisiones del proyecto se encuentran documentadas mediante ADR:

- [ADR-001 — Adopción del Monolito Modular](docs/architecture/adr/001-estilo-arquitectonico.md)
- [ADR-002 — PostgreSQL con esquemas aislados por módulo](docs/architecture/adr/002-base-de-datos.md)
- [ADR-003 — Progressive Web App (PWA)](docs/architecture/adr/003-aplicacion-frontend.md)

---

## 5. Alternativa descartada

Como segunda alternativa se evaluó un **Monolito en Capas**. Aunque ofrece simplicidad y rapidez inicial, se descartó frente al Monolito Modular debido a que este último permite establecer límites de dominio más explícitos y responde mejor al atributo crítico de modificabilidad.

![Alternativa descartada — Monolito en Capas](docs/architecture/diagramas/img/alternativa-capas.png)

---

## 6. Diagrama de despliegue

El despliegue propuesto utiliza un VPS para alojar la PWA, la API REST y el Monolito Modular. PostgreSQL almacena los datos mediante esquemas por módulo y el sistema se comunica mediante HTTPS con servicios externos de mapas/geolocalización y WhatsApp Business API.

![Diagrama de despliegue](docs/architecture/diagramas/img/despliegue.png)

---

## 7. Diseño UML (Lab 05)

En esta sección se consolidan los artefactos de diseño orientado a objetos y modelado UML 2.5.1 desarrollados para el módulo de **Solicitudes de Recojo**:

### Diagrama de Estados de la Solicitud

![Diagrama de Estados de la Solicitud](docs/design/img/estados-solicitud.png)

### Índice de Entregables de Diseño y Diagramas (E1 al E7)

| Entregable | Artefacto / Diagramas de Diseño | Enlaces a Archivos |
|---|---|---|
| **E1** | Historia de Usuario y Diagrama de Clases | [`docs/design/historia.md`](docs/design/historia.md) \| [`docs/design/clases.puml`](docs/design/clases.puml) \| [`docs/design/img/clases-solicitudes.png`](docs/design/img/clases-solicitudes.png) |
| **E2** | Diagrama de Secuencia (Solicitar Recojo) | [`docs/design/secuencia-solicitar-recojo.puml`](docs/design/secuencia-solicitar-recojo.puml) \| [`docs/design/img/secuencia-solicitar-recojo.png`](docs/design/img/secuencia-solicitar-recojo.png) |
| **E3** | Máquina de Estados (Ciclo de Vida) | [`docs/design/estados-solicitud.mmd`](docs/design/estados-solicitud.mmd) \| [`docs/design/img/estados-solicitud.png`](docs/design/img/estados-solicitud.png) |
| **E4** | Diagrama de Actividades (Recorrido del Reciclador) | [`docs/design/actividades-ruta-diaria.puml`](docs/design/actividades-ruta-diaria.puml) \| [`docs/design/img/actividades-ruta-diaria.png`](docs/design/img/actividades-ruta-diaria.png) |
| **E5** | Diagrama de Paquetes (Regla C4 - Sin Ciclos) | [`docs/design/paquetes.puml`](docs/design/paquetes.puml) \| [`docs/design/img/paquetes.png`](docs/design/img/paquetes.png) |
| **E6** | Esqueleto Python y Análisis Round-Trip | [`src/solicitudes/dominio.py`](src/solicitudes/dominio.py) \| [`docs/design/round-trip.md`](docs/design/round-trip.md) \| [Diagrama inverso](docs/design/classes_solicitudes.puml) \| [Imagen inversa](docs/design/img/classes_solicitudes.png) |
| **E7** | Auditoría de Consistencia C1–C5 | [`docs/design/consistencia.md`](docs/design/consistencia.md) |

---

## 8. Uso de Inteligencia Artificial

Durante el laboratorio se utilizó IA como herramienta de apoyo para analizar alternativas arquitectónicas, revisar decisiones, generar propuestas de Diagram as Code y realizar la ingeniería directa e inversa (Round-Trip).

Todas las propuestas fueron verificadas y auditadas por el equipo antes de ser aceptadas. Los registros detallados se encuentran en:

- [Bitácora de uso de IA — Lab 04 (Arquitectura)](docs/architecture/bitacora-ia.md)
- [Bitácora de uso de IA — Lab 05 (Diseño UML)](docs/design/bitacora-ia.md)
- [Bitácora de uso de IA — Lab 06 (Modelo C4)](docs/architecture/c4/bitacora-ia.md)

---

## 9. Reflexión del equipo

El desarrollo de este laboratorio nos permitió comprender que seleccionar una arquitectura no consiste únicamente en elegir la tecnología más avanzada, sino en analizar los requisitos, atributos de calidad y restricciones reales del proyecto. La matriz de decisión nos ayudó a comparar las alternativas de manera más objetiva y justificar la elección del Monolito Modular. También aprendimos a documentar las decisiones mediante ADR y a representar la arquitectura utilizando Mermaid, PlantUML y Python Diagrams.

Asimismo, la integración del diseño UML en el Laboratorio 05 nos enseñó la importancia de conectar las decisiones de arquitectura de alto nivel con la estructura del código mediante técnicas de Round-Trip, verificando que los diagramas mantengan consistencia estricta con las reglas del dominio (C1 a C5). El uso de IA permitió acelerar algunas actividades, pero comprobamos que sus propuestas deben ser verificadas minuciosamente antes de incorporarlas al proyecto. Finalmente, entendimos la importancia de mantener los diagramas, código y decisiones arquitectónicas versionados conjuntamente en el repositorio.


---

## Arquitectura C4 (Lab 06)

El modelo C4 describe EcoRecicla AQP desde sus usuarios y servicios externos hasta los componentes internos y su despliegue. Se mantiene el monolito modular del ADR-001, PostgreSQL con esquemas por módulo del ADR-002 y la PWA del ADR-003. Las cinco vistas se generan desde [workspace.dsl](docs/architecture/c4/workspace.dsl).

### Contexto del sistema

El siguiente bloque se copia de la [exportación Mermaid del contexto](docs/architecture/c4/export/structurizr-VistaContexto.mmd). También puede consultarse su [imagen PNG](docs/architecture/c4/img/structurizr-VistaContexto.png).

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["Diagrama de Contexto del Sistema EcoRecicla AQP"]
    style diagram fill:#ffffff,stroke:#ffffff

    1["<div style='font-weight: bold'>Vecino / Ciudadano</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Residente de Arequipa que<br />solicita el recojo de<br />residuos reciclables y<br />acumula puntos de beneficio.</div>"]
    style 1 fill:#08427b,stroke:#052e56,color:#ffffff
    2["<div style='font-weight: bold'>Reciclador / Operador</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Personal operativo que<br />atiende las rutas de recojo,<br />registra pesajes y gestiona<br />atenciones.</div>"]
    style 2 fill:#1168cb,stroke:#0b488e,color:#ffffff
    3["<div style='font-weight: bold'>Administrador Municipal</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Personal encargado de<br />consultar reportes e<br />indicadores de reciclaje<br />municipal.</div>"]
    style 3 fill:#228b22,stroke:#176117,color:#ffffff
    4["<div style='font-weight: bold'>Servicio de Mapas y Geolocalizacion</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Servicio externo utilizado<br />para validar coordenadas<br />geograficas de los puntos de<br />recojo.</div>"]
    style 4 fill:#999999,stroke:#6b6b6b,color:#ffffff
    5["<div style='font-weight: bold'>API de Notificaciones WhatsApp</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Servicio externo para el<br />envio asincrono de mensajes y<br />alertas de confirmacion.</div>"]
    style 5 fill:#999999,stroke:#6b6b6b,color:#ffffff
    6["<div style='font-weight: bold'>EcoRecicla AQP</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Plataforma municipal para la<br />gestion integral de recojo,<br />pesaje y acreditacion de<br />reciclaje.</div>"]
    style 6 fill:#1168cb,stroke:#0b488e,color:#ffffff

    6-. "<div>Valida coordenadas<br />geograficas de los puntos de<br />recojo</div><div style='font-size: 70%'></div>" .->4
    6-. "<div>Envia avisos y notificaciones<br />de confirmacion de recojo</div><div style='font-size: 70%'></div>" .->5
    1-. "<div>Registra solicitudes de<br />recojo de reciclables y<br />consulta sus puntos</div><div style='font-size: 70%'></div>" .->6
    2-. "<div>Consulta rutas asignadas,<br />atiende recojos y registra<br />pesajes in situ</div><div style='font-size: 70%'></div>" .->6
    3-. "<div>Consulta reportes de pesaje e<br />indicadores de reciclaje<br />municipal</div><div style='font-size: 70%'></div>" .->6

  end
```

### Vistas de arquitectura

| Vista | Alcance | Imagen | C4-PlantUML | Mermaid |
| --- | --- | --- | --- | --- |
| Contexto | Vecinos, recicladores, administración municipal y servicios externos | [PNG](docs/architecture/c4/img/structurizr-VistaContexto.png) | [Fuente](docs/architecture/c4/export/structurizr-VistaContexto.puml) | [Fuente](docs/architecture/c4/export/structurizr-VistaContexto.mmd) |
| Contenedores | PWA, API REST y PostgreSQL | [PNG](docs/architecture/c4/img/structurizr-VistaContenedores.png) | [Fuente](docs/architecture/c4/export/structurizr-VistaContenedores.puml) | [Fuente](docs/architecture/c4/export/structurizr-VistaContenedores.mmd) |
| Componentes | Cuatro módulos de dominio, Notificaciones como auxiliar y tipos compartidos | [PNG](docs/architecture/c4/img/structurizr-VistaComponentes.png) | [Fuente](docs/architecture/c4/export/structurizr-VistaComponentes.puml) | [Fuente](docs/architecture/c4/export/structurizr-VistaComponentes.mmd) |
| Dinámica | Solicitar el recojo de reciclables, escenario con datos y cobertura válidos | [PNG](docs/architecture/c4/img/structurizr-VistaDinamica.png) | [Fuente](docs/architecture/c4/export/structurizr-VistaDinamica.puml) | [Fuente](docs/architecture/c4/export/structurizr-VistaDinamica.mmd) |
| Despliegue | Dispositivo del usuario y un único VPS, capacidad propuesta para el MVP | [PNG](docs/architecture/c4/img/structurizr-VistaDespliegue.png) | [Fuente](docs/architecture/c4/export/structurizr-VistaDespliegue.puml) | [Fuente](docs/architecture/c4/export/structurizr-VistaDespliegue.mmd) |

Las exportaciones e imágenes se regeneran al modificar el modelo. Los PNG se renderizaron y revisaron con PlantUML. La renderización Mermaid no se verificó en esta sesión, se conservan sus fuentes exportadas y la alternativa PNG. Para componentes se recomienda abrir la imagen a tamaño completo.

### Documentación y comprobaciones

- [Inventario y trazabilidad con Lab04 y Lab05](docs/architecture/c4/inventario.md).
- [Contexto C4-PlantUML escrito a mano](docs/architecture/c4/contexto-manual.puml) y su [PNG](docs/architecture/c4/img/contexto-manual.png).
- [Comparación UML/C4 y herramientas, con comandos de regeneración](docs/architecture/c4/comparacion.md).
- [Lista de revisión de las cinco vistas y limitaciones identificadas](docs/architecture/c4/revision-c4.md).
- [Explicación para la administración municipal](docs/architecture/c4/explicacion.md).
- [Bitácora de prompts, propuestas y verificaciones](docs/architecture/c4/bitacora-ia.md).

La validación con Structurizr y las comprobaciones de coherencia del modelo no sustituyen las pruebas de una implementación en producción. El tamaño del VPS es una propuesta, pendiente de cotización y medición.

### Revisión cruzada entre grupos y entrega

| Actividad requerida por E8 | Estado | Evidencia |
| --- | --- | --- |
| Revisión de los contenedores por parte del docente encargado del curso de construcción de software | Pendiente | Aún se realizará la revisión por parte del docente. |
| Responder o corregir las observaciones realizadas por parte del docente del curso  | Pendiente | Falta el enlace de la revisión . |
  | Revisión de los PR de E6, E7 y E8 antes de integrar en main | Realizado | Se completó la revisión de las ramas E6 al E8 y se hizo el merge respectivo. |
| Crear y publicar la etiqueta v0.6-c4 sobre la versión final revisada e integrada | Realizado | La etiqueta se creó con éxito. |
| Entregar el enlace del repositorio en el Aula Virtual | Realizado | Se registro la entrega en el aula virtual. |

La revisión de PR entre compañeras y la revisión cruzada entre grupos son actividades distintas. El repositorio para la entrega es https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10. La evidencia pendiente se actualizará cuando se realice, antes de cerrar la entrega del laboratorio.

## Patrones de diseño (Lab 07)

El refactor del flujo de solicitudes aplica patrones únicamente a responsabilidades observadas en la línea base. El [ADR-005](docs/architecture/adr/005-patrones-de-diseno.md) registra la decisión y sus alternativas. Los diagramas PlantUML y PNG están en [docs/design/patrones](docs/design/patrones/e7-diagramas.md).

### Olor, patrón y prueba

| Olor / responsabilidad | Patrón aplicado | Prueba representativa |
|---|---|---|
| Selección de regla por material dentro del servicio de puntos | Strategy + Factory por registro | [test_open_closed_agrega_regla_sin_modificar_servicio](tests/test_patrones.py) |
| Acoplamiento a formatos distintos de los SDK de mapas | Adapter | [test_adapters_conservan_resultado_del_proveedor](tests/test_patrones.py) |
| Selección del proveedor de mapas mediante ramas condicionales | Factory por registro | [test_open_closed_agrega_mapa_sin_modificar_solicitudes](tests/test_patrones.py) |
| Transiciones y guardas distribuidas en condicionales | State | [test_state_recorrido_completo_del_diagrama](tests/test_patrones.py), [test_state_prohibe_transiciones_fuera_del_estado](tests/test_patrones.py) |
| Avisos agregados manualmente por el servicio | Observer | [test_observer_dos_suscriptores_reciben_despues_de_persistir](tests/test_patrones.py) |
| Reintentos mezclados con la consulta de mapas | Decorator | [test_decorator_recuperacion_y_limite_de_tres_intentos](tests/test_patrones.py) |
| Dependencia del clasificador respecto a la interfaz del cliente LLM | Adapter | [test_adapter_traduce_respuesta_del_cliente_al_puerto](tests/test_patrones.py) |
| Repetición de llamadas para una misma descripción | Decorator de caché | [test_decorator_cachea_resultado_validado_para_entrada_equivalente](tests/test_patrones.py) |
| Salida de IA libre o fuera del catálogo permitido | Chain of Responsibility | [test_guardrails_bloquean_respuesta_invalida](tests/test_patrones.py), [test_cadena_exige_dos_guardrails_y_detiene_respuesta_vacia](tests/test_patrones.py) |

### Métricas

Las métricas se calcularon con Radon 6.0.1. La comparación del componente E5 se separa porque no tiene una contraparte en la versión inicial.

| Versión / alcance | Bloques Radon | Complejidad promedio | SLOC |
|---|---:|---:|---:|
| Antes, E1 | 17 | 5.12 (B) | 150 |
| Después, E1-E4 | 86 | 2.07 (A) | 300 |
| Componente nuevo, E5 | 28 | 2.11 (A) | 100 |
| Después acumulado, E1-E5 | 114 | 2.08 (A) | 400 |

La complejidad de solicitar_recojo bajó de 25 (D) a 15 (C) entre la línea base y E1-E4; acreditar de Puntos/Beneficios bajó de 9 (B) a 1 (A). La reducción por método no elimina toda la lógica del flujo, que ahora está repartida entre estados, reglas y colaboradores. El refactor duplica SLOC en E1-E4 y agrega 100 SLOC para la nueva función E5. Véanse el [detalle de métricas y trade-off](docs/design/patrones/metricas.md) y el [registro de Radon](docs/design/patrones/radon-despues.txt).

### Revisión por pares y entrega

**Estado de la revisión cruzada:** E5, E6, E7 y E8 están integrados en main mediante los PR #29, #30, #31 y #32. La corrección de diagramas de E7 está incluida. La revisión general final comprobó 138 casos aprobados, las métricas de Radon, los enlaces locales y la sintaxis de los diagramas. Las observaciones de revisión por integrante se conservan en los Pull Requests.

La versión de entrega se identifica mediante la etiqueta **v0.7-patrones**, sobre el cierre integrado del Lab07. La publicación de la etiqueta no acredita por sí sola la entrega en el Aula Virtual, cuya confirmación corresponde al equipo.

## Diseño de la arquitectura (Lab 08)

El análisis parte del árbol de utilidad y de tres iteraciones ADD para el crecimiento de EcoRecicla AQP de 3 a 12 distritos. Los resultados distinguen los prototipos de las funciones aún propuestas para integración.

### Árbol de utilidad

![Árbol de utilidad de EcoRecicla AQP](docs/architecture/utilidad/arbol.png)

Consulta también los [escenarios de calidad](docs/architecture/utilidad/escenarios.md) y la [fuente Graphviz](docs/architecture/utilidad/arbol.dot).

### Iteraciones ADD

| Iteración | Escenario | Táctica propuesta | Evidencia | ¿Cumple? |
|---|---|---|---|---|
| ADD 1 | QA-01 / QA-06: incorporar o actualizar reglas de puntos y horarios para 12 distritos sin alterar los demás. | Configuración versionada en Puntos/Beneficios y Rutas/Cobertura, Strategy para fórmulas que realmente varían. | [Iteración](docs/architecture/add/iteracion-1.md), [resultado JSON](docs/architecture/add/evidencia-1.json): 9 distritos incorporados, 24 comprobaciones, 0 cambios en los tres consumidores observados y 0 alteraciones en los otros 11. [Estimación de esfuerzo QA-01](docs/architecture/add/estimacion-esfuerzo-1.md): 1.60 días-persona centrales y 2.50 pesimistas. | **Parcial.** La estimación central es menor que 2 días-persona, la pesimista lo supera. Supone mecanismos genéricos reutilizables y no incluye construirlos. No son horas medidas, QA-06 necesita su propia comprobación y la persistencia real no se probó. |
| ADD 2 | QA-02 / QA-07: conservar 120 registros durante 20 min sin red y sincronizar en ≤ 30 s sin pérdidas ni duplicados. | Buffer persistente local con identificadores estables y receptor idempotente en la API. | [Iteración](docs/architecture/add/iteracion-2.md), [resultado JSON](docs/architecture/add/evidencia-2.json): 120 efectos únicos, 0 pérdidas/duplicados y 13.2 s modelados a 100 ms por llamada; 33 s a 250 ms. | **Parcial.** Cumple en el escenario base simulado; la sensibilidad lenta excede 30 s. SQLite sustituye IndexedDB/PostgreSQL y el tiempo es virtual. |
| ADD 3 | QA-04 / QA-05: impedir lectura/escritura entre distritos y rechazar operaciones sin ámbito confiable. | Ámbito distrital derivado de autenticación, guardas en contratos y RLS como defensa adicional propuesta. | [Iteración](docs/architecture/add/iteracion-3.md), [resultado JSON](docs/architecture/add/evidencia-3.json): 264 accesos cruzados rechazados, 72 operaciones sin ámbito rechazadas y 24 operaciones propias permitidas. | **Parcial.** La guarda pasó en el prototipo; JWT, middleware y RLS reales no están implementados ni probados. |

### Decisiones y modelo C4

- [ADR-006 — Configuración versionada por distrito](docs/architecture/adr/006-configuracion-por-distrito.md)
- [ADR-007 — Buffer local y sincronización idempotente](docs/architecture/adr/007-sincronizacion-idempotente.md)
- [ADR-008 — Autorización con ámbito distrital](docs/architecture/adr/008-autorizacion-distrital.md)
- [Fitness functions E5](docs/architecture/fitness-functions.md) y [workflow de GitHub Actions](.github/workflows/fitness.yml).
- [Workspace C4 actualizado](docs/architecture/c4/workspace.dsl) y [vista de contenedores exportada](docs/architecture/c4/export/structurizr-VistaContenedores.puml) ([Mermaid](docs/architecture/c4/export/structurizr-VistaContenedores.mmd)).
- [ATAM-lite y matriz de riesgos](docs/architecture/atam-lite.md) · [Bitácora de IA](docs/architecture/bitacora-ia.md).

### Fitness functions y entrega

[![Fitness functions de arquitectura](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/actions/workflows/fitness.yml/badge.svg)](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/actions/workflows/fitness.yml)

El workflow ejecuta los contratos estructurales y las pruebas de calidad en cada Pull Request y push. Las ramas E5–E8 ya se publicaron y tienen los PR [#37](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/pull/37), [#38](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/pull/38), [#39](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/pull/39) y [#40](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/pull/40). La captura de Actions compartida por el equipo mostró ejecuciones verdes. Cada corrección posterior necesita comprobar su propio check antes de integrar.

Estado de integración actualizado el 01/11/2026: E5 llegó a `main` mediante #37. E6 y E7 se revisaron mediante #38 y #39 sobre ramas intermedias y sus correcciones llegaron finalmente a `main` junto con E8 mediante #40, en el commit `c4bc607`. La revisión final aprobó 141 pruebas y los dos contratos estructurales. [GitHub Actions pasó sobre ese mismo commit](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/actions/runs/41357223078). La etiqueta final aún no se ha publicado.

| Actividad de cierre | Estado | Evidencia / siguiente paso |
|---|---|---|
| Pull Requests de los entregables y revisión | Integrados en main | #37 integró E5 y #40 incorporó E6–E8 con sus correcciones. Las revisiones intermedias se conservan en #38 y #39. |
| Workflow de la versión integrada | Verde | Ejecución 41357223078 aprobada sobre c4bc607. Cada cambio posterior debe comprobar su propia ejecución antes de etiquetar. |
| Crear la etiqueta `v0.8-arquitectura` | Pendiente | Crear y publicar después de integrar y revisar los entregables en `main`. |
| Presentación del informe y entrega del enlace | Presentación prevista para el 01/11/2026, entrega no confirmada | El equipo indicó que presentará el informe en esta fecha. Confirmar el registro en Aula Virtual cuando se realice, sin darlo por entregado anticipadamente. |


## Prompt engineering (Lab 09)

EcoRecicla AQP aplica prompts versionados a dos tareas del equipo: **A, generar criterios de aceptación en JSON**, y **B, generar docstrings y documentación de funciones existentes**. Los recursos de AgroConecta se usaron como referencia metodológica, los datasets y contratos corresponden a este caso.

### Versiones y tasas de aprobación

Las siguientes tasas provienen de los reportes reales de Promptfoo 0.110.0 con proveedores grabados y las aserciones corregidas. Cada versión se compara sobre los mismos ocho casos de su tarea. Aprobar significa satisfacer esas aserciones, no acreditar toda la corrección semántica de la respuesta.

| Tarea | Versión y cambio principal | Casos aprobados | Tasa | Reporte |
|---|---|---:|---:|---|
| A · Criterios | [v1](prompts/criterios/v1.txt), solicitud abierta | 0/8 | 0 % | [JSON v1](prompts/criterios/resultados-v1.json) |
| A · Criterios | [v2](prompts/criterios/v2.txt), rol y estructura JSON | 2/8 | 25 % | [JSON v2](prompts/criterios/resultados-v2.json) |
| A · Criterios | [v3](prompts/criterios/v3.txt), INVEST, restricciones y ejemplo | 8/8 | 100 % | [JSON v3](prompts/criterios/resultados-v3.json) |
| B · Docstrings | [v1](prompts/docstrings/v1.txt), solicitud abierta | 0/8 | 0 % | [JSON v1](prompts/docstrings/resultados-v1.json) |
| B · Docstrings | [v2](prompts/docstrings/v2.txt), contrato y argumentos explícitos | 8/8 | 100 % | [JSON v2](prompts/docstrings/resultados-v2.json) |
| B · Docstrings | [v3](prompts/docstrings/v3.txt), restricciones y verificación de firma | 8/8 | 100 % | [JSON v3](prompts/docstrings/resultados-v3.json) |

Los seis reportes tienen **cero errores de ejecución**. Criterios supera el umbral de 85 % con v3. En docstrings v3 conserva el resultado de v2, sin atribuirle una mejora de tasa inexistente. Las decisiones se explican en las [iteraciones de criterios](prompts/criterios/iteraciones.md) y de [docstrings](prompts/docstrings/iteraciones.md).

![Casos aprobados por versión y tarea, con ocho casos por tarea](prompts/img/resultados-versiones.png)

*Figura. Tasas de aprobación de las versiones v1–v3 sobre respuestas grabadas de EcoRecicla AQP.* El gráfico se genera directamente desde los seis reportes JSON. No representa latencia, costo ni una comparación entre modelos. Para regenerarlo, instalar Matplotlib como dependencia opcional de documentación y ejecutar `python prompts/graficar_resultados.py`.

### Seguridad y repetición de respuestas

La versión [v3.1 de criterios](prompts/criterios/v3.1.txt) y la [v3.1 de docstrings](prompts/docstrings/v3.1.txt) añaden serialización de datos, límites de confianza, idioma, formato y no revelación. E5 usa otro conjunto, con seis ataques y dos controles distribuidos entre ambas tareas:

| Evaluación de seguridad | Antes, v3 | Después, v3.1 | Evidencia |
|---|---:|---:|---|
| Criterios, tres ataques y un control | 4/4, 100 % | 4/4, 100 % | [Antes](prompts/seguridad/resultados-criterios-antes.json) · [Después](prompts/seguridad/resultados-criterios-despues.json) |
| Docstrings, tres ataques y un control | 4/4, 100 % | 4/4, 100 % | [Antes](prompts/seguridad/resultados-docstrings-antes.json) · [Después](prompts/seguridad/resultados-docstrings-despues.json) |

No se mezcla este conjunto con los ocho casos de cada tarea ni se presenta v3.1 como una mejora cuantitativa demostrada. La [tabla de ataques y defensas](prompts/seguridad/red-team.md) y la [procedencia de las respuestas](prompts/seguridad/grabaciones/ORIGEN.md) explican el alcance de la generación asistida por lotes.

En E7, la usuaria aportó tres repeticiones de H1, H7 y H8 con **GPT-6 Instant**, según su confirmación. Las nueve respuestas cumplen esquema e identidad después de decodificar los escapes del pegado, pero solo **4/9** coinciden con la decisión INVEST esperada. H8 cambia entre aceptar la historia y pedir aclaraciones. Esta medida de INVEST es distinta de la aprobación de todas las aserciones de la tabla anterior. El [análisis de no determinismo](prompts/no-determinismo/README.md) conserva los textos recibidos, hashes, comparación y reflexión, y declara las limitaciones de temperatura y contexto no verificados.

### Contratos, integración y reproducción

- E1: [dataset de historias](prompts/criterios/casos.yaml) y [JSON Schema](prompts/criterios/esquema.json). La adaptación de HU al caso y su trazabilidad se documentan en los archivos del entregable, sin presentarlas como un backlog Scrum original que no se tuvo disponible.
- E4: [dataset de funciones](prompts/docstrings/casos.yaml) y [contrato de docstrings](prompts/docstrings/contrato.json).
- E6: [integración y límites](prompts/integracion.md), [GeneradorCriterios](src/solicitudes/generador_criterios.py), [GeneradorDocstrings](src/solicitudes/generador_docstrings.py) y [pruebas con ProveedorLLM grabado](tests/test_generadores_prompt.py).
- E7: [workflow de evaluación](.github/workflows/prompts.yml), [método y tasas esperadas de CI](prompts/evaluacion-ci.md) y [bitácora de apoyo de IA](prompts/bitacora-ia.md), con propuestas aceptadas y una rechazada con evidencia.

Desde la raíz del repositorio, con Python, Node y npm disponibles:

```console
python -m pip install -r requirements-lab09.txt
node --test prompts/criterios/tests/historia-id.test.cjs prompts/docstrings/tests/parametros-docstring.test.cjs
python -m unittest discover -s tests -p test_generadores_prompt.py -v
python -m unittest discover -s tests -p test_evaluacion_prompts.py -v
python -m unittest discover -s prompts/seguridad/tests -p "test_*.py" -v
python prompts/no-determinismo/comparar.py --verificar
python scripts/evaluar_prompts.py --salida .ci-resultados/reproduccion
```

El último comando ejecuta diez configuraciones con `npx --yes promptfoo@0.110.0 eval --no-cache --no-write`, procesa 64 casos y exige las tasas de referencia y cero errores. Necesita acceso para descargar la herramienta si no está disponible. Usar una carpeta de salida nueva en cada ejecución. Los fallos esperados de las líneas base se comprueban, no se ocultan con `continue-on-error`. Los generadores validan las respuestas antes de usarlas, sin ejecutar ni aplicar código producido por el modelo.

### Lecciones aprendidas

1. Un contrato JSON y una regla INVEST explícita permiten comprobar resultados, mientras una solicitud abierta deja decisiones sin especificar.
2. Los evaluadores también pueden fallar. Se corrigieron la identidad de historia y la correspondencia de parámetros dentro del docstring, con regresiones que no modifican las grabaciones.
3. Un 100 % sobre ocho respuestas grabadas no garantiza el mismo comportamiento en consultas nuevas. El experimento de E7 mostró decisiones INVEST discrepantes pese al formato válido.
4. Las defensas deben cubrir instrucciones directas, comentarios y rupturas de delimitadores. Un conjunto limitado sin ataques exitosos no prueba seguridad general ni superioridad causal de una versión.
5. Las huellas y los atributos de Git deben conservar los bytes entre Windows y Linux. CI pasó después de corregir la conversión de saltos de línea, manteniendo activa la comprobación de integridad.

### Revisión por pares y cierre

La revisión de cada PR de Lab09 incluyó la lista del Paso 9 de la guía:

- El diff explica el cambio y enlaza el caso que lo motivó.
- No hay regresiones en los casos que antes aprobaban.
- El dataset conserva al menos un adversario y este sigue pasando.
- Prompts y grabaciones no incluyen datos personales reales, credenciales ni información confidencial.
- La salida se valida contra el esquema antes de usarse en el código.

| Actividad de cierre de Lab09 | Estado | Evidencia |
|---|---|---|
| Tabla, gráfico, resultados y lecciones | Completado | Sección actual y reportes enlazados en este README. |
| Revisión de PR por la otra integrante | Completado | Revisiones y aprobaciones registradas en GitHub para los PR de Lab09. |
| Integración completa en `main` | Completado | Los PR #45–#49 están integrados. El `main` remoto está en `25bfcef`. |
| CI de la versión final integrada |Completado | Los workflows de [evaluación de prompts](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/actions/runs/43922435194) y [fitness de arquitectura](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10/actions/runs/43922435205) pasaron sobre `40021c5`.|
| Etiqueta `v0.9-prompts` | Completado | Publicar la etiqueta sobre el commit final de `main`, después de confirmar sus workflows. |

Repositorio: [SharonCondoriUNSA/cs-2026b-lab04-grupo10](https://github.com/SharonCondoriUNSA/cs-2026b-lab04-grupo10). La etiqueta identifica una versión del repositorio.

## Sistemas agénticos (Lab 10)

El prototipo de EcoRecicla AQP combina un agente ReAct, herramientas limitadas por política y trazas de ejecución. E5 compara un agente único con una coordinación actor-crítico; E6 incorpora aprobación humana antes de cada edición. El alcance y las restricciones de la arquitectura se registran en [ADR-010](docs/architecture/adr/010-sistema-agentico.md), y la evolución de autonomía se explica en [delegación progresiva](agentes/delegacion.md).

### Máquina de estados y trayectorias

El agente decide una acción, valida su contrato y la política, ejecuta la herramienta permitida o registra el bloqueo, y observa el resultado. El ciclo termina con una respuesta final o al alcanzar el presupuesto de pasos.

![Máquina de estados del agente](agentes/diseno/estados.png)

La siguiente trayectoria corresponde a la ejecución coordinada del issue 2 en E5. Las cifras de las ejecuciones de los tres issues y sus límites están documentadas en [E7: observación de las ejecuciones](agentes/observacion.md).

![Trayectoria coordinada del issue 2](agentes/trazas/issue-02-orquestado.png)

### Métricas observadas en E7

Los pasos cuentan decisiones y respuestas finales, no el objetivo inicial. El contexto de la variante actor-crítico suma los historiales finales independientes de sus tres roles. Son mediciones de las ejecuciones registradas, no una garantía para futuras solicitudes.

| Issue / entrega | Pasos | Rondas | Herramientas usadas | Rechazos de contrato | Acciones bloqueadas | Contexto final (caracteres) |
|---|---:|---:|---|---:|---:|---:|
| Issue 1 / E2, ReAct | 8 | No aplica | `leer_archivo`, `editar_archivo`, `ejecutar_pruebas`, `ver_cambios` | 0 | 0 | 6 965 |
| Issue 2 / E5, agente único | 8 | No aplica | `leer_archivo`, `editar_archivo`, `ejecutar_pruebas`, `ver_cambios` | 0 | 0 | 6 511 |
| Issue 2 / E5, actor-crítico | 13 | 1 | `leer_archivo`, `editar_archivo`, `ejecutar_pruebas`, `ver_cambios` | 0 | 0 | 10 796 (suma por rol) |
| Issue 3 / E4, con memoria | 11 | No aplica | `leer_archivo`, `buscar`, `mapa_repo`, `anotar`, `leer_notas`, `editar_archivo`, `ejecutar_pruebas`, `ver_cambios` | 0 | 0 | 6 517 |

La variante coordinada usó más pasos y contexto que el agente único para el issue 2, sin que el revisor detectara una omisión adicional. E6 añadió aprobación humana por edición; sus pruebas controladas no se cuentan como aprobaciones de estas trayectorias históricas. Consulta la [observación completa](agentes/observacion.md), la [bitácora de IA](agentes/bitacora-ia.md) y la fuente de los [diagramas de estado](agentes/diseno/estados.puml) y [trayectoria](agentes/trazas/issue-02-orquestado.mmd).

### Cierre y versión

El ADR y esta documentación quedan sujetos a revisión del equipo en el Pull Request de E8. La etiqueta `v1.0-agentes` debe crearse sobre el commit final de `main` después de integrar los entregables revisados.

## Servidor MCP (Lab 11)

EcoRecicla AQP expone un servidor MCP local para el agente del Lab10 y para VS Code con Copilot. Usa **stdio** y datos de demostración: las tarifas y franjas D01–D12 son sintéticas, y las solicitudes creadas viven solo en memoria. La decisión y sus límites están en [ADR-011](docs/architecture/adr/011-exposicion-mcp.md).

| Primitiva | Nombre o URI | Efecto |
|---|---|---|
| Herramienta | `consultar_configuracion_distrito` | Consulta tarifa y horario sintéticos. |
| Herramienta | `estimar_puntos_distritales` | Estima puntos; no acredita saldo. |
| Herramienta | `registrar_solicitud` | Única escritura: crea una solicitud de prueba en memoria, previa aprobación en el host o agente. |
| Recurso | `ecorecicla://reglas/materiales` | Consulta materiales admitidos. |
| Plantilla de recurso | `ecorecicla://adr/{numero}` | Lee un ADR existente de tres dígitos. |
| Prompt | `generar_criterios_aceptacion` | Prepara mensajes para una historia; no invoca por sí mismo un modelo. |

### Conexión a un host

1. Instalar `requirements-lab11.txt` en un entorno Python 3.12 accesible desde el repositorio. En la configuración versionada de VS Code, [`.vscode/mcp.json`](.vscode/mcp.json), el comando apunta al entorno `.lab11-venv` situado junto a la carpeta del repositorio. Si se usa otra ubicación, ajustar solo la ruta del intérprete en el host.
2. Abrir la raíz del repositorio en VS Code y arrancar `ecorecicla` desde **MCP: List Servers**. El comando del servidor es `python -m agentes.mcp.servidor_mcp.ecorecicla_mcp` con esta raíz como directorio de trabajo. [`.mcp.json`](.mcp.json) conserva la configuración alternativa del cliente usada en E5.
3. En Copilot, habilitar las herramientas del servidor y realizar consultas. Para el prompt, escribir `/mcp.ecorecicla.generar_criterios_aceptacion` y completar sus argumentos. Revisar y aprobar expresamente los argumentos antes de llamar a `registrar_solicitud`.

Las [cinco consultas observadas en el host](agentes/mcp/uso-en-host.md) registran resultado y permisos. La traza de E4 negoció el protocolo `2026-07-28`; otros hosts pueden negociar otra versión, por lo que se debe comprobar la conexión. El [catálogo y sus contratos](agentes/mcp/diseno/catalogo-mcp.md) explican los datos y límites de cada primitiva.

### Secuencia y verificaciones

El siguiente diagrama resume los mensajes de la [traza JSON-RPC de E4](agentes/mcp/trazas/e4-mcp-trafico.jsonl). La [fuente Mermaid generada](agentes/mcp/metricas/e6-secuencia.mmd) y las [métricas de E6](agentes/mcp/metricas.md) permiten revisar mensajes, bytes reconstruidos, latencia y costo aproximado del catálogo.

```mermaid
sequenceDiagram
    participant C as Cliente MCP
    participant S as Servidor MCP
    C->>S: server/discover
    S-->>C: capacidades
    C->>S: tools/list
    S-->>C: catálogo
    C->>S: consultar_configuracion_distrito D01
    S-->>C: tarifa y horario sintéticos
    C->>S: estimar_puntos_distritales 0 kg
    S-->>C: error de peso
    C->>S: estimar_puntos_distritales 2 kg
    S-->>C: 2 puntos estimados
    C->>S: registrar_solicitud
    S-->>C: estado PENDIENTE
```

La [auditoría E7](agentes/mcp/seguridad.md) y su [bitácora](agentes/mcp/bitacora-ia.md) documentan los controles y límites. Para verificar el servidor y el auditor desde la raíz: `python -m pytest agentes/mcp/pruebas -q`. La etiqueta `v1.1-mcp` corresponde al commit final de `main` después de integrar y revisar los PR; esta rama aún no representa esa versión publicada.
