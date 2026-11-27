# 🧠 AI Core — `my-agents-and-skills-ia`

Repositório central (**Single Source of Truth**) para gerenciar, versionar e distribuir **agentes**, **skills** (MCP servers e `SKILL.md`) e **scripts** de automação relacionados a Inteligência Artificial, permitindo reutilizá-los de forma simples e modular em qualquer projeto.

---

## 🎯 Propósito do Projeto

Trabalhar com múltiplos projetos e múltiplas ferramentas de IA (como **Antigravity / `agy`** e **OpenCode**) gera um problema comum: **duplicação e inconsistência** de prompts, regras de código, skills e servidores MCP espalhados por dezenas de repositórios.

Este projeto resolve isso centralizando tudo em um único lugar com três objetivos principais:

1. **Fonte Única da Verdade (SSOT):** Editar um agente, regra ou skill uma única vez e propagar para qualquer projeto ou ferramenta.
2. **Separação por Responsabilidades:** Evitar um "super-agente" genérico que infla a janela de contexto. Cada agente e skill tem um escopo claro (Frontend, Backend, Arquitetura, Dados, QA, etc.), permitindo levar para cada projeto **apenas o que faz sentido**.
3. **Exportação Multi-Ferramenta (`agy` e `opencode`):** Adaptar e exportar facilmente os mesmos artefatos para o formato e estrutura esperados pelo **Antigravity (`agy`)** e pelo **OpenCode** (além de compatibilidade legada com Claude Code e Cursor).

---

## 📂 Estrutura do Repositório

### Estrutura Atual

```text
my-agents-and-skills-ia/
├── agents/                     # Definições de agentes por responsabilidade (*.md)
│   ├── backend-python.md       # Especialista em FastAPI, SQLAlchemy, Pydantic, DDD
│   └── senior-frontend.md      # Especialista em React, TypeScript, Next.js, a11y
├── skills/                     # Skills locais executáveis (ex.: servidores MCP em Python)
│   └── db-inspector.py
├── external/                   # Submódulos Git de terceiros (somente leitura)
│   ├── antfu-skills/           # Skills/instruções da comunidade (Vite, Vue, Vitest, etc.)
│   ├── community-subagents/    # Subagentes prontos por especialidade
│   └── vercel-skills/          # Skills oficiais Vercel / React / Next.js
├── external-skills/            # Skills/servidores MCP externos (Node/Python/Rust)
├── .agents/                    # Customizações nativas no padrão Antigravity (agy)
│   └── skills/speckit-*/       # Skills do fluxo SpecKit
├── .opencode/                  # Artefatos locais no padrão OpenCode
│   └── plans/
├── scripts/
│   └── publish.py              # Publicador global (MCP servers + agentes)
├── setup-project.sh            # Script para vincular um agente a um projeto via symlinks
└── package.json                # Atalhos via pnpm (publish, test, setup)
```

---

## 🚀 Como Usar Hoje

### 1. Vincular um agente a um projeto específico

No diretório raiz do projeto de destino, execute o `setup-project.sh` informando o nome do agente (sem `.md`):

```bash
# Exemplo: configurando um projeto com o agente de frontend
/caminho/para/my-agents-and-skills-ia/setup-project.sh senior-frontend
```

O que ele faz atualmente:
- Cria links simbólicos (`ln -sf`) apontando para `agents/<agent-name>.md`:
  - `AGENTS.md` (lido por **OpenCode** e **Antigravity / `agy`**)
  - `.github/copilot-instructions.md`
  - `.claude-instructions.md`

### 2. Publicar globalmente na máquina

Para registrar servidores MCP (`skills/` e `external-skills/`) e agentes globalmente:

```bash
# Via pnpm
pnpm publish

# Ou diretamente via Python
python3 scripts/publish.py

# Preview (dry-run) dos servidores MCP detectados
pnpm test
# ou
python3 scripts/publish.py --dry-run --verbose
```

Destinos atuais do `scripts/publish.py`:
- **OpenCode:** `~/.config/opencode/mcp.json` e `~/.config/opencode/agents/`
- **Antigravity (`agy`):** `~/.gemini/antigravity/mcp_config.json` e `~/.gemini/antigravity/agents/`
- **Claude Code:** `~/.config/claude.json` e `~/.claude-instructions.md`
- **Cursor:** `~/.cursor/mcp.json` e `~/.cursor/rules/`

---

## 🏗️ Plano Arquitetural

Para evoluir o repositório de um conjunto inicial de scripts para uma plataforma modular de distribuição de agentes, skills e scripts — com foco em **separação por responsabilidades**, **cópia/vínculo fácil por projeto** e **exportação nativa para `agy` e `opencode`** — propõe-se a arquitetura abaixo.

### 1. Princípios Arquiteturais

