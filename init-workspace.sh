#!/usr/bin/env bash
set -euo pipefail

# init-workspace.sh
# Conecta este repositório (como subpasta) à pasta-mãe onde estão os projetos do ecossistema.
# Uso: dentro da pasta-mãe (ou de qualquer lugar), execute:
#   ./my-agents-and-skills-ia/init-workspace.sh [--dry-run] [--force]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_NAME="$(basename "$SCRIPT_DIR")"
PARENT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

DRY_RUN=false
FORCE=false

for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=true ;;
    --force)   FORCE=true ;;
    -h|--help)
      echo "Uso: $0 [--dry-run] [--force]"
      echo ""
      echo "Pluga este repositório ($REPO_NAME) na pasta-mãe ($PARENT_DIR)"
      echo "criando links simbólicos para AGENTS.md, GEMINI.md, .agents/ e .specify/."
      echo ""
      echo "Opções:"
      echo "  --dry-run  Mostra o que seria criado sem alterar arquivos"
      echo "  --force    Substitui links/arquivos existentes na pasta-mãe"
      exit 0
      ;;
    *)
      echo "Argumento desconhecido: $arg" >&2
      exit 1
      ;;
  esac
done

log() { echo "[init-workspace] $*"; }

link_item() {
  local src="$1"
  local dest="$2"
  local rel_src

  # Caminho relativo a partir da pasta onde o symlink vai morar
  rel_src="$(python3 -c "import os, sys; print(os.path.relpath(sys.argv[1], os.path.dirname(sys.argv[2])))" "$src" "$dest")"

  if [ -L "$dest" ]; then
    local current_target
    current_target="$(readlink "$dest")"
    if [ "$current_target" = "$rel_src" ]; then
      log "OK (já linkado): $dest -> $rel_src"
      return 0
    fi
    if [ "$FORCE" = false ]; then
      log "AVISO: $dest já é um symlink para '$current_target'. Use --force para sobrescrever."
      return 0
    fi
  elif [ -e "$dest" ]; then
    if [ "$FORCE" = false ]; then
      log "AVISO: $dest já existe e não é symlink. Use --force para substituir."
      return 0
    fi
  fi

  if [ "$DRY_RUN" = true ]; then
    log "[dry-run] ln -sfn $rel_src $dest"
  else
    rm -rf "$dest"
    ln -sfn "$rel_src" "$dest"
    log "Linkado: $dest -> $rel_src"
  fi
}

ensure_dir() {
  local dir="$1"
  if [ "$DRY_RUN" = true ]; then
    [ -d "$dir" ] || log "[dry-run] mkdir -p $dir"
  else
    mkdir -p "$dir"
  fi
}

copy_if_missing() {
  local src="$1"
  local dest="$2"
  if [ -e "$dest" ] && [ "$FORCE" = false ]; then
    log "OK (mantido local): $dest"
    return 0
  fi
  if [ "$DRY_RUN" = true ]; then
    log "[dry-run] cp $src $dest"
  else
    cp "$src" "$dest"
    log "Copiado inicial: $dest"
  fi
}

log "Repositório AI Core : $SCRIPT_DIR"
log "Workspace Raiz (pai): $PARENT_DIR"
[ "$DRY_RUN" = true ] && log "Modo DRY-RUN ativo (nenhuma alteração será feita)."

# 1. Instruções raiz (lidas por agy, OpenCode, etc.)
link_item "$SCRIPT_DIR/AGENTS.md" "$PARENT_DIR/AGENTS.md"
link_item "$SCRIPT_DIR/GEMINI.md" "$PARENT_DIR/GEMINI.md"

# 2. Customizações .agents/ (rules, skills, agents)
link_item "$SCRIPT_DIR/.agents" "$PARENT_DIR/.agents"

# 3. Estrutura .specify/ (templates/scripts compartilhados, memory/ local do ecossistema)
ensure_dir "$PARENT_DIR/.specify"
ensure_dir "$PARENT_DIR/.specify/memory"
ensure_dir "$PARENT_DIR/specs"

for item in templates scripts integrations init-options.json integration.json; do
  if [ -e "$SCRIPT_DIR/.specify/$item" ]; then
    link_item "$SCRIPT_DIR/.specify/$item" "$PARENT_DIR/.specify/$item"
  fi
done

# Constitution inicial local (pode ser customizada por ecossistema sem sujar este repo)
if [ -f "$SCRIPT_DIR/.specify/memory/constitution.md" ]; then
  copy_if_missing "$SCRIPT_DIR/.specify/memory/constitution.md" "$PARENT_DIR/.specify/memory/constitution.md"
fi

# 4. MCP config (se existir)
if [ -f "$SCRIPT_DIR/mcp_config.json" ]; then
  copy_if_missing "$SCRIPT_DIR/mcp_config.json" "$PARENT_DIR/mcp_config.json"
fi

log ""
log "Workspace pronto! Próximos passos:"
log "  1. Abra a pasta '$PARENT_DIR' no Antigravity (agy) ou OpenCode."
log "  2. Peça ao agente para rodar a skill 'ecosystem-discovery' para mapear todos os projetos da pasta."
log "  3. Use o fluxo SDD (/speckit-specify -> /speckit-plan -> /speckit-tasks -> /speckit-implement) para criar features cross-project."
