# Regra: Ciclo de Vida SDD (Tags, Commits por Task e Rastreio de Arquivos)

Todo fluxo SDD (`/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`) neste workspace DEVE seguir estas três regras obrigatórias:

## 1. Tags de Funcionalidade e Projetos na Spec (`spec.md`)
- Toda `spec.md` DEVE iniciar com metadados/frontmatter contendo:
  - `tags`: palavras-chave da funcionalidade **e** os nomes dos projetos envolvidos (ex.: `tags: [autenticacao, jwt, backend-api, frontend-web]`).
  - `projects`: lista explícita das pastas de projetos impactados.

## 2. Um Commit por Task com Referência (`tasks.md`)
- Durante `/speckit-implement`, **cada task concluída (`T###`) DEVE gerar um commit separado** no repositório Git do projeto correspondente (e alterações de documentação/specs ficam no repositório `<company-folder>-specs/`).
- A mensagem de commit DEVE incluir a referência da spec e da task:
  - Formato: `<type>(<project-ou-escopo>): <descrição curta> [ref: <###-feature-name> | T###]`
  - Exemplo: `feat(backend-api): add refresh token endpoint [ref: 001-auth-flow | T004]`
- Após o commit, registre o hash curto (`<sha>`) na própria linha da task em `tasks.md` (ex.: ``- [x] T004 ... (`a1b2c3d`)``).

## 3. Lista de Arquivos Modificados na Spec (`spec.md`)
- Toda `spec.md` DEVE manter uma seção **`## Modified Files`** (Arquivos Modificados) atualizada ao longo do ciclo de vida da feature (especialmente durante `/speckit-implement`).
- Cada entrada deve registrar: **Projeto**, **Caminho do Arquivo**, **Ação** (`created` | `modified` | `deleted`), **Task (`T###`)** e **Commit Ref (`<sha>`)**, permitindo consulta rápida em revisões, `/speckit-converge` ou rollbacks.
