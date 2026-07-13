# Source Availability — high-school history & literature textbooks, 19 countries

> Researched 2026-06-12 (web agent; URLs verified live unless noted). This is the Phase 1
> acquisition map. Headline: **nine countries publish free official full textbooks online.**
> Russia's new unified textbook is the most politically significant and is NOT openly
> published (federal programme is the legal proxy). Even fully-commercial countries
> publish detailed curriculum/set-text lists free.

## Summary table: ease of access

| Tier | Country | What you get free | Key URL | Lang |
|---|---|---|---|---|
| **A** | India | All textbooks, PDF, no login — verified | ncert.nic.in/textbook.php | EN+HI |
| A | Greece | All textbooks, HTML+PDF — verified | ebooks.edu.gr | EL |
| A | Turkey | All lise textbooks, PDF — verified | ogmmateryal.eba.gov.tr/etkilesimli-kitaplar | TR |
| A | Ethiopia | G9–12 textbooks, direct PDFs verified | elearn.moe.gov.et | EN |
| A | China | All textbooks, browser viewing (login to download) | basic.smartedu.cn/tchMaterial | ZH |
| A− | Iran | All textbooks, PDF — geo-restricted outside Iran | chap.sch.ir | FA |
| A− | Egypt | All textbooks, PDF — portal bot-blocks abroad | studentbooks.moe.gov.eg | AR |
| A− | Saudi Arabia | Textbook PDFs via iEN; may need login | ien.edu.sa | AR |
| A− | Mexico | Free full textbooks for Telebachillerato only | libros.conaliteg.gob.mx | ES |
| **B** | South Korea | Publisher e-book viewers + NCIC curriculum | ncic.re.kr | KO |
| B | France | Programmes + bac set-works; Lelivrescolaire partial | eduscol.education.fr | FR |
| B | UK | Exam specs incl. set-text lists (very detailed) | aqa.org.uk | EN |
| B | USA | OpenStax full free textbook + state standards | openstax.org | EN |
| B | Russia | Federal programmes mirroring unified textbook | edsoo.ru/rabochie-programmy | RU |
| B | Brazil | BNCC + PNLD guide + FUVEST reading lists | basenacionalcomum.mec.gov.br | PT |
| B | Japan | Course of Study + ~400pp commentaries | mext.go.jp | JA |
| B | Nigeria | Free WASSCE History Textbook (KCL) + WAEC syllabi | wasscehistorytextbook.com | EN |
| **C** | Germany | Länder curricula + Abitur set-text lists | lehrplanplus.bayern.de | DE |
| C | Italy | Indicazioni Nazionali PDF + maturità papers | istruzione.it | IT |

## Per-country detail

### Japan
- Commercial publishers, MEXT-screened. **Yamakawa 『詳説日本史』 ≈ 52–60% adoption — the dominant history textbook.** 歴史総合 (compulsory modern JP+world): Yamakawa, Teikoku Shoin, Tokyo Shoseki.
- No free textbooks. Proxies: 2018 HS Course of Study PDF — mext.go.jp/content/20230120-mxt_kyoiku02-100002604_03.pdf ; Geography-History 解説 commentary (~400pp, content-dictating) — mext.go.jp/content/20220802-mxt_kyoiku02-100002620_03.pdf
- Literature: 現代の国語/言語文化 (Daiichi Gakushūsha, Tokyo Shoseki lead); proxy = 国語 chapter of Course of Study.

### United Kingdom (England)
- Commercial; content driven by exam boards (AQA ~55%, Edexcel ~30%, OCR ~15%).
- Specs are complete free syllabi: AQA GCSE History 8145 — aqa.org.uk/subjects/history/gcse/history-8145/specification ; Edexcel 1HI0 PDF; OCR A-level H505; DfE KS3 programme.
- Literature: GCSE set texts (Macbeth, A Christmas Carol, An Inspector Calls, Power & Conflict anthology) in AQA 8702 spec.

### France
- Commercial (Nathan, Belin, Hachette…); binding national programmes. **Lelivrescolaire.fr** CC BY-NC-SA manuals — lycée titles only partially unlocked since Hachette acquisition.
- Programmes: eduscol.education.fr/1667/… ; BO text education.gouv.fr/bo/19/Special1/MENE1901577A.htm
- Literature: annual bac set-works lists in the BO (2026–27: Corneille, Musset, Rimbaud, Balzac, Colette, Sarraute…).

### Greece
- Full state monopoly, all free: ebooks.edu.gr. Lykeio history: Α' Ancient World; Β' Medieval & Modern 565–1815; Γ' Modern & Contemporary 1815–today; Γ' humanities Θέματα Νεοελληνικής Ιστορίας.
- Literature: Κείμενα Νεοελληνικής Λογοτεχνίας anthologies, same portal.

### USA
- No national curriculum; HMH, McGraw Hill, Savvas dominate. AP classics: The American Pageant, Give Me Liberty!
- Free: **OpenStax** US History + World History (CC-licensed full textbooks) — openstax.org/details/books/us-history ; CA H-SS Framework PDF; Texas TEKS; AP CEDs.
- Literature proxy: Common Core ELA + Appendix B exemplar texts.
- **Acquired 2026-07-13**: OpenStax *U.S. History* full PDF (987 pp, 130 MiB, assets CDN,
  byte-complete) → `data/sources/us/` — 61 curated units, lane extracted & verified same
  day. NOTE: license is **CC BY-NC-SA 4.0**, not plain CC BY (see `RIGHTS.md` §USA).
  Standards layer (CA Framework / TEKS framing) and World History remain unacquired —
  candidates for a later enrichment pass, Japan-style.

