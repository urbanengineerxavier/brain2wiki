#!/usr/bin/env python3
"""
pdf_to_md.py — Convert a PDF to Markdown using OpenDataLoader

Usage:
  python pdf_to_md.py raw/paper.pdf

Output:
  raw/paper.md  (written alongside the original PDF)

Requirements:
  Java 11+  (check: java -version)
  pip install -U opendataloader-pdf
"""

import sys
import subprocess
from pathlib import Path


def ensure_opendataloader():
    try:
        import opendataloader_pdf
        return opendataloader_pdf
    except ImportError:
        print("opendataloader-pdf not found — installing...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-U", "opendataloader-pdf"]
        )
        import opendataloader_pdf
        return opendataloader_pdf


def convert(pdf_path: str) -> str:
    path = Path(pdf_path).resolve()

    if not path.exists():
        print(f"Error: file not found — {pdf_path}")
        sys.exit(1)

    if path.suffix.lower() != ".pdf":
        print(f"Error: expected a .pdf file, got — {path.name}")
        sys.exit(1)

    odl = ensure_opendataloader()

    output_dir = path.parent
    md_path = output_dir / (path.stem + ".md")

    print(f"Converting {path.name} → {md_path.name} ...")
    odl.convert(
        input_path=[str(path)],
        output_dir=str(output_dir),
        format="markdown",
    )

    if md_path.exists() and md_path.stat().st_size > 0:
        size_kb = md_path.stat().st_size // 1024
        print(f"✅  Done: {md_path}  ({size_kb} KB)")
        return str(md_path)

    # OpenDataLoader produced empty output — fall back to pdftotext
    print("⚠️   OpenDataLoader produced empty output. Falling back to pdftotext...")
    result = subprocess.run(
        ["pdftotext", str(path), str(md_path)],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print("❌  pdftotext also failed.")
        print("    Make sure Java 11+ is installed: java -version")
        print("    For pdftotext: sudo apt install poppler-utils  (Linux) or brew install poppler (Mac)")
        sys.exit(1)

    size_kb = md_path.stat().st_size // 1024
    print(f"✅  Done (via pdftotext fallback): {md_path}  ({size_kb} KB)")
    return str(md_path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    convert(sys.argv[1])
