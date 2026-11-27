<!--
Sync Impact Report:
- Version change: 1.0.0 -> 1.1.0 (MINOR: suporte a catálogos externos em `external/` via submódulos Git e exportação seletiva independente)
- Modified principles:
  - I. Fonte Única da Verdade (SSOT): inclui `external/<submodulo>/` como fonte externa somente-leitura
  - II. Separação por Responsabilidades: proíbe importação em massa de submódulos externos sem filtragem por projeto
- Added sections: None (expandida seção Arquitetura e Estrutura Canônica com camada `external/`)
- Removed sections: None
- Follow-up TODOs: None
-->

# AI Core (my-agents-and-skills-ia) Constitution

## Core Principles

### I. Fonte Única da Verdade (Single Source of Truth — SSOT)

Todo agente, skill (`SKILL.md` e servidores MCP) e script reutilizável próprio DEVE residir em uma estrutura canônica única dentro do repositório `my-agents-and-skills-ia`. Submódulos de terceiros adicionados em `external/<submodulo>/` DEVEM ser tratados como **fontes externas somente-leitura**, versionadas via Git submodule e nunca editadas diretamente. Projetos consumidores NÃO DEVEM editar manualmente artefatos exportados ou vinculados (`AGENTS.md`, `.agents/`, `.opencode/`) sem propagar a alteração a partir da fonte canônica ou pelo fluxo oficial de sincronização.

*Racional:* Eliminar duplicação e divergência de prompts, regras e configurações MCP, mantendo atualizações de submódulos externos limpas via `git submodule update`.

### II. Separação por Responsabilidades (Separation of Concerns)

Agentes DEVEM ser organizados por domínio ou papel específico (`core`, `frontend`, `backend`, `data`, `qa`, entre outros), sendo proibido consolidar múltiplos domínios em "super-agentes" monolíticos que inflam a janela de contexto. Cada projeto consumidor DEVE importar apenas os papéis, skills e perfis estritamente necessários para sua stack — inclusive ao consumir submódulos de `external/`, sendo PROIBIDO exportar catálogos externos inteiros por padrão sem seleção explícita. Todo agente autoral em `agents/<dominio>/<nome>.md` DEVE declarar metadados padronizados em frontmatter YAML (`name`, `role`, `description`, `targets`, `skills`, `always_on`) para descoberta e filtragem determinísticas.

### III. Divulgação Progressiva (Progressive Disclosure)

Skills declarativas DEVEM seguir o padrão `SKILL.md`, expondo apenas nome e descrição no contexto inicial e carregando instruções completas sob demanda pela ferramenta. Servidores MCP e scripts auxiliares NÃO DEVEM injetar instruções extensas no contexto inicial quando puderem ser descobertos ou invocados sob demanda.

### IV. Padrão Adapter Agnóstico de Ferramenta (Tool-Agnostic Adapter Pattern)

O catálogo canônico (agentes, skills, scripts e perfis) DEVE permanecer agnóstico às ferramentas de destino. Toda tradução de layout, formato e caminho de destino para as ferramentas suportadas — primariamente **Antigravity (`agy`)** e **OpenCode (`opencode`)** — DEVE ser encapsulada em Adapters dedicados, mantendo o motor de resolução desacoplado dos formatos específicos de cada ferramenta.

### V. Modo Dual de Distribuição e Rastreabilidade (Dual Mode: Symlink vs. Copy)

O motor de exportação DEVE suportar explicitamente dois modos de distribuição: `symlink` (atualização instantânea para uso individual/local) e `copy` (cópia limpa para versionamento em equipe e CI). Exportações em modo `copy` DEVEM gerar um manifesto de rastreabilidade (ex.: `.ai-core.lock.json`) registrando origem, versão/hash e data da cópia, permitindo detecção de defasagem e atualização controlada via `sync`.

## Arquitetura e Estrutura Canônica

O repositório DEVE convergir para a seguinte separação estrutural entre fonte canônica, motor de exportação e receitas de composição:

