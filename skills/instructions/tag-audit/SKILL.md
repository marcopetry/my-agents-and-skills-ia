---
name: tag-audit
description: Vasculha agentes e skills (autorais em agents/ e skills/, e submódulos em external/) para identificar itens sem tags e propor ou aplicar a categorização correta em frontmatter ou catalog.json.
tags: [dx, governance]
targets: [agy, opencode]
---

# Tag Audit Skill

Use esta skill sempre que o usuário pedir para verificar se há skills ou agentes sem tag, ao adicionar novos submódulos em `external/`, ou ao criar novos arquivos em `agents/` e `skills/`.

## Como Executar a Auditoria

1. Execute o comando de auditoria em JSON a partir da raiz do repositório:
   ```bash
   node bin/cli.mjs --audit-tags --json
   ```
   *(Ou `pnpm audit:tags` para saída legível em texto.)*

2. Analise os dois grupos retornados no JSON:
   - **`internalUntagged`** (`agents/` e `skills/`): itens autorais sem `tags: [...]` no frontmatter YAML.
   - **`externalUntagged`** (`external/<submodulo>/`): skills ou subagentes de terceiros que ainda não estão listados em `catalog.json` (nem em `tags`, nem em `ignored`).

## Regras de Categorização

- **Nunca edite arquivos dentro de `external/`** (são submódulos Git somente-leitura). Toda tag para itens externos DEVE ser registrada em `catalog.json`.
- **Para itens em `internalUntagged`:**
  - Leia o arquivo `.md` ou `SKILL.md` e adicione/atualize o frontmatter YAML no topo com `tags: [<tags-adequadas>]` (ex.: `frontend`, `backend`, `qa`, `devops`, `mobile`, `dx`, `data`).
- **Para itens em `externalUntagged`:**
  - Leia o `SKILL.md` ou `<agent>.md` apenas para entender o propósito.
  - Pergunte ou proponha ao usuário em qual tag de `catalog.json` cada item deve entrar — ou se deve ser adicionado em `"ignored"` (ex.: skills pessoais de terceiros ou utilitários fora do escopo dos seus projetos).
- **Validação final:**
  - Após aplicar as tags, execute novamente `pnpm audit:tags` e `pnpm list:tags` para confirmar que os novos itens aparecem nas tags esperadas.
