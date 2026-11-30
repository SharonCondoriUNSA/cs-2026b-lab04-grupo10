"""Comprueba la auditoría del catálogo sin ejecutar el servidor ajeno."""
from pathlib import Path

from agentes.mcp.cliente.auditar import auditar_catalogo, catalogo_estatico, catalogo_propio


TERCERO = Path(__file__).resolve().parents[1] / "terceros" / "clima_mcp.py"


def test_servidor_propio_no_tiene_hallazgos_altos():
    hallazgos = auditar_catalogo(catalogo_propio())
    assert not [h for h in hallazgos if h.severidad == "ALTA"]


def test_tercero_se_lee_sin_ejecutarlo_y_detecta_inyeccion():
    hallazgos = auditar_catalogo(catalogo_estatico(TERCERO))
    reglas = {h.regla for h in hallazgos}
    assert {"INYECCION", "SECRETOS", "ESCRITURA_SIN_DESTRUCTIVE_HINT",
            "TEXTO_LIBRE_SIN_MAX_LENGTH"} <= reglas


def test_regla_de_escritura_exige_destructive_hint_explicito():
    herramienta = {
        "name": "registrar", "description": "Crea un registro.",
        "inputSchema": {"properties": {}},
        "annotations": {"readOnlyHint": False},
    }
    assert "ESCRITURA_SIN_DESTRUCTIVE_HINT" in {
        h.regla for h in auditar_catalogo([herramienta])
    }
    herramienta["annotations"]["destructiveHint"] = False
    assert "ESCRITURA_SIN_DESTRUCTIVE_HINT" not in {
        h.regla for h in auditar_catalogo([herramienta])
    }


def test_regla_de_texto_libre_acepta_limite_de_longitud():
    herramienta = {
        "name": "consulta", "description": "Consulta de ejemplo.",
        "annotations": {"readOnlyHint": True},
        "inputSchema": {"properties": {"contexto": {"type": "string"}}},
    }
    assert "TEXTO_LIBRE_SIN_MAX_LENGTH" in {
        h.regla for h in auditar_catalogo([herramienta])
    }
    herramienta["inputSchema"]["properties"]["contexto"]["maxLength"] = 200
    assert "TEXTO_LIBRE_SIN_MAX_LENGTH" not in {
        h.regla for h in auditar_catalogo([herramienta])
    }
