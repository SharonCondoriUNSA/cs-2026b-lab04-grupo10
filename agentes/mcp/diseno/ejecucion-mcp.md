# Ejecución local del servidor MCP — Lab 11

Este documento complementa E2 con los pasos para instalar la dependencia y explorar el servidor. No configura un host real ni realiza llamadas a una IA.

## Requisitos e instalación

- Python 3.11 o superior.
- Instalar el SDK oficial MCP Python 2.x en el entorno virtual elegido:

```powershell
python -m pip install -r requirements-lab11.txt
```

## Explorar con el cliente adaptado

Desde la raíz del repositorio, ejecutar:

```powershell
python -m agentes.mcp.cliente.explorar
```

El cliente inicia `agentes.mcp.servidor_mcp.ecorecicla_mcp` como subproceso con transporte stdio. Lista herramientas, recursos, plantilla ADR y prompt; consulta D01, calcula una estimación, crea una solicitud de demostración en memoria, obtiene el prompt de Lab09 junto con su esquema JSON, lee el ADR-010 y muestra errores de entrada accionables.

Los valores de distritos, horarios y tarifas son sintéticos. La solicitud, el repositorio y los adaptadores existen solo durante el proceso y no hacen llamadas de red. El prompt se devuelve renderizado; no se invoca ningún modelo.

## Inspector

La guía solicita las capturas comentadas de MCP Inspector en E3, no en E2. Al llegar a E3, se documentarán ahí las capturas del catálogo, la llamada exitosa y la llamada con error.
