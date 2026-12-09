"""Proveedores de modelos de lenguaje que usa eterd."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Protocol


class ProveedorError(Exception):
    """Falla del proveedor, con un mensaje que se puede mostrar al usuario."""


class Proveedor(Protocol):
    nombre: str
    modelo: str

    def responder(self, mensajes: list[dict[str, str]]) -> AsyncIterator[str]: ...

    async def estado(self) -> dict[str, Any]: ...

    async def cerrar(self) -> None: ...
