# Japan Sourcing — the four-layer triangulation

> Scouted and URL-verified 2026-07-02 (all links live-fetched; "text OK" = pypdf-confirmed).
> Japan has no free official textbooks (tier B), but four legal free layers triangulate to a
> real lane. **Upgrade path:** the user is buying physical textbooks (詳説日本史, 歴史総合,
> 言語文化) and will scan them — when those arrive, extract the real books and supersede;
> until then the lane is honestly labeled curriculum + broadcast-course + publisher excerpts.
> Working copies of everything below: `data/sources/jp/`.

## Layer 1 — MEXT 学習指導要領 + 解説 (the legal backbone; `curriculum-standard`)
Content-dictating government documents: prescribe unit-by-unit what must be taught and the
interpretive angle. Verbatim quoting unproblematic. Lack narrative voice.
- 本文 (all HS subjects, 604 pp, text OK): mext.go.jp/content/20230120-mxt_kyoiku02-100002604_03.pdf → `shidoyoryo_honbun.pdf`
- 解説 地理歴史編 (455 pp — full 歴史総合/日本史探究/世界史探究 chapters, text OK): mext.go.jp/content/20220802-mxt_kyoiku02-100002620_03.pdf → `kaisetsu_chireki.pdf`
- 解説 国語編 (288 pp; AES-encrypted empty password — needs `pip install cryptography`, installed): mext.go.jp/content/20250410-mxt_kyoiku01-100002620_02.pdf → `kaisetsu_kokugo.pdf`

## Layer 2 — NHK高校講座 学習メモ via Wayback Machine (`broadcast-course`, new schema kind)
Two-page narrative lesson essays by course professors (日本史=本郷和人, 世界史=本村凌二) —
the closest free proxy to textbook storytelling, clean text layers. Live site is now
auth-gated (NHK ONE, Oct 2025; PDFs 401) — **fetch via web.archive.org**; CDX inventory
saved at `data/sources/jp/cdx_all.txt`.
- 日本史: full 2019 set `…/kokokoza/tv/nihonshi/archive/19_nihonshi_01..48.pdf` (+ newer memo_00000005xx set)
- 世界史: 46 memo PDFs; 国語 radio courses (国語総合53/古典53/現代文43); 言語文化 sparse (3).
- Sample verified: web.archive.org/web/20191204214433/https://www.nhk.or.jp/kokokoza/tv/nihonshi/archive/19_nihonshi_11.pdf → `nhk_memo_11.pdf`
- Posture: NHK content is copyrighted — facts + ≤2-sentence cited quotes, never redistribute.
- Caveat: 日本史 course predates the 2022 reform (old 日本史B alignment — fine for events).

## Layer 3 — Publisher materials (`commercial-textbook`; the Tokyo Shoseki lead)
- **MEXT centrally hosts every approved textbook's 編修趣意書** (editorial-intent statement,
  chapter-by-chapter, in the publisher's own voice — framing data, and intra-Japan divergence
  when compared across the 7 日本史探究 publishers). Hub: mext.go.jp/a_menu/shotou/kyoukasho/tenji/1371187.htm
  - 山川 詳説日本史 (日探705) 趣意書 (10pp, clean): → `shuisho_nichitan705.pdf`
  - 東京書籍 歴史総合 (歴総002) 趣意書 → `ts_rekiso_shuisho.pdf`; 精選言語文化 趣意書 → `ts_genbun_shuisho.pdf`
- **Yamakawa** (new-textbook.yamakawa.co.jp): 内容解説資料 digest with REAL 詳説日本史 sample
  spreads whose prose extracts verbatim (19pp) → `nichitan705_digest.pdf`; 年間指導計画 XLSX =
  full TOC + per-unit aims + primary sources + 配当時数 (hours = emphasis proxy):
  `setan704_syllabus.xlsx` (詳説世界史), `rekisou_syllabus.xlsx` (歴史総合).
- **Tokyo Shoseki** (real domain **ten.tokyo-shoseki.co.jp**; user's lead): product pages
  `…/text/hs/{shakai|kokugo}/<id>/` with 趣意書/シラバス per book. 精選言語文化 syllabus
  (43pp, every 教材名 = the de-facto literary canon, per-work goals) → `ts_genbun_syllabus.pdf`.
- Digital-textbook viewers: login-gated, not an extraction path. Free HS digital textbooks: none (confirmed).

## Layer 4 — Exams + public-domain literature
- DNC 共通テスト past papers free (dnc.ac.jp/kyotsu/kakomondai/): canonicality signal
  (`exam-syllabus`). Caveat: CID fonts → mojibake, needs OCR; 国語 passages partially omitted.
  Sample: `dnc_nihonshi_r7.pdf`. Use as a check, not a primary source, in v1.
- **The literature itself is free**: Japan has NO national set-text list — the publishers'
  TOCs ARE the canon (they converge: 羅生門 in essentially every 言語文化 book). Quote the
  works at full fidelity from Aozora Bunko (aozora.gr.jp — 羅生門, 山月記, Sōseki, Dazai…)
  and NDL (dl.ndl.go.jp) for classical texts (万葉集, 平家物語, 徒然草, 奥の細道).

## Extraction plan (v1, free-source lane)
Units: NHK 日本史 essays grouped into era units (primary event source) + NHK 世界史 (Japan's
world-telling) + 解説 歴史総合/探究 chapters (official framing) + 趣意書/digest (textbook
framing, incl. intra-publisher divergence notes) + 言語文化 canon units (publisher syllabus
works-list + Aozora verbatim quotes). Honest manifest: this is NOT textbook extraction —
label kinds precisely; upgrade when the user's scans arrive.
