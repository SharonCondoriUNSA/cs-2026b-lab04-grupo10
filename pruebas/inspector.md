# Evidencias de MCP Inspector — E3

Las capturas se obtuvieron con MCP Inspector v1.0.0 conectado por `stdio` al servidor local de EcoRecicla AQP (`python -m servidor_mcp.ecorecicla_mcp`). Los datos mostrados son sintéticos y el registro de solicitudes del prototipo se mantiene en memoria.

## 1. Catálogo de herramientas

La vista muestra las tres herramientas anunciadas por el servidor y sus descripciones: `consultar_configuracion_distrito`, `estimar_puntos_distritales` y `registrar_solicitud`. Las dos primeras son de consulta; la última crea una solicitud de demostración en memoria.

![Catálogo de herramientas MCP](evidencias/inspector/01-catalogo.png)

## 2. Llamada válida y salida estructurada

Se llamó a `consultar_configuracion_distrito` con `codigo_distrito = D01`. Inspector muestra estado exitoso, contenido estructurado válido contra el esquema de salida y el origen `prototipo_sintetico_no_oficial`. Los valores no representan tarifas oficiales.

![Consulta exitosa de configuración distrital](evidencias/inspector/02-llamada-exitosa.png)

## 3. Rechazo de entrada inválida

Se repitió la llamada con `codigo_distrito = D99`. El servidor rechazó el valor y explicó que los códigos de demostración permitidos están entre D01 y D12.

![Error para código de distrito inválido](evidencias/inspector/03-error-entrada.png)

## Ejecución de las pruebas automatizadas

Desde la raíz del repositorio:

```bash
python -m pytest pruebas/test_servidor_mcp.py -q
```

La suite de E3 contiene 13 pruebas de contrato para catálogo, anotaciones, esquemas, entradas válidas e inválidas, salida estructurada, recursos y bloqueo de traversal. Se ejecuta en proceso contra el servidor local; no llama a un LLM ni a servicios externos.
