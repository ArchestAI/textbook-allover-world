# Data license

## 1. The dataset — CC BY 4.0

The dataset in `data/` (event records, alignment-key registry, theme vocabulary,
source manifests) is © the One Earth textbook project contributors and is licensed
under the **Creative Commons Attribution 4.0 International** license (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/

You may share and adapt it for any purpose, including commercially, provided you
give appropriate credit ("One Earth textbook dataset"), link the license, and
indicate changes.

Two clarifications on what that license covers:

- **Facts are not copyrightable** — dates, actors, places, and the fact that a
  given textbook teaches a given event are free for anyone regardless of this
  license. What CC BY 4.0 covers is our curation and compilation: the selection,
  the summaries-as-taught, the framing notes, the alignment keys, the theme
  vocabulary, and the translations we authored.
- **The license does not cover the quoted textbook passages.** See §2.

## 2. Quotations remain © their publishers

Each event record may carry a short quotation (≤2 sentences) from the textbook it
documents, in the original language, with a full citation (title, publisher, year,
page locator, link to the official source). These quotations remain the copyright
of their respective publishers — national ministries of education and their
publishing organs — and are reproduced here under the quotation right recognized
in the source jurisdictions and internationally (Berne Convention art. 10(1);
e.g. Egypt Law 82/2002 art. 171, PRC Copyright Law art. 24(2), Iran 1970 Act
art. 7), for the purposes of documentation, comparison, criticism, and teaching.

If you redistribute the dataset, keep the citations attached to the quotes.
If you are a rights holder with a concern about a specific quotation, open an
issue; per-source posture notes live in `docs/RIGHTS.md`.

## 3. What is deliberately NOT in this repository

- No textbook scans, PDFs, or full text — ever. The manifests under
  `data/sources/<cc>/` record exactly which official editions were used and where
  they are published; the books stay with their publishers.
- No API keys or acquisition session state.
