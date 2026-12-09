"""Configuración de eterd.

Se lee en capas, cada una pisa a la anterior:
1. Valores por defecto de este módulo.
2. `/usr/share/eteros/eterd.toml` (lo trae la imagen).
3. `/etc/eteros/eterd.toml` (ajustes de la máquina).
4. `~/.config/eteros/eterd.toml` (ajustes del usuario).

Un archivo roto se ignora con un aviso en el log: el agente del sistema
tiene que arrancar igual.
"""

from __future__ import annotations

import copy
import logging
import os
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

log = logging.getLogger(__name__)

URL_OLLAMA_POR_DEFECTO = "http://127.0.0.1:11434"
HOSTS_LOCALES = {"127.0.0.1", "localhost", "::1"}

PROMPT_SISTEMA = (
    "Sos el asistente de eterOS, un sistema operativo. Respondé en español rioplatense, "
    "breve y directo. Si no sabés algo, decilo. Todavía no podés ejecutar acciones en el "
    "sistema: solo responder."
)

POR_DEFECTO: dict[str, Any] = {
    "ollama": {
        "url": URL_OLLAMA_POR_DEFECTO,
        "modelo": "qwen3:1.7b",
        "pensar": False,
        "timeout_conexion": 5.0,
        "timeout_lectura": 120.0,
        # Solo para desarrollo: permite un Ollama fuera de esta máquina.
        "permitir_remoto": False,
    },
    "asistente": {
        "prompt_sistema": PROMPT_SISTEMA,
        "max_pedidos": 4,
        "max_caracteres": 20000,
    },
}


@dataclass(frozen=True)
class ConfigOllama:
    url: str
    modelo: str
    pensar: bool
    timeout_conexion: float
    timeout_lectura: float
    permitir_remoto: bool


@dataclass(frozen=True)
class ConfigAsistente:
    prompt_sistema: str
    max_pedidos: int
    max_caracteres: int


@dataclass(frozen=True)
class Config:
    ollama: ConfigOllama
    asistente: ConfigAsistente


def rutas_por_defecto() -> list[Path]:
    base_usuario = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return [
        Path("/usr/share/eteros/eterd.toml"),
        Path("/etc/eteros/eterd.toml"),
        base_usuario / "eteros" / "eterd.toml",
    ]


def _fusionar(base: dict[str, Any], encima: dict[str, Any]) -> dict[str, Any]:
    resultado = copy.deepcopy(base)
    for clave, valor in encima.items():
        if isinstance(valor, dict) and isinstance(resultado.get(clave), dict):
            resultado[clave] = _fusionar(resultado[clave], valor)
        else:
            resultado[clave] = valor
    return resultado


def _leer(ruta: Path) -> dict[str, Any]:
    try:
        with ruta.open("rb") as archivo:
            return tomllib.load(archivo)
    except FileNotFoundError:
        return {}
    except (tomllib.TOMLDecodeError, OSError) as error:
        log.warning("Ignoro %s: no se pudo leer (%s)", ruta, error)
        return {}


def _es_local(url: str) -> bool:
    host = urlparse(url).hostname
    return host is not None and host in HOSTS_LOCALES


def _validar(datos: dict[str, Any]) -> Config:
    defecto_ollama = POR_DEFECTO["ollama"]
    defecto_asistente = POR_DEFECTO["asistente"]
    o = datos.get("ollama", {})
    a = datos.get("asistente", {})

    def tomar(seccion: dict[str, Any], defecto: dict[str, Any], clave: str, tipo: type) -> Any:
        valor = seccion.get(clave, defecto[clave])
        if tipo is float and isinstance(valor, int) and not isinstance(valor, bool):
            valor = float(valor)
        if not isinstance(valor, tipo) or (tipo is int and isinstance(valor, bool)):
            log.warning("Valor inválido para %s: %r. Uso %r", clave, valor, defecto[clave])
            return defecto[clave]
        return valor

    ollama = ConfigOllama(
        url=tomar(o, defecto_ollama, "url", str).rstrip("/"),
        modelo=tomar(o, defecto_ollama, "modelo", str),
        pensar=tomar(o, defecto_ollama, "pensar", bool),
        timeout_conexion=tomar(o, defecto_ollama, "timeout_conexion", float),
        timeout_lectura=tomar(o, defecto_ollama, "timeout_lectura", float),
        permitir_remoto=tomar(o, defecto_ollama, "permitir_remoto", bool),
    )
    if not _es_local(ollama.url) and not ollama.permitir_remoto:
        log.error(
            "La URL de Ollama %s no es local y permitir_remoto está apagado. Uso %s",
            ollama.url,
            URL_OLLAMA_POR_DEFECTO,
        )
        ollama = ConfigOllama(**{**ollama.__dict__, "url": URL_OLLAMA_POR_DEFECTO})

    asistente = ConfigAsistente(
        prompt_sistema=tomar(a, defecto_asistente, "prompt_sistema", str),
        max_pedidos=max(1, tomar(a, defecto_asistente, "max_pedidos", int)),
        max_caracteres=max(1, tomar(a, defecto_asistente, "max_caracteres", int)),
    )
    return Config(ollama=ollama, asistente=asistente)


def cargar(rutas: list[Path] | None = None) -> Config:
    datos = POR_DEFECTO
    for ruta in rutas if rutas is not None else rutas_por_defecto():
        datos = _fusionar(datos, _leer(ruta))
    return _validar(datos)
