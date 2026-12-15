# CHANGELOG: commercial edition

**Scope.** All changes were made to both editions. They are built from one source tree (`book/src/{ar,en}`) by one build (`book/scripts/build.py`).

**How to verify.** `book/checks/REPORT.md` holds every check result, and `python3 book/checks/run_checks.py` re-runs them all.

**Page counts.**

| Edition | Old | New |
|---|---|---|
| Arabic, digital | 630 | 564 |
| Arabic, print | — | 576 |
| English, digital | 639 | 581 |
| English, print | — | 590 |

The new counts include the new title, copyright, preface, glossary, references and index pages.

---

## First: intellectual-property risks

### 1. Exam questions rewritten

**What was rewritten.**
- The four sample finals A–D (chapter c10) and the eight practice exams (c11) are rewritten from scratch.
- The 22 boxes «في نماذج الاختبارات» / "In the sample exams" in Units 1–5 are rewritten to point to the new exams.

**How they were built.**
- `book/exams/content.py` defines the exams.
- `book/exams/engine.py` writes every computational solution step by step, in English and Arabic.
- `book/exams/render.py` writes `src/{ar,en}/c10.html`, `src/{ar,en}/c11.html` and `exams/answers.json`.

**New numbers.**
- None of the old primes is reused: 853, 947, 983, 1013, 1031, 1201, 1229, 1301, 1999, 2129, 2239.
- The Legendre questions use 1061, 1153, 1409, 1489, 1597, 1621, 1747, 1777, 1879, 1951, 2003 and 2083.
- The CRT systems, factorials, primitive roots, φ values and towers are all new.

**No fixed template.**
- The times are 90, 100, 120 and 150 minutes for the samples and 90–120 for the practice exams.
- The totals are 39–48 marks for the samples and 26–31 for the practice exams.
- Only B and D have a bonus.
- The question order differs from exam to exam, and so does the split of marks into parts.
- None of these remain in the book: "35 marks + Bonus", "120 minutes", "two hours", "(1+3+1 points)", "Don’t", "Show that 853 is a prime", "Use the properties of the Legendre symbol to find".

**Same types and difficulty.** CRT with coefficients; primality + Legendre symbol + solvability; perfect numbers; primitive roots (test, full list, non-existence); Wilson; φ (value, φ(n)=k, proofs); nested exponents; d(n); short Unit 1/2 proofs.

**Solutions.** Every question has a full step-by-step solution in both languages.

**Checks.** 1331 SymPy assertions run during generation, and the build stops if any fails. They cover:
- every number printed in a computed solution;
- every final answer;
- a numeric check of every proof.

**Old exam material inside lessons and review chapters also removed.** This was found by searching for the old numbers:
- worked examples on (858|2129), the CRT system mod 29/30/31, 17^{3^{50}}, 10 | 3^{4n}+9, φ(54936), (385|1999) and 1031;
- the quiz item on 1031, the self-check on 853, n^4+64;
- the "You will use it in: Sample …" references.

They were replaced by new, engine-generated examples (`exams/fix_review.py`, `fix_lessons.py`, `fix_c04.py`, `regen_lesson_examples.py`).

**Not changed.** Lessons still contain standard textbook results that any number-theory course proves, such as (p−2)! ≡ 1, n⁴+4 being composite, and αa+βb=1 ⇒ gcd = 1. They are general theorems, not copies of exam papers, so I left them.

### 2. Lecture-note fingerprints

**"Note" as something the reader already knows.**
- Every "the Note" / «الـ Note» is now a standalone "Remark" / «ملاحظة» or a numbered lemma.
- Unit 4's "Note" on divisor pairs became **Lemma 4.1**, with its own short proof.

**Exam wording.**
- "as written in the exam" / «كما تُكتب في الاختبار» → "the formal statement" / «الصيغة الرسمية».
- "the proof as you write it in the exam" → "the written proof" / «البرهان المكتوب».

**Lecturer numbering → the book's own numbering, with every internal reference updated.**
- Lemmas, numbered by unit: 1.1–1.9, 2.1, 3.1, 3.2, 4.1–4.5.
- Corollaries, numbered by unit and lesson: 1.4.1–1.4.3, 4.1.1, 4.3.1, 4.5.1, 4.7.1, 4.7.2, 4.8.1.
- Arabic forms: «تمهيدية 2.1», «نتيجة 1.4.2».

