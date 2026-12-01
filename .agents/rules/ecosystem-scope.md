# Regra: Escopo Multi-Projeto (Ecosystem Scope)

1. **Reconhecimento do Escopo**:
   - Este workspace agrupa múltiplos projetos na mesma pasta raiz.
   - Ignore pastas de infraestrutura de IA (`my-agents-and-skills-ia/`, `.agents/`, `.specify/`, `specs/`) ao listar os projetos de negócio do usuário.
   - Antes de propor alterações arquiteturais ou planejar features, consulte `.specify/memory/ecosystem-map.md`. Caso não exista ou falte algum projeto novo, ative a skill `ecosystem-discovery`.

2. **Isolamento de Convenções**:
   - Nunca imponha o estilo, linter, gerenciador de pacotes ou padrões de um projeto em outro projeto irmão.
   - Ao trabalhar dentro de um projeto específico, verifique seu `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile` ou `AGENTS.md`/`README.md` local.

3. **Verificação por Projeto**:
   - Toda alteração cross-project só é considerada concluída quando os testes, build e typecheck/lint de **cada projeto modificado** forem executados e passarem.
