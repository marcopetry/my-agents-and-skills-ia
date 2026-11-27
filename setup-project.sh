#!/usr/bin/env bash
# ============================================================================
# setup-project.sh
#
# Uso:
#   ./setup-project.sh <agent-name>
#
#   Exemplo:
#     ./setup-project.sh senior-frontend    # usa agents/senior-frontend.md
#
# Descrição:
#   Cria ou atualiza os links simbólicos de instruções do projeto apontando
#   para os agentes centralizados no ai-core. Deve ser executado dentro do
#   diretório raiz de qualquer projeto de desenvolvimento.
#
#   Links criados:
#     .github/copilot-instructions.md  -> ai-core/agents/<agent>.md
#     .claude-instructions.md          -> ai-core/agents/<agent>.md
#     AGENTS.md                        -> ai-core/agents/<agent>.md
# ============================================================================

set -euo pipefail

# ---------------------------------------------------------------------------
# Configurações
# ---------------------------------------------------------------------------

# Caminho absoluto para o repositório ai-core na sua máquina.
# Altere AI_CORE_HOME abaixo para o caminho real do seu monorepo.
AI_CORE_HOME="$HOME/Documents/my-agents-and-skills-ia"

# Caminho relativo (usado para fallback se AI_CORE_HOME não existir)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_AI_CORE="$SCRIPT_DIR"

# ---------------------------------------------------------------------------
# Funções auxiliares
# ---------------------------------------------------------------------------

usage() {
    echo "Uso: $0 <agent-name>"
    echo ""
    echo "Parâmetros:"
    echo "  agent-name    Nome do arquivo de agente em ai-core/agents/ (sem .md)"
    echo ""
    echo "Exemplos:"
    echo "  $0 senior-frontend"
    echo "  $0 backend-python"
    exit 1
}

log()  { printf "🔗 \033[1;34m%s\033[0m\n" "$*" >&2; }
warn() { printf "⚠️  \033[1;33m%s\033[0m\n" "$*" >&2; }
err()  { printf "❌ \033[1;31m%s\033[0m\n" "$*" >&2; exit 1; }

# ---------------------------------------------------------------------------
# Validações
# ---------------------------------------------------------------------------

# Nome do agente
AGENT_NAME="${1:-}"
if [[ -z "$AGENT_NAME" ]]; then
    usage
fi

# Localiza o ai-core
if [[ -d "$AI_CORE_HOME" ]]; then
    AI_CORE="$AI_CORE_HOME"
elif [[ -d "$DEFAULT_AI_CORE" ]]; then
    AI_CORE="$DEFAULT_AI_CORE"
else
    err "Não foi possível localizar o diretório ai-core. Verifique AI_CORE_HOME no script."
fi

AGENT_FILE="$AI_CORE/agents/${AGENT_NAME}.md"
if [[ ! -f "$AGENT_FILE" ]]; then
    err "Agente não encontrado: $AGENT_FILE"
fi

log "Usando agente: $AGENT_FILE"

# ---------------------------------------------------------------------------
# Criação dos links simbólicos
# ---------------------------------------------------------------------------

PROJECT_ROOT="$(pwd)"
log "Configurando projeto em: $PROJECT_ROOT"
log ""

# 1. .github/copilot-instructions.md
if [[ ! -d ".github" ]]; then
    mkdir -p ".github"
    log "  📁 .github/ criado"
fi
ln -sf "$AGENT_FILE" ".github/copilot-instructions.md"
log "  ✅ .github/copilot-instructions.md -> $AGENT_NAME.md"

# 2. .claude-instructions.md
ln -sf "$AGENT_FILE" ".claude-instructions.md"
log "  ✅ .claude-instructions.md -> $AGENT_NAME.md"

# 3. AGENTS.md (padrão OpenCode)
ln -sf "$AGENT_FILE" "AGENTS.md"
log "  ✅ AGENTS.md -> $AGENT_NAME.md"

# ---------------------------------------------------------------------------
# Verificação final
# ---------------------------------------------------------------------------

echo ""
log "🎯 Projeto configurado com o agente '$AGENT_NAME'!"
log "    Links criados:"
ls -la \
    ".github/copilot-instructions.md" \
    ".claude-instructions.md" \
    "AGENTS.md" 2>/dev/null
