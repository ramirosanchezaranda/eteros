from __future__ import annotations

from pathlib import Path

from eterd import config


def escribir(tmp_path: Path, nombre: str, contenido: str) -> Path:
    ruta = tmp_path / nombre
    ruta.write_text(contenido, encoding="utf-8")
    return ruta


def test_valores_por_defecto():
    cfg = config.cargar(rutas=[])
    assert cfg.ollama.url == "http://127.0.0.1:11434"
    assert cfg.ollama.modelo == "qwen3:1.7b"
    assert cfg.ollama.pensar is False
    assert cfg.asistente.max_pedidos == 4


def test_cada_capa_pisa_solo_lo_que_define(tmp_path):
    sistema = escribir(tmp_path, "sistema.toml", '[ollama]\nmodelo = "a"\ntimeout_lectura = 60\n')
    usuario = escribir(tmp_path, "usuario.toml", '[ollama]\nmodelo = "b"\n')

    cfg = config.cargar(rutas=[sistema, usuario, tmp_path / "no-existe.toml"])

    assert cfg.ollama.modelo == "b"
    assert cfg.ollama.timeout_lectura == 60.0
    assert cfg.ollama.url == "http://127.0.0.1:11434"


def test_archivo_roto_se_ignora(tmp_path, caplog):
    roto = escribir(tmp_path, "roto.toml", "[ollama\nmodelo = ")

    cfg = config.cargar(rutas=[roto])

    assert cfg.ollama.modelo == "qwen3:1.7b"
    assert "no se pudo leer" in caplog.text


def test_tipo_invalido_vuelve_al_valor_por_defecto(tmp_path):
    malo = escribir(tmp_path, "malo.toml", '[asistente]\nmax_pedidos = "muchos"\n')

    assert config.cargar(rutas=[malo]).asistente.max_pedidos == 4


def test_url_remota_se_rechaza_sin_permiso(tmp_path, caplog):
    remota = escribir(tmp_path, "remota.toml", '[ollama]\nurl = "http://192.168.1.10:11434"\n')

    assert config.cargar(rutas=[remota]).ollama.url == "http://127.0.0.1:11434"
    assert "no es local" in caplog.text


def test_url_remota_con_permiso_explicito(tmp_path):
    remota = escribir(
        tmp_path,
        "remota.toml",
        '[ollama]\nurl = "http://192.168.1.10:11434/"\npermitir_remoto = true\n',
    )

    assert config.cargar(rutas=[remota]).ollama.url == "http://192.168.1.10:11434"
