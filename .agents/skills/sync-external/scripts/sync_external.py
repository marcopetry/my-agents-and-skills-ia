#!/usr/bin/env python3
"""Synchronize external submodule agents, skills, and rules into .agents/."""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path


def find_repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def remove_existing_symlinks(target_dir: Path) -> int:
    removed = 0
    if not target_dir.exists():
        return removed
    for entry in target_dir.iterdir():
        if entry.is_symlink():
            entry.unlink()
            removed += 1
    return removed


def collect_external_exports(repo_root: Path) -> dict[str, list[Path]]:
    agents = sorted((repo_root / "external/community-subagents/agents").glob("*.md"))
    skills: list[Path] = []
    for base in (
        "external/vercel-skills/skills",
        "external/antfu-skills/skills",
    ):
        base_dir = repo_root / base
        if base_dir.is_dir():
            for item in sorted(base_dir.iterdir()):
                if item.is_dir() and (item / "SKILL.md").is_file():
                    skills.append(item)
    rules = sorted((repo_root / "external/antfu-skills/instructions").glob("*.md"))
    return {"agents": agents, "skills": skills, "rules": rules}


def export_name(category: str, src: Path) -> str:
    if category in ("agents", "rules"):
        return f"{src.stem}.ext{src.suffix}"
    return f"{src.name}.ext"


def find_broken_symlinks(agents_root: Path) -> list[Path]:
    broken: list[Path] = []
    for folder in ("agents", "skills", "rules"):
        subdir = agents_root / folder
        if not subdir.exists():
            continue
        for entry in subdir.iterdir():
            if entry.is_symlink() and not entry.exists():
                broken.append(entry)
    return broken


def run_check(repo_root: Path) -> int:
    agents_root = repo_root / ".agents"
    broken = find_broken_symlinks(agents_root)
    exports = collect_external_exports(repo_root)
    missing: list[str] = []

    for category, sources in exports.items():
        target_dir = agents_root / category
        for src in sources:
            dest = target_dir / export_name(category, src)
            if not dest.exists() and not dest.is_symlink():
                missing.append(f".agents/{category}/{dest.name}")

    if broken:
        print("Symlinks quebrados encontrados:")
        for b in broken:
            print(f"  - {b.relative_to(repo_root)}")
    if missing:
        print("Exports externos ausentes:")
        for m in missing:
            print(f"  - {m}")

    if broken or missing:
        return 1

    print(
        f"OK: todos os exports externos validos "
        f"(agents={len(exports['agents'])}, skills={len(exports['skills'])}, rules={len(exports['rules'])})."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync external agents, skills, and rules symlinks into .agents/."
    )
    parser.add_argument(
        "--update",
        action="store_true",
        help="Run git submodule update --init --remote --recursive before syncing.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Only check for broken symlinks or missing external exports.",
    )
    args = parser.parse_args()
    repo_root = find_repo_root()

    if args.check:
        return run_check(repo_root)

    if args.update:
        subprocess.run(
            ["git", "submodule", "update", "--init", "--remote", "--recursive"],
            cwd=repo_root,
            check=True,
        )

    agents_root = repo_root / ".agents"
    exports = collect_external_exports(repo_root)
    total_removed = 0
    total_created = 0
    skipped_native: list[str] = []

    for category, sources in exports.items():
        target_dir = agents_root / category
        target_dir.mkdir(parents=True, exist_ok=True)
        total_removed += remove_existing_symlinks(target_dir)

        for src in sources:
            dest = target_dir / export_name(category, src)
            if dest.exists() or dest.is_symlink():
                skipped_native.append(f".agents/{category}/{dest.name}")
                continue
            rel = os.path.relpath(src, target_dir)
            dest.symlink_to(rel)
            total_created += 1

    broken = find_broken_symlinks(agents_root)
    print(f"Removidos (symlinks antigos): {total_removed}")
    print(f"Criados (symlinks novos)    : {total_created}")
    if skipped_native:
        print(f"Preservados (nativos)       : {', '.join(skipped_native)}")
    if broken:
        print("ERRO: symlinks quebrados encontrados:")
        for b in broken:
            print(f"  - {b.relative_to(repo_root)}")
        return 1

    print("Sync concluido sem symlinks quebrados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
