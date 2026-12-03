# Regra: Implementação Paralela Multi-Projeto

Apenas na fase de **implementação** (`/speckit-implement`), quando `tasks.md` impactar **2 ou mais projetos**, o agente principal deve atuar como **Coordenador** e executar as tasks em paralelo usando **1 subagente dedicado por projeto** (`invoke_subagent`).

## 1. Papel do Coordenador (Agente Principal)
- Ler `tasks.md`, `plan.md`, `contracts/` e `.specify/memory/ecosystem-map.md`.
- Agrupar as tasks (`T###`) por projeto alvo e organizá-las em **ondas de dependência** (respeitando `cross-project-contracts.md`):
  1. **Onda 1 — Contratos e Schemas compartilhados** (quando existirem alterações em pacotes compartilhados, migrations base ou specs de contrato).
  2. **Onda 2 — Produtores / Backend / Workers** (podem rodar em paralelo entre si).
  3. **Onda 3 — Consumidores / Frontend / Mobile / SDKs** (podem rodar em paralelo entre si; se os contratos em `contracts/` já estiverem fechados e não houver dependência de runtime/código gerado, podem rodar em paralelo com a Onda 2).
- **Centralizar a escrita na documentação viva:** somente o Coordenador edita `tasks.md` (marcando `[x] T### (<sha>)`) e `spec.md` (tabela `## Modified Files`), evitando conflitos de edição concorrente.

## 2. Papel de cada Subagente de Projeto
- Receber do Coordenador:
  - Escopo restrito à pasta do seu projeto (`<projeto>/`) e lista exata de tasks (`T###`).
  - Caminhos de `PROJECT_STANDARDS.md` (se existir), `plan.md` e `contracts/` relevantes.
  - Instrução explícita de **não editar** `tasks.md`, `spec.md` nem arquivos de outros projetos.
- Escolher o subagente especialista compatível com a stack do projeto (ex.: `backend-python`, `senior-backend`, `senior-frontend`, ou `self`/especialista da stack em `.agents/agents/`).
- Para cada task atribuída:
  1. Implementar respeitando os padrões locais do projeto.
  2. Executar testes, lint/typecheck e build do projeto.
  3. Fazer **1 commit por task** no repositório Git do projeto seguindo `sdd-lifecycle.md`:
     `<type>(<projeto>): <descrição curta> [ref: <###-feature-name> | T###]`
- Retornar ao Coordenador um resumo estruturado contendo:
  - Lista de tasks concluídas com seus respectivos `<sha>` de commit.
  - Lista de arquivos (`Projeto`, `Caminho`, `Ação`, `T###`, `<sha>`) para atualizar `## Modified Files`.
  - Resultado dos testes/lint/build executados no projeto.
  - Eventuais falhas ou bloqueios para decisão do Coordenador.