| Princípio | Descrição |
| :--- | :--- |
| **Single Source of Truth (SSOT)** | Todo agente, skill e script vive em uma estrutura canônica única. Nenhum arquivo de destino (`AGENTS.md`, `.agents/`, `.opencode/`) deve ser editado manualmente nos projetos consumidores sem passar pelo fluxo de sincronização. |
| **Separação por Responsabilidades** | Agentes são organizados por domínio/papel (`frontend`, `backend`, `architecture`, `qa`, `devops`, `data`). Um projeto importa apenas os papéis necessários, mantendo o contexto da IA enxuto e preciso. |
| **Progressive Disclosure** | Para skills (`SKILL.md`), apenas nome e descrição ficam no contexto inicial; instruções completas são carregadas sob demanda pela ferramenta (nativo no `agy` e suportado via estrutura modular no `opencode`). |
| **Adapter Pattern por Ferramenta** | A lógica de negócio (catálogo de agentes/skills) é agnóstica de ferramenta. Cada alvo (`agy`, `opencode`) possui um **Adapter** responsável por traduzir e gravar os arquivos no layout e formato exigidos. |
| **Dual Mode (Symlink vs. Copy)** | **Symlink** para projetos pessoais (atualização instantânea) e **Cópia limpa** para projetos em equipe/CI que exigem arquivos commitados no Git. |

---

### 2. Arquitetura Alvo & Fluxo de Exportação

```mermaid
flowchart LR
    subgraph SRC["📦 Fonte Canônica (my-agents-and-skills-ia)"]
        A["agents/<br/>(autorais por papel)"]
        S["skills/<br/>(SKILL.md + MCPs)"]
        EXT["external/<br/>(submódulos Git)"]
        SC["scripts/<br/>(automações)"]
        P["profiles/<br/>(bundles por stack)"]
    end

    subgraph CORE["⚙️ Motor de Exportação (CLI)"]
        RES["Resolver<br/>(seleciona agentes, skills,<br/>scripts e dependências)"]
        ADP_AGY["Adapter: agy"]
        ADP_OC["Adapter: opencode"]
    end

    subgraph TGT_PROJ["📁 Projeto Destino (Local)"]
        AGY_L[".agents/skills/<br/>.agents/rules/<br/>AGENTS.md / GEMINI.md"]
        OC_L[".opencode/agents/<br/>.opencode/skills/<br/>AGENTS.md"]
    end

    subgraph TGT_GLOB["🌐 Máquina (Global)"]
        AGY_G["~/.gemini/config/<br/>~/.gemini/antigravity/"]
        OC_G["~/.config/opencode/"]
    end

    A & S & EXT & SC & P --> RES
    RES --> ADP_AGY
    RES --> ADP_OC

    ADP_AGY -->|"copy ou symlink"| AGY_L
    ADP_AGY -->|"publish global"| AGY_G

    ADP_OC -->|"copy ou symlink"| OC_L
    ADP_OC -->|"publish global"| OC_G
```

---

### 3. Organização por Responsabilidades (Estrutura Proposta)

Em vez de manter todos os arquivos planos, os artefatos são agrupados por **domínio de responsabilidade** e acompanhados de metadados leves (YAML frontmatter):

```text
my-agents-and-skills-ia/
├── agents/
│   ├── core/                   # Regras universais (git, segurança, estilo base)
│   ├── frontend/               # senior-frontend.md, a11y-reviewer.md
│   ├── backend/                # backend-python.md, api-architect.md
│   ├── data/                   # sql-specialist.md
│   └── qa/                     # test-engineer.md, code-reviewer.md
├── skills/
│   ├── instructions/           # Skills declarativas no padrão SKILL.md
│   │   ├── speckit-*/
│   │   └── code-review/SKILL.md
│   └── mcp/                    # Servidores MCP executáveis (Python/Node)
│       └── db-inspector.py
├── external/                   # Submódulos Git de agentes/skills prontas (somente leitura)
│   ├── antfu-skills/
│   ├── community-subagents/
│   └── vercel-skills/
├── scripts/
│   ├── export.py               # Nova CLI unificada de exportação por projeto
│   ├── publish.py              # Publicação global na máquina
│   └── tools/                  # Scripts utilitários reutilizáveis entre projetos
├── profiles/                   # Receitas prontas (bundles) por tipo de projeto
│   ├── fullstack-nextjs-python.yaml
│   ├── python-api.yaml
│   └── frontend-react.yaml
└── README.md
```

#### Padrão de Metadados (Frontmatter)

Cada agente em `agents/<dominio>/<nome>.md` pode declarar metadados no topo para facilitar descoberta, filtragem e mapeamento pelos adapters:

```yaml
---
name: senior-frontend
role: frontend
description: Especialista em React, TypeScript, Next.js e acessibilidade.
targets: [agy, opencode]
skills: [frontend-testing]      # Skills recomendadas para acompanhar este agente
always_on: false                # Se true, entra nas regras globais do projeto (AGENTS.md)
---
```

