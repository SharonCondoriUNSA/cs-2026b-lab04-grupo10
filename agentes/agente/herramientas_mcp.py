"""Adaptador síncrono del agente Lab10 hacia herramientas MCP de EcoRecicla."""
from __future__ import annotations

import asyncio
from functools import partial
import json
import threading

from mcp import Client


class HerramientasMCP:
    """Presenta el catálogo MCP al núcleo Lab10 y ejecuta las llamadas por stdio."""

    def __init__(self, parametros_servidor, timeout_inicio: float = 30.0):
        self._parametros = parametros_servidor
        self._listo = threading.Event()
        self._error: BaseException | None = None
        self._cliente = None
        self._herramientas = {}
        self._loop = asyncio.new_event_loop()
        self._detener: asyncio.Event | None = None
        self._hilo = threading.Thread(target=self._ejecutar_loop, name="cliente-mcp", daemon=True)
        self._hilo.start()

        if not self._listo.wait(timeout_inicio):
            self.cerrar()
            raise TimeoutError("El servidor MCP no publicó su catálogo a tiempo.")
        if self._error is not None:
            raise RuntimeError(f"No se pudo abrir la conexión MCP: {self._error}") from self._error

    def _ejecutar_loop(self) -> None:
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self._sesion())
        except BaseException as error:
            self._error = error
            self._listo.set()
        finally:
            self._loop.close()

    async def _sesion(self) -> None:
        try:
            async with Client(self._parametros) as cliente:
                self._cliente = cliente
                resultado = await cliente.list_tools()
                self._herramientas = {herramienta.name: herramienta for herramienta in resultado.tools}
                self._detener = asyncio.Event()
                self._listo.set()
                await self._detener.wait()
        except BaseException as error:
            self._error = error
            self._listo.set()
            raise

    def catalogo(self) -> dict[str, str]:
        """Devuelve descripción y parámetros publicados realmente por el servidor."""
        catalogo = {}
        for nombre, herramienta in self._herramientas.items():
            propiedades = herramienta.input_schema.get("properties", {})
            parametros = json.dumps(propiedades, ensure_ascii=False, sort_keys=True)
            catalogo[nombre] = (
                f"{(herramienta.description or '').strip()} Parámetros JSON: {parametros}"
            )
        return catalogo

    def herramientas_de_escritura(self) -> set[str]:
        """Deriva las escrituras de las anotaciones readOnlyHint del catálogo MCP."""
        escrituras = set()
        for nombre, herramienta in self._herramientas.items():
            anotaciones = herramienta.annotations
            if not anotaciones or not anotaciones.read_only_hint:
                escrituras.add(nombre)
        return escrituras

    def __getattr__(self, nombre: str):
        herramientas = self.__dict__.get("_herramientas", {})
        if nombre in herramientas:
            return partial(self._invocar, nombre)
        raise AttributeError(nombre)

    def _invocar(self, nombre: str, **argumentos) -> str:
        if nombre not in self._herramientas:
            return f"ERROR: herramienta MCP desconocida: {nombre}"
        if not self._hilo.is_alive() or self._cliente is None:
            return "ERROR: la sesión MCP no está activa."

        operacion = self._cliente.call_tool(nombre, argumentos)
        futuro = asyncio.run_coroutine_threadsafe(operacion, self._loop)
        try:
            resultado = futuro.result(timeout=60)
        except Exception as error:
            return f"ERROR DE TRANSPORTE MCP: {type(error).__name__}: {error}"

        textos = [
            contenido.text
            for contenido in resultado.content
            if getattr(contenido, "type", None) == "text"
        ]
        if resultado.is_error:
            detalle = "\n".join(textos) or "El servidor marcó la llamada como error."
            return f"ERROR DE HERRAMIENTA MCP: {detalle}"

        estructurado = resultado.structured_content
        if estructurado is not None:
            return json.dumps(estructurado, ensure_ascii=False, indent=2)
        return "\n".join(textos) or "La herramienta terminó sin contenido." 

    def cerrar(self) -> None:
        """Cierra la sesión y el hilo de asyncio de manera ordenada."""
        if self._loop.is_running() and self._detener is not None:
            try:
                self._loop.call_soon_threadsafe(self._detener.set)
            except RuntimeError:
                pass
        if self._hilo.is_alive():
            self._hilo.join(timeout=10)
