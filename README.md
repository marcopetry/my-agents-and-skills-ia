# 🧠 Spec Team

A pluggable **Multi-Project Orchestration & Spec-Driven Development (SDD)** layer containing **agents**, **skills**, **rules**, and **MCP servers** that run directly inside your workspace to understand, plan, and implement features across **all projects** in a folder.

---

## 🎯 Purpose

When working across an ecosystem of multiple repositories/projects (e.g., `backend-api/`, `frontend-web/`, `worker/`, `shared-contracts/`), a single feature rarely touches just one project.

**Spec Team** acts as a **pluggable workspace brain**: you drop it inside the parent folder containing your projects, run the bootstrap script, and your AI coding tool (**Antigravity / `agy`** or **OpenCode**) gains full awareness of **every project in scope**, their cross-project contracts, per-project coding standards, and a unified SDD workflow.

---

## 📂 Workspace Structure

```text
company-folder/                    # Root workspace opened in agy / OpenCode
├── AGENTS.md                      # (symlink) Multi-Project Orchestrator instructions
├── GEMINI.md                      # (symlink) Antigravity (agy) entry instructions
├── .agents/                       # (symlink) Workspace-native agents, rules & skills
│   ├── agents/                    # Specialists (project-standards-architect, backend-python, senior-frontend)
│   ├── rules/                     # Always-on rules (ecosystem-scope, cross-project-contracts, sdd-lifecycle)
│   └── skills/                    # ecosystem-discovery + speckit-* SDD workflow
├── .specify/                      # Linked templates/scripts + symlink to company-folder-specs/memory
│   └── memory -> ../company-folder-specs/memory
├── company-folder-specs/          # Dedicated Git repo for living docs & specs (auto-created by init)
│   ├── .git/                      # Independent Git repository you push to GitHub
│   ├── README.md                  # Living documentation index
│   ├── memory/                    # constitution.md, ecosystem-map.md, standards-registry.md
│   └── specs/                     # Feature specs, plans, contracts & tasks
├── frontend-project/              # Your frontend repo (with its own PROJECT_STANDARDS.md)
├── backend-project/               # Your backend repo (with its own PROJECT_STANDARDS.md)
└── spec-team/                     # This repository
    ├── init-workspace.sh          # Bootstrap script for the parent folder
    ├── mcp/                       # Local MCP servers (e.g., db-inspector.py)
    └── external/                  # Reference community submodules
```

> **Clean isolation:** All living documentation (`specs/` and `memory/`) lives inside its own Git repository `<company-folder>-specs/` (outside `spec-team/` and without loose `specs/` folders in `company-folder/`), keeping `spec-team` reusable and your company docs versioned separately on GitHub.

---

## 🛠️ Prerequisites

- **Git** & **Bash**
- **Python 3** (used by SpecKit scripts)
- **Antigravity (`agy`)** or **OpenCode**
- Optional: **pnpm** (to run convenience scripts in `package.json`)

---

## 🚀 Getting Started

### 1. Clone `spec-team` inside your company folder

```bash
cd /path/to/company-folder
git clone --recurse-submodules <repo-url> spec-team
```

### 2. Run the workspace bootstrap (`init-workspace.sh`)

```bash
# Preview what will be created/linked without making changes
./spec-team/init-workspace.sh --dry-run

# Create <company-folder>-specs/ (with git init) and workspace symlinks
./spec-team/init-workspace.sh
```

> Use `--force` if you need to overwrite existing symlinks or files in the parent folder.

### 3. (Optional) Connect `<company-folder>-specs/` to GitHub

```bash
cd company-folder-specs
git remote add origin <your-specs-repo-url>
git add . && git commit -m "chore: initialize living specs repository"
git push -u origin main
```

### 4. Open `company-folder` in `agy` or OpenCode

Open `/path/to/company-folder` as your workspace root (not `spec-team/`).

---

## 🔄 Multi-Project SDD Workflow

### Phase 0 — Map the Ecosystem (`ecosystem-discovery`)
Run this when setting up a workspace or whenever a new project is added:
> *"Run the `ecosystem-discovery` skill to map all projects in this workspace."*

This scans all project folders and generates `.specify/memory/ecosystem-map.md` with stacks, test/lint/build commands, and cross-project integrations.

