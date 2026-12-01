#!/usr/bin/env python3
"""
publish.py — Publica skills MCP e agentes para todas as IAs da máquina.

Uso:
  python scripts/publish.py                     # publica para todas as IAs
  python scripts/publish.py --dry-run           # apenas preview
  python scripts/publish.py --target claude     # apenas Claude Code

Alvos automáticos (MCP servers):
  • Claude Code     → ~/.config/claude.json
  • AntiGravity     → ~/.gemini/antigravity/mcp_config.json
  • OpenCode        → ~/.config/opencode/mcp.json
  • Cursor          → ~/.cursor/mcp.json

Agentes publicados globalmente:
  • Claude Code     → ~/.claude-instructions.md        (instruções globais)
  • OpenCode        → ~/.config/opencode/agents/       (agentes)
  • Cursor          → ~/.cursor/rules/                 (regras globais)
  • AntiGravity     → ~/.gemini/antigravity/agents/    (agentes)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
EXTERNAL_SKILLS_DIR = REPO_ROOT / "external-skills"
AGENTS_DIR = REPO_ROOT / "agents"
DEFAULT_PYTHON = sys.executable

HOME = Path(os.path.expanduser("~"))
CONFIG_DIRS: dict[str, Path] = {
    "claude": HOME / ".config" / "claude.json",
    "antigravity": HOME / ".gemini" / "antigravity" / "mcp_config.json",
    "opencode-mcp": HOME / ".config" / "opencode" / "mcp.json",
    "cursor": HOME / ".cursor" / "mcp.json",
}
OPENCODE_AGENTS_DIR = HOME / ".config" / "opencode" / "agents"
CURSOR_RULES_DIR = HOME / ".cursor" / "rules"
ANTIGRAVITY_AGENTS_DIR = HOME / ".gemini" / "antigravity" / "agents"
CLAUDE_INSTRUCTIONS = HOME / ".claude-instructions.md"


# ---------------------------------------------------------------------------
# Discovery helpers
# ---------------------------------------------------------------------------


def find_python_servers(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    return sorted(directory.glob("*.py"))


def find_external_servers(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    entries: list[Path] = []
    for child in directory.iterdir():
        if child.is_dir():
            configs = ["package.json", "pyproject.toml", "setup.cfg", "Cargo.toml"]
            if any((child / c).exists() for c in configs):
                entries.append(child)
    return sorted(entries)


def find_agents() -> list[Path]:
    if not AGENTS_DIR.exists():
        return []
    return sorted(AGENTS_DIR.glob("*.md"))


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9_-]", "", name.lower().replace(" ", "-"))


# ---------------------------------------------------------------------------
# Config builders
# ---------------------------------------------------------------------------


def build_mcp_servers() -> dict[str, dict[str, Any]]:
    servers: dict[str, dict[str, Any]] = {}

    for py_file in find_python_servers(SKILLS_DIR):
        name = _slug(py_file.stem)
        servers[name] = {
            "type": "python",
            "command": str(DEFAULT_PYTHON),
            "args": [str(py_file)],
            "env": {},
            "description": f"Skill local: {py_file.name}",
        }

    for ext_dir in find_external_servers(EXTERNAL_SKILLS_DIR):
        name = _slug(ext_dir.name)
        entry_candidates = [
            ext_dir / "main.py",
            ext_dir / "src" / "main.py",
            ext_dir / "index.py",
            ext_dir / "dist" / "index.js",
            ext_dir / "build" / "index.js",
        ]
        entrypoint: Path | None = None
        for cand in entry_candidates:
            if cand.exists():
                entrypoint = cand
                break

        if entrypoint and entrypoint.suffix == ".py":
            servers[name] = {
                "type": "python",
                "command": str(DEFAULT_PYTHON),
                "args": [str(entrypoint)],
                "env": {},
                "description": f"Skill externa: {ext_dir.name}",
            }
        elif entrypoint and entrypoint.suffix == ".js":
            servers[name] = {
                "type": "node",
                "command": "node",
                "args": [str(entrypoint)],
                "env": {},
                "description": f"Skill externa: {ext_dir.name}",
            }
        else:
            pkg_json = ext_dir / "package.json"
            if pkg_json.exists():
                try:
                    pkg = json.loads(pkg_json.read_text())
                    bin_cmd = pkg.get("bin") or pkg.get("main", "index.js")
                    if isinstance(bin_cmd, dict):
                        bin_cmd = next(iter(bin_cmd.values()))
                    servers[name] = {
                        "type": "node",
                        "command": "node",
                        "args": [str(ext_dir / bin_cmd)],
                        "env": {},
                        "description": f"Skill externa: {ext_dir.name}",
                    }
                except Exception:
                    continue

    return servers


# ---------------------------------------------------------------------------
# Publishers — cada IA tem seu formato
# ---------------------------------------------------------------------------


def publish_claude(config: dict[str, Any]) -> None:
    """~/.config/claude.json — Claude Code e AntiGravity"""
    path = CONFIG_DIRS["claude"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"  ✅ Claude Code / AntiGravity  → {path}")


def publish_opencode_mcp(config: dict[str, Any]) -> None:
    """~/.config/opencode/mcp.json — OpenCode"""
    path = CONFIG_DIRS["opencode-mcp"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"  ✅ OpenCode MCP              → {path}")


def publish_opencode_agents() -> None:
    """Copia agents/*.md para ~/.config/opencode/agents/"""
    agents = find_agents()
    if not agents:
        return
    OPENCODE_AGENTS_DIR.mkdir(parents=True, exist_ok=True)
    for agent_file in agents:
        dest = OPENCODE_AGENTS_DIR / agent_file.name
        shutil.copy2(agent_file, dest)
    names = [a.name for a in agents]
    print(f"  ✅ OpenCode Agents           → {OPENCODE_AGENTS_DIR} ({', '.join(names)})")


def publish_antigravity(config: dict[str, Any]) -> None:
    """~/.gemini/antigravity/mcp_config.json — AntiGravity"""
    path = CONFIG_DIRS["antigravity"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"  ✅ AntiGravity              → {path}")


def publish_cursor(config: dict[str, Any]) -> None:
    """~/.cursor/mcp.json — Cursor"""
    path = CONFIG_DIRS["cursor"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"  ✅ Cursor                   → {path}")


# ---------------------------------------------------------------------------
# Agent publishers — distribui agents/*.md para todas as IAs
# ---------------------------------------------------------------------------


def _agent_header() -> str:
    """Cabeçalho fixo do arquivo de instruções global do Claude."""
    return (
        "# Spec Team — Global Agent Instructions\n"
        "# Este arquivo foi gerado automaticamente por publish.py\n"
        "# Edite os agentes em spec-team/agents/ e rode publish para atualizar.\n\n"
    )


def publish_agents_opencode() -> None:
    """Copia agents/*.md para ~/.config/opencode/agents/"""
    agents = find_agents()
    if not agents:
        return
    OPENCODE_AGENTS_DIR.mkdir(parents=True, exist_ok=True)
    for agent_file in agents:
        dest = OPENCODE_AGENTS_DIR / agent_file.name
        shutil.copy2(agent_file, dest)
    names = [a.name for a in agents]
    print(f"  ✅ OpenCode agents          → {OPENCODE_AGENTS_DIR} ({', '.join(names)})")


def publish_agents_cursor() -> None:
    """Copia agents/*.md para ~/.cursor/rules/"""
    agents = find_agents()
    if not agents:
        return
    CURSOR_RULES_DIR.mkdir(parents=True, exist_ok=True)
    for agent_file in agents:
        dest = CURSOR_RULES_DIR / agent_file.name
        shutil.copy2(agent_file, dest)
    names = [a.name for a in agents]
    print(f"  ✅ Cursor rules             → {CURSOR_RULES_DIR} ({', '.join(names)})")


def publish_agents_antigravity() -> None:
    """Copia agents/*.md para ~/.gemini/antigravity/agents/"""
    agents = find_agents()
    if not agents:
        return
    ANTIGRAVITY_AGENTS_DIR.mkdir(parents=True, exist_ok=True)
    for agent_file in agents:
        dest = ANTIGRAVITY_AGENTS_DIR / agent_file.name
        shutil.copy2(agent_file, dest)
    names = [a.name for a in agents]
    print(f"  ✅ AntiGravity agents       → {ANTIGRAVITY_AGENTS_DIR} ({', '.join(names)})")


def publish_agents_claude() -> None:
    """
    Gera ~/.claude-instructions.md com o conteúdo combinado de todos os
    agentes. Cada agente vira uma seção no arquivo global.
    """
    agents = find_agents()
    if not agents:
        return
    content = _agent_header()
    for agent_file in agents:
        content += agent_file.read_text(encoding="utf-8")
        content += "\n\n---\n\n"
    CLAUDE_INSTRUCTIONS.write_text(content, encoding="utf-8")
    print(f"  ✅ Claude Code instructions → {CLAUDE_INSTRUCTIONS}")


def publish_agents() -> None:
    """Publica agentes em todas as IAs."""
    print("  ── Agentes ──")
    publish_agents_claude()
    publish_agents_opencode()
    publish_agents_cursor()
    publish_agents_antigravity()


ALL_TARGETS = {
    "claude": publish_claude,
    "antigravity": publish_antigravity,
    "opencode": publish_opencode_mcp,
    "cursor": publish_cursor,
}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Publica skills MCP e agentes para todas as IAs da máquina.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Apenas exibe o JSON no terminal, sem salvar.",
    )
    parser.add_argument(
        "--target",
        type=str,
        choices=[*ALL_TARGETS, "all"],
        default="all",
        help="Qual IA publicar: claude, antigravity, opencode, cursor (default: all).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Exibe os arquivos encontrados durante o scan.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.verbose:
        py_skills = find_python_servers(SKILLS_DIR)
        ext_skills = find_external_servers(EXTERNAL_SKILLS_DIR)
        agents = find_agents()
        print(f"📁 Skills Python:      {[p.name for p in py_skills]}")
        print(f"📁 Skills externas:    {[p.name for p in ext_skills]}")
        print(f"📁 Agentes:            {[p.name for p in agents]}")
        print()

    config_mcp = {"mcpServers": build_mcp_servers()}

    if args.dry_run:
        print(json.dumps(config_mcp, indent=2, ensure_ascii=False))
        return 0

    targets = list(ALL_TARGETS) if args.target == "all" else [args.target]

    print("📦 Publicando IA Core...")
    print("  ── MCP Servers ──")
    for t in targets:
        ALL_TARGETS[t](config_mcp)

    publish_agents()

    agent_count = len(find_agents())
    print(f"\n🔗 {len(config_mcp['mcpServers'])} servidor(es) MCP · {agent_count} agente(s) publicados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
