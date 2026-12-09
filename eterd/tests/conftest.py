from __future__ import annotations

import asyncio
import shutil
import subprocess
from collections.abc import AsyncIterator, Iterator
from typing import Any

import pytest
from dbus_fast.aio import MessageBus

from eterd import config
from eterd.servicio import publicar


class ProveedorFalso:
    """Proveedor de prueba: devuelve trozos fijos y anota lo que recibe."""

    nombre = "local"
    modelo = "falso:1b"

    def __init__(
        self,
        trozos: tuple[str, ...] = ("Ho", "la"),
        error: Exception | None = None,
        demora: float = 0.0,
    ):
        self.trozos = trozos
        self.error = error
        self.demora = demora
        self.recibidos: list[list[dict[str, str]]] = []

    async def responder(self, mensajes: list[dict[str, str]]) -> AsyncIterator[str]:
        self.recibidos.append(mensajes)
        for trozo in self.trozos:
            if self.demora:
                await asyncio.sleep(self.demora)
            yield trozo
        if self.error:
            raise self.error

    async def estado(self) -> dict[str, Any]:
        return {"disponible": True, "modelo": self.modelo, "modelo_descargado": True}

    async def cerrar(self) -> None:
        return None


@pytest.fixture
def bus_address() -> Iterator[str]:
    """Un bus de sesión privado por test, para no tocar el del sistema."""
    if shutil.which("dbus-daemon") is None:
        pytest.skip("falta dbus-daemon")
    proceso = subprocess.Popen(
        ["dbus-daemon", "--session", "--nofork", "--print-address=1"],
        stdout=subprocess.PIPE,
        text=True,
    )
    assert proceso.stdout is not None
    direccion = proceso.stdout.readline().strip()
    yield direccion
    proceso.terminate()
    proceso.wait(timeout=5)


@pytest.fixture
def cfg() -> config.Config:
    return config.cargar(rutas=[])


@pytest.fixture
async def levantar(bus_address: str, cfg: config.Config):
    """Devuelve una función que publica eterd con el proveedor y la config que le pases."""
    buses: list[MessageBus] = []

    async def _levantar(proveedor: Any, configuracion: config.Config | None = None):
        bus = await MessageBus(bus_address=bus_address).connect()
        buses.append(bus)
        return await publicar(bus, proveedor, configuracion or cfg)

    yield _levantar
    for bus in buses:
        bus.disconnect()


@pytest.fixture
async def cliente(bus_address: str):
    """Devuelve una función que conecta un cliente y entrega la interfaz remota."""
    from eterd.cli import _interfaz

    buses: list[MessageBus] = []

    async def _cliente():
        bus = await MessageBus(bus_address=bus_address).connect()
        buses.append(bus)
        return await _interfaz(bus)

    yield _cliente
    for bus in buses:
        bus.disconnect()
