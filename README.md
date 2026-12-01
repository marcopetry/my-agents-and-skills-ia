# 🧠 Spec Team

Camada plugável de **Orquestração Multi-Projeto com SDD (Spec-Driven Development)**, contendo **agents**, **skills**, **rules** e **MCPs** usados diretamente no workspace para entender e implementar funcionalidades em **todos os projetos** dentro da pasta onde você colocar este repositório.

---

## 🎯 Propósito

Quando você trabalha com um ecossistema de vários repositórios/projetos (ex: `backend-api/`, `frontend-web/`, `worker/`, `shared-contracts/`), desenvolver uma feature raramente toca apenas um projeto.

O **Spec Team** funciona como o **cérebro do workspace** (Opção B): você o coloca dentro da pasta-mãe dos seus projetos, roda `init-workspace.sh`, e todos os **agents**, **skills**, **rules** e **SDDs** passam a operar diretamente sobre todos os projetos daquele escopo — sem exportação para projetos externos.

---

## 📂 Estrutura

```text
pasta-dos-seus-projetos/          # Workspace aberto no agy / OpenCode
├── AGENTS.md                     # (symlink) Instruções do Orquestrador Multi-Projeto
├── GEMINI.md                     # (symlink) Instruções para agy
├── .agents/                      # (symlink) Tudo usado diretamente no workspace
│   ├── agents/                   # Especialistas (project-standards-architect, backend-python, senior-frontend)
│   ├── rules/                    # Regras permanentes (ecosystem-scope, cross-project-contracts, sdd-lifecycle)
│   └── skills/                   # ecosystem-discovery + fluxo speckit-*
├── .specify/                     # Scripts/templates linkados + memory/ local do ecossistema
│   └── memory/
│       ├── constitution.md       # Princípios do Spec Team
│       ├── ecosystem-map.md      # Mapa gerado pela skill ecosystem-discovery
│       └── standards-registry.md # Índice de refs dos padrões de cada projeto
├── specs/                        # Especificações e planos das features (locais do ecossistema)
├── projeto-a/                    # Seu projeto 1 (com PROJECT_STANDARDS.md próprio)
├── projeto-b/                    # Seu projeto 2 (com PROJECT_STANDARDS.md próprio)
└── spec-team/                    # Este repositório
    ├── init-workspace.sh         # Script de bootstrap na pasta-mãe
    ├── mcp/                      # Servidores MCP locais (ex: db-inspector.py)
    ├── scripts/publish.py        # Registra os MCPs locais nas IAs da máquina
    └── external/                 # Submódulos de referência (skills/subagentes da comunidade)
```

---

## 🚀 Como usar em uma pasta de projetos

### 1. Coloque este repositório dentro da pasta dos projetos

```bash
cd /caminho/para/sua-pasta-de-projetos
git clone <url-deste-repo> spec-team
```

### 2. Rode o bootstrap (`init-workspace.sh`)

```bash
./spec-team/init-workspace.sh
```

*(Use `--dry-run` para simular antes, ou `--force` para substituir links existentes.)*

### 3. Abra a pasta-mãe no Antigravity (`agy`) ou OpenCode

Abra `/caminho/para/sua-pasta-de-projetos` como workspace.

### 4. Onboarding e Fluxo SDD Multi-Projeto

1. **Fase 0 — Mapear o escopo (`ecosystem-discovery`):**
   Peça ao agente para rodar a skill `ecosystem-discovery`. Ela gera `.specify/memory/ecosystem-map.md` com stacks, comandos de teste/build e contratos entre os projetos.
2. **Alinhar padrões por projeto (`project-standards-architect`):**
   Na inserção de cada projeto, use o agente `.agents/agents/project-standards-architect.md` para discutir padrões, documentar `<projeto>/PROJECT_STANDARDS.md` e registrar a `ref` (`std:<projeto>@v1.0.0`) em `.specify/memory/standards-registry.md`.
3. **Especificar (`/speckit-specify`):**
   Gera a `spec.md` com `tags` (funcionalidade + projetos), **Multi-Project Impact Matrix** e a tabela **`## Modified Files`**.
4. **Planejar (`/speckit-plan`) e Quebrar em Tasks (`/speckit-tasks`):**
   Define a ordem de execução por dependência (`shared` → `backend` → `frontend`) e tasks tagueadas por projeto.
5. **Implementar (`/speckit-implement`):**
   Executa cada task gerando **1 commit por task com referência** (`[ref: <###-feature> | T###]`), atualiza `## Modified Files` na `spec.md` e valida testes em cada projeto modificado.

---

## 🔌 Scripts & MCPs

```bash
# Validar bootstrap e detecção de MCPs (dry-run)
pnpm test

# Registrar servidores MCP locais (mcp/*.py) nas IAs da máquina
pnpm publish:mcp
```