---

### 4. Mapeamento dos Adapters (`agy` e `opencode`)

#### Adapter `agy` (Antigravity)

| Origem no `ai-core` | Destino no Projeto (`--scope project`) | Destino Global (`--scope global`) | Observação |
| :--- | :--- | :--- | :--- |
| `agents/core/*.md` | `AGENTS.md` ou `.agents/rules/*.md` | `~/.gemini/config/` | Regras base do workspace |
| `agents/<role>/<agent>.md` | `.agents/rules/<agent>.md` | `~/.gemini/antigravity/agents/` | Regras por responsabilidade |
| `skills/instructions/<skill>/` | `.agents/skills/<skill>/SKILL.md` | `~/.gemini/config/skills/<skill>/` | Descoberta progressiva nativa |
| `skills/mcp/*.py` | `mcp_config.json` (se local) | `~/.gemini/antigravity/mcp_config.json` | Servidores MCP |
| `scripts/tools/*` | `.agents/scripts/` (opcional) | — | Scripts auxiliares do projeto |

#### Adapter `opencode`

| Origem no `ai-core` | Destino no Projeto (`--scope project`) | Destino Global (`--scope global`) | Observação |
| :--- | :--- | :--- | :--- |
| `agents/core/*.md` | `AGENTS.md` | `~/.config/opencode/AGENTS.md` | Instruções principais do projeto |
| `agents/<role>/<agent>.md` | `.opencode/agents/<agent>.md` | `~/.config/opencode/agents/<agent>.md` | Subagentes/papéis especializados |
| `skills/instructions/<skill>/` | `.opencode/skills/<skill>/SKILL.md` | `~/.config/opencode/skills/<skill>/` | Skills disponíveis no OpenCode |
| `skills/mcp/*.py` | `opencode.json` / `.opencode/mcp.json` | `~/.config/opencode/mcp.json` | Servidores MCP |

---

### 5. Interface da CLI de Exportação (Design Alvo)

A evolução do `setup-project.sh` para uma CLI única (`export.py` ou `ai-core` CLI) permitirá copiar ou vincular agentes e skills por responsabilidade com um comando simples dentro de qualquer projeto:

```bash
# Exportar agentes específicos para agy e opencode (cópia limpa para versionar no repo)
ai-core export \
  --to /caminho/do/projeto \
  --targets agy,opencode \
  --agents frontend/senior-frontend,backend/backend-python \
  --mode copy

# Exportar usando um perfil pré-definido (via symlink para desenvolvimento pessoal)
ai-core export \
  --to . \
  --targets agy,opencode \
  --profile fullstack-nextjs-python \
  --mode symlink

# Exportar apenas uma responsabilidade inteira + skills associadas
ai-core export \
  --to . \
  --targets agy,opencode \
  --role backend \
  --with-skills

# Exportar seletivamente itens de submódulos em external/ sem levar agentes autorais
ai-core export \
  --to /caminho/do/projeto \
  --targets agy,opencode \
  --skills external:vercel-skills/react-best-practices,external:antfu-skills/vitest \
  --agents external:community-subagents/playwright-expert \
  --mode symlink
```

#### Comportamento esperado dos modos:
- **`--mode copy` (Padrão recomendado para times):** Copia os arquivos selecionados e gera um manifesto leve (ex.: `.ai-core.lock.json`) registrando origem, versão/hash e data da cópia, permitindo atualizar depois com `ai-core sync`.
- **`--mode symlink` (Recomendado para uso solo):** Cria symlinks apontando diretamente para `my-agents-and-skills-ia`, garantindo que qualquer melhoria no repositório central reflita imediatamente em todos os projetos.

---

### 6. Roadmap de Implementação

- [ ] **Fase 1 — Taxonomia & Metadados:** Reorganizar `agents/` em subpastas por responsabilidade (`core/`, `frontend/`, `backend/`, `qa/`, `data/`) e adicionar frontmatter YAML padrão nos arquivos `.md` e `SKILL.md`.
- [ ] **Fase 2 — Motor de Exportação (`export.py`):** Implementar a CLI com suporte a `--targets agy,opencode`, seleção por `--agents`, `--role` ou `--profile`, e modos `--mode copy|symlink`.
- [ ] **Fase 3 — Perfis & Manifesto (`profiles/` + `.ai-core.lock.json`):** Criar perfis compostos por stack e comando `sync` para detectar e atualizar arquivos copiados que ficaram desatualizados em relação ao central.
- [ ] **Fase 4 — Validação Automatizada:** Adicionar checks (`pnpm test` / CI) para validar frontmatter dos agentes, estrutura dos `SKILL.md`, links quebrados e schemas de configuração MCP.
