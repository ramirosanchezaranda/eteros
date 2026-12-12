# eterOS

A Linux distribution with an AI agent built into the system. Image-based (Fedora Atomic / bootc), with its own shell on Hyprland and a system agent (`eterd`) that routes requests between a local model (Ollama) and the cloud, behind explicit permissions, confirmations and an audit log.

> **Status: Phase 0 (lab).** The image and the agent are written; the agent passes its tests against a simulated Ollama. Next: building and booting the image in a VirtualBox test VM. No shell, tools or cloud yet. See the [roadmap](docs/roadmap.md).

*Resumen en español: eterOS es una distro Linux con un agente de IA integrado al sistema. Hoy está en la Fase 0: la imagen y el agente están escritos, y lo que sigue es construirla y probarla en una VM de VirtualBox. Guía: [docs/fase-0-vm.md](docs/fase-0-vm.md).*

## Architecture

```
[Shell (AGS, phase 1): top bar · Spaces · eterAI bar · confirmations]
        │  D-Bus session bus: com.etercore.Eter1
[eterd: systemd user service, Python]
   ├─ Router: Ollama (127.0.0.1) ⇄ Claude API (phase 1)
   ├─ Policy: risk class → confirmation → audit log (phase 1)
   └─ Tools via MCP (phase 1)
[Image: Fedora Atomic (bootc) + Hyprland, built from a Containerfile]
```

- No HTTP server in the agent: the only API is the D-Bus session bus ([ADR-0002](docs/adr/0002-api-dbus-sin-http.md)).
- Ollama only listens on 127.0.0.1.
- Selected text and any external content reach the model as delimited data, never as instructions.

Full design: [docs/arquitectura.md](docs/arquitectura.md).

## Try it (phase 0)

Follow [docs/fase-0-vm.md](docs/fase-0-vm.md): a Fedora Silverblue VM, then

```bash
sudo podman build --build-arg VARIANT=vm -f image/Containerfile -t localhost/eteros-vm:dev .
sudo bootc switch --transport containers-storage localhost/eteros-vm:dev
systemctl reboot
# after reboot
eteros descargar-modelo
eteros preguntar "hola"
```

## Repository

| Folder | What |
|---|---|
| `image/` | Containerfile, build script, system files, variants (`vm`; `nvidia` in phase 1), smoke tests |
| `eterd/` | The system agent: D-Bus API, Ollama provider, `eteros` CLI, tests |
| `shell/` | The desktop shell (phase 1) |
| `mcp/` | Tools the agent can use, with risk classes (phase 1) |
| `docs/` | Architecture, decisions (ADR), roadmap, guides |

## What it is not

Not a new kernel, not a new compositor, not a macOS clone. It ships no Apple fonts, icons, logos, wallpapers or trademarks.

## Development

```bash
cd eterd
uv sync
uv run pytest      # each test starts its own private D-Bus daemon
uv run ruff check .
```

License: to be defined.
