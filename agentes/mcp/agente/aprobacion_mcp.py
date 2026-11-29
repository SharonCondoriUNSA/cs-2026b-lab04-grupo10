"""Solicitud explícita de aprobación antes de invocar herramientas MCP de escritura."""
from __future__ import annotations

import json


def aprobar_escritura_mcp(herramienta: str, argumentos: dict) -> bool:
    """Pide s/n para una operación concreta; EOF o interrupción deniegan."""
    print("\n=== Aprobación humana requerida para herramienta MCP ===")
    print(f"Herramienta: {herramienta}")
    print("Argumentos propuestos:")
    print(json.dumps(argumentos, ensure_ascii=False, indent=2, sort_keys=True))
    print("Efecto declarado por EcoRecicla: solicitud sintética en memoria del servidor.")
    print("No contacta un servicio externo ni guarda la solicitud en disco.")
    try:
        while True:
            respuesta = input("¿Autoriza esta escritura de demostración? [s/n]: ").strip().casefold()
            if respuesta in {"s", "n"}:
                return respuesta == "s"
            print("Respuesta inválida. Escriba únicamente s o n.")
    except (EOFError, KeyboardInterrupt):
        print("Aprobación no recibida; se deniega la escritura.")
        return False
