"""Proveedor local: Ollama por HTTP en 127.0.0.1."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

import httpx

from eterd.config import ConfigOllama
from eterd.proveedores import ProveedorError


class Ollama:
    nombre = "local"

    def __init__(self, config: ConfigOllama, transport: httpx.AsyncBaseTransport | None = None):
        self.modelo = config.modelo
        self._config = config
        self._cliente = httpx.AsyncClient(
            base_url=config.url,
            timeout=httpx.Timeout(
                connect=config.timeout_conexion,
                read=config.timeout_lectura,
                write=10.0,
                pool=config.timeout_conexion,
            ),
            transport=transport,
        )

    def _sin_conexion(self) -> ProveedorError:
        return ProveedorError(
            f"No pude conectar con Ollama en {self._config.url}. "
            "Revisá que esté corriendo: systemctl status eteros-ollama"
        )

    async def estado(self) -> dict[str, Any]:
        try:
            respuesta = await self._cliente.get("/api/tags")
            respuesta.raise_for_status()
            modelos = [m.get("name", "") for m in respuesta.json().get("models", [])]
        except (httpx.HTTPError, ValueError):
            return {"disponible": False, "modelo": self.modelo, "modelo_descargado": False}
        return {
            "disponible": True,
            "modelo": self.modelo,
            "modelo_descargado": self.modelo in modelos,
        }

    async def responder(self, mensajes: list[dict[str, str]]) -> AsyncIterator[str]:
        cuerpo = {
            "model": self.modelo,
            "messages": mensajes,
            "stream": True,
            "think": self._config.pensar,
        }
        try:
            async with self._cliente.stream("POST", "/api/chat", json=cuerpo) as respuesta:
                if respuesta.status_code != 200:
                    await respuesta.aread()
                    raise self._error_http(respuesta)
                async for linea in respuesta.aiter_lines():
                    if not linea.strip():
                        continue
                    try:
                        dato = json.loads(linea)
                    except ValueError as error:
                        raise ProveedorError("Ollama devolvió una respuesta ilegible") from error
                    if "error" in dato:
                        raise ProveedorError(f"Ollama: {dato['error']}")
                    trozo = dato.get("message", {}).get("content", "")
                    if trozo:
                        yield trozo
                    if dato.get("done"):
                        return
        except httpx.ConnectError as error:
            raise self._sin_conexion() from error
        except httpx.TimeoutException as error:
            raise ProveedorError("Ollama tardó demasiado en responder") from error
        except httpx.HTTPError as error:
            raise ProveedorError(f"Error hablando con Ollama: {error}") from error

    def _error_http(self, respuesta: httpx.Response) -> ProveedorError:
        try:
            detalle = respuesta.json().get("error", "")
        except ValueError:
            detalle = respuesta.text
        if respuesta.status_code == 404:
            return ProveedorError(
                f"El modelo {self.modelo} no está descargado. Corré: eteros descargar-modelo"
            )
        return ProveedorError(f"Ollama respondió {respuesta.status_code}: {detalle}".strip())

    async def cerrar(self) -> None:
        await self._cliente.aclose()
