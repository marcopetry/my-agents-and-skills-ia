# Ecosystem Orchestrator — Multi-Project Workspace

Este workspace segue a arquitetura de **Orquestração Multi-Projeto com SDD**.
Leia e siga integralmente as instruções em `AGENTS.md` e as regras em `.agents/rules/`.

Resumo operacional:
- **Repositório de Documentação Viva:** `<company-folder>-specs/` (contendo `memory/` — linkado em `.specify/memory/` — e `specs/`).
- **Mapa do Ecossistema:** `.specify/memory/ecosystem-map.md` (gerado/atualizado pela skill `ecosystem-discovery`).
- **Especificações e Planos:** `<company-folder>-specs/specs/<feature>/` (use `SPECIFY_FEATURE_DIRECTORY=<company-folder>-specs/specs/<feature>` no SpecKit).
- **Execução Cross-Project:** identifique contratos compartilhados antes de editar código, implemente na ordem de dependência (contratos/libs → backend/serviços → frontend/clientes) e valide testes em cada projeto afetado.