### Egypt
- State-published, free PDFs yearly: studentbooks.moe.gov.eg (geo/bot-blocks abroad but live). التاريخ for الثانوية العامة. Literature inside اللغة العربية books.
- **Acquired 2026-07-06** via the portal's own unfenced Azure CDN,
  `elearnningcontent.blob.core.windows.net` (blob URLs leaked by mirror sites; local MD5
  matches CDN Content-MD5 → byte-identical ministry originals). 4 books in
  `data/sources/eg/`: G10 «مصر الحضارة» (171pp), G11 أدبي «مصر والحضارة الإسلامية» (201pp),
  G12 أدبي «تاريخ مصر والعرب الحديث والمعاصر» (152pp, the 8-chapter classic), + G12
  اللغة العربية (232pp, poetry anthology) — all ٢٠٢٥–٢٠٢٦ editions.
- **All are raster scans (no text layer)** → OCR lane: macOS Vision ar-SA via
  `scripts/ocr_vision.swift` (see FIELD-NOTES 2026-07-06). History books are whole-year
  volumes (no term split). Baccalaureate transition: G10 2025/26 is the first البكالوريا
  cohort; new track-specific G11 books expected ~Sept 2026 — re-check the CDN's 2027 tree.

### Saudi Arabia
- State-published, free via iEN: ien.edu.sa (may need Saudi login from abroad). Track-based التاريخ / الدراسات الاجتماعية. Literature: الكفايات اللغوية.

### Italy
- Fully commercial (Zanichelli, Laterza…). Giardina–Sabbatucci–Vidotto *Nuovi profili storici* the licei classic; Barbero–Carocci.
- Free proxy: Indicazioni Nazionali per i licei (DM 211/2010, ~445pp PDF) + maturità past papers. Literature anthology: Baldi–Giusso (commercial).

### Ethiopia
- State-published, free, in English: elearn.moe.gov.et (slow). Direct G9 & G11 History PDFs verified. Mirrors: fetena.net, kehulum.com. No standalone literature subject.

### Mexico
- CONALITEG free books fully cover primaria/secundaria; at prepa level only **Telebachillerato** books are free: Historia de México I/II, Historia Universal Contemporánea, Literatura I/II — libros.conaliteg.gob.mx (verified). 2023 MCCEMS reform folds history into Ciencias Sociales progressions.

### China
- State-unified 统编版 (PEP/MoE). History: 中外历史纲要 上/下 + 3 selective volumes. Free: basic.smartedu.cn/tchMaterial (view free, login to download); jc.pep.com.cn. Literature: 统编版 语文 5 volumes.

### India
- NCERT, all free, verified. Class 11 *Themes in World History*; Class 12 *Themes in Indian History* I–III. Literature: Hornbill, Snapshots, Flamingo, Vistas, Aroh… same portal. **Easiest country to start with.**

### Iran
- State (OERP), free PDFs: chap.sch.ir — geo-restricted from US IPs; mirrors exist. تاریخ ۱–۳ (Iran + world). Literature: فارسی + علوم و فنون ادبی.

### Turkey
- MEB, free PDFs verified: ogmmateryal.eba.gov.tr. Tarih 9–11, İnkılap Tarihi 12, Çağdaş Türk ve Dünya Tarihi. Literature: Türk Dili ve Edebiyatı 9–12 same hub.

### Russia
- **Unified state textbook since 2023 (Medinsky & Torkunov, Просвещение)** — not openly published; digital behind Gosuslugi login. Legal proxy: federal work programme ФРП История 10–11 (edsoo.ru PDF, mirrors the book's structure). Unofficial full text: trojden.com (flag legal status). Literature: ФРП Литература with full canonical list.

### Germany
- 16 Länder, commercial books (Klett *Geschichte und Geschehen*, Cornelsen, Westermann). Free: LehrplanPLUS Bayern, NRW Zentralabitur Vorgaben, KMK standards. Literature canon largely public domain (projekt-gutenberg.org).

### South Korea
- Government-authorized commercial 한국사 (~8 publishers; Miraen/Visang lead). Several publishers host free e-book viewers (Visang full Korean History e-book!). Curriculum full-text: ncic.re.kr.

### Nigeria
- Commercial; history dropped ~2009, reintroduced 2018. **Free full textbook: WASSCE History Textbook (KCL + West African historians, 2021)** — wasscehistorytextbook.com (direct PDF). WAEC e-learning + NERDC e-curriculum as proxies. Literature: WAEC rotating prescribed lists.

### Brazil
- PNLD: state buys commercial books, distributes free physically; PDFs not public. PNLD digital guide has reviews + sample pages of every approved book. Free: BNCC full PDF, ENEM past exams, FUVEST reading lists; texts on dominiopublico.gov.br.

## Implications for Phase 1
1. **Start extraction with tier A**: India, Greece, Turkey, Ethiopia (+ China via viewer). Full real textbooks, zero legal friction.
2. Mexico pilot should use the **Telebachillerato** Historia de México I/II — they're the free official ones.
3. Japan (a tier-1 priority for this project) needs the Course of Study + 解説 commentary as scaffold, plus library access to Yamakawa 詳説日本史 for quote-level work.
4. Russia: use ФРП programme as the legal skeleton; treat the Medinsky textbook narrative as a special case study.
5. Record per-source license metadata from day one (see docs/prior-art.md §4).
