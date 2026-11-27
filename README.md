# 🧠 AI Core — `my-agents-and-skills-ia`

Central repository (**Single Source of Truth**) to manage, version, and distribute AI-related **agents**, **skills** (MCP servers and `SKILL.md`), and automation **scripts**, making it simple and modular to reuse them across any project.

---

## 🎯 Project Purpose

Working across multiple projects and multiple AI tools (such as **Antigravity / `agy`** and **OpenCode**) creates a common problem: **duplication and inconsistency** of prompts, coding rules, skills, and MCP servers scattered across dozens of repositories.

This project solves that by centralizing everything in one place with three main goals:

1. **Single Source of Truth (SSOT):** Edit an agent, rule, or skill once and propagate it to any project or tool.
2. **Separation of Concerns:** Avoid a generic "super-agent" that bloats the context window. Each agent and skill has a clear scope (Frontend, Backend, Architecture, Data, QA, etc.), allowing you to bring into each project **only what makes sense**.
3. **Multi-Tool Export (`agy` and `opencode`):** Easily adapt and export the same artifacts into the format and structure expected by **Antigravity (`agy`)** and **OpenCode** (plus legacy compatibility with Claude Code and Cursor).

---

## 📂 Repository Structure

### Current Structure

```text
my-agents-and-skills-ia/
├── agents/                     # Agent definitions by responsibility (*.md)
│   ├── backend-python.md       # Specialist in FastAPI, SQLAlchemy, Pydantic, DDD
│   └── senior-frontend.md      # Specialist in React, TypeScript, Next.js, a11y
├── skills/                     # Local executable skills (e.g., Python MCP servers)
│   └── db-inspector.py
├── external/                   # Third-party Git submodules (read-only)
│   ├── antfu-skills/           # Community skills/instructions (Vite, Vue, Vitest, etc.)
│   ├── community-subagents/    # Ready-to-use subagents by specialty
│   └── vercel-skills/          # Official Vercel / React / Next.js skills
├── external-skills/            # External skills/MCP servers (Node/Python/Rust)
├── .agents/                    # Native customizations in Antigravity (agy) format
│   └── skills/speckit-*/       # SpecKit workflow skills
├── .opencode/                  # Local artifacts in OpenCode format
│   └── plans/
├── scripts/
│   └── publish.py              # Global publisher (MCP servers + agents)
├── setup-project.sh            # Script to link an agent to a project via symlinks
└── package.json                # Shortcuts via pnpm (publish, test, setup)
```

---

## 🚀 How to Use Today

### 1. Link an agent to a specific project

In the root directory of the target project, run `setup-project.sh` passing the agent name (without `.md`):

```bash
# Example: configuring a project with the frontend agent
/path/to/my-agents-and-skills-ia/setup-project.sh senior-frontend
```

What it currently does:
- Creates symbolic links (`ln -sf`) pointing to `agents/<agent-name>.md`:
  - `AGENTS.md` (read by **OpenCode** and **Antigravity / `agy`**)
  - `.github/copilot-instructions.md`
  - `.claude-instructions.md`

### 2. Publish globally on the machine

To register MCP servers (`skills/` and `external-skills/`) and agents globally:

```bash
# Via pnpm
pnpm publish

# Or directly via Python
python3 scripts/publish.py

# Preview (dry-run) of detected MCP servers
pnpm test
# or
python3 scripts/publish.py --dry-run --verbose
```

Current targets of `scripts/publish.py`:
- **OpenCode:** `~/.config/opencode/mcp.json` and `~/.config/opencode/agents/`
- **Antigravity (`agy`):** `~/.gemini/antigravity/mcp_config.json` and `~/.gemini/antigravity/agents/`
- **Claude Code:** `~/.config/claude.json` and `~/.claude-instructions.md`
- **Cursor:** `~/.cursor/mcp.json` and `~/.cursor/rules/`

---

## 🏗️ Architectural Plan

To evolve the repository from an initial set of scripts into a modular distribution platform for agents, skills, and scripts — focused on **separation of concerns**, **easy per-project copy/linking**, and **native export to `agy` and `opencode`** — the architecture below is proposed.

### 1. Architectural Principles

