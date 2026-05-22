![brain2wiki](brain2wiki.png)

# brain2wiki

A personal knowledge base maintained by Claude. Drop sources in, ask questions, get a wiki that compounds over time.

Not a RAG system. No embeddings. No vector database. Claude reads your sources, writes structured wiki pages, and keeps everything cross-referenced and up to date.

---

## Setup

**1. Clone the repo**

```bash
git clone https://github.com/your-username/brain2wiki.git
cd brain2wiki
```

**2. Open in Claude**

- **Claude Code:** `claude .`
- **Claude Desktop:** open Claude Desktop → Projects → New Project → attach the `brain2wiki/` folder → paste the contents of `CLAUDE.md` into the project instructions.

**3. Personalize your tags**

Open `CLAUDE.md` and edit the tag vocabulary to match your domain. Tags are how you filter and browse pages — keep the list short and relevant to what you actually work on.

**4. (Optional) Add PDF support**

Skip this if you're only ingesting text and Markdown files.

```bash
# Requires Java 11+
pip install -U opendataloader-pdf
```

**5. Add your first source and ingest it**

Drop any text file into `raw/`, then tell Claude:

```
ingest raw/filename.md
```

That's it. Claude reads the source, writes a wiki page, and updates the index.

---

## Day-to-day use

**Ask questions** — just ask Claude anything. It finds the relevant pages and answers with citations.

**Lint the wiki** — `lint the wiki` — Claude reports broken links, orphan pages, missing metadata.

**Fact-check a page** — `audit [[Page Name]]` — Claude cross-checks every claim against its sources.

**Browse without Claude** — `wiki.py` is a small CLI for browsing your wiki from the terminal:

```bash
python wiki.py list                 # all pages with summaries
python wiki.py show <PageName>      # print a page
python wiki.py query <terms>        # keyword search
```

---

## How it's structured

```
raw/        ← you drop sources here
wiki/       ← Claude writes here; one .md page per topic or source
index.md    ← auto-maintained catalog of every wiki page
log.md      ← append-only session log
CLAUDE.md   ← instructions Claude reads every session; edit this to shape behavior
```

Every wiki page looks like this:

```markdown
---
summary: "One sentence — precise enough to decide relevance without reading further."
tags: [concept, ai, research]
last_updated: YYYY-MM-DD
---

## Overview
...

## Sources
- [source or URL]
```

The `summary` is the most important field — it's what Claude uses to decide whether a page is relevant to a query without reading the full content.
