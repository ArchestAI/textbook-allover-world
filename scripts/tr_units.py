#!/usr/bin/env python3
"""Write TR extraction unit files from /tmp/<book>.txt page-marked dumps.

Usage: edit UNITS below, run. Each unit: (slug, title_tr, book, [(a,b), ...] page ranges).
Cleans page-number lines, figure-caption lead lines, repeated unit headers.
"""
import re, os, sys, json

OUT = '/Users/bbtiger/cc/textbook-allover-world/data/sources/tr/chapters'

capre = re.compile(r'^\s*(Görsel|Harita|Tablo|Grafik|Şema|Şekil)\s+\d+\.\d+\s*$')

def load_pages(book):
    txt = open(f'/tmp/{book}.txt').read()
    parts = re.split(r'\n===== PAGE (\d+) =====\n', txt)
    return {int(parts[i]): parts[i+1] for i in range(1, len(parts), 2)}

def clean(t, header_words):
    out = []
    for ln in t.split('\n'):
        s = ln.strip()
        if not s:
            continue
        if s.isdigit():
            continue
        if capre.match(s):
            continue
        if re.fullmatch(r'\d+\. (ÜNİTE|Ünite|ünite)', s):
            continue
        if s in header_words:
            continue
        out.append(s)
    return '\n'.join(out)

def write_units(units, header_words=()):
    cache = {}
    report = []
    for slug, title, book, ranges in units:
        if book not in cache:
            cache[book] = load_pages(book)
        pgs = cache[book]
        body = '\n'.join(pgs.get(p, '') for a, b in ranges for p in range(a, b+1))
        body = clean(body, set(header_words))
        text = f"===== {title} =====\n" + body + "\n"
        path = os.path.join(OUT, slug + '.txt')
        with open(path, 'w') as f:
            f.write(text)
        report.append({
            'slug': slug, 'title': title, 'book': book,
            'pages': ','.join(f'{a}-{b}' for a, b in ranges),
            'words': len(body.split()), 'bytes': len(text.encode()),
        })
    print(json.dumps(report, ensure_ascii=False, indent=1))