| Principle | Description |
| :--- | :--- |
| **Single Source of Truth (SSOT)** | Every agent, skill, and script lives in a single canonical structure. No target file (`AGENTS.md`, `.agents/`, `.opencode/`) should be manually edited in consumer projects without going through the sync workflow. |
| **Separation of Concerns** | Agents are organized by domain/role (`frontend`, `backend`, `architecture`, `qa`, `devops`, `data`). A project imports only the roles it needs, keeping the AI context lean and accurate. |
| **Progressive Disclosure** | For skills (`SKILL.md`), only the name and description stay in the initial context; full instructions are loaded on demand by the tool (native in `agy` and supported via modular structure in `opencode`). |
| **Per-Tool Adapter Pattern** | Business logic (agent/skill catalog) is tool-agnostic. Each target (`agy`, `opencode`) has an **Adapter** responsible for translating and writing files in the required layout and format. |
| **Dual Mode (Symlink vs. Copy)** | **Symlink** for personal projects (instant updates) and **Clean Copy** for team/CI projects that require files committed to Git. |

---

### 2. Target Architecture & Export Flow

```mermaid
flowchart LR
    subgraph SRC["📦 Canonical Source (my-agents-and-skills-ia)"]
        A["agents/<br/>(authored by role)"]
        S["skills/<br/>(SKILL.md + MCPs)"]
        EXT["external/<br/>(Git submodules)"]
        SC["scripts/<br/>(automations)"]
        P["profiles/<br/>(stack bundles)"]
    end

    subgraph CORE["⚙️ Export Engine (CLI)"]
        RES["Resolver<br/>(selects agents, skills,<br/>scripts & dependencies)"]
        ADP_AGY["Adapter: agy"]
        ADP_OC["Adapter: opencode"]
    end

    subgraph TGT_PROJ["📁 Target Project (Local)"]
        AGY_L[".agents/skills/<br/>.agents/rules/<br/>AGENTS.md / GEMINI.md"]
        OC_L[".opencode/agents/<br/>.opencode/skills/<br/>AGENTS.md"]
    end

    subgraph TGT_GLOB["🌐 Machine (Global)"]
        AGY_G["~/.gemini/config/<br/>~/.gemini/antigravity/"]
        OC_G["~/.config/opencode/"]
    end

    A & S & EXT & SC & P --> RES
    RES --> ADP_AGY
    RES --> ADP_OC

    ADP_AGY -->|"copy or symlink"| AGY_L
    ADP_AGY -->|"publish global"| AGY_G

    ADP_OC -->|"copy or symlink"| OC_L
    ADP_OC -->|"publish global"| OC_G
```

---

### 3. Organization by Responsibility (Proposed Structure)

Instead of keeping all files flat, artifacts are grouped by **responsibility domain** and accompanied by lightweight metadata (YAML frontmatter):

```text
my-agents-and-skills-ia/
├── agents/
│   ├── core/                   # Universal rules (git, security, base style)
│   ├── frontend/               # senior-frontend.md, a11y-reviewer.md
│   ├── backend/                # backend-python.md, api-architect.md
│   ├── data/                   # sql-specialist.md
│   └── qa/                     # test-engineer.md, code-reviewer.md
├── skills/
│   ├── instructions/           # Declarative skills in SKILL.md format
│   │   ├── speckit-*/
│   │   └── code-review/SKILL.md
│   └── mcp/                    # Executable MCP servers (Python/Node)
│       └── db-inspector.py
├── external/                   # Git submodules of ready-made agents/skills (read-only)
│   ├── antfu-skills/
│   ├── community-subagents/
│   └── vercel-skills/
├── scripts/
│   ├── export.py               # New unified per-project export CLI
│   ├── publish.py              # Global machine publishing
│   └── tools/                  # Reusable utility scripts across projects
├── profiles/                   # Ready-made recipes (bundles) by project type
│   ├── fullstack-nextjs-python.yaml
│   ├── python-api.yaml
│   └── frontend-react.yaml
└── README.md
```

#### Metadata Standard (Frontmatter)

Each agent in `agents/<domain>/<name>.md` can declare metadata at the top to facilitate discovery, filtering, and mapping by the adapters:

```yaml
---
name: senior-frontend
role: frontend
description: Specialist in React, TypeScript, Next.js, and accessibility.
targets: [agy, opencode]
skills: [frontend-testing]      # Recommended skills to accompany this agent
always_on: false                # If true, included in the project's global rules (AGENTS.md)
---
```

