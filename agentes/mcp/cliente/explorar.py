"""Explora las primitivas MCP y ejecuta ejemplos locales de EcoRecicla.

Ejecutar desde la raíz: python -m agentes.mcp.cliente.explorar
"""
from __future__ import annotations

import anyio
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="backslashreplace")


async def imprimir_catalogo(cliente) -> None:
    """Muestra nombres, descripciones breves y esquema publicado por el servidor."""
    herramientas = await cliente.list_tools()
    print("HERRAMIENTAS")
    for herramienta in herramientas.tools:
        anotaciones = herramienta.annotations
        escritura = not bool(anotaciones and anotaciones.read_only_hint)
        print(f"- {herramienta.name} | escribe={escritura}")
        print(f"  {herramienta.description.strip()}")
        print(f"  entrada={herramienta.input_schema}")
        print(f"  salida={herramienta.output_schema}")


async def main() -> None:
    parametros = StdioServerParameters(
        command=sys.executable,
        args=["-m", "agentes.mcp.servidor_mcp.ecorecicla_mcp"],
        cwd=ROOT,
    )
    async with Client(parametros) as cliente:
        await imprimir_catalogo(cliente)

        recursos = await cliente.list_resources()
        plantillas = await cliente.list_resource_templates()
        prompts = await cliente.list_prompts()
        print("\nRECURSOS:", [recurso.uri for recurso in recursos.resources])
        print("PLANTILLAS:", [plantilla.uri_template for plantilla in plantillas.resource_templates])
        print("PROMPTS:", [prompt.name for prompt in prompts.prompts])

        reglas = await cliente.read_resource("ecorecicla://reglas/materiales")
        print("\nREGLAS DE MATERIALES:", reglas.contents[0].text[:240])

        consulta = await cliente.call_tool(
            "consultar_configuracion_distrito", {"codigo_distrito": "D01"}
        )
        print("\nCONSULTA DE CONFIGURACIÓN D01")
        print(consulta.structured_content or [contenido.text for contenido in consulta.content])

        estimacion = await cliente.call_tool(
            "estimar_puntos_distritales",
            {"codigo_distrito": "D01", "material": "PLASTICO", "peso_estimado_kg": 2.5},
        )
        print("\nESTIMACIÓN SINTÉTICA")
        print(estimacion.structured_content or [contenido.text for contenido in estimacion.content])

        solicitud = await cliente.call_tool(
            "registrar_solicitud",
            {
                "codigo_distrito": "D01",
                "latitud": -16.3988,
                "longitud": -71.5369,
                "detalles": [{"material": "PAPEL", "peso_estimado_kg": 1.25}],
                "proveedor": "MAPA",
            },
        )
        print("\nSOLICITUD DE DEMOSTRACIÓN CREADA EN MEMORIA")
        print(solicitud.structured_content or [contenido.text for contenido in solicitud.content])

        prompt = await cliente.get_prompt(
            "generar_criterios_aceptacion",
            {
                "historia_id": "DEMO-01",
                "historia": "Como vecino, quiero registrar una solicitud de recojo para coordinar la recolección.",
            },
        )
        print("\nPROMPT LAB09 RENDERIZADO (sin llamada a modelo)")
        texto_prompt = prompt.messages[-1].content.text
        esquema_embebido = prompt.messages[0].content.resource.text
        print(f"Esquema adjunto: {len(esquema_embebido)} caracteres")
        print(f"Recibido: {len(texto_prompt)} caracteres; inicia con {texto_prompt[:160]!r}")

        adr = await cliente.read_resource("ecorecicla://adr/010")
        print("\nRECURSO ADR-010")
        texto_adr = adr.contents[0].text
        print(f"Recibido: {len(texto_adr)} caracteres; inicia con {texto_adr.splitlines()[0]!r}")

        error = await cliente.call_tool(
            "consultar_configuracion_distrito", {"codigo_distrito": "D99"}
        )
        print("\nERROR ACCIONABLE DE ENTRADA")
        print("is_error:", error.is_error)
        print("mensaje:", [contenido.text for contenido in error.content])

        error_material = await cliente.call_tool(
            "estimar_puntos_distritales",
            {"codigo_distrito": "D01", "material": "VIDRIO", "peso_estimado_kg": 1.0},
        )
        print("\nERROR DE MATERIAL NO ADMITIDO")
        print("is_error:", error_material.is_error)
        print("mensaje:", [contenido.text for contenido in error_material.content])


if __name__ == "__main__":
    anyio.run(main)
