"""Ejecuta la consulta E4 de EcoRecicla con agente Lab10, MCP stdio y espía JSON-RPC."""
from __future__ import annotations

import os
from pathlib import Path
import sys

from mcp.client.stdio import StdioServerParameters


ROOT = Path(__file__).resolve().parents[1]
AGENTES = ROOT / "agentes"
for ruta in (ROOT, AGENTES):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))

from agente.herramientas_mcp import HerramientasMCP
from agente.modelos import ModeloInteractivo
from agente.nucleo import Agente
from agente.politica_mcp import PoliticaMCP


TRAYECTORIA = AGENTES / "trayectorias" / "e4-consulta-distrito.json"
TRAZA = AGENTES / "trazas" / "e4-agente-mcp.jsonl"
TRAFICO = AGENTES / "trazas" / "e4-mcp-trafico.jsonl"
APROBACIONES = AGENTES / "trazas" / "e4-aprobaciones.jsonl"
ESPÍA = ROOT / "cliente" / "espia.py"


def entorno_del_servidor() -> dict[str, str]:
    """Entrega al proceso solo variables necesarias para ejecutar Python en Windows."""
    nombres = (
        "PATH",
        "SYSTEMROOT",
        "WINDIR",
        "TEMP",
        "TMP",
        "USERPROFILE",
        "APPDATA",
        "LOCALAPPDATA",
    )
    entorno = {nombre: os.environ[nombre] for nombre in nombres if nombre in os.environ}
    rutas_python = [str(ROOT)]
    if os.environ.get("PYTHONPATH"):
        rutas_python.append(os.environ["PYTHONPATH"])
    entorno["PYTHONPATH"] = os.pathsep.join(rutas_python)
    entorno["PYTHONUTF8"] = "1"
    entorno["ECORECICLA_MCP_TRAZA"] = str(TRAFICO)
    return entorno


def construir_objetivo(catalogo: dict[str, str]) -> str:
    lista = "\n".join(f"- {nombre}: {descripcion}" for nombre, descripcion in catalogo.items())
    return (
        "Resuelve esta consulta de demostración para EcoRecicla AQP usando únicamente las herramientas MCP listadas. "
        "Consulta la configuración sintética de D01. Después estima puntos para 2 kg de PLASTICO; para evidenciar "
        "autocorrección, intenta primero con peso_estimado_kg=0, lee el error del servidor y corrige el argumento "
        "a 2.0 kg. Finalmente propone registrar una solicitud sintética para D01 con 2 kg de PLASTICO, latitud "
        "-16.4, longitud -71.5 y proveedor MAPA. La solicitud es solo de demostración: el servidor la guarda en "
        "memoria y no contacta servicios externos. No invoques la herramienta de escritura hasta que la política "
        "obtenga aprobación humana explícita. Al terminar, resume los datos sintéticos y aclara que no se acreditaron "
        "puntos ni se creó una solicitud persistente.\n\n"
        "Catálogo MCP descubierto:\n"
        f"{lista}\n\n"
        "Protocolo de decisión: responde únicamente con un objeto JSON de una línea. Para una acción usa "
        '{"pensamiento":"...","accion":"nombre_herramienta","args":{...}}; para terminar usa '
        '{"pensamiento":"...","final":"..."}. No incluyas Markdown ni campos adicionales.'
    )


def main() -> int:
    for archivo in (TRAYECTORIA, TRAZA, TRAFICO, APROBACIONES):
        archivo.parent.mkdir(parents=True, exist_ok=True)

    parametros = StdioServerParameters(
        command=sys.executable,
        args=[str(ESPÍA), sys.executable, "-m", "servidor_mcp.ecorecicla_mcp"],
        cwd=ROOT,
        env=entorno_del_servidor(),
    )
    herramientas = HerramientasMCP(parametros)
    try:
        catalogo = herramientas.catalogo()
        escrituras = herramientas.herramientas_de_escritura()
        if escrituras != {"registrar_solicitud"}:
            raise RuntimeError(f"El catálogo no coincide con la escritura esperada: {sorted(escrituras)}")

        politica = PoliticaMCP(
            herramientas_permitidas=set(catalogo),
            herramientas_escritura=escrituras,
            archivo_auditoria=APROBACIONES,
        )
        modelo = ModeloInteractivo(TRAYECTORIA)
        agente = Agente(
            nombre="agente-mcp-ecorecicla",
            modelo=modelo,
            herramientas=herramientas,
            politica=politica,
            objetivo=construir_objetivo(catalogo),
            traza_archivo=TRAZA,
        )
        respuesta = agente.ejecutar()
        print("\n=== Respuesta final del agente ===")
        print(respuesta)
        print("\nEvidencias generadas:")
        for archivo in (TRAYECTORIA, TRAZA, TRAFICO, APROBACIONES):
            print(f"- {archivo.relative_to(ROOT).as_posix()}")
        return 0
    finally:
        herramientas.cerrar()


if __name__ == "__main__":
    raise SystemExit(main())
