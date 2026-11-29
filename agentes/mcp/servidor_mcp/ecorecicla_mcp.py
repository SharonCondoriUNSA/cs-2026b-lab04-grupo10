"""Servidor MCP stdio de EcoRecicla AQP para el Laboratorio 11.

Los datos distritales son fixtures sintéticos de Lab08. El único registro
persistente durante una ejecución es el repositorio en memoria del proceso.
"""
from __future__ import annotations

import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys
from typing import Annotated

from typing_extensions import TypedDict
from uuid import uuid4

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError
from mcp.types import EmbeddedResource, TextResourceContents, ToolAnnotations
from pydantic import BaseModel, Field
from mcp.server.mcpserver.prompts.base import Message, UserMessage

ROOT = Path(__file__).resolve().parents[3]
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(ROOT))

from fitness.distritos import CatalogoDistritos, ConsultaDistrital, configuraciones
from src.puntos_beneficios.reglas import FabricaReglas
from src.solicitudes.modelos import Detalle, Solicitud
from src.solicitudes.prompts_json import MAX_ENTRADA, validar_texto
from src.solicitudes.servicio import ServicioSolicitudes

ADR_DIR = (ROOT / "docs" / "architecture" / "adr").resolve()
PROMPT_FILE = ROOT / "prompts" / "criterios" / "v3.1.txt"
SCHEMA_FILE = ROOT / "prompts" / "criterios" / "esquema.json"

_CONFIGURACIONES = configuraciones()
_DISTRITOS_DEMO = frozenset(c.distrito for c in _CONFIGURACIONES)
_CATALOGO = CatalogoDistritos(_CONFIGURACIONES)
_CONSULTA = ConsultaDistrital(_CATALOGO, FabricaReglas())
_SOLICITUDES = ServicioSolicitudes(cobertura=lambda codigo: codigo in _DISTRITOS_DEMO)
_CODIGO_DISTRITO = re.compile(r"D(?:0[1-9]|1[0-2])\Z")
_ADR_FILES = {
    archivo.name[:3]: archivo
    for archivo in ADR_DIR.glob("[0-9][0-9][0-9]-*.md")
    if archivo.name != "000-plantilla.md"
}


class DetalleEntrada(BaseModel):
    """Detalle de material recibido por registrar_solicitud."""

    material: str = Field(description="Material admitido: PLASTICO o PAPEL.")
    peso_estimado_kg: float = Field(strict=True, description="Peso decimal estimado, mayor que cero.")


class ConfiguracionDistritoSalida(TypedDict):
    codigo_distrito: str
    tarifa_demo_por_kg: str
    inicio_hora: int
    fin_hora: int
    version: int
    origen: str


class EstimacionPuntosSalida(TypedDict):
    codigo_distrito: str
    material: str
    peso_estimado_kg: str
    puntos_estimados: int
    acredita_puntos: bool
    origen: str


class SolicitudCreadaSalida(TypedDict):
    id: str
    estado: str
    ubicacion_validada: bool
    revision_ubicacion: bool


SOLO_LECTURA = ToolAnnotations(
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=False,
)
SOLO_CREACION = ToolAnnotations(
    readOnlyHint=False,
    destructiveHint=False,
    idempotentHint=False,
    openWorldHint=False,
)

mcp = MCPServer(
    name="EcoRecicla AQP",
    title="EcoRecicla AQP — Lab 11",
    description="Consultas locales de demostración y creación de solicitudes en memoria.",
    instructions=(
        "Los datos de distritos, tarifas y horarios son sintéticos. "
        "La herramienta de escritura solo crea solicitudes de demostración en memoria."
    ),
)


def _validar_distrito(codigo_distrito: str):
    if not isinstance(codigo_distrito, str) or not _CODIGO_DISTRITO.fullmatch(codigo_distrito):
        raise ToolError("codigo_distrito debe ser un código sintético entre D01 y D12.")
    try:
        return _CATALOGO.obtener(codigo_distrito)
    except ValueError as error:
        raise ToolError(f"No existe configuración de demostración para {codigo_distrito}.") from error


def _decimal_finito(valor: object, nombre: str) -> Decimal:
    if isinstance(valor, bool):
        raise ToolError(f"{nombre} debe ser un número decimal finito.")
    try:
        decimal = Decimal(str(valor))
    except (InvalidOperation, ValueError, TypeError):
        raise ToolError(f"{nombre} debe ser un número decimal finito.") from None
    if not decimal.is_finite():
        raise ToolError(f"{nombre} debe ser un número decimal finito.")
    return decimal


@mcp.tool(annotations=SOLO_LECTURA)
def consultar_configuracion_distrito(
    codigo_distrito: Annotated[str, Field(description="Código de demostración D01–D12.")],
) -> ConfiguracionDistritoSalida:
    """Consulta la tarifa y el horario sintéticos de un distrito D01–D12.

    Los valores son fixtures del prototipo de Lab08; no son datos oficiales.
    """
    config = _validar_distrito(codigo_distrito)
    return {
        "codigo_distrito": config.distrito,
        "tarifa_demo_por_kg": str(config.tarifa),
        "inicio_hora": config.inicio_hora,
        "fin_hora": config.fin_hora,
        "version": config.version,
        "origen": "prototipo_sintetico_no_oficial",
    }


