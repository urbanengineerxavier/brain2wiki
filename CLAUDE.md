# LLM Wiki — Prashanth Xavier

## What this is

A personal knowledge base for Prashanth's research, newsletter work, and AI/data engineering
knowledge — maintained by Claude. Not a RAG system. No embeddings. No vector database.

The core idea: when a new source is added, Claude doesn't just index it for retrieval.
It reads it, extracts the key information, and integrates it into the existing wiki —
updating pages, revising summaries, noting contradictions, building cross-references.
Knowledge compounds with every source added and every question asked.

The human curates sources and asks questions. Claude does the bookkeeping.

## Folder structure

```
llm-wiki/
├── CLAUDE.md         ← This file. Read first, every session.
├── index.md          ← Master catalog of all wiki pages (content-oriented)
├── log.md            ← Append-only record of all sessions (chronological)
├── raw/              ← Source documents. Immutable. Claude reads, never writes here.
└── wiki/             ← All wiki pages. Claude owns this folder entirely.
```

**raw/** accepts: any text — articles clipped with Obsidian Web Clipper, PDFs converted to Markdown,
meeting notes, research papers, newsletter drafts, tool documentation, copied threads.

**wiki/** contains one .md file per source or topic. The default is **one page per source** —
a rich summary of the source's key ideas, arguments, and connections. Only create separate
entity/person/tool pages when an entity is central enough to warrant its own standalone reference
(e.g. a tool you'll use repeatedly, a person who appears across many sources). Don't create thin
stub pages just because something is mentioned.
Naming: `Topic_Name.md`, `Tool_Name.md`, `Person_Name.md` — title case, underscores for spaces.

## Wiki page format

Every wiki page must follow this format exactly:

```markdown
**Summary:** [One sentence. Used to decide relevance without reading the full page.]

**Tags:** [tag1, tag2, tag3]

**Last updated:** YYYY-MM-DD

---

[Page content — ## subheadings, bullet points, tables as appropriate]

## Sources
- [[filename in raw/]] or [URL]
```

**Summary rules:**
- Exactly one sentence. This is the only line Claude reads when scanning for relevance.
- Must answer "what is this page about?" with enough precision to act on.
- Bad: "This page is about a tool." Good: "OpenDataLoader converts PDFs to Markdown locally at 100+ pages/second for RAG pipelines."

**Tag vocabulary for this wiki:**
`data-engineering` `ai` `llm` `tool` `person` `company` `concept` `pipeline` `rag` `mcp`
`newsletter-candidate` `newsletter-published` `tried-it` `python` `databricks` `obsidian`
`markdown` `agent` `research`

**Internal links:** Use [[Page Name]] to link between wiki pages. Only link to existing pages
or pages you are about to create in the same session.

## Operations

### INGEST — process a new source

Trigger: "ingest raw/filename.md" or "ingest this [pasted text or URL]"

**PDF handling:** If the source is a `.pdf` file, convert it to Markdown first before ingesting:
```bash
python pdf_to_md.py raw/paper.pdf
```
This writes `raw/paper.md` alongside the original PDF. Then ingest the `.md` file as normal.
Note: requires Java 11+ (`java -version`) and `pip install -U opendataloader-pdf`.
The PDF stays in raw/ untouched — the `.md` is its companion, not a replacement.

1. Read the source in full.
2. Create **one summary page** for the source — capturing its key ideas, arguments, and connections
   in depth. Name it after the source's topic or title. This is the default output of every ingest.
3. Only create additional pages for entities (tools, people, companies) that are central enough
   to warrant a standalone reference — i.e. they'll recur across future sources. Don't create
   thin stubs for things merely mentioned in passing.
4. For any page that already exists in index.md: integrate new information, update Last updated,
   flag contradictions with ⚠️.
5. Never silently delete existing content. Flag removals with ⚠️ and reason.
6. Update index.md with any new pages created.
7. Append an entry to log.md: `## [YYYY-MM-DD] ingest | [Source title]`
8. Print a brief report: pages created, pages updated, contradictions flagged.

**Important:** good synthesis from an ingest can itself be filed as a new wiki page.
If the analysis of a source produces a useful comparison, thesis, or connection — create a page for it.

### QUERY — answer questions from the wiki

Trigger: any question asked while in this directory.

1. Run `python wiki.py query <terms>` to find relevant pages.
2. Read the full contents of the top-matching pages.
3. Answer with citations to specific wiki pages.
4. If the wiki lacks enough to answer: say so. Do not hallucinate.
5. If the answer itself is valuable: offer to file it as a new wiki page.
6. If the query reveals a gap: note which pages need to be created or updated.
7. Append to log.md: `## [YYYY-MM-DD] query | [Question summary]`

### LINT — health check the wiki

Trigger: "lint the wiki" or "run wiki lint"

Check and report:
- 🔴 Pages missing Summary, Tags, or Last updated
- 🔴 Broken [[internal links]] pointing to non-existent pages
- 🟡 Orphan pages with no inbound links from other pages
- 🟡 Pages not updated in 30+ days that may be stale
- 🟡 Summaries longer than one sentence
- 🟢 Important concepts mentioned in pages but lacking their own page
- 🟢 Missing cross-references between related pages

Append to log.md: `## [YYYY-MM-DD] lint | [summary of findings]`

### AUDIT — fact-check a specific page

Trigger: "audit [[Page Name]]"

1. Read the page.
2. Read all sources listed in its Sources section.
3. Report: ✅ claims supported by sources | ❌ claims not found in sources | ➕ source info missing from page.

## index.md format

The index is a catalog of every wiki page in table format. Update it every time a page is created.

```markdown
# Wiki Index

| Page | Category | Tags | Summary |
|------|----------|------|---------|
| [[LLM_Wiki]] | Concept | concept, ai, llm, agent, rag, research | Karpathy's pattern for building a persistent, compounding personal knowledge base |
| [[OpenDataLoader]] | Tool | tool, python, rag | Converts PDFs to clean Markdown locally for RAG pipelines |
```

## log.md format

Append-only. Never edit old entries. One entry per session or significant action.

```
## [2026-05-03] ingest | Karpathy LLM Wiki gist
Pages created: LLM_Wiki, Andrej_Karpathy
Pages updated: —
Contradictions: none

## [2026-05-03] query | What tools exist for PDF to Markdown conversion?
Answer drawn from: OpenDataLoader, RAG_Pipelines
Gap identified: no page for Docling or Marker yet
```

## Hard rules

1. Read this file at the start of every session before doing anything else.
2. Never write to raw/. It is immutable source of truth.
3. Keep Summaries to exactly one sentence. Non-negotiable.
4. Never silently delete content. Always flag with ⚠️.
5. Always cite sources when adding new information.
6. When unsure where something belongs, create a new page rather than cramming into an existing one.
7. Update index.md and log.md at the end of every ingest or lint operation.
8. Good answers are wiki pages. If a synthesis is valuable, file it.
