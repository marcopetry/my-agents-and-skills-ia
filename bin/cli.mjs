#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");

const RESERVED_FLAGS = new Set([
  "tag",
  "tags",
  "all",
  "targets",
  "target",
  "mode",
  "to",
  "dry-run",
  "list",
  "audit-tags",
  "audit",
  "json",
  "strict",
  "help",
  "h",
]);

/**
 * Parse simple YAML frontmatter (`key: value` and `key: [a, b]`).
 * Zero-dependency parser for agent/skill metadata.
 */
function parseFrontmatter(filePath) {
  const raw = fs.readFileSync(filePath, "utf8");
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!match) return {};

  const meta = {};
  for (const line of match[1].split(/\r?\n/)) {
    const idx = line.indexOf(":");
    if (idx === -1) continue;
    const key = line.slice(0, idx).trim();
    let val = line.slice(idx + 1).trim();
    if (!key) continue;

    if (val.startsWith("[") && val.endsWith("]")) {
      meta[key] = val
        .slice(1, -1)
        .split(",")
        .map((s) => s.trim().replace(/^["']|["']$/g, ""))
        .filter(Boolean);
    } else {
      meta[key] = val.replace(/^["']|["']$/g, "");
    }
  }
  return meta;
}

/** Walk directory recursively collecting files matching predicate. */
function walkFiles(dir, predicate, results = []) {
  if (!fs.existsSync(dir)) return results;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const fullPath = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walkFiles(fullPath, predicate, results);
    } else if (predicate(fullPath, entry.name)) {
      results.push(fullPath);
    }
  }
  return results;
}

/** Load catalog.json if present. */
function loadCatalog() {
  const catalogPath = path.join(REPO_ROOT, "catalog.json");
  if (!fs.existsSync(catalogPath)) {
    return { tags: {}, ignored: [] };
  }
  const data = JSON.parse(fs.readFileSync(catalogPath, "utf8"));
  return {
    tags: data.tags ?? {},
    ignored: new Set(data.ignored ?? []),
  };
}

/** Discover all internal and external agents and skills. */
function discoverCatalog() {
  const catalog = loadCatalog();
  const items = new Map();

  const addItem = (item) => {
    items.set(item.id, item);
  };

  // 1. Internal agents: agents/**/*.md
  const agentsDir = path.join(REPO_ROOT, "agents");
  for (const file of walkFiles(agentsDir, (_, name) => name.endsWith(".md"))) {
    const rel = path.relative(agentsDir, file).replace(/\.md$/, "").replace(/\\/g, "/");
    const meta = parseFrontmatter(file);
    const fmTags = Array.isArray(meta.tags) ? meta.tags : [];
    addItem({
      id: `agents/${rel}`,
      name: path.basename(rel),
      type: "agent",
      scope: "internal",
      source: file,
      tags: new Set(fmTags),
      ignored: catalog.ignored.has(`agents/${rel}`),
    });
  }

  // 2. Internal skills: skills/**/SKILL.md
  const skillsDir = path.join(REPO_ROOT, "skills");
  for (const file of walkFiles(skillsDir, (_, name) => name === "SKILL.md")) {
    const skillDir = path.dirname(file);
    const rel = path.relative(skillsDir, skillDir).replace(/\\/g, "/");
    const meta = parseFrontmatter(file);
    const fmTags = Array.isArray(meta.tags) ? meta.tags : [];
    addItem({
      id: `skills/${rel}`,
      name: path.basename(skillDir),
      type: "skill",
      scope: "internal",
      source: skillDir,
      tags: new Set(fmTags),
      ignored: catalog.ignored.has(`skills/${rel}`),
    });
  }

  // 3. External submodules: external/<repo>/skills/*/SKILL.md & external/<repo>/agents/*.md
  const externalDir = path.join(REPO_ROOT, "external");
  if (fs.existsSync(externalDir)) {
    for (const repoEntry of fs.readdirSync(externalDir, { withFileTypes: true })) {
      if (!repoEntry.isDirectory()) continue;
      const repoName = repoEntry.name;
      const repoPath = path.join(externalDir, repoName);

      const extSkillsDir = path.join(repoPath, "skills");
      if (fs.existsSync(extSkillsDir)) {
        for (const skillEntry of fs.readdirSync(extSkillsDir, { withFileTypes: true })) {
          if (!skillEntry.isDirectory()) continue;
          const skillDir = path.join(extSkillsDir, skillEntry.name);
          if (!fs.existsSync(path.join(skillDir, "SKILL.md"))) continue;
          const id = `external:${repoName}/${skillEntry.name}`;
          addItem({
            id,
            name: skillEntry.name,
            type: "skill",
            scope: "external",
            source: skillDir,
            tags: new Set(),
            ignored: catalog.ignored.has(id),
          });
        }
      }

      const extAgentsDir = path.join(repoPath, "agents");
      if (fs.existsSync(extAgentsDir)) {
        for (const agentFile of walkFiles(extAgentsDir, (_, name) => name.endsWith(".md"))) {
          const agentName = path.basename(agentFile, ".md");
          const id = `external:${repoName}/${agentName}`;
          addItem({
            id,
            name: agentName,
            type: "agent",
            scope: "external",
            source: agentFile,
            tags: new Set(),
            ignored: catalog.ignored.has(id),
          });
        }
      }
    }
  }

  // Merge tags from catalog.json
  for (const [tag, ids] of Object.entries(catalog.tags)) {
    for (const id of ids) {
      const item = items.get(id);
      if (item) item.tags.add(tag);
    }
  }

  return Array.from(items.values());
}

/** Parse CLI arguments, treating unknown --<flag> as tag names. */
function parseArgs(argv) {
  const opts = {
    tags: new Set(),
    all: false,
    targets: ["agy", "opencode"],
    mode: "copy",
    to: process.cwd(),
    dryRun: false,
    list: false,
    auditTags: false,
    json: false,
    strict: false,
    help: false,
  };

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "audit") {
      opts.auditTags = true;
      continue;
    }
    if (!arg.startsWith("-")) continue;

    const clean = arg.replace(/^--?/, "");
    if (clean === "help" || clean === "h") opts.help = true;
    else if (clean === "all") opts.all = true;
    else if (clean === "dry-run") opts.dryRun = true;
    else if (clean === "list") opts.list = true;
    else if (clean === "audit-tags" || clean === "audit") opts.auditTags = true;
    else if (clean === "json") opts.json = true;
    else if (clean === "strict") opts.strict = true;
    else if (clean === "tag" || clean === "tags") {
      const next = argv[++i] ?? "";
      next.split(",").map((s) => s.trim()).filter(Boolean).forEach((t) => opts.tags.add(t));
    } else if (clean === "targets" || clean === "target") {
      const next = argv[++i] ?? "";
      opts.targets = next.split(",").map((s) => s.trim()).filter(Boolean);
    } else if (clean === "mode") {
      opts.mode = argv[++i] ?? "copy";
    } else if (clean === "to") {
      opts.to = path.resolve(argv[++i] ?? ".");
    } else if (!RESERVED_FLAGS.has(clean)) {
      opts.tags.add(clean);
    }
  }
  return opts;
}

