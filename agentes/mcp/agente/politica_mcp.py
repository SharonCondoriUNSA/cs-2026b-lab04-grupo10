"""Política ampliada: limita el catálogo MCP y audita la aprobación de escrituras."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Callable

from agentes.mcp.agente.aprobacion_mcp import aprobar_escritura_mcp
from agente.politica import Decision


class PoliticaMCP:
    """Solo habilita herramientas descubiertas y consulta a una persona para escribir."""

    def __init__(
        self,
        herramientas_permitidas: set[str],
        herramientas_escritura: set[str],
        archivo_auditoria: Path,
        aprobar: Callable[[str, dict], bool] = aprobar_escritura_mcp,
        max_pasos: int = 8,
    ):
        if not herramientas_escritura <= herramientas_permitidas:
            raise ValueError("Las escrituras deben pertenecer al catálogo permitido.")
        self.herramientas_permitidas = set(herramientas_permitidas)
        self.herramientas_escritura = set(herramientas_escritura)
        self.archivo_auditoria = Path(archivo_auditoria)
        self.aprobar = aprobar
        self.max_pasos = max_pasos

    def evaluar(self, accion: str, args: dict, paso: int) -> Decision:
        if paso > self.max_pasos:
            return Decision(False, f"Se alcanzó el máximo de {self.max_pasos} pasos")
        if accion not in self.herramientas_permitidas:
            return Decision(False, f"Herramienta MCP no permitida: {accion}")
        if accion not in self.herramientas_escritura:
            return Decision(True)

        aprobada = self.aprobar(accion, args)
        motivo = (
            f"Aprobación humana concedida para {accion}"
            if aprobada
            else f"El usuario denegó o no concedió la aprobación para {accion}"
        )
        evento = {
            "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "herramienta": accion,
            "argumentos": args,
            "decision": "aprobada" if aprobada else "denegada",
            "origen_decision": "confirmación humana en consola",
            "efecto": "registro de demostración en memoria del proceso; sin servicio externo",
        }
        self.archivo_auditoria.parent.mkdir(parents=True, exist_ok=True)
        with self.archivo_auditoria.open("a", encoding="utf-8") as archivo:
            archivo.write(json.dumps(evento, ensure_ascii=False) + "\n")
        return Decision(aprobada, motivo)