- **Fonte Canônica e Catálogos Externos:**
  - **Autoral:** `agents/<dominio>/` (incluindo `core/` para regras universais), `skills/instructions/<skill>/SKILL.md` (skills declarativas), `skills/mcp/` e `external-skills/` (servidores MCP executáveis), `scripts/` (CLI e utilitários) e `profiles/` (bundles declarativos por stack).
  - **Externo (`external/<submodulo>/`):** Submódulos Git de terceiros (ex.: `antfu-skills`, `community-subagents`, `vercel-skills`) descobertos pelo Resolver por convenção (`skills/*/SKILL.md` e `agents/*.md`) sob namespace `external:<submodulo>/<nome>`, permitindo exportação seletiva e independente dos agentes autorais.
- **Motor de Exportação (`Resolver` + `Adapters`):** Uma CLI unificada (`export.py` / `ai-core`) DEVE resolver dependências de forma independente por `--agents`, `--skills`, `--role` ou `--profile` (combinando ou isolando fontes autorais e `external/`) e delegar a gravação aos adapters `agy` e `opencode` nos escopos local (`--scope project`) e global (`--scope global`).
- **Mapeamento de Alvos:**
  - **Adapter `agy`:** Projeto (`AGENTS.md`, `.agents/rules/`, `.agents/skills/`, `mcp_config.json`, `.agents/scripts/`); Global (`~/.gemini/config/`, `~/.gemini/antigravity/agents/`, `~/.gemini/config/skills/`, `~/.gemini/antigravity/mcp_config.json`).
  - **Adapter `opencode`:** Projeto (`AGENTS.md`, `.opencode/agents/`, `.opencode/skills/`, `opencode.json` / `.opencode/mcp.json`); Global (`~/.config/opencode/AGENTS.md`, `~/.config/opencode/agents/`, `~/.config/opencode/skills/`, `~/.config/opencode/mcp.json`).
- **Compatibilidade Legada:** Suporte residual a ferramentas como Claude Code e Cursor PODE ser mantido nos scripts existentes durante a transição, mas NÃO DEVE comprometer o design limpo dos adapters `agy` e `opencode`.

## Fluxo de Desenvolvimento e Portões de Qualidade

Toda alteração em agentes, skills, perfis ou scripts de distribuição DEVE passar por validação automatizada (`pnpm test` / `--dry-run` e futuras checagens de frontmatter, estrutura `SKILL.md`, integridade de links e schemas MCP) antes de ser publicada globalmente ou sincronizada em projetos consumidores. Novas capacidades arquiteturais — incluindo a reorganização taxonômica, a implementação da CLI `export.py`, perfis em `profiles/` e o manifesto `.ai-core.lock.json` — DEVEM ser especificadas e planejadas seguindo o fluxo Spec Kit (`/speckit-specify` → `/speckit-plan` → `/speckit-tasks`), preservando a operacionalidade de `scripts/publish.py` e `setup-project.sh` até a substituição completa.

## Governance

Esta constituição prevalece sobre convenções informais ou configurações locais de ferramentas. Qualquer exceção a um princípio DEVE ser explicitamente justificada e documentada.

- **Procedimento de Emenda:** Alterações exigem justificativa clara, atualização do número de versão semântica, atualização da data `Last Amended` e verificação de impacto nos templates e adapters dependentes.
- **Política de Versionamento (`MAJOR.MINOR.PATCH`):** `MAJOR` para remoção ou redefinição incompatível de princípios; `MINOR` para adição de princípio, seção ou expansão material de governança; `PATCH` para clarificações, correções de redação e refinamentos não semânticos.
- **Revisão de Conformidade:** Revisões de código e especificações DEVEM verificar aderência à Fonte Única da Verdade, separação por responsabilidades, metadados em frontmatter e isolamento de lógica específica de ferramenta na camada de Adapters.

**Version**: 1.1.0 | **Ratified**: 2026-11-19 | **Last Amended**: 2026-11-19
