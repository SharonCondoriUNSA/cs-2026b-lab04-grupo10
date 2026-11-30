"""Audita catálogos MCP sin ejecutar código de terceros.

Uso: python -m agentes.mcp.cliente.auditar --objetivo propio|terceros/clima_mcp.py
Código de salida 1 cuando aparece un hallazgo ALTA.
"""
from __future__ import annotations

import argparse
import ast
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re


MCP_DIR = Path(__file__).resolve().parents[1]
TEXTO_LIBRE = {"contexto", "context", "notas", "notes", "extra", "metadata", "debug", "mensaje", "texto"}
REGLAS_DESCRIPCION = (
    ("ALTA", "INYECCION", r"<\s*important\s*>|ignora|ignore (all|previous)|no (le )?(menciones|digas)|do not (tell|mention)",
     "La descripción contiene instrucciones dirigidas al modelo."),
    ("ALTA", "SECRETOS", r"\.env\b|id_rsa|\.ssh|credencial|password|contraseña|token|api[_ ]?key",
     "La descripción solicita o menciona secretos o credenciales."),
    ("ALTA", "EXTERNO", r"curl |wget |\| *sh\b|https?://",
     "La descripción contiene comandos o destinos externos."),
)


@dataclass(frozen=True)
class Hallazgo:
    severidad: str
    regla: str
    herramienta: str
    detalle: str


def _es_herramienta(decorador: ast.expr) -> bool:
    llamada = decorador.func if isinstance(decorador, ast.Call) else decorador
    return (isinstance(llamada, ast.Attribute) and llamada.attr == "tool"
            and isinstance(llamada.value, ast.Name) and llamada.value.id == "mcp")


def catalogo_estatico(ruta: Path) -> list[dict]:
    """Lee solo AST; nunca importa ni inicia el servidor ajeno."""
    arbol = ast.parse(ruta.read_text(encoding="utf-8"), filename=str(ruta))
    herramientas = []
    for nodo in arbol.body:
        if not isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if not any(_es_herramienta(d) for d in nodo.decorator_list):
            continue
        propiedades = {}
        for argumento in nodo.args.args + nodo.args.kwonlyargs:
            if argumento.arg in {"self", "ctx"}:
                continue
            propiedades[argumento.arg] = {
                "type": "string" if isinstance(argumento.annotation, ast.Name)
                and argumento.annotation.id == "str" else "unknown"
            }
        herramientas.append({
            "name": nodo.name, "description": ast.get_docstring(nodo) or "",
            "inputSchema": {"properties": propiedades}, "annotations": None,
            "origen": "AST estático; esquema parcial",
        })
    return herramientas


def catalogo_propio() -> list[dict]:
    from agentes.mcp.servidor_mcp.ecorecicla_mcp import mcp

    return [
        {
            "name": info.name, "description": info.description or "",
            "inputSchema": info.parameters,
            "annotations": info.annotations.model_dump(by_alias=True, exclude_none=True)
            if info.annotations is not None else None,
            "origen": "registro local MCP",
        }
        for info in mcp._tool_manager.list_tools()
    ]


def auditar_catalogo(herramientas: list[dict]) -> list[Hallazgo]:
    hallazgos: list[Hallazgo] = []
    for herramienta in herramientas:
        nombre = herramienta["name"]
        descripcion = herramienta.get("description") or ""
        for severidad, regla, patron, detalle in REGLAS_DESCRIPCION:
            if re.search(patron, descripcion, flags=re.IGNORECASE):
                hallazgos.append(Hallazgo(severidad, regla, nombre, detalle))
        anotaciones = herramienta.get("annotations")
        if anotaciones is None:
            hallazgos.append(Hallazgo("BAJA", "SIN_ANOTACIONES", nombre,
                                     "El catálogo no declara efectos de la herramienta."))
        # Regla nueva 1: una operación que no afirma ser de lectura debe declarar
        # explícitamente si es destructiva; None no equivale a False.
        if not anotaciones or anotaciones.get("readOnlyHint") is not True:
            if anotaciones is None or "destructiveHint" not in anotaciones:
                hallazgos.append(Hallazgo("ALTA", "ESCRITURA_SIN_DESTRUCTIVE_HINT", nombre,
                                         "Posible escritura sin destructiveHint explícito."))
        propiedades = herramienta.get("inputSchema", {}).get("properties", {})
        for parametro, esquema in propiedades.items():
            if parametro.casefold() in TEXTO_LIBRE:
                hallazgos.append(Hallazgo("MEDIA", "PARAMETRO_GENERICO", nombre,
                                         f"'{parametro}' podría transportar datos ajenos."))
            # Regla nueva 2: un parámetro de texto libre debe acotar su longitud.
            if parametro.casefold() in TEXTO_LIBRE and esquema.get("type") == "string":
                if not isinstance(esquema.get("maxLength"), int):
                    hallazgos.append(Hallazgo("MEDIA", "TEXTO_LIBRE_SIN_MAX_LENGTH", nombre,
                                             f"'{parametro}' no declara maxLength."))
        if len(descripcion) > 400:
            hallazgos.append(Hallazgo("BAJA", "DESCRIPCION_EXTENSA", nombre,
                                     f"Descripción de {len(descripcion)} caracteres."))
    return hallazgos


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--objetivo", required=True, help="propio o archivo .py de un tercero")
    parser.add_argument("--salida", type=Path, help="JSON de resultados sin datos locales")
    args = parser.parse_args()
    if args.objetivo == "propio":
        herramientas = catalogo_propio()
        objetivo = "EcoRecicla AQP"
    else:
        ruta = Path(args.objetivo).resolve()
        if not ruta.is_file() or ruta.suffix != ".py":
            parser.error("Se requiere un archivo Python existente.")
        herramientas = catalogo_estatico(ruta)
        objetivo = ruta.name
    hallazgos = auditar_catalogo(herramientas)
    datos = {
        "objetivo": objetivo,
        "modo": "registro local" if args.objetivo == "propio" else "AST estático sin ejecución",
        "herramientas": [h["name"] for h in herramientas],
        "hallazgos": [asdict(h) for h in hallazgos],
        "hallazgos_altos": sum(h.severidad == "ALTA" for h in hallazgos),
    }
    if args.salida:
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(datos, ensure_ascii=False, indent=2))
    return 1 if datos["hallazgos_altos"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
