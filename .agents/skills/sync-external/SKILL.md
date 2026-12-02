---
name: sync-external
description: Atualiza os submódulos em external/ e recria do zero os symlinks de agents, skills e rules externos em .agents/ (preservando os arquivos nativos do spec-team). Use quando o usuário pedir para atualizar ou sincronizar agentes, skills ou rules externos.
---

# Sync External (`agents`, `skills`, `rules`)

Esta skill atualiza os submódulos em `external/` e recria do zero todos os symlinks externos em `.agents/agents/`, `.agents/skills/` e `.agents/rules/`, preservando os arquivos nativos do `spec-team`.

## Quando usar

- Após atualizar os submódulos (`external/community-subagents`, `external/vercel-skills`, `external/antfu-skills`).
- Quando um symlink externo estiver quebrado ou faltando em `.agents/`.
- Quando o usuário pedir para atualizar ou ressincronizar os agentes, skills e rules externos.

## Como executar

1. **Para atualizar submódulos + limpar e recriar todos os symlinks externos:**
   ```bash
   python3 spec-team/.agents/skills/sync-external/scripts/sync_external.py --update
   ```
   *(Se estiver rodando dentro da pasta `spec-team/`, execute `pnpm update:external` ou `python3 .agents/skills/sync-external/scripts/sync_external.py --update`.)*

2. **Para apenas recriar os symlinks a partir do estado atual de `external/` (sem fetch remoto):**
   ```bash
   python3 .agents/skills/sync-external/scripts/sync_external.py
   ```

3. **Para validar se todos os exports estão íntegros e sem symlinks quebrados:**
   ```bash
   python3 .agents/skills/sync-external/scripts/sync_external.py --check
   ```

## Comportamento garantido

- Remove todos os symlinks existentes em `.agents/agents/`, `.agents/skills/` e `.agents/rules/` antes de recriar, eliminando órfãos de versões antigas.
- Exporta `agents` e `rules` externos com sufixo `.ext.md` (ex.: `react-expert.ext.md`) e pastas de `skills` com sufixo `.ext` (ex.: `vue.ext/SKILL.md`).
- Nunca remove nem sobrescreve arquivos ou pastas nativas do `spec-team`.
- Valida ao final que não restou nenhum symlink quebrado.
