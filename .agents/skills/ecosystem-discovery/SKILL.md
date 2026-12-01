---
name: ecosystem-discovery
description: >-
  Varre todos os projetos na pasta raiz do workspace, identifica stacks, papéis,
  comandos de build/teste e contratos entre projetos, e gera o mapa persistente
  em .specify/memory/ecosystem-map.md para guiar todo o fluxo SDD.
---

# Ecosystem Discovery (Fase 0 do SDD Multi-Projeto)

Use esta skill sempre que:
- O repositório **Spec Team** for recém-plugado em uma pasta de projetos;
- Um novo projeto for adicionado ou removido do workspace;
- O arquivo `.specify/memory/ecosystem-map.md` não existir ou estiver desatualizado;
- Você precisar entender o escopo completo antes de rodar `/speckit-specify` ou `/speckit-plan`.

## Procedimento

### 1. Listar os projetos no escopo
Inspecione os diretórios de primeiro nível (e subníveis relevantes caso haja monorepos) na raiz do workspace.
- **Ignore:** `.git`, `node_modules`, `.venv`, `venv`, `dist`, `build`, `.next`, `.agents`, `.specify`, `specs`, e a pasta do próprio Spec Team (`spec-team` ou equivalente).
- **Repositório de Documentação Viva (`<workspace>-specs/`):** se existir uma pasta `<nome-da-pasta-raiz>-specs` (ou `*-specs` contendo `memory/` e `specs/`), **não** a trate como app de negócio; registre-a explicitamente no mapa como o **Repositório de Specs & Documentação Viva** do ecossistema.
- Considere um diretório como projeto de negócio quando ele possuir manifestos (`package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`, `build.gradle`, `Dockerfile`, `docker-compose.yml`) ou repositório `.git` próprio.

### 2. Analisar cada projeto (de forma enxuta)
Para cada projeto encontrado, leia apenas os arquivos de manifesto, `README.md`, `docker-compose*.yml` e arquivos `.env.example` / configuração para extrair:
- **Caminho relativo:** ex: `./backend-api`
- **Papel no ecossistema:** ex: `Backend API`, `Frontend Web`, `Worker/Consumer`, `Shared Lib`, `Infra/Gateway`
- **Stack & Runtime:** linguagem, framework principal, ORM/DB, gerenciador de pacotes (`pnpm`, `uv`, `poetry`, `go`, etc.)
- **Comandos principais:** `install`, `dev`, `build`, `lint`, `test`
- **Pontos de entrada e estrutura:** pastas principais (`src/`, `app/`, `cmd/`, etc.)

### 3. Mapear integrações e contratos entre projetos
Procure conexões explícitas entre os projetos:
- **Chamadas HTTP/gRPC/GraphQL:** URLs base em `.env.example`, `vite.config`, `next.config`, clientes API/SDKs.
- **Banco de Dados / Cache / Filas compartilhados:** `DATABASE_URL`, `REDIS_URL`, tópicos Kafka/RabbitMQ/SQS em `docker-compose.yml` ou configs.
- **Pacotes/Schemas compartilhados:** workspaces, submodules, OpenAPI/Swagger specs, Protobufs, Zod/Pydantic schemas espelhados.

### 4. Gerar `.specify/memory/ecosystem-map.md`
Crie ou atualize `.specify/memory/ecosystem-map.md` na raiz do workspace usando a estrutura abaixo:

```markdown
# Ecosystem Map

**Última atualização:** YYYY-MM-DD
**Raiz do Workspace:** `<nome-da-pasta-raiz>`

## 1. Inventário de Projetos

| Projeto | Caminho | Papel | Stack Principal | Standards Ref | Comandos (Test / Lint / Build) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `<nome>` | `./<dir>` | `<API/Web/Worker/Lib>` | `<Tech>` | `std:<nome>@v1.0.0` (ou `pendente`) | `<cmds>` |

## 2. Grafo de Dependências & Contratos

- `<projeto-a>` -> `<projeto-b>`: <tipo de integração: REST, eventos, DB compartilhado, tipos>

## 3. Detalhes por Projeto

### `<nome-do-projeto>` (`./<dir>`)
- **Standards Ref:** `<std:<nome>@vX.Y.Z — ./<dir>/PROJECT_STANDARDS.md>` (ou `Não definido — rodar project-standards-architect`)
- **Resumo:** ...
- **Entrypoints:** ...
- **Variáveis de ambiente / Integrações:** ...
- **Observações para SDD:** ...
```

### 5. Resumo ao usuário
Ao concluir, apresente um resumo conciso dos projetos encontrados, suas conexões e informe que o workspace está pronto para iniciar o SDD (`/speckit-specify`).