@mcp.tool(annotations=SOLO_LECTURA)
def estimar_puntos_distritales(
    codigo_distrito: Annotated[str, Field(description="Código de demostración D01–D12.")],
    material: Annotated[str, Field(description="Material admitido: PLASTICO o PAPEL.")],
    peso_estimado_kg: Annotated[float, Field(strict=True, description="Peso decimal finito estimado, mayor que cero.")],
) -> EstimacionPuntosSalida:
    """Estima puntos con tarifa sintética; no acredita saldo ni crea solicitud."""
    config = _validar_distrito(codigo_distrito)
    if material not in {"PLASTICO", "PAPEL"}:
        raise ToolError("material debe ser PLASTICO o PAPEL.")
    peso = _decimal_finito(peso_estimado_kg, "peso_estimado_kg")
    if peso <= 0:
        raise ToolError("peso_estimado_kg debe ser mayor que cero.")
    try:
        puntos = _CONSULTA.calcular(codigo_distrito, material, peso)
    except ValueError as error:
        raise ToolError(f"No se pudo estimar: {error}") from error
    return {
        "codigo_distrito": codigo_distrito,
        "material": material,
        "peso_estimado_kg": str(peso),
        "puntos_estimados": puntos,
        "acredita_puntos": False,
        "origen": "prototipo_sintetico_no_oficial",
    }


@mcp.tool(annotations=SOLO_CREACION)
def registrar_solicitud(
    codigo_distrito: Annotated[str, Field(description="Código de demostración D01–D12.")],
    latitud: Annotated[float, Field(strict=True, description="Latitud decimal entre -90 y 90.")],
    longitud: Annotated[float, Field(strict=True, description="Longitud decimal entre -180 y 180.")],
    detalles: Annotated[
        list[DetalleEntrada],
        Field(description="Entre 1 y 10 materiales; cada peso debe ser finito y mayor que cero."),
    ],
    proveedor: Annotated[str, Field(description="Adaptador local: MAPA o GEO.")] = "MAPA",
) -> SolicitudCreadaSalida:
    """Crea una solicitud de demostración en memoria; no edita ni elimina datos."""
    _validar_distrito(codigo_distrito)
    if proveedor not in {"MAPA", "GEO"}:
        raise ToolError("proveedor debe ser MAPA o GEO.")
    if not 1 <= len(detalles) <= 10:
        raise ToolError("detalles debe contener entre 1 y 10 elementos.")

    detalles_dominio: list[Detalle] = []
    for indice, detalle in enumerate(detalles, start=1):
        if detalle.material not in {"PLASTICO", "PAPEL"}:
            raise ToolError(f"detalles[{indice - 1}].material debe ser PLASTICO o PAPEL.")
        peso = _decimal_finito(detalle.peso_estimado_kg, f"detalles[{indice - 1}].peso_estimado_kg")
        if peso <= 0:
            raise ToolError(f"detalles[{indice - 1}].peso_estimado_kg debe ser mayor que cero.")
        detalles_dominio.append(Detalle(detalle.material, peso))

    lat = _decimal_finito(latitud, "latitud")
    lon = _decimal_finito(longitud, "longitud")
    if abs(lat) > 90:
        raise ToolError("latitud debe estar entre -90 y 90.")
    if abs(lon) > 180:
        raise ToolError("longitud debe estar entre -180 y 180.")

    solicitud = Solicitud(
        id=f"demo-{uuid4().hex}",
        distrito=codigo_distrito,
        latitud=lat,
        longitud=lon,
        detalles=detalles_dominio,
    )
    try:
        resultado = _SOLICITUDES.solicitar_recojo(solicitud, proveedor=proveedor)
    except ValueError as error:
        raise ToolError(f"No se pudo registrar la solicitud: {error}") from error
    return resultado


@mcp.resource("ecorecicla://reglas/materiales", mime_type="application/json")
def recurso_reglas_materiales() -> dict[str, object]:
    """Materiales admitidos por la regla de puntos actual y alcance de la estimación."""
    return {
        "materiales_admitidos": ["PLASTICO", "PAPEL"],
        "nota": "La estimación de puntos usa tarifas sintéticas y no acredita saldo.",
        "fuente": "src/puntos_beneficios/reglas.py",
    }


@mcp.resource("ecorecicla://adr/{numero}", mime_type="text/markdown")
def recurso_adr(numero: str) -> str:
    """Lee un ADR existente de tres dígitos dentro del directorio permitido."""
    if not re.fullmatch(r"\d{3}", numero):
        raise ResourceNotFoundError("Use un número ADR de tres dígitos, por ejemplo 010.")
    archivo = _ADR_FILES.get(numero)
    if archivo is None:
        raise ResourceNotFoundError(f"No existe el ADR {numero}.")
    ruta = archivo.resolve()
    if ruta.parent != ADR_DIR or not ruta.is_file():
        raise ResourceNotFoundError("El recurso solicitado no está disponible.")
    return ruta.read_text(encoding="utf-8")


@mcp.prompt()
def generar_criterios_aceptacion(historia_id: str, historia: str) -> list[Message]:
    """Prepara el prompt de Lab09 para una historia, sin invocar un modelo."""
    try:
        validar_texto(historia_id, "historia_id", maximo=40)
        validar_texto(historia, "historia", maximo=MAX_ENTRADA)
    except ValueError as error:
        raise ValueError(str(error)) from error

    valores = {
        "id_json": json.dumps(historia_id, ensure_ascii=False),
        "historia_json": json.dumps(historia, ensure_ascii=False),
    }
    plantilla = PROMPT_FILE.read_text(encoding="utf-8")
    prompt_renderizado = re.sub(
        r"\{\{\s*(\w+)\s*\}\}",
        lambda coincidencia: valores.get(coincidencia.group(1), coincidencia.group(0)),
        plantilla,
    )
    esquema = SCHEMA_FILE.read_text(encoding="utf-8")
    return [
        UserMessage(EmbeddedResource(resource=TextResourceContents(
            uri="ecorecicla://prompts/criterios/esquema",
            mime_type="application/json",
            text=esquema,
        ))),
        UserMessage(prompt_renderizado),
    ]


def main() -> None:
    """Inicia el servidor usando el transporte stdio de MCP."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
