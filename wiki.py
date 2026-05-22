#\!/usr/bin/env python3
"""
wiki.py — LLM Wiki CLI

Usage:
  python wiki.py query <terms>       Search wiki pages by keyword
  python wiki.py list                List all pages in the index
  python wiki.py show <PageName>     Print a specific wiki page
"""

import sys
import os
import re
from pathlib import Path
from dataclasses import dataclass, field
try:
    import yaml
    _YAML_AVAILABLE = True
except ImportError:
    _YAML_AVAILABLE = False

WIKI_DIR = Path(__file__).parent / "wiki"

# ── ANSI colours ────────────────────────────────────────────────────────────
BOLD   = "\033[1m"
DIM    = "\033[2m"
CYAN   = "\033[96m"
YELLOW = "\033[93m"
GREEN  = "\033[92m"
RESET  = "\033[0m"

def bold(s):   return f"{BOLD}{s}{RESET}"
def dim(s):    return f"{DIM}{s}{RESET}"
def cyan(s):   return f"{CYAN}{s}{RESET}"
def yellow(s): return f"{YELLOW}{s}{RESET}"
def green(s):  return f"{GREEN}{s}{RESET}"


# ── Page parsing ─────────────────────────────────────────────────────────────
@dataclass
class Page:
    name: str           # filename stem, e.g. "LLM_Wiki"
    path: Path
    summary: str = ""
    tags: list = field(default_factory=list)
    body: str = ""      # full raw text

def load_pages() -> list[Page]:
    pages = []
    for path in sorted(WIKI_DIR.rglob("*.md")):
        if path.name.startswith("_"):
            continue
        text = path.read_text(encoding="utf-8")
        page = Page(name=path.stem, path=path, body=text)

        # extract YAML front matter (--- ... ---)
        fm_match = re.match(r"^---\n(.*?\n)---\n", text, re.DOTALL)
        if fm_match:
            fm_text = fm_match.group(1)
            if _YAML_AVAILABLE:
                try:
                    fm = yaml.safe_load(fm_text)
                    if isinstance(fm, dict):
                        page.summary = str(fm.get("summary", "")).strip('"')
                        raw_tags = fm.get("tags", [])
                        if isinstance(raw_tags, list):
                            page.tags = [str(t).strip() for t in raw_tags]
                        elif isinstance(raw_tags, str):
                            page.tags = [t.strip() for t in raw_tags.split(",")]
                except Exception:
                    pass
            else:
                # fallback: simple regex extraction from YAML block
                m = re.search(r'^summary:\s*"?([^"\n]+)"?', fm_text, re.MULTILINE)
                if m:
                    page.summary = m.group(1).strip()
                m = re.search(r'^tags:\s*\[([^\]]+)\]', fm_text, re.MULTILINE)
                if m:
                    page.tags = [t.strip() for t in m.group(1).split(",")]

        pages.append(page)
    return pages


# ── Scoring ──────────────────────────────────────────────────────────────────
def score(page: Page, terms: list[str]) -> tuple[int, list[str]]:
    """Return (score, matched_snippets). Higher score = better match."""
    total = 0
    snippets = []
    body_lower = page.body.lower()

    for term in terms:
        t = term.lower()

        # title match (highest weight)
        if t in page.name.lower():
            total += 10

        # tag match
        for tag in page.tags:
            if t in tag.lower():
                total += 6
                break

        # summary match
        if t in page.summary.lower():
            total += 4

        # body match — find context lines
        for line in page.body.splitlines():
            if t in line.lower() and line.strip() and not line.startswith("**"):
                total += 1
                clean = line.strip().lstrip("- ").lstrip("* ")
                if clean and clean not in snippets and len(snippets) < 2:
                    snippets.append(clean)

    return total, snippets


def highlight(text: str, terms: list[str]) -> str:
    for term in terms:
        pattern = re.compile(re.escape(term), re.IGNORECASE)
        text = pattern.sub(lambda m: yellow(m.group(0)), text)
    return text


# ── Commands ──────────────────────────────────────────────────────────────────
def cmd_query(terms: list[str]):
    if not terms:
        print("Usage: python wiki.py query <terms>")
        sys.exit(1)
    # split any quoted multi-word args into individual tokens
    terms = " ".join(terms).split()

    pages = load_pages()
    if not pages:
        print(dim("No wiki pages found."))
        return

    results = []
    for page in pages:
        s, snippets = score(page, terms)
        if s > 0:
            results.append((s, page, snippets))

    results.sort(key=lambda x: x[0], reverse=True)

    if not results:
        print(dim(f"No results for: {' '.join(terms)}"))
        return

    print(f"\n{bold('Search:')} {' '.join(terms)}   {dim(f'({len(results)} result(s))')}\n")

    for rank, (s, page, snippets) in enumerate(results, 1):
        tag_str = "  " + dim("·  ".join(page.tags)) if page.tags else ""
        summary = highlight(page.summary, terms)
        print(f"  {cyan(bold(page.name.replace('_', ' ')))}{tag_str}")
        print(f"  {summary}")
        for snippet in snippets:
            snippet_hi = highlight(snippet[:120], terms)
            print(f"  {dim('›')} {dim(snippet_hi)}")
        print()


def cmd_list():
    pages = load_pages()
    if not pages:
        print(dim("No wiki pages found."))
        return

    print(f"\n{bold('Wiki pages')}  {dim(f'({len(pages)} total)')}\n")
    col1 = max((len(p.name) for p in pages), default=10) + 2
    for page in pages:
        name_padded = page.name.replace("_", " ").ljust(col1)
        tags = dim(", ".join(page.tags)) if page.tags else ""
        print(f"  {cyan(name_padded)}  {page.summary[:70]}{'…' if len(page.summary)>70 else ''}")
        if tags:
            print(f"  {' ' * col1}  {tags}")
    print()


def cmd_show(name: str):
    # try exact match first, then case-insensitive
    candidates = list(WIKI_DIR.rglob("*.md"))
    match = None
    for p in candidates:
        if p.stem.lower() == name.lower().replace(" ", "_"):
            match = p
            break
    if not match:
        for p in candidates:
            if name.lower() in p.stem.lower():
                match = p
                break
    if not match:
        print(dim(f"Page not found: {name}"))
        sys.exit(1)
    print()
    print(match.read_text(encoding="utf-8"))


# ── Entry point ───────────────────────────────────────────────────────────────
def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return

    cmd = args[0].lower()

    if cmd == "query":
        cmd_query(args[1:])
    elif cmd == "list":
        cmd_list()
    elif cmd == "show":
        if len(args) < 2:
            print("Usage: python wiki.py show <PageName>")
            sys.exit(1)
        cmd_show(" ".join(args[1:]))
    else:
        print(f"Unknown command: {cmd}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
