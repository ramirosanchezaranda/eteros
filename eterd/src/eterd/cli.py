"""CLI `eteros`: hablar con eterd desde una terminal.

eteros preguntar "¿qué hora es en Tokio?"
eteros estado
eteros modelo
eteros descargar-modelo
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
from typing import Any, TextIO
from urllib.parse import urlparse

from dbus_fast import DBusError
from dbus_fast.aio import MessageBus

from eterd import INTERFAZ, NOMBRE_BUS, RUTA_OBJETO, __version__, config
from eterd.bus import SinBusError, conectar

AYUDA_SIN_ETERD = "eterd no responde. Revisá: systemctl --user status eterd"


async def _interfaz(bus: MessageBus) -> Any:
    introspeccion = await bus.introspect(NOMBRE_BUS, RUTA_OBJETO)
    objeto = bus.get_proxy_object(NOMBRE_BUS, RUTA_OBJETO, introspeccion)
    return objeto.get_interface(INTERFAZ)


async def preguntar(
    texto: str,
    contexto: str = "",
    bus_address: str | None = None,
    salida: TextIO = sys.stdout,
    errores: TextIO = sys.stderr,
    timeout: float = 300.0,
) -> int:
    bus = await conectar(bus_address)
    try:
        try:
            interfaz = await _interfaz(bus)
        except DBusError:
            print(AYUDA_SIN_ETERD, file=errores)
            return 3
        eventos: asyncio.Queue[tuple[str, str, Any]] = asyncio.Queue()
        interfaz.on_chunk(lambda i, t: eventos.put_nowait(("chunk", i, t)))
        interfaz.on_done(lambda i, r, c: eventos.put_nowait(("done", i, r)))
        interfaz.on_error(lambda i, m: eventos.put_nowait(("error", i, m)))
        try:
            pedido = await interfaz.call_ask(texto, contexto)
        except DBusError as error:
            print(f"eterd: {error.text}", file=errores)
            return 2
        while True:
            try:
                tipo, pedido_id, dato = await asyncio.wait_for(eventos.get(), timeout)
            except TimeoutError:
                print("\neterd: no hubo respuesta a tiempo", file=errores)
                return 1
            if pedido_id != pedido:
                continue
            if tipo == "chunk":
                salida.write(dato)
                salida.flush()
            elif tipo == "done":
                salida.write("\n")
                salida.flush()
                return 0
            else:
                print(f"\neterd: {dato}", file=errores)
                return 1
    finally:
        bus.disconnect()


async def estado(bus_address: str | None = None, salida: TextIO = sys.stdout) -> int:
    bus = await conectar(bus_address)
    try:
        try:
            interfaz = await _interfaz(bus)
            datos = json.loads(await interfaz.call_status())
        except DBusError:
            print(AYUDA_SIN_ETERD, file=sys.stderr)
            return 3
    finally:
        bus.disconnect()
    ollama = datos.get("ollama", {})
    print(f"eterd {datos.get('version')} · fase {datos.get('fase')}", file=salida)
    print(f"Modelo local: {ollama.get('modelo')}", file=salida)
    print(f"Ollama disponible: {'sí' if ollama.get('disponible') else 'no'}", file=salida)
    print(f"Modelo descargado: {'sí' if ollama.get('modelo_descargado') else 'no'}", file=salida)
    print(f"Nube: {'activada' if datos.get('nube') else 'apagada'}", file=salida)
    print(f"Pedidos en curso: {datos.get('pedidos_activos')}", file=salida)
    return 0


def descargar_modelo() -> int:
    cfg = config.cargar()
    if shutil.which("ollama") is None:
        print("No encuentro el comando ollama.", file=sys.stderr)
        return 3
    url = urlparse(cfg.ollama.url)
    entorno = {**os.environ, "OLLAMA_HOST": f"{url.hostname}:{url.port or 11434}"}
    print(f"Descargando {cfg.ollama.modelo}…")
    return subprocess.run(
        ["ollama", "pull", cfg.ollama.modelo], env=entorno, check=False
    ).returncode


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="eteros", description="Hablá con el agente de eterOS")
    parser.add_argument("--version", action="version", version=f"eteros {__version__}")
    sub = parser.add_subparsers(dest="comando", required=True)
    p = sub.add_parser("preguntar", help="Hacerle una pregunta al agente")
    p.add_argument("texto", nargs="+")
    p.add_argument("--seleccion", default="", help="Texto de trabajo que acompaña la pregunta")
    sub.add_parser("estado", help="Ver el estado de eterd y del modelo local")
    sub.add_parser("modelo", help="Ver qué modelo local está configurado")
    sub.add_parser("descargar-modelo", help="Descargar el modelo local configurado")
    args = parser.parse_args(argv)

    try:
        if args.comando == "preguntar":
            contexto = json.dumps({"seleccion": args.seleccion}) if args.seleccion else ""
            codigo = asyncio.run(preguntar(" ".join(args.texto), contexto))
        elif args.comando == "estado":
            codigo = asyncio.run(estado())
        elif args.comando == "modelo":
            print(config.cargar().ollama.modelo)
            codigo = 0
        else:
            codigo = descargar_modelo()
    except SinBusError as error:
        print(error, file=sys.stderr)
        codigo = 3
    except KeyboardInterrupt:
        codigo = 130
    raise SystemExit(codigo)
