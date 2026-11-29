"""Ejecuta la consulta E4 de EcoRecicla con agente Lab10, MCP stdio y espía JSON-RPC."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys
import tempfile

from mcp.client.stdio import StdioServerParameters


MCP_DIR = Path(__file__).resolve().parent
ROOT = MCP_DIR.parents[1]
AGENTES = ROOT / "agentes"
for ruta in (ROOT, AGENTES):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))

from agentes.mcp.agente.herramientas_mcp import HerramientasMCP
from agente.modelos import ModeloInteractivo
from agente.nucleo import Agente
from agentes.mcp.agente.politica_mcp import PoliticaMCP


ESPIA = MCP_DIR / "cliente" / "espia.py"


def entorno_del_servidor(trafico: Path) -> dict[str, str]:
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
    entorno["ECORECICLA_MCP_TRAZA"] = str(trafico)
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, help="Directorio nuevo para las evidencias de esta sesión.")
    opciones = parser.parse_args()
    if opciones.salida is None:
        salida = Path(tempfile.mkdtemp(prefix="ecorecicla-e4-"))
    else:
        salida = opciones.salida.resolve()
        try:
            salida.mkdir(parents=True, exist_ok=False)
        except FileExistsError:
            parser.error("El directorio de salida ya existe. Elige uno nuevo para esta sesión.")

    trayectoria = salida / "e4-consulta-distrito.json"
    traza = salida / "e4-agente-mcp.jsonl"
    trafico = salida / "e4-mcp-trafico.jsonl"
    aprobaciones = salida / "e4-aprobaciones.jsonl"
    print(f"Evidencias de esta sesión: {salida}")

    parametros = StdioServerParameters(
        command=sys.executable,
        args=[str(ESPIA), sys.executable, "-m", "agentes.mcp.servidor_mcp.ecorecicla_mcp"],
        cwd=ROOT,
        env=entorno_del_servidor(trafico),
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
            archivo_auditoria=aprobaciones,
        )
        modelo = ModeloInteractivo(trayectoria)
        agente = Agente(
            nombre="agente-mcp-ecorecicla",
            modelo=modelo,
            herramientas=herramientas,
            politica=politica,
            objetivo=construir_objetivo(catalogo),
            traza_archivo=traza,
        )
        respuesta = agente.ejecutar()
        print("\n=== Respuesta final del agente ===")
        print(respuesta)
        print("\nEvidencias generadas:")
        for archivo in (trayectoria, traza, trafico, aprobaciones):
            if archivo.is_file():
                print(f"- {archivo}")
        completadas = {
            evento["accion"] for evento in agente.eventos
            if evento["estado"] == "OBSERVANDO" and not evento["observacion"].startswith("ERROR")
        }
        requeridas = {"consultar_configuracion_distrito", "estimar_puntos_distritales", "registrar_solicitud"}
        if agente.eventos[-1]["estado"] != "FINALIZADO" or not requeridas <= completadas:
            print("Consulta incompleta. Revisa las observaciones y aprobaciones de esta sesión.")
            return 1
        return 0
    finally:
        herramientas.cerrar()


if __name__ == "__main__":
    raise SystemExit(main())