**Unit 5, Lesson 3.**
- Title: «اختبار الجذر الأولي» / "The Primitive-Root Test", in the heading, nav, contents and bookmarks.
- "Some references call it the Euler Criterion" is removed.
- The warning now appears once, as a remark inside the lesson; the duplicate in the formula sheet was removed.

**Problem-type wording.** «من أكثر أسئلة الاختبارات شيوعاً» → «من أهم أنواع المسائل», and likewise in English.

### 3. "All the questions were written for this book"

Deleted in both languages, in c10 and c11. The search now finds 0 occurrences.

### 4. «المحاضرة» → «الجلسة»; self-learner orientation

- «المحاضرة» → «الجلسة» in the study plans, and "lecture" → "session" in English. The 20-session plan is now a "study plan", not a "teaching plan".
- Exam-cram phrases were also removed: "the night before the exam", "tonight", "Mistakes That Cost Marks" / «أخطاء تضيع الدرجات».

---

## Second: publishing requirements

### 5. Title page

Comes after the cover (`src/{ar,en}/title.html`). It contains the title, the subtitle «[دليل الطالب العربي لمقرر نظرية الأعداد]», [اسم المؤلف] and [الناشر].

### 6. Copyright page

- © 2026 [اسم المؤلف]، جميع الحقوق محفوظة.
- ISBN [للورقي] / [للرقمي], and «الطبعة الأولى».
- The disclaimer, verbatim: «هذا الكتاب مرجع تعليمي مستقل، غير تابع لأي جامعة أو مقرر أو محاضر، ولم تعتمده أي جهة أكاديمية».
- The optional line [إفصاح عن استخدام أدوات الذكاء الاصطناعي في الإعداد].
- The font licences.

### 7. Author preface

One page (`src/{ar,en}/preface.html`). It covers:
- who the book is for;
- what it covers;
- what it does not cover: Möbius, Pell, continued fractions, Jacobi, Hensel;
- an explicit paragraph naming the three theorems stated without proof: (2|p), quadratic reciprocity, and the existence of primitive roots (U(p) cyclic).

Unit 5 now says "stated without proof" at each of those three places. Lesson 8 (reciprocity) lacked it before.

### 8. Back matter

**Index.** Generated automatically, with real page numbers.
- 65 terms (`data/terms_src.py` → `data/terms.json`).
- Each term is anchored at its first use in each lesson, and the page is read from the PDF.
- Arabic matching takes whole words only.

**Glossary.** Bilingual: Arabic → English in the Arabic edition, English → Arabic in the English edition.

**References.** Burton; Rosen; Niven–Zuckerman–Montgomery; William Stein (free). The glossary and references are printed as one flow.

### 9. Fonts

- Every font is embedded, including both covers (`pdffonts`: 0 not embedded).
- The page numbers were in Helvetica, which was **not** embedded and came from ReportLab's default font. They are now stamped in IBM Plex Sans Arabic (Latin digits), embedded.

---

## Third: content corrections

### 10. Perfect numbers

The text now reads: «يُعرف حتى الآن 52 عدداً تاماً، آخرها مرتبط بعدد ميرسين 2^136279841 − 1 المكتشف في أكتوبر 2024، ويتجاوز عدد أرقامه 82 مليون رقم» (and the same in English). "About 51" and "2018" are gone.

### 11. φ definition

- Unified everywhere: «عدد الأعداد الصحيحة x التي تحقق 1 ≤ x ≤ n و gcd(x, n) = 1».
- The patch «نضع φ(1)=1» is removed; φ(1)=1 now follows from the definition.
- U(n) = {1 ≤ x ≤ n−1 …} is kept in group contexts only, with a remark (n ≥ 2).

### 12. Arabic terms

- «عدد تام» for perfect number, including the key-proofs chapter and the index.
- «مربع كامل» for perfect square.
- «مبرهنة» for theorem, e.g. «أي مبرهنة أستخدم؟».
- «نظرية» is kept only where it means "theory", as in «نظرية الأعداد».

### 13. Division algorithm

