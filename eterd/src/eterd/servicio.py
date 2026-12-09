"""Punto de entrada del servicio: `eterd` (lo arranca systemd como servicio de usuario)."""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import signal

from dbus_fast import NameFlag, RequestNameReply
from dbus_fast.aio import MessageBus

from eterd import NOMBRE_BUS, RUTA_OBJETO, __version__, config
from eterd.bus import SinBusError, conectar
from eterd.dbus_api import Eter1
from eterd.proveedores import Proveedor
from eterd.proveedores.ollama import Ollama

log = logging.getLogger("eterd")


class NombreOcupadoError(RuntimeError):
    pass


async def publicar(bus: MessageBus, proveedor: Proveedor, cfg: config.Config) -> Eter1:
    """Exporta la interfaz y toma el nombre del bus. Lo usan el servicio y los tests."""
    interfaz = Eter1(proveedor, cfg)
    bus.export(RUTA_OBJETO, interfaz)
    respuesta = await bus.request_name(NOMBRE_BUS, NameFlag.DO_NOT_QUEUE)
    if respuesta not in (RequestNameReply.PRIMARY_OWNER, RequestNameReply.ALREADY_OWNER):
        bus.unexport(RUTA_OBJETO, interfaz)
        raise NombreOcupadoError(f"{NOMBRE_BUS} ya está tomado: ¿hay otro eterd corriendo?")
    return interfaz


async def servir(cfg: config.Config) -> None:
    proveedor = Ollama(cfg.ollama)
    bus = await conectar()
    interfaz = await publicar(bus, proveedor, cfg)
    log.info("eterd %s en %s (modelo local: %s)", __version__, NOMBRE_BUS, cfg.ollama.modelo)

    parar = asyncio.Event()
    loop = asyncio.get_running_loop()
    for senal in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(senal, parar.set)
    desconexion = asyncio.ensure_future(bus.wait_for_disconnect())
    espera = asyncio.ensure_future(parar.wait())
    await asyncio.wait({desconexion, espera}, return_when=asyncio.FIRST_COMPLETED)

    log.info("Cerrando eterd")
    espera.cancel()
    await interfaz.cerrar()
    await proveedor.cerrar()
    if not desconexion.done():
        bus.disconnect()
        await asyncio.gather(desconexion, return_exceptions=True)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="eterd", description="Agente de IA de eterOS")
    parser.add_argument("--version", action="version", version=f"eterd {__version__}")
    parser.parse_args(argv)
    logging.basicConfig(
        level=os.environ.get("ETERD_LOG", "INFO").upper(),
        format="%(levelname)s %(name)s: %(message)s",
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    try:
        asyncio.run(servir(config.cargar()))
    except (NombreOcupadoError, SinBusError) as error:
        log.error("%s", error)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
