# Regra: Exportação de Agentes, Skills e Rules Externos

1. **Sincronização Obrigatória com `external/`:**
   - Todos os submódulos em `external/` (`community-subagents/agents/*.md`, `vercel-skills/skills/*/SKILL.md`, `antfu-skills/skills/*/SKILL.md` e `antfu-skills/instructions/*.md`) devem estar exportados em `.agents/agents/`, `.agents/skills/` e `.agents/rules/` por meio de **symlinks relativos** (`../../external/...`).
   - Para separar visualmente dos arquivos nativos do `spec-team` e evitar colisões, os exports externos usam o sufixo **`.ext.md`** em `agents/` e `rules/` (ex.: `react-expert.ext.md`) e **`.ext`** nas pastas de `skills/` (ex.: `vue.ext/SKILL.md`).
   - Arquivos e pastas nativos do `spec-team` dentro de `.agents/` (não-symlinks) têm precedência e **nunca** devem ser sobrescritos por itens externos com o mesmo nome.

2. **Integridade dos Symlinks:**
   - Nunca deixe symlinks quebrados dentro de `.agents/` (ex.: após remover, renomear ou atualizar um submódulo em `external/`).
   - Sempre que `external/` for atualizado, modificado ou um novo submódulo for adicionado, execute a skill `sync-external` (ou `pnpm sync:external`) para limpar os symlinks antigos e recriá-los do zero.
   - Valide a integridade verificando que `find -L .agents -type l` não retorna nenhum caminho.
