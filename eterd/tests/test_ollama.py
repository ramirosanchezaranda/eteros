from __future__ import annotations

import json

import httpx
import pytest

from eterd import config
from eterd.proveedores import ProveedorError
from eterd.proveedores.ollama import Ollama


def ollama_con(manejador) -> Ollama:
    return Ollama(config.cargar(rutas=[]).ollama, transport=httpx.MockTransport(manejador))


def ndjson(*objetos: dict) -> bytes:
    return "\n".join(json.dumps(o) for o in objetos).encode()


async def juntar(proveedor: Ollama) -> list[str]:
    return [t async for t in proveedor.responder([{"role": "user", "content": "hola"}])]


async def test_transmite_los_trozos_y_manda_el_pedido_correcto():
    pedidos: list[dict] = []

    def manejador(request: httpx.Request) -> httpx.Response:
        pedidos.append(json.loads(request.content))
        return httpx.Response(
            200,
            content=ndjson(
                {"message": {"content": "Ho"}, "done": False},
                {"message": {"content": "la"}, "done": False},
                {"message": {"content": ""}, "done": True},
            ),
        )

    proveedor = ollama_con(manejador)
    assert await juntar(proveedor) == ["Ho", "la"]
    assert pedidos[0]["model"] == "qwen3:1.7b"
    assert pedidos[0]["stream"] is True
    assert pedidos[0]["think"] is False
    await proveedor.cerrar()


async def test_error_dentro_del_stream():
    proveedor = ollama_con(lambda r: httpx.Response(200, content=ndjson({"error": "boom"})))
    with pytest.raises(ProveedorError, match="boom"):
        await juntar(proveedor)


async def test_modelo_sin_descargar_explica_que_hacer():
    proveedor = ollama_con(lambda r: httpx.Response(404, json={"error": "model not found"}))
    with pytest.raises(ProveedorError, match="eteros descargar-modelo"):
        await juntar(proveedor)


async def test_sin_conexion():
    def manejador(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("conexión rechazada", request=request)

    with pytest.raises(ProveedorError, match="No pude conectar"):
        await juntar(ollama_con(manejador))


async def test_respuesta_ilegible():
    proveedor = ollama_con(lambda r: httpx.Response(200, content=b"esto no es json"))
    with pytest.raises(ProveedorError, match="ilegible"):
        await juntar(proveedor)


async def test_estado_con_el_modelo_descargado():
    proveedor = ollama_con(lambda r: httpx.Response(200, json={"models": [{"name": "qwen3:1.7b"}]}))
    assert await proveedor.estado() == {
        "disponible": True,
        "modelo": "qwen3:1.7b",
        "modelo_descargado": True,
    }


async def test_estado_con_ollama_caido():
    def manejador(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("caído", request=request)

    estado = await ollama_con(manejador).estado()
    assert estado["disponible"] is False
    assert estado["modelo_descargado"] is False
