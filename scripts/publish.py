#!/usr/bin/env python3
"""
publish.py — Registra os servidores MCP locais do Spec Team nas IAs da máquina.

Uso:
  python3 scripts/publish.py                     # publica para todas as IAs
  python3 scripts/publish.py --dry-run           # apenas preview
  python3 scripts/publish.py --target antigravity
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent.parent
MCP_DIR = REPO_ROOT / "mcp"
DEFAULT_PYTHON = sys.executable

HOME = Path(os.path.expanduser("~"))
CONFIG_DIRS: dict[str, Path] = {
    "claude": HOME / ".config" / "claude.json",
    "antigravity": HOME / ".gemini" / "antigravity" / "mcp_config.json",
    "opencode-mcp": HOME / ".config" / "opencode" / "mcp.json",
    "cursor": HOME / ".cursor" / "mcp.json",
}


def find_python_servers(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    return sorted(directory.glob("*.py"))


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9_-]", "", name.lower().replace(" ", "-"))


def build_mcp_servers() -> dict[str, dict[str, Any]]:
    servers: dict[str, dict[str, Any]] = {}
    for py_file in find_python_servers(MCP_DIR):
        name = _slug(py_file.stem)
        servers[name] = {
            "type": "python",
            "command": str(DEFAULT_PYTHON),
            "args": [str(py_file)],
            "env": {},
            "description": f"MCP local (Spec Team): {py_file.name}",
        }
    return servers


def _merge_json_mcp(path: Path, key: str, servers: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, Any] = {}
    if path.exists():
        try:
            existing = json.loads(path.read_text())
        except Exception:
            existing = {}
    existing[key] = {**existing.get(key, {}), **servers}
    path.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n")


def publish_claude(config: dict[str, Any]) -> None:
    _merge_json_mcp(CONFIG_DIRS["claude"], "mcpServers", config["mcpServers"])
    print(f"  ✅ Claude Code  → {CONFIG_DIRS['claude']}")


def publish_antigravity(config: dict[str, Any]) -> None:
    _merge_json_mcp(CONFIG_DIRS["antigravity"], "mcpServers", config["mcpServers"])
    print(f"  ✅ AntiGravity  → {CONFIG_DIRS['antigravity']}")


def publish_opencode_mcp(config: dict[str, Any]) -> None:
    oc_servers = {
        name: {
            "type": "local",
            "command": [cfg["command"], *cfg.get("args", [])],
            "enabled": True,
            **({"environment": cfg["env"]} if cfg.get("env") else {}),
        }
        for name, cfg in config["mcpServers"].items()
    }
    _merge_json_mcp(CONFIG_DIRS["opencode-mcp"], "mcp", oc_servers)
    print(f"  ✅ OpenCode MCP → {CONFIG_DIRS['opencode-mcp']}")


def publish_cursor(config: dict[str, Any]) -> None:
    _merge_json_mcp(CONFIG_DIRS["cursor"], "mcpServers", config["mcpServers"])
    print(f"  ✅ Cursor       → {CONFIG_DIRS['cursor']}")


ALL_TARGETS = {
    "claude": publish_claude,
    "antigravity": publish_antigravity,
    "opencode": publish_opencode_mcp,
    "cursor": publish_cursor,
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Registra servidores MCP locais do Spec Team nas IAs da máquina.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Exibe o JSON sem gravar arquivos.")
    parser.add_argument(
        "--target",
        type=str,
        choices=[*ALL_TARGETS, "all"],
        default="all",
        help="Alvo para publicar (default: all).",
    )
    parser.add_argument("--verbose", action="store_true", help="Exibe os arquivos encontrados.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.verbose:
        print(f"📁 MCPs Python: {[p.name for p in find_python_servers(MCP_DIR)]}\n")

    config_mcp = {"mcpServers": build_mcp_servers()}
    if args.dry_run:
        print(json.dumps(config_mcp, indent=2, ensure_ascii=False))
        return 0

    targets = list(ALL_TARGETS) if args.target == "all" else [args.target]
    print("📦 Registrando MCP Servers do Spec Team...")
    for t in targets:
        ALL_TARGETS[t](config_mcp)
    print(f"\n🔗 {len(config_mcp['mcpServers'])} servidor(es) MCP registrados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