- Stated as «لكل عدد صحيح a ولكل b > 0» in the lesson and in the formula sheet.
- The existence proof now covers negative a, with the example −7 = (−2)(4) + 1.
- The old letters b = qa + r were changed to a = qb + r everywhere.

### 14. History

- Fermat's margin note: «نحو 1637». The little theorem stays at 1640.
- Euler 1736: «أول برهان منشور».
- Also fixed in the history timeline figure.

### 15. Unit 3, Lesson 4

- Now relies on the existence of inverses from Unit 2 (Lesson 8, linear congruences), with a short proof that the inverse is in U(p).
- "a theorem from abstract algebra used without proof" is removed.
- The word «زمرة» no longer appears in Unit 3; it first appears in Unit 4 (Lagrange).

### 16. Recurring-questions table

- Rebuilt from the exam data itself, covering all four sample exams A–D.
- The stated count is computed, not typed: **6 types appear in all four** (CRT, Legendre, perfect numbers, primitive roots, Wilson, φ).

### 17. English

- "In simple terms In simple terms" and other doubled labels are removed.
- "Don’t" → "Do not".
- The fixed headings now read naturally:
  - "The idea"
  - "Study tip"
  - "Where this fits"
  - "Exercises"
  - "Step by step"
  - "Proof idea"
  - "Unit N test"

---

## Fourth: layout

### 18. Orphan pages

- `orphans: 2; widows: 2`.
- `break-after: avoid` on headings.
- Boxes and tables shorter than a third of the printable height get `break-inside: avoid`, measured at print width.
- Lessons, exams and front-matter sections now flow on instead of each starting a new page.
- If a document still has a page whose content ends above 30% of its height, the build reprints it at a slightly different scale (at most 4% smaller) and keeps the best result.
- **Result: 0 low-fill pages in all four PDFs.** Part dividers, the cover and the title/copyright pages are exempt by design.

### 19. Lesson title pages

The 45 full-page lesson title pages are now a compact band, well under half a page, with the lesson starting directly after it.

| | Old | New digital |
|---|---|---|
| Arabic | 630 | 564 |
| English | 639 | 581 |

That is 66 and 58 fewer pages, even after adding about 8 pages of new front and back matter.

### 20. Arabic contents table

- Generated from the real page numbers.
- Latin and math runs are isolated with `<bdi dir="ltr">`.
- The row «الدرس 7: (−1|p) و (2|p)» now has its page number.

### 21. Formatted symbols

| Where | Form |
|---|---|
| Contents table, lesson headers, headings | typeset with KaTeX |
| Bookmarks | Unicode: `ordₘ(a)`, `2ᵏ − 1`, `(−1|p)` |

No raw `ord_m` or `2^k` remains (search result 0).

### 22. Extractable Arabic text

**The bug.** Chromium writes letter-ligature glyphs (لا، لى …) with an ActualText in logical order inside a reversed run, and poppler and MuPDF then swapped those letters.

**The fix.** `scripts/fix_text_layer.py` corrects the text layer: it reverses those ActualText strings and decomposes presentation forms in ToUnicode.

**Result.** `pdftotext` gives «الأعداد» and «مبرهنة» correctly, about 330 and 282 times, with 0 swapped forms.

**Remaining limitation.** pdftotext still inserts a space after some non-joining letters («نظر ية»). This is a poppler spacing heuristic: the characters themselves are correct.

### 23. Two versions per language

**Digital.** Colour, with the cover.

**Print (black and white).**
- Colours are converted to grey of the same lightness, including the SVG figures.
- Boxes are light grey with dark, clear borders (`css/print-bw.css`).
- Symmetric margins: 16 mm top, 18 mm bottom, 20 mm inside and outside. 20 mm = 0.79 in, which is at least 0.75 in.
- No background reaches the page edge, so there is no bleed.

### 24. Cover

**Front.** The raster cover (200 ppi, undocumented source) is replaced by an original **vector** design: a Sacks spiral of the primes, generated by `scripts/cover_art.py`. [اسم المؤلف] is on the front cover.

**Full print cover** (`dist/NumberTheory_{AR,EN}_cover_print.pdf`, vector, plus a 300 ppi PNG):
- back + spine + front, with 0.125 in bleed;
- spine from the KDP formula on the final print page count, assuming white paper (see TODO_AUTHOR.md).