function printHelp() {
  console.log(`
my-agents — Exporta agentes e skills por tag para seus projetos (agy & opencode)

Uso:
  my-agents --frontend                     Instala tudo com a tag "frontend"
  my-agents --tag frontend,qa              Instala itens com as tags informadas
  my-agents --all                          Instala todos os itens tagueados
  my-agents --list                         Lista tags e itens disponíveis
  my-agents --audit-tags [--json --strict] Verifica skills/agentes sem tag

Opções:
  --targets agy,opencode   Ferramentas alvo (padrão: agy,opencode)
  --mode copy|symlink      Modo de exportação (padrão: copy)
  --to <caminho>           Diretório do projeto destino (padrão: .)
  --dry-run                Simula a exportação sem gravar arquivos
  -h, --help               Exibe esta ajuda
`);
}

function runList(items) {
  const byTag = new Map();
  for (const item of items) {
    for (const tag of item.tags) {
      if (!byTag.has(tag)) byTag.set(tag, []);
      byTag.get(tag).push(item);
    }
  }

  console.log("📦 Tags disponíveis:\n");
  for (const [tag, list] of [...byTag.entries()].sort()) {
    console.log(`  #${tag} (${list.length})`);
    for (const item of list) {
      console.log(`    - [${item.type}] ${item.id}`);
    }
  }
  const untaggedCount = items.filter((i) => i.tags.size === 0 && !i.ignored).length;
  console.log(`\nℹ️  Itens sem tag: ${untaggedCount} (rode "my-agents --audit-tags" para inspecionar)`);
}

