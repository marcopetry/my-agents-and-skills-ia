# 🧠 Ecosystem AI Workspace — `my-agents-and-skills-ia`

Camada plugável de **Orquestração Multi-Projeto com SDD (Spec-Driven Development)**, contendo **agents**, **skills**, **rules** e **MCPs** para entender e implementar funcionalidades em **todos os projetos** dentro da pasta onde você colocar este repositório.

---

## 🎯 Propósito

Quando você trabalha com um ecossistema de vários repositórios/projetos (ex: `backend-api/`, `frontend-web/`, `worker/`, `shared-contracts/`), desenvolver uma feature raramente toca apenas um projeto.

Este repositório resolve isso funcionando como um **cérebro plugável** (Opção B): você o coloca dentro da pasta-mãe dos seus projetos, roda o bootstrap, e o agente (Antigravity / `agy` ou OpenCode) passa a enxergar **todos os projetos no mesmo escopo**, mapear seus contratos e executar SDD cross-project.

---

## 📂 Estrutura

```text
pasta-dos-seus-projetos/          # Workspace aberto no agy / OpenCode
├── AGENTS.md                     # (symlink) Instruções do Orquestrador Multi-Projeto
├── GEMINI.md                     # (symlink) Instruções para agy
├── .agents/                      # (symlink) Rules, Skills e SDD
│   ├── rules/
│   │   ├── ecosystem-scope.md
│   │   └── cross-project-contracts.md
│   └── skills/
│       ├── ecosystem-discovery/  # Fase 0: mapeia todos os projetos do escopo
│       └── speckit-*/            # Fluxo SDD (specify, plan, tasks, implement...)
├── .specify/                     # Scripts/templates linkados + memory/ e specs/ locais
│   └── memory/
│       ├── constitution.md       # Princípios do ecossistema
│       └── ecosystem-map.md      # Mapa gerado pela skill ecosystem-discovery
├── specs/                        # Especificações e planos das features (locais do ecossistema)
├── projeto-a/                    # Seu projeto 1
├── projeto-b/                    # Seu projeto 2
└── my-agents-and-skills-ia/      # Este repositório
    ├── init-workspace.sh         # Script de bootstrap na pasta-mãe
    ├── agents/                   # Especialistas (backend-python, senior-frontend, etc.)
    ├── skills/                   # MCPs e skills locais (ex: db-inspector.py)
    └── external/                 # Submódulos de skills/subagentes da comunidade
```

> **Isolamento limpo:** `.specify/memory/ecosystem-map.md` e `specs/` ficam na **pasta-mãe** (fora de `my-agents-and-skills-ia`), mantendo este repositório limpo e reutilizável em qualquer conjunto de projetos.

---

## 🚀 Como usar em uma pasta de projetos

### 1. Coloque este repositório dentro da pasta dos projetos

```bash
cd /caminho/para/sua-pasta-de-projetos
git clone <url-deste-repo> my-agents-and-skills-ia
```

### 2. Rode o bootstrap (`init-workspace.sh`)

```bash
./my-agents-and-skills-ia/init-workspace.sh
```

*(Use `--dry-run` para simular antes, ou `--force` para substituir links existentes.)*

O script cria na pasta-mãe os links simbólicos para `AGENTS.md`, `GEMINI.md`, `.agents/` e `.specify/{templates,scripts,...}`, além das pastas locais `.specify/memory/` e `specs/`.

### 3. Abra a pasta-mãe no Antigravity (`agy`) ou OpenCode

Abra `/caminho/para/sua-pasta-de-projetos` como workspace.

### 4. Execute o fluxo SDD Multi-Projeto

1. **Fase 0 — Entender todos os projetos do escopo:**
   Peça ao agente para rodar a skill **`ecosystem-discovery`** (ex: *"Rode o ecosystem-discovery para mapear os projetos deste workspace"*).
   Isso gera `.specify/memory/ecosystem-map.md` com stacks, comandos de teste/build e contratos entre os projetos.
2. **Especificar (`/speckit-specify`):**
   Descreva a funcionalidade desejada. O template gera a **Multi-Project Impact Matrix** identificando quais projetos mudam e quais contratos são afetados.
3. **Planejar (`/speckit-plan`):**
   Define a **ordem de execução por dependência** (ex: `shared` → `backend-api` → `frontend-web`) e os contratos em `specs/<feature>/contracts/`.
4. **Quebrar em tarefas (`/speckit-tasks`):**
   Gera tarefas tagueadas por projeto (`[backend-api]`, `[frontend-web]`).
5. **Implementar (`/speckit-implement`):**
   Executa as tarefas na ordem correta e valida testes/build em cada projeto modificado.

---

## 🔌 MCPs Globais (opcional)

Para publicar servidores MCP locais (como `skills/db-inspector.py`) globalmente na máquina para `agy`, OpenCode, Claude Code ou Cursor:

```bash
python3 my-agents-and-skills-ia/scripts/publish.py --dry-run --verbose
python3 my-agents-and-skills-ia/scripts/publish.py
```