| | Pages | Spine | Full size |
|---|---|---|---|
| Arabic | 576 | 1.297 in | 18.087 × 11.94 in |
| English | 590 | 1.329 in | 18.119 × 11.94 in |

---

## Fifth: verification

See `book/checks/REPORT.md`, produced by `book/checks/run_checks.py`:

- fonts;
- low-fill pages;
- bookmarks against the contents table against the page titles;
- SymPy;
- banned strings;
- AR/EN parity;
- Arabic text extraction.

All passed at the time of this build.

---

## Addition: the visual guide (الدليل المصوّر)

A companion PDF in each language:
- `dist/NumberTheory_VisualGuide_AR.pdf`
- `dist/NumberTheory_VisualGuide_EN.pdf`

Each is 40 landscape A4 pages: a cover, a contents page with a key to the diagrams, and 38 plates.

- **Overview.** The book at a glance (chapter lengths), the big map of how the ideas connect across the five units, and how to study with the book.
- **Each unit.**
  - A mind map of all its lessons, each with its key idea.
  - A concept map with labelled arrows.
  - Computed diagrams. Unit 1: Euclid's algorithm as squares, the sieve to 100, gcd/lcm as a Venn diagram, Diophantine lattice points. Unit 2: the congruence clock, power cycles, the CRT grid, a linear-congruence flow. Unit 3: powers mod 7, Wilson pairs mod 13, the divisors of 72, d(n) to 40. Unit 4: abundant/perfect/deficient to 60, Mersenne → perfect, φ(n) to 100, Σφ(d) = n, nested exponents. Unit 5: powers mod 11, primitive-root cycles, residues mod 13, (−1|p) and (2|p) by p mod 8, the reciprocity table, Legendre-symbol steps.
- **Review.** Which tool for which question, and a map of the marks for each question type in the 12 exams (taken from `exams/answers.json`).

How the guide is built:
- Every plate gives the lesson and page of the topic in the digital edition of the book.
- Every number in the figures is computed by the build, and hand-typed claims are checked with SymPy: 708 checks.
- All fonts are embedded, and the Arabic text layer is repaired as in the book.
- Bookmarks: one per plate, grouped by unit.
- Build: `python3 book/guide/make_guide.py` (needs the book built first, for the page numbers).

---

## The visual guide merged into the book

The 38 plates of the visual guide, with its contents page and key to the diagrams, are now pages of all four editions of the book.

Where they are:
- Part One opens with the guide's contents page and key, then the three overview plates.
- Each unit (chapter) ends with its plates: a mind map, a concept map and the computed diagrams (6, 6, 6, 7 and 8 plates).
- Part Two (review) ends with the two review plates, just before the exams.

How they are set:
- Digital editions: landscape pages, in colour. The page number is in the plate's own footer.
- Print editions: every page keeps the A4 portrait trim that KDP needs. Each plate is turned a quarter turn (its top to the left edge), scaled to 88% inside the print margins (20 mm inner and outer), and printed in grey. The page number is stamped upright as on every other page.
- The "In the book" page references on each plate are the page numbers of that edition, so they differ between the digital and the print edition.
- The contents table, the bookmarks and the PDF page labels list every plate.
- "How to Use This Book" has a new point that explains the plates.

Other changes:
- The plate "Why Σφ(d) = n" is now titled "Why the sum of φ(d) over the divisors of n is n", so that its title can be found in the text of the page.
- `scripts/fix_text_layer.py` marks each repaired font map and does not repair it twice. The print plates are repaired before they are turned, and the second repair had swapped two Arabic letters.

Page counts and spines:

| Edition | Before | After |
|---|---|---|
| Arabic, digital | 564 | 604 |
| Arabic, print | 576 | 616 |
| English, digital | 581 | 620 |
| English, print | 590 | 630 |

The KDP covers were rebuilt for the new spines: Arabic 1.387 in, English 1.419 in, on white paper.

The separate guide PDFs (`NumberTheory_VisualGuide_AR/EN.pdf`) are still built. Their page references are to the new digital edition.

`checks/run_checks.py` passes on all four PDFs.
