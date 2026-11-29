"""Comprueba el recorrido real por stdio con decisiones y aprobaciones de prueba."""
import json
from pathlib import Path
import subprocess
import sys

import pytest


MCP = Path(__file__).resolve().parents[1]
RAIZ = MCP.parents[1]


@pytest.mark.parametrize("decision, codigo", [("s", 0), ("n", 1)])
def test_aprobacion_controla_el_registro_en_el_servidor(tmp_path, decision, codigo):
    salida = tmp_path / "sesion"
    trayectoria = json.loads((MCP / "trayectorias/e4-consulta-distrito.json").read_text(encoding="utf-8"))
    entradas = []
    for paso in trayectoria[:-1]:
        entradas.append(json.dumps(paso))
        if paso["accion"] == "registrar_solicitud":
            entradas.append(decision)
    entradas.append(json.dumps({"pensamiento": "Cerrar prueba", "final": "Fin de la sesión de prueba."}))
    comando = [sys.executable, "-X", "utf8", "-m", "agentes.mcp.ejecutar_e4_mcp", "--salida", str(salida)]
    sesion = subprocess.run(comando, cwd=RAIZ, input="\n".join(entradas) + "\n",
                            encoding="utf-8", capture_output=True, timeout=60)
    assert sesion.returncode == codigo, (sesion.stdout, sesion.stderr)
    auditoria = json.loads((salida / "e4-aprobaciones.jsonl").read_text(encoding="utf-8"))
    assert auditoria["decision"] == ("aprobada" if decision == "s" else "denegada")

    trafico = (salida / "e4-mcp-trafico.jsonl").read_text(encoding="utf-8").splitlines()
    mensajes = [json.loads(linea)["mensaje"] for linea in trafico]
    llamadas = [msg["params"]["name"] for msg in mensajes if msg.get("method") == "tools/call"]
    assert llamadas[:3] == ["consultar_configuracion_distrito", "estimar_puntos_distritales",
                            "estimar_puntos_distritales"]
    assert llamadas[3:] == (["registrar_solicitud"] if decision == "s" else [])
    observaciones = [json.loads(linea) for linea in (salida / "e4-agente-mcp.jsonl").read_text(encoding="utf-8").splitlines()]
    assert "mayor que cero" in observaciones[2]["observacion"]
    assert json.loads(observaciones[3]["observacion"])["puntos_estimados"] == 2