### Project Onboarding — Define Standards (`project-standards-architect`)
When adding a project to the ecosystem, use `.agents/agents/project-standards-architect.md`:
- Inspects existing manifests and linters, then interviews you about architecture, naming, error handling, and testing.
- Documents the decisions inside the project at `<project>/PROJECT_STANDARDS.md` with a versioned reference (`standards_ref: std:<project>@v1.0.0`).
- Registers the `ref` in `.specify/memory/standards-registry.md` so every SDD phase respects each project's conventions.

### Feature Lifecycle (`/speckit-*`)
1. **`/speckit-specify`**: Creates `specs/<###-feature>/spec.md` with:
   - `tags` (feature keywords + involved project names) and `projects` metadata.
   - **Multi-Project Impact Matrix** detailing what changes in each project.
   - **`## Modified Files`** table (updated throughout implementation).
2. **`/speckit-plan`**: Defines the **Cross-Project Execution Order & Dependencies** (e.g., `shared-contracts` → `backend-api` → `frontend-web`) and documents shared contracts in `specs/<###-feature>/contracts/`.
3. **`/speckit-tasks`**: Breaks work into dependency-ordered tasks tagged by project (`[backend-api]`, `[frontend-web]`).
4. **`/speckit-implement`**:
   - **Parallel Multi-Project Execution:** When `tasks.md` spans 2+ projects, acts as Coordinator and dispatches **1 dedicated subagent per project in parallel** (ordered by dependency waves), centralizing `tasks.md` and `spec.md` updates to avoid edit conflicts.
   - **1 Task = 1 Commit with Ref:** commits each completed task in its target project repository using `<type>(<project>): <summary> [ref: <###-feature> | T###]` and records the commit SHA in `tasks.md`.
   - Updates `## Modified Files` in `spec.md` for full lifecycle traceability.
   - Runs tests, lint, and build checks in every modified project.

---

## 📜 Built-in Rules, Agents & Scripts

### Rules (`.agents/rules/`)
- `ecosystem-scope.md`: Enforces ecosystem map lookup, per-project convention isolation, `PROJECT_STANDARDS.md` adherence, and per-project test verification.
- `cross-project-contracts.md`: Enforces contract-first planning and producer-to-consumer implementation order.
- `sdd-lifecycle.md`: Enforces spec `tags`, 1-commit-per-task with `[ref: ...]`, and `## Modified Files` tracking.
- `parallel-implementation.md`: Enforces parallel 1-subagent-per-project execution during `/speckit-implement` with centralized `tasks.md` / `spec.md` updates by the coordinator.
- `external-exports.md`: Enforces valid relative symlinks in `.agents/` for all external submodules (`external/*`) without broken links or overwriting native files.

### Agents (`.agents/agents/`)
- `project-standards-architect.md`: Interactive onboarding and standards documentation (`PROJECT_STANDARDS.md` + `standards_ref`).
- `project-configurator.md`: Technical project setup and tooling configuration (linters, formatters, typecheck, test runners, scripts, env vars, Docker, and hooks) within each project's isolated scope.
- `senior-frontend.md`: React, Next.js (App Router/RSC), TypeScript, Design Systems, Core Web Vitals, accessibility (WCAG 2.2 AA), and testing specialist.
- `senior-backend.md`: Multi-stack backend engineer (Node.js/TypeScript, Python, Go) for APIs, data modeling, idempotency, observability, and testing.
- `backend-python.md`: FastAPI, SQLAlchemy, Pydantic v2, and DDD specialist.
- `frontend-architect.md`: Frontend architecture, rendering strategies (RSC/SSR/SSG/CSR), state architecture, Design Systems, monorepos, and BFF contracts.
- `backend-architect.md`: Backend system design, DDD/Hexagonal architecture, OpenAPI/AsyncAPI/gRPC contracts, Outbox/Sagas, scalability, and resilience.
- `frontend-security.md`: Client-side AppSec specialist (XSS/DOM sinks, CSP, CSRF, CORS, browser token storage, SRI, supply chain).
- `backend-security.md`: Server-side AppSec specialist (OWASP Top 10 & API Security Top 10, BOLA/IDOR, AuthN/AuthZ, Injection, SSRF, cryptography, rate limiting).

### Package Scripts (run inside `spec-team/`)
```bash
pnpm test             # Dry-run of init-workspace.sh and external exports check
pnpm init             # Run init-workspace.sh
pnpm init:dry-run     # Preview init-workspace.sh symlinks
pnpm sync:external    # Recreate .agents/ symlinks from external/*
pnpm update:external  # Update external git submodules and resync .agents/ symlinks
```
