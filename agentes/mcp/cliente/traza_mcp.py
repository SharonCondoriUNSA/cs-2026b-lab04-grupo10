"""Genera diagrama y métricas E6 desde la traza JSON-RPC real de E4."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path

from mcp.types import Tool as MCPTool

from agentes.mcp.servidor_mcp.ecorecicla_mcp import mcp


MCP_DIR = Path(__file__).resolve().parents[1]
TRAZA = MCP_DIR / "trazas" / "e4-mcp-trafico.jsonl"
SALIDA = MCP_DIR / "metricas"


def compacto(valor: object) -> bytes:
    return json.dumps(valor, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def etiqueta(mensaje: dict) -> str:
    metodo = mensaje.get("method")
    if metodo == "tools/call":
        return f"tools/call: {mensaje['params']['name']}"
    if metodo:
        return metodo
    resultado = mensaje.get("result", {})
    if resultado.get("isError"):
        return "error de herramienta"
    return "respuesta"


def analizar_traza(ruta: Path) -> tuple[list[dict], dict, list[dict]]:
    eventos = [json.loads(linea) for linea in ruta.read_text(encoding="utf-8").splitlines()]
    pendientes: dict[object, tuple[str, datetime]] = {}
    metodos: dict[str, list[float]] = defaultdict(list)
    mensajes = {"cliente->servidor": 0, "servidor->cliente": 0}
    bytes_reconstruidos = {direccion: 0 for direccion in mensajes}
    llamadas = []
    for evento in eventos:
        direccion = evento["direccion"]
        mensaje = evento["mensaje"]
        instante = datetime.fromisoformat(evento["fecha_utc"])
        mensajes[direccion] += 1
        # El espía guardó JSON parseado, no los bytes originales de stdio.
        bytes_reconstruidos[direccion] += len(compacto(mensaje)) + 1
        if direccion == "cliente->servidor" and "method" in mensaje and "id" in mensaje:
            metodo = mensaje["method"]
            if metodo == "tools/call":
                metodo = f"tools/call:{mensaje['params']['name']}"
            pendientes[mensaje["id"]] = (metodo, instante)
            if mensaje["method"] == "tools/call":
                llamadas.append({"herramienta": mensaje["params"]["name"], "id": mensaje["id"]})
        elif direccion == "servidor->cliente" and mensaje.get("id") in pendientes:
            metodo, inicio = pendientes.pop(mensaje["id"])
            metodos[metodo].append(round((instante - inicio).total_seconds() * 1000, 3))
    catalogos = [
        evento["mensaje"]["result"]["tools"]
        for evento in eventos
        if evento["direccion"] == "servidor->cliente"
        and isinstance(evento["mensaje"].get("result"), dict)
        and "tools" in evento["mensaje"]["result"]
    ]
    if len(catalogos) != 1 or pendientes:
        raise ValueError("Se esperaba un catálogo y ninguna respuesta JSON-RPC pendiente.")
    resumen = {
        "fuente": ruta.relative_to(MCP_DIR).as_posix() if ruta.is_relative_to(MCP_DIR) else ruta.name,
        "mensajes": {**mensajes, "total": sum(mensajes.values())},
        "bytes_json_rpc_reconstruidos": {**bytes_reconstruidos, "total": sum(bytes_reconstruidos.values())},
        "latencia_ms_por_metodo": {
            nombre: {"muestras": len(valores), "valores": valores,
                     "media": round(sum(valores) / len(valores), 3)}
            for nombre, valores in metodos.items()
        },
        "llamadas_herramienta": llamadas,
    }
    return eventos, resumen, catalogos[0]


def catalogo_actual() -> list[dict]:
    # La misma conversión que MCPServer.list_tools, sin abrir una segunda sesión.
    salida = []
    for info in mcp._tool_manager.list_tools():
        herramienta = MCPTool(
            name=info.name, title=info.title, description=info.description,
            input_schema=info.parameters, output_schema=info.output_schema,
            annotations=info.annotations, icons=info.icons, _meta=info.meta,
        )
        salida.append(herramienta.model_dump(by_alias=True, exclude_none=True))
    return salida


def comparar_catalogos(antes: list[dict], despues: list[dict]) -> dict:
    nombres_antes = [herramienta["name"] for herramienta in antes]
    nombres_despues = [herramienta["name"] for herramienta in despues]
    if nombres_antes != nombres_despues:
        raise ValueError("La optimización no debe cambiar las tres herramientas públicas.")
    bytes_antes = len(compacto(antes))
    bytes_despues = len(compacto(despues))
    return {
        "alcance": "Array tools de tools/list, JSON compacto UTF-8; no incluye envoltura JSON-RPC",
        "herramientas": nombres_despues,
        "antes_bytes": bytes_antes,
        "despues_bytes": bytes_despues,
        "reduccion_bytes": bytes_antes - bytes_despues,
        "reduccion_porcentaje": round(100 * (bytes_antes - bytes_despues) / bytes_antes, 2),
        "tokens_catalogo_estimados": {
            "metodo": "aproximación bytes UTF-8 / 4, no conteo de un tokenizador de modelo",
            "antes": round(bytes_antes / 4),
            "despues": round(bytes_despues / 4),
        },
    }


def diagrama(eventos: list[dict]) -> str:
    lineas = ["sequenceDiagram", "    autonumber", "    participant C as Cliente MCP",
              "    participant S as Servidor MCP"]
    metodos: dict[object, str] = {}
    for evento in eventos:
        mensaje = evento["mensaje"]
        if evento["direccion"] == "cliente->servidor":
            rotulo = etiqueta(mensaje)
            metodos[mensaje.get("id")] = rotulo
            lineas.append(f"    C->>S: {rotulo}")
        elif "id" in mensaje:
            rotulo = metodos.pop(mensaje["id"], "respuesta")
            if mensaje.get("result", {}).get("isError"):
                lineas.append(f"    S-->>C: Error en {rotulo}")
            else:
                lineas.append(f"    S-->>C: Respuesta a {rotulo}")
    return "\n".join(lineas) + "\n"


def resumir_repeticion(directorio: Path) -> dict:
    """Resume la repetición sin publicar el ID aleatorio ni rutas del equipo."""
    eventos, _, _ = analizar_traza(directorio / "e4-mcp-trafico.jsonl")
    llamadas = [
        evento["mensaje"]["params"]["name"]
        for evento in eventos
        if evento["direccion"] == "cliente->servidor"
        and evento["mensaje"].get("method") == "tools/call"
    ]
    respuestas = [
        evento["mensaje"]["result"]
        for evento in eventos
        if evento["direccion"] == "servidor->cliente"
        and "isError" in evento["mensaje"].get("result", {})
    ]
    auditoria = [json.loads(linea) for linea in
                 (directorio / "e4-aprobaciones.jsonl").read_text(encoding="utf-8").splitlines()]
    esperado = ["consultar_configuracion_distrito", "estimar_puntos_distritales",
                "estimar_puntos_distritales", "registrar_solicitud"]
    resultado = [False, True, False, False]
    correcto = llamadas == esperado and [r["isError"] for r in respuestas] == resultado
    correcto &= len(auditoria) == 1 and auditoria[0]["decision"] == "aprobada"
    correcto &= respuestas[-1].get("structuredContent", {}).get("estado") == "PENDIENTE"
    return {
        "tipo": "repetición con decisiones de E4 alimentadas manualmente; no selección autónoma nueva",
        "herramientas_invocadas": llamadas,
        "errores_en_orden": [r["isError"] for r in respuestas],
        "aprobacion_escritura": auditoria[0]["decision"] if auditoria else None,
        "origen_aprobacion_repeticion": "entrada s suministrada por el guion de repetición",
        "estado_registro": respuestas[-1].get("structuredContent", {}).get("estado"),
        "trayectoria_reproducida": correcto,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--traza", type=Path, default=TRAZA)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    parser.add_argument("--repeticion", type=Path, help="Directorio de una repetición de E4.")
    args = parser.parse_args()
    eventos, resumen, antes = analizar_traza(args.traza)
    despues = catalogo_actual()
    resumen["catalogo"] = comparar_catalogos(antes, despues)
    if args.repeticion:
        resumen["repeticion_optimizada"] = resumir_repeticion(args.repeticion)
    args.salida.mkdir(parents=True, exist_ok=True)
    (args.salida / "e6-protocolo.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.salida / "e6-secuencia.mmd").write_text(diagrama(eventos), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