---

### 4. Adapter Mapping (`agy` and `opencode`)

#### `agy` Adapter (Antigravity)

| Source in `ai-core` | Project Target (`--scope project`) | Global Target (`--scope global`) | Notes |
| :--- | :--- | :--- | :--- |
| `agents/core/*.md` | `AGENTS.md` or `.agents/rules/*.md` | `~/.gemini/config/` | Base workspace rules |
| `agents/<role>/<agent>.md` | `.agents/rules/<agent>.md` | `~/.gemini/antigravity/agents/` | Rules by responsibility |
| `skills/instructions/<skill>/` | `.agents/skills/<skill>/SKILL.md` | `~/.gemini/config/skills/<skill>/` | Native progressive disclosure |
| `skills/mcp/*.py` | `mcp_config.json` (if local) | `~/.gemini/antigravity/mcp_config.json` | MCP servers |
| `scripts/tools/*` | `.agents/scripts/` (optional) | — | Auxiliary project scripts |

#### `opencode` Adapter

| Source in `ai-core` | Project Target (`--scope project`) | Global Target (`--scope global`) | Notes |
| :--- | :--- | :--- | :--- |
| `agents/core/*.md` | `AGENTS.md` | `~/.config/opencode/AGENTS.md` | Main project instructions |
| `agents/<role>/<agent>.md` | `.opencode/agents/<agent>.md` | `~/.config/opencode/agents/<agent>.md` | Specialized subagents/roles |
| `skills/instructions/<skill>/` | `.opencode/skills/<skill>/SKILL.md` | `~/.config/opencode/skills/<skill>/` | Skills available in OpenCode |
| `skills/mcp/*.py` | `opencode.json` / `.opencode/mcp.json` | `~/.config/opencode/mcp.json` | MCP servers |

---

### 5. Export CLI Interface (Target Design)

Evolving `setup-project.sh` into a single CLI (`export.py` or `ai-core` CLI) will allow copying or linking agents and skills by responsibility with a simple command inside any project:

```bash
# Export specific agents for agy and opencode (clean copy to version in the repo)
ai-core export \
  --to /path/to/project \
  --targets agy,opencode \
  --agents frontend/senior-frontend,backend/backend-python \
  --mode copy

# Export using a predefined profile (via symlink for personal development)
ai-core export \
  --to . \
  --targets agy,opencode \
  --profile fullstack-nextjs-python \
  --mode symlink

# Export an entire responsibility + associated skills
ai-core export \
  --to . \
  --targets agy,opencode \
  --role backend \
  --with-skills

# Selectively export items from submodules in external/ without bringing authored agents
ai-core export \
  --to /path/to/project \
  --targets agy,opencode \
  --skills external:vercel-skills/react-best-practices,external:antfu-skills/vitest \
  --agents external:community-subagents/playwright-expert \
  --mode symlink
```

#### Expected behavior of modes:
- **`--mode copy` (Recommended default for teams):** Copies the selected files and generates a lightweight manifest (e.g., `.ai-core.lock.json`) recording source, version/hash, and copy date, allowing later updates with `ai-core sync`.
- **`--mode symlink` (Recommended for solo use):** Creates symlinks pointing directly to `my-agents-and-skills-ia`, ensuring any improvement in the central repository is immediately reflected across all projects.

---

### 6. Implementation Roadmap

- [ ] **Phase 1 — Taxonomy & Metadata:** Reorganize `agents/` into subfolders by responsibility (`core/`, `frontend/`, `backend/`, `qa/`, `data/`) and add standard YAML frontmatter to `.md` and `SKILL.md` files.
- [ ] **Phase 2 — Export Engine (`export.py`):** Implement the CLI supporting `--targets agy,opencode`, selection by `--agents`, `--role`, or `--profile`, and `--mode copy|symlink`.
- [ ] **Phase 3 — Profiles & Manifest (`profiles/` + `.ai-core.lock.json`):** Create composite profiles by stack and a `sync` command to detect and update copied files that have fallen behind the central repository.
- [ ] **Phase 4 — Automated Validation:** Add checks (`pnpm test` / CI) to validate agent frontmatter, `SKILL.md` structure, broken links, and MCP configuration schemas.
