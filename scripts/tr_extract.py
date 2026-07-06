#!/usr/bin/env python3
"""Extract page-marked text from TR MEB PDFs and report unit structure."""
import re, sys
from pypdf import PdfReader

def extract(slug):
    r = PdfReader(f'/Users/bbtiger/cc/textbook-allover-world/data/sources/tr/{slug}.pdf')
    n = len(r.pages)
    with open(f'/tmp/{slug}.txt', 'w') as f:
        for i, p in enumerate(r.pages, 1):
            f.write(f"\n===== PAGE {i} =====\n")
            try:
                f.write(p.extract_text() or '')
            except Exception as e:
                f.write(f"[extract error: {e}]")
    print(slug, 'pages:', n)

def load_pages(slug):
    txt = open(f'/tmp/{slug}.txt').read()
    parts = re.split(r'\n===== PAGE (\d+) =====\n', txt)
    return {int(parts[i]): parts[i+1] for i in range(1, len(parts), 2)}

if __name__ == '__main__':
    for slug in sys.argv[1:]:
        extract(slug)
