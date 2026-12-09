"""Conexión al bus de sesión, con un respaldo para sesiones por SSH."""

from __future__ import annotations

import os
from pathlib import Path

from dbus_fast.aio import MessageBus


class SinBusError(RuntimeError):
    pass


def direccion_sesion() -> str | None:
    """Dirección del bus de sesión.

    Usa DBUS_SESSION_BUS_ADDRESS si está. Si no (algunas sesiones por SSH), prueba el
    socket estándar de systemd en $XDG_RUNTIME_DIR/bus.
    """
    if os.environ.get("DBUS_SESSION_BUS_ADDRESS"):
        return None  # dbus-fast la toma del entorno
    runtime = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    socket = Path(runtime) / "bus"
    if socket.exists():
        return f"unix:path={socket}"
    raise SinBusError(
        "No encuentro el bus de sesión de D-Bus. Entrá con tu usuario (no con root) "
        "y revisá que exista $XDG_RUNTIME_DIR/bus."
    )


async def conectar(direccion: str | None = None) -> MessageBus:
    return await MessageBus(bus_address=direccion or direccion_sesion()).connect()
