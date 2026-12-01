<!--
Sync Impact Report:
- Version change: 1.1.0 -> 2.0.0 (MAJOR: mudança de propósito de catálogo exportador para Orquestrador Multi-Projeto com SDD — Spec Team)
- Modified principles:
  - I. Escopo Multi-Projeto e Mapa Persistente (substitui SSOT de exportação)
  - II. Contratos Cross-Project Antes do Código
  - III. Isolamento de Convenções por Projeto
  - IV. Especialistas sob Demanda e Divulgação Progressiva
  - V. Portões de Qualidade por Projeto
- Added sections: Arquitetura do Workspace (Opção B)
- Removed sections: Motor de Exportação legado (export.py / .ai-core.lock.json)
- Follow-up TODOs: None
-->

# Spec Team Constitution

## Core Principles

### I. Escopo Multi-Projeto e Mapa Persistente

O **Spec Team** atua como camada central de SDD, rules, skills, agentes e MCPs plugada na pasta-mãe de um conjunto de projetos. Antes de especificar ou planejar qualquer funcionalidade, o agente DEVE consultar `.specify/memory/ecosystem-map.md`. Caso o mapa não exista ou esteja desatualizado, a skill `ecosystem-discovery` DEVE ser executada primeiro para inventariar stacks, papéis, comandos e integrações de todos os projetos no escopo.

### II. Contratos Cross-Project Antes do Código

Toda funcionalidade que atravessa mais de um projeto DEVE explicitar na especificação (`spec.md`) a **Multi-Project Impact Matrix** e no plano (`plan.md`) os contratos compartilhados (APIs HTTP/gRPC/GraphQL, eventos/filas, schemas de banco, tipos compartilhados e variáveis de ambiente) em `specs/<feature>/contracts/` antes da implementação. Alterações DEVEM seguir a ordem de dependência: contratos/schemas → serviços produtores/backend → clientes consumidores/frontend.

### III. Isolamento de Convenções por Projeto

Cada projeto no workspace mantém sua própria stack, gerenciador de pacotes, linter, estilo e suíte de testes. É PROIBIDO impor padrões de um projeto em outro projeto irmão. Artefatos de estado do ecossistema (`.specify/memory/ecosystem-map.md`, `specs/`) DEVEM residir na pasta-mãe do workspace, mantendo o repositório `spec-team` limpo e reutilizável entre diferentes conjuntos de projetos.

### IV. Especialistas sob Demanda e Divulgação Progressiva

Skills declarativas DEVEM seguir o padrão `SKILL.md` com carregamento progressivo. Regras permanentes em `.agents/rules/` DEVEM permanecer enxutas e focadas em coordenação multi-projeto. Para tarefas específicas de stack durante a implementação, o Orquestrador DEVE delegar ou consultar os agentes especialistas (`agents/*.md`) e skills técnicas sem poluir o contexto global.

### V. Portões de Qualidade e Rastreabilidade por Task

Nenhuma feature cross-project é considerada concluída até que os testes, build e verificações (lint/typecheck) de **cada projeto modificado** tenham sido executados e validados. Além disso:
- Toda `spec.md` DEVE declarar `tags` (funcionalidade e projetos envolvidos) e manter atualizada a tabela `## Modified Files` com todos os arquivos alterados ao longo do ciclo de vida.
- Durante `/speckit-implement`, **cada task concluída (`T###`) DEVE gerar um commit individual** contendo a referência da spec e da task (`[ref: <###-feature> | T###]`), com o hash registrado em `tasks.md`.
- Alterações no próprio `spec-team` DEVEM passar por `pnpm test` (`init-workspace.sh --dry-run` + `scripts/publish.py --dry-run`).

## Arquitetura do Workspace (Opção B)

- **Pasta-mãe (Workspace aberto no `agy` / `opencode`):**
  - Links simbólicos gerenciados por `init-workspace.sh`: `AGENTS.md`, `GEMINI.md`, `.agents/`, `.specify/{templates,scripts,integrations,init-options.json,integration.json}`.
  - Estado local do ecossistema: `.specify/memory/constitution.md`, `.specify/memory/ecosystem-map.md` e `specs/<feature>/`.
- **Repositório `spec-team`:**
  - `init-workspace.sh`: bootstrap de conexão na pasta-mãe.
  - `.agents/`: `agents/` (especialistas por domínio), `rules/` (regras multi-projeto e ciclo SDD) e `skills/` (`ecosystem-discovery` e fluxo `speckit-*`).
  - `mcp/`: servidores MCP locais (ex: `db-inspector.py`).
  - `external/`: submódulos de referência da comunidade.

## Governance

Esta constituição prevalece sobre convenções informais ou configurações locais de ferramentas. Qualquer exceção a um princípio DEVE ser explicitamente justificada e documentada.

- **Política de Versionamento (`MAJOR.MINOR.PATCH`):** `MAJOR` para mudança ou remoção incompatível de princípios; `MINOR` para novos princípios ou seções; `PATCH` para clarificações e ajustes editoriais.

**Version**: 2.0.0 | **Ratified**: 2026-11-19 | **Last Amended**: 2026-12-01