function runAudit(items, { json, strict }) {
  const untagged = items.filter((i) => i.tags.size === 0 && !i.ignored);
  const tagged = items.filter((i) => i.tags.size > 0);
  const ignored = items.filter((i) => i.ignored);

  const internalUntagged = untagged.filter((i) => i.scope === "internal");
  const externalUntagged = untagged.filter((i) => i.scope === "external");

  if (json) {
    console.log(
      JSON.stringify(
        {
          summary: {
            total: items.length,
            tagged: tagged.length,
            ignored: ignored.length,
            untagged: untagged.length,
            internalUntagged: internalUntagged.length,
            externalUntagged: externalUntagged.length,
          },
          internalUntagged: internalUntagged.map((i) => ({ id: i.id, type: i.type, source: i.source })),
          externalUntagged: externalUntagged.map((i) => ({ id: i.id, type: i.type, source: i.source })),
        },
        null,
        2
      )
    );
  } else {
    console.log("🔍 Auditoria de Tags — my-agents\n");
    console.log(`  Total catalogado: ${items.length}`);
    console.log(`  Tagueados:        ${tagged.length}`);
    console.log(`  Ignorados:        ${ignored.length}`);
    console.log(`  Sem tag:          ${untagged.length}\n`);

    if (internalUntagged.length > 0) {
      console.log("  ⚠️  Internos sem tag (adicione `tags: [...]` no frontmatter):");
      for (const item of internalUntagged) {
        console.log(`    - [${item.type}] ${item.id}`);
      }
      console.log("");
    }
    if (externalUntagged.length > 0) {
      console.log("  ⚠️  Externos sem tag (adicione em catalog.json ou em \"ignored\"):");
      for (const item of externalUntagged) {
        console.log(`    - [${item.type}] ${item.id}`);
      }
      console.log("");
    }
    if (untagged.length === 0) {
      console.log("  ✅ Todos os agentes e skills estão tagueados ou ignorados!");
    }
  }

  if (strict && untagged.length > 0) {
    process.exitCode = 1;
  }
}

function getDestPath(projectRoot, target, item) {
  if (target === "agy") {
    return item.type === "agent"
      ? path.join(projectRoot, ".agents", "rules", `${item.name}.md`)
      : path.join(projectRoot, ".agents", "skills", item.name);
  }
  if (target === "opencode") {
    return item.type === "agent"
      ? path.join(projectRoot, ".opencode", "agents", `${item.name}.md`)
      : path.join(projectRoot, ".opencode", "skills", item.name);
  }
  throw new Error(`Target não suportado: ${target}`);
}

function installItem(source, dest, mode, dryRun) {
  if (dryRun) {
    console.log(`  [dry-run] ${mode}: ${path.relative(REPO_ROOT, source)} -> ${dest}`);
    return;
  }
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.rmSync(dest, { recursive: true, force: true });

  if (mode === "symlink") {
    fs.symlinkSync(source, dest);
  } else {
    fs.cpSync(source, dest, { recursive: true });
  }
}

function runExport(items, opts) {
  const selected = opts.all
    ? items.filter((i) => i.tags.size > 0)
    : items.filter((i) => [...opts.tags].some((t) => i.tags.has(t)));

  if (selected.length === 0) {
    console.error("❌ Nenhum agente ou skill encontrado para as tags informadas.");
    console.error('💡 Dica: rode "my-agents --list" para ver as tags disponíveis.');
    process.exitCode = 1;
    return;
  }

  const tagLabel = opts.all ? "all" : [...opts.tags].join(", ");
  console.log(`📦 Exportando ${selected.length} item(ns) [tags: ${tagLabel}] para ${opts.to} (${opts.mode})...\n`);

  const exported = [];
  for (const item of selected) {
    for (const target of opts.targets) {
      const dest = getDestPath(opts.to, target, item);
      installItem(item.source, dest, opts.mode, opts.dryRun);
      exported.push({ id: item.id, type: item.type, target, dest: path.relative(opts.to, dest) });
      if (!opts.dryRun) {
        console.log(`  ✅ [${target}] ${item.id} -> ${path.relative(opts.to, dest)}`);
      }
    }
  }

  if (opts.mode === "copy" && !opts.dryRun) {
    const pkg = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, "package.json"), "utf8"));
    const lockPath = path.join(opts.to, ".ai-core.lock.json");
    fs.writeFileSync(
      lockPath,
      JSON.stringify(
        {
          package: pkg.name,
          version: pkg.version,
          installedAt: new Date().toISOString(),
          tags: opts.all ? ["all"] : [...opts.tags],
          targets: opts.targets,
          items: exported,
        },
        null,
        2
      ) + "\n",
      "utf8"
    );
    console.log(`\n📝 Manifesto salvo em ${path.relative(opts.to, lockPath) || ".ai-core.lock.json"}`);
  }
}

function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help) {
    printHelp();
    return;
  }

  const items = discoverCatalog();

  if (opts.auditTags) {
    runAudit(items, opts);
    return;
  }
  if (opts.list) {
    runList(items);
    return;
  }
  if (!opts.all && opts.tags.size === 0) {
    printHelp();
    return;
  }

  runExport(items, opts);
}

main();
