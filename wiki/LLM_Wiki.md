**Summary:** A pattern for building a persistent, compounding personal knowledge base where an LLM incrementally writes and maintains a structured wiki of markdown files, rather than re-deriving knowledge from raw documents on every query.

**Tags:** concept, ai, llm, agent, markdown, rag, research, obsidian

**Last updated:** 2026-05-03

---

## Core idea

Most RAG systems ([[NotebookLM]], ChatGPT file uploads) retrieve from raw documents at query time — the LLM rediscovers knowledge from scratch on every question. Nothing accumulates.

LLM Wiki flips this: the LLM **incrementally builds and maintains a persistent wiki** that sits between you and the raw sources. When a new source arrives, the LLM reads it, extracts key information, and integrates it — updating entity pages, revising summaries, flagging contradictions, strengthening cross-references. Knowledge is compiled once and kept current, not re-derived on every query.

Key insight: **the wiki is a persistent, compounding artifact.** Cross-references are already there. Contradictions have already been flagged. Synthesis already reflects everything read. The wiki gets richer with every source added and every question asked.

## Division of labour

- **Human:** curates sources, explores the wiki, asks questions, directs analysis
- **LLM:** summarizing, cross-referencing, filing, bookkeeping — all the maintenance work humans abandon

In practice: LLM agent open on one side, [[Obsidian]] open on the other. The LLM makes edits; you browse results in real time. Obsidian = IDE; LLM = programmer; wiki = codebase.

## Architecture (three layers)

1. **Raw sources** — immutable source documents (articles, papers, images). LLM reads, never writes.
2. **The wiki** — LLM-generated markdown files (summaries, entity pages, concept pages, comparisons). LLM owns this entirely.
3. **The schema** — a config doc (CLAUDE.md / AGENTS.md) that tells the LLM the wiki's structure, conventions, and workflows. You and the LLM co-evolve this over time.

## Operations

**Ingest** — Drop a source into raw/, tell LLM to process. LLM reads source, writes summary, updates index, touches 10–15 entity/concept pages, appends to log. One source at a time preferred (stay involved, read summaries, guide emphasis). Batch ingestion possible with less supervision.

**Query** — Ask questions; LLM searches index, reads relevant pages, synthesizes answer with citations. Answers can be filed back into the wiki as new pages — explorations compound just like ingested sources.

**Lint** — Periodic health check: contradictions, stale claims, orphan pages, missing cross-references, data gaps, new questions to investigate.

## Indexing and logging

**index.md** — Content-oriented catalog. Each page listed with a one-line summary, organized by category. LLM reads it first on every query to find relevant pages. Works well at ~100 sources / hundreds of pages without embedding-based RAG infrastructure.

**log.md** — Append-only chronological record of ingests, queries, lint passes. Parseable with unix tools: `grep "^## \[" log.md | tail -5`.

## Use cases

- Personal: goals, health, psychology, self-improvement from journal entries and articles
- Research: going deep on a topic over weeks/months, building a wiki with an evolving thesis
- Reading a book: per-chapter filing, building character/theme/plot wikis (like Tolkien Gateway, solo)
- Business/team: internal wiki fed by Slack threads, meeting transcripts, project docs
- Competitive analysis, due diligence, trip planning, course notes, hobby deep-dives

## Optional CLI tooling

At scale, [[qmd]] offers local markdown search with hybrid BM25/vector search and LLM re-ranking, with both CLI and MCP server interfaces.

## Why it works

The bottleneck of knowledge base maintenance is bookkeeping, not thinking. Humans abandon wikis because maintenance burden grows faster than value. LLMs don't get bored, don't forget to update cross-references, and can touch 15 files in one pass.

## Relation to Memex

Spiritually related to [[Memex]] (Vannevar Bush, 1945) — a personal, curated knowledge store with associative trails between documents. The part Bush couldn't solve was who does the maintenance. The LLM handles that.

```mermaid
flowchart TD A[/Source\narticle · PDF · note/] -->|Obsidian Web Clipper| B subgraph BRONZE [Bronze — raw/] B[Immutable source files\nnever modified] end B -->|ingest raw/file.md| C{{Claude\nmaintainer}} subgraph SILVER [Silver — wiki/] D[Structured Markdown pages\nsummaries · tags · cross-refs] end C -->|creates and updates pages| D D -->|reads index and relevant pages| E{{Claude\nreader}} F([Your question]) --> E E -->|synthesises| G([Answer — Gold, on demand]) G -.->|optionally filed back as a new wiki page| D
```

## Sources
- [[llm-wiki]] — https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f