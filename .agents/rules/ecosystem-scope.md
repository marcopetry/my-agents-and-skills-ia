# Regra: Escopo Multi-Projeto (Ecosystem Scope)

1. **Reconhecimento do Escopo**:
   - Este workspace agrupa múltiplos projetos na mesma pasta raiz (`<company-folder>/`).
   - Ignore pastas de infraestrutura de IA (`spec-team/`, `.agents/`, `.specify/`, `specs/`) ao listar os projetos de negócio do usuário.
   - Reconheça `<company-folder>-specs/` (ex.: `*-specs/`) como o **repositório Git de Documentação Viva e Especificações** (onde residem `memory/` e `specs/`, acessíveis também via symlinks `.specify/memory/` e `specs/` na raiz). Mantenha-o mapeado e atualizado como documentação viva do ecossistema.
   - Antes de propor alterações arquiteturais ou planejar features, consulte `.specify/memory/ecosystem-map.md`. Caso não exista ou falte algum projeto novo, ative a skill `ecosystem-discovery`.

2. **Isolamento e Padrões por Projeto**:
   - Nunca imponha o estilo, linter, gerenciador de pacotes ou padrões de um projeto em outro projeto irmão.
   - Antes de editar ou planejar mudanças em um projeto, consulte `.specify/memory/standards-registry.md` (ou a coluna `Standards Ref` em `ecosystem-map.md`) e leia `./<projeto>/PROJECT_STANDARDS.md` caso exista.
   - Se um projeto recém-inserido ainda não tiver `PROJECT_STANDARDS.md`, sugira acionar o agente `project-standards-architect` (`.agents/agents/project-standards-architect.md`) para discutir e documentar os padrões antes da primeira implementação.
   - Ao trabalhar dentro de um projeto específico, verifique também seu `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile` ou `AGENTS.md`/`README.md` local.

3. **Verificação por Projeto**:
   - Toda alteração cross-project só é considerada concluída quando os testes, build e typecheck/lint de **cada projeto modificado** forem executados e passarem.
