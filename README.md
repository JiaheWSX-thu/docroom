# Docroom

> **A reversible context-governance Skill for file-heavy work**
> It uses the official Headroom runtime to compress reconstructable tool output while preserving the original meaning of documents, tables, numbers, citations, and final conclusions.

Docroom is built on the official [Headroom](https://github.com/headroomlabs-ai/headroom) runtime and uses SmartCrusher, ContentRouter, CCR (Compress–Cache–Retrieve), and token metrics. It adds content classification, format-fidelity rules, source retrieval, and task-quality gates for general file workflows.

```text
Source materials / tool output
        │
        ├─ Office files · web pages · images · tables · evidence
        │        ↓
        │   Fidelity gate: preserve originals; do not compress them
        │
        └─ Logs · JSON · search results · diagnostics · structural indexes
                 ↓
      Headroom SmartCrusher / ContentRouter
                 ↓
         Compressed context + CCR source hash
                 ↓
  Use compressed output for navigation; retrieve originals for exact conclusions
```

## What it solves

File-heavy work has two competing requirements:

1. **Fidelity** — formal documents, tables, numbers, citations, layout, and final deliverables must not be replaced by summaries.
2. **Context efficiency** — large tool outputs, repeated records, search results, and diagnostics can consume the context window even though much of that material only helps decide what to inspect next.

Docroom separates these responsibilities:

- **Originals and evidence** stay intact and are read, located, cited, or edited as needed.
- **Navigation and diagnostics** compress reconstructable derived output to reduce repeated context.
- **CCR retrieval** returns the complete source content by hash whenever an exact fact is needed.

## Installation

### 1. Requirements

Docroom is a Skill workflow; it does not install Headroom for you. Before using it, ensure that:

- Your agent supports folder-based `SKILL.md` Skills.
- Official Headroom `headroom-ai>=0.31.0` is installed and `headroom._core` can load in the target runtime.
- The agent's MCP configuration exposes `headroom mcp serve` as these tools:
  `headroom_compress`, `headroom_retrieve`, and `headroom_stats`.

Install the official runtime using the upstream package:

```bash
python -m pip install "headroom-ai[mcp]>=0.31.0"
headroom mcp serve
```

Each agent has its own MCP configuration surface. Register `headroom mcp serve` as a local MCP server in that agent before using Docroom. Docroom performs compression and source retrieval only when those three MCP tools are available.

> Normal users do **not** need to run Docroom's test scripts. During real use, Docroom checks for positive token savings and successful CCR source retrieval. If either condition fails, it keeps the original material and skips compression.

### 2. Get the Skill

Download the packaged `docroom.zip` from SkillHub or an official release, or clone this repository:

```bash
git clone https://github.com/JiaheWSX-thu/docroom.git <skill-directory>/docroom
```

Copy or clone the complete `docroom/` folder, not only `SKILL.md`. The `references/`, `config/`, `scripts/`, `templates/`, and test files are part of the Skill package.

### 3. Install for your agent

| Agent | User-wide location | Project location / recommended import method |
|---|---|---|
| **Codex** | `~/.agents/skills/docroom/` | `.agents/skills/docroom/` |
| **Claude Code** | `~/.claude/skills/docroom/` | `.claude/skills/docroom/` |
| **CodeBuddy** | `~/.codebuddy/skills/docroom/` | `.codebuddy/skills/docroom/` |
| **WorkBuddy** | `~/.workbuddy/skills/docroom/` | Import `docroom.zip`; use SkillHub when the marketplace release is available |
| **TRAE** | Windows: `%USERPROFILE%/.trae/skills/docroom/` | `.trae/skills/docroom/`, or upload `docroom.zip` via **Settings > Skills & Commands > Create** |
| **Qoder IDE / CLI** | `~/.qoder/skills/docroom/` | `.qoder/skills/docroom/` |
| **QoderWork** | `~/.qoderwork/skills/docroom/` | Select **Install Skill** on the Skills page and upload `docroom.zip` |

Start a new session after installation. If your agent has a Skill list or reload action, confirm that `docroom` is visible. Claude Code, Codex, Qoder, and CodeBuddy can discover Docroom automatically for matching tasks or invoke it explicitly; TRAE and QoderWork also support explicitly naming Docroom in a chat.

## How to use it

Describe the file-heavy task naturally, for example:

- “Locate the sections and tables about this topic in the Word report.”
- “Analyze these JSON logs and identify the anomalies that need follow-up.”
- “Review these slides and spreadsheets for materials that lack a source.”

Docroom first classifies information by responsibility. Only reconstructable A/B-class output that is used for navigation or filtering may be compressed. Word, Excel, PowerPoint, HTML, images, table relationships, formulas, exact numbers, verbatim citations, and sensitive material remain original by default.

## Operating model

| Stage | What Docroom does | Result |
|---|---|---|
| Classification | Assigns material to classes A–E | Only A/B material may be evaluated for compression |
| Fidelity | Intercepts originals, facts, and sensitive material | Office files, HTML, images, numbers, and citations remain intact |
| Compression | Calls official Headroom | Reduces repetitive logs, JSON, search results, and diagnostics |
| Retrieval | Retrieves source content through a CCR hash | Exact facts, citations, and write decisions remain auditable |
| Quality gate | Checks savings, retrieval, and task result | Falls back to the original material when the result is uncertain or unhelpful |

## File-fidelity boundaries

| Format or material | Original handling | Eligible derived output | Exact-task handling |
|---|---|---|---|
| **Word / DOCX** | Preserve headings, paragraphs, tables, images, comments, revisions, and layout | Section indexes, table-shape diagnostics, locators | Return to the source paragraph or table |
| **Excel / XLSX** | Preserve worksheets, cells, formulas, formats, charts, and merged ranges | Exception lists, aggregate statistics, filter results | Return to the specified worksheet or cell range |
| **PowerPoint / PPTX** | Preserve slides, layouts, charts, images, animations, and narrative order | Slide indexes, object statistics, resource diagnostics | Return to the specified slide or object |
| **HTML / web reports** | Preserve DOM, CSS, scripts, charts, interaction, and layout | Runtime logs, table shapes, field-completeness diagnostics | Return to the target DOM, table, or data block |
| **Images / charts** | Preserve original visual content, color, layout, labels, and relationships | Resource lists, page numbers, and locator metadata | Inspect the original visual asset |

Compressed output is used only for **navigation, filtering, and priority decisions**. Retrieve the source content before reporting exact numbers, table statistics, evidence, version differences, verbatim citations, or before writing a deliverable.

## Measured results

| Scenario | Without Docroom | With Docroom | Token reduction | Result quality |
|---|---:|---:|---:|---|
| Structured web-derived diagnostics | 6,969 | 713 | **89.8%** | Byte-identical CCR retrieval |
| Office section navigation | 32,988 | 23,086 | **30.0%** | Identical result |
| Office structural statistics | 32,988 | 23,086 | **30.0%** | Identical result |
| Targeted source-block question answering | 32,988 | 2,949 | **91.1%** | Identical result |

These values were measured with specific materials, tokenizers, and runtime conditions. They are not universal compression guarantees. Small, one-off, or full-text-exact tasks should not be compressed merely to reduce token count.

## Safe defaults

Docroom uses only local, on-demand compression, retrieval, and token statistics by default. It leaves transparent proxying, persistent memory, learning, wrapping, and automatic context injection disabled unless an operator explicitly enables them.

When Headroom returns passthrough output, saves no tokens, cannot load its native core, cannot retrieve source content, detects a changed source, or encounters uncertain classification, Docroom stops automatic compression and falls back to the original tool output or file.

## Repository layout

```text
.
├── SKILL.md                 # Agent instructions and quality gates
├── config/                  # Thresholds and feature switches
├── references/              # Classification, fidelity, payload, and API contracts
├── scripts/                 # Maintainer regression checks
├── templates/               # Compression metadata template
├── tests/                   # Regression and acceptance plan
├── LICENSE                  # License notice
└── NOTICE.md                # Copyright and upstream attribution
```

## Copyright and license

Copyright © 2026 **Ethanjhli**. The original Docroom workflow, fidelity policy, configuration, validation scripts, and documentation retain all rights. This repository is source-available for review and evaluation; it does not grant redistribution or republishing rights. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

## Acknowledgements

Docroom is built on **Headroom**'s native compression, ContentRouter, SmartCrusher, CCR, and observability capabilities. Thanks to the Headroom project for providing a reversible, measurable, local-first foundation for context engineering.

- Headroom: <https://github.com/headroomlabs-ai/headroom>
- Headroom docs: <https://headroom-docs.vercel.app/docs>
