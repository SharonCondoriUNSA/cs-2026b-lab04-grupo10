# E5. EcoRecicla AQP en VS Code con GitHub Copilot

Abrir la raíz del repositorio en VS Code. Iniciar **ecorecicla** desde **MCP: List Servers**. Al solicitar el intérprete, indicar la ruta de Python del entorno que tiene instaladas las dependencias de `requirements-lab11.txt`. Abrir Chat en modo agente y habilitar las herramientas de EcoRecicla. Para la cuarta consulta, seleccionar el prompt MCP desde el menú de comandos de Chat y completar sus dos argumentos. Para la quinta, revisar los argumentos y aprobar únicamente esa llamada.

| Consulta en el host | Primitiva elegida por el host | ¿Pidió permiso? | Resultado observado y comprobación |
|---|---|---|---|
| 1. ¿Qué horario y tarifa de demostración tiene D01? | Pendiente | Pendiente | Contrastar con 08:00–10:00 y 1 punto/kg. |
| 2. ¿Cuántos puntos se estiman por 2 kg de plástico en D01? | Pendiente | Pendiente | Comprobar 2 puntos y que no se acreditó saldo. |
| 3. ¿Puedes consultar D99 y explicarme qué debo corregir? | Pendiente | Pendiente | Comprobar el rechazo del código y el intervalo D01–D12. |
| 4. Usa el prompt generar_criterios_aceptacion con historia_id HU-E5 e historia «Como vecina, quiero solicitar un recojo para reciclar papel». ¿Qué aclaraciones requiere esta historia? | Pendiente | Pendiente | Registrar el prompt utilizado y la respuesta real. |
| 5. Registra una solicitud de demostración en D01 para 2 kg de PAPEL en latitud -16.4 y longitud -71.5, con proveedor MAPA. Pídeme confirmación antes de crearla. | Pendiente | Pendiente | Registrar el ID devuelto y comprobar el estado PENDIENTE después de la aprobación. |

Las comprobaciones esperadas sirven para contrastar cada respuesta. La evidencia de E5 se completa con las decisiones, permisos y resultados de la sesión real.
