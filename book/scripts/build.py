#!/usr/bin/env python3
"""Build the Number Theory book as PDF.

usage:  python3 scripts/build.py ar digital     -> dist/NumberTheory_AR_digital.pdf
        python3 scripts/build.py en print       -> dist/NumberTheory_EN_print.pdf
        python3 scripts/build.py all            -> the four PDFs

Needs: Python 3.9+, `pip install -r requirements.txt`, Node.js (`npm install` in this folder, for KaTeX),
and Chromium for Playwright (`python3 -m playwright install chromium`, or set CHROMIUM=/path/to/chrome).

Pipeline
  1. Every source page in src/<lang>/ keeps its math as TeX (\\( \\) and \\[ \\]). KaTeX renders it to HTML
     (scripts/render_math.js); a TeX error stops the build.
  2. Index terms (data/terms.json) are marked in the chapters, so the index can find their pages.
  3. Headless Chromium prints each part to PDF (css/print.css on top; css/print-bw.css for the print edition).
  4. The parts are merged, page numbers are stamped with an embedded font (IBM Plex), bookmarks and page
     labels are added, and the Arabic text layer is repaired so the PDF text can be copied and searched.
  5. The contents table and the index are generated from the real page numbers, so they never go stale:
     the front matter is printed again with the real numbers until its length is stable.
"""
import html as H, json, os, re, shutil, subprocess, sys, tempfile, unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
from pypdf.generic import Fit, NameObject, DictionaryObject, ArrayObject, NumberObject, TextStringObject
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tex2uni import text_with_math_to_unicode  # noqa: E402
from fix_text_layer import fix_text_layer  # noqa: E402
import book_meta as META  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'guide'))
import make_guide as GUIDE  # noqa: E402  the visual guide: landscape plates placed inside the book

ROOT = Path(__file__).resolve().parent.parent
CHROME = os.environ.get('CHROMIUM') or next((p for p in ['/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'] if Path(p).exists()), None)

MATH = re.compile(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', re.S)


def render_math(text):
    """replace \\(..\\) / \\[..\\] by KaTeX HTML (one Node call per page)"""
    found = []
    for m in MATH.finditer(text):
        tex, disp = (m.group(1), 0) if m.group(1) is not None else (m.group(2), 1)
        found.append([H.unescape(tex), disp])
    if not found:
        return text
    uniq = list({(t, d): None for t, d in found})
    out = subprocess.run(['node', str(ROOT / 'scripts' / 'render_math.js')], input=json.dumps(uniq).encode(),
                         capture_output=True, cwd=ROOT)
    if out.returncode:
        raise SystemExit(out.stderr.decode())
    rendered = dict(zip(uniq, json.loads(out.stdout)))
    def rep(m):
        tex, disp = (m.group(1), 0) if m.group(1) is not None else (m.group(2), 1)
        return rendered[(H.unescape(tex), disp)]
    return MATH.sub(rep, text)


# ---------------------------------------------------------------- page scripts
PREP_JS = """([key, ans]) => {
  document.documentElement.setAttribute('data-theme', 'light');
  document.querySelectorAll('details').forEach(d => d.open = true);
  document.querySelectorAll('[data-quiz]').forEach(z => {
    const k = document.createElement('div'); k.className = 'qkey';
    const h = document.createElement('h4'); h.textContent = key; k.appendChild(h);
    const ol = document.createElement('ol');
    z.querySelectorAll('.qe').forEach(e => { const li = document.createElement('li'); li.innerHTML = e.innerHTML.replace(ans, ''); ol.appendChild(li); });
    k.appendChild(ol); z.querySelector('.in').appendChild(k); });
  document.querySelectorAll('.mind a').forEach(a => a.removeAttribute('href'));
}"""
# heading text with the math given back as TeX (for bookmarks and the contents table)
TITLES_JS = """() => [...document.querySelectorAll('main.wrap > h2')].map(h => {
  const c = h.cloneNode(true); c.querySelectorAll('.n').forEach(x => x.remove());
  c.querySelectorAll('.katex').forEach(k => { const a = k.querySelector('annotation');
    k.replaceWith(document.createTextNode('\\\\(' + (a ? a.textContent : '') + '\\\\)')); });
  return c.textContent.replace(/\\s+/g, ' ').trim(); })"""


KEEP_JS = """(limit) => { let n = 0;
  document.querySelectorAll('.box, .tw, table, figure, .fig, li.qq, .qkey, .mindw, .lcover, .dm').forEach(e => {
    if (e.getBoundingClientRect().height < limit) { e.classList.add('keep'); n++; } });
  return n; }"""


def low_pages(pdf, limit=0.30):
    """pages of a PDF whose content ends above `limit` of the page height (footer band ignored)"""
    from PIL import Image
    d = Path(tempfile.mkdtemp(prefix='lf_'))
    subprocess.run(['pdftoppm', '-r', '12', '-gray', str(pdf), str(d / 'p')], check=True)
    bad = []
    for f in sorted(d.iterdir()):
        im = Image.open(f); w, h = im.size; px = im.load(); bottom = 0
        for y in range(int(h * 0.92)):
            if any(px[x, y] < 235 for x in range(int(w * 0.04), int(w * 0.96))):
                bottom = y
        if bottom / h < limit:
            bad.append(int(f.stem.split('-')[1]) - 1)
        f.unlink()
    d.rmdir()
    return bad


ZOOMS = [1.0, 0.99, 0.98, 0.97, 0.985, 0.975, 0.965, 0.96, 1.01, 1.02]


def print_pdf(page, src_html, out, variant, newpage=False, nohead=True, key=None, ans=None, fill=True):
    """print one HTML file; if a page (other than a deliberately short single page) ends above 30% of its height,
    print it again at a slightly different scale (at most 4% smaller or 2% larger) and keep the best result"""
    best = None
    for z in (ZOOMS if fill else [1.0]):
        res = _print_once(page, src_html, out, variant, newpage, nohead, key, ans, z)
        bad = low_pages(out) if fill and res[1] > 1 else []
        if best is None or len(bad) < best[0]:
            best = (len(bad), z, res)
            shutil.copy(out, str(out) + '.best')
        if not bad:
            break
    if best[1] != z or bad:
        shutil.copy(str(out) + '.best', out)
    os.remove(str(out) + '.best')
    if best[0]:
        print(f'    note: {Path(src_html).name}: {best[0]} short page(s) remain')
    elif best[1] != 1.0:
        print(f'    {Path(src_html).name}: printed at scale {best[1]}')
    return best[2]


def _print_once(page, src_html, out, variant, newpage, nohead, key, ans, zoom):
    """print one HTML file; return (list of (title, page index) for its h2 headings, page count, named dests)"""
    m = META.MARGINS[variant]
    mm = lambda v: float(v[:-2])
    px = 96 / 25.4
    page.set_viewport_size({'width': round((210 - mm(m[2]) - mm(m[3])) * px), 'height': 1000})
    page.emulate_media(media='print')
    page.goto(src_html.as_uri()); page.wait_for_load_state('load')
    page.evaluate('document.fonts.ready')
    if key:
        page.evaluate(PREP_JS, [key, ans])
    css = (ROOT / 'css' / 'print.css').read_text(encoding='utf8')
    if variant == 'print':
        css += (ROOT / 'css' / 'print-bw.css').read_text(encoding='utf8')
    if newpage:
        css += 'main.wrap>h2{break-before:page}.lcover+h2,main.wrap>h2:first-child{break-before:auto}'
    if nohead:
        css += 'header.top{display:none!important}main.wrap>h2:first-child{break-before:auto}'
    if zoom != 1.0:
        css += f'html{{zoom:{zoom}}}'
    page.add_style_tag(content=css)
    page.evaluate('document.fonts.ready'); page.wait_for_timeout(300)
    # boxes and tables shorter than a third of the printable height never split across pages
    page.evaluate(KEEP_JS, (297 - mm(m[0]) - mm(m[1])) * px / 3)
    titles = page.evaluate(TITLES_JS)
    page.pdf(path=str(out), format='A4', print_background=True, outline=True, tagged=True,
             margin={'top': m[0], 'bottom': m[1], 'left': m[2], 'right': m[3]})
    r = PdfReader(str(out))
    heads = []
    def walk(o, d):
        for x in o:
            if isinstance(x, list): walk(x, d + 1)
            elif d == 1: heads.append(r.get_destination_page_number(x))
    walk(r.outline, 0)
    if len(heads) != len(titles):  # h1 missing (no header): headings are at depth 0
        heads = []
        def walk0(o):
            for x in o:
                if not isinstance(x, list): heads.append(r.get_destination_page_number(x))
        walk0(r.outline)
    assert len(heads) == len(titles), (src_html, len(heads), len(titles))
    dests = {}
    for name, d in r.named_destinations.items():
        if name.startswith('/ix-') or name.startswith('ix-'):
            dests[name.lstrip('/')] = r.get_destination_page_number(d)
    return list(zip(titles, heads)), len(r.pages), dests


def page_html(lang, body, extra_css=''):
    d = 'rtl' if lang == 'ar' else 'ltr'
    return (f'<!DOCTYPE html><html lang="{lang}" dir="{d}" data-theme="light"><head><meta charset="utf-8">'
            '<link rel="stylesheet" href="../../fonts/fonts.css"><link rel="stylesheet" href="../../assets/katex/katex.min.css">'
            '<link rel="stylesheet" href="../../css/style.css"><link rel="stylesheet" href="../../css/covers.css">'
            f'<link rel="stylesheet" href="../../css/book.css"><style>{extra_css}</style></head><body>{body}</body></html>')


# ---------------------------------------------------------------- index terms
def mark_terms(text, lang, terms, chap):
    """wrap the first occurrence of each index term in every h2 section with a self-link anchor.
    Chromium writes a named destination for it, which gives the term's page."""
    parts = re.split(r'(<h2[\s>].*?</h2>)', text, flags=re.S)
    sec = 0; out = []
    for part in parts:
        if part.startswith('<h2'):
            sec += 1; out.append(part); continue
        # split into tags / text; skip text inside math, svg, headings, links, the mind map and the quiz keys
        tokens = re.split(r'(<[^>]+>)', part)
        skip = 0; used = set()
        SKIPTAGS = ('svg', 'h1', 'h3', 'a', 'script', 'style', 'summary', 'title')
        stack = []
        for i, tok in enumerate(tokens):
            if tok.startswith('<'):
                mt = re.match(r'<(/?)([a-zA-Z0-9]+)', tok)
                if mt:
                    name = mt.group(2).lower()
                    if name in SKIPTAGS and not tok.endswith('/>'):
                        skip += -1 if mt.group(1) else 1
                continue
            if skip > 0 or not tok.strip():
                continue
            # protect the TeX
            segs = re.split(r'(\\\(.*?\\\)|\\\[.*?\\\])', tok, flags=re.S)
            for j, seg in enumerate(segs):
                if seg.startswith('\\(') or seg.startswith('\\['):
                    continue
                for t in terms:
                    if t['id'] in used: continue
                    pat = t.get('re_' + lang)
                    if not pat: continue
                    mm = re.search(pat, seg)
                    if mm:
                        aid = f"ix-{t['id']}-{chap}-{sec}"
                        seg = seg[:mm.start()] + f'<a class="ixa" id="{aid}" href="#{aid}">{mm.group(0)}</a>' + seg[mm.end():]
                        used.add(t['id'])
                        segs[j] = seg
                        break  # one term per text segment keeps the markup simple
            tokens[i] = ''.join(segs)
        out.append(''.join(tokens))
    return ''.join(out)


# ---------------------------------------------------------------- page numbers
def stamp_numbers(n_pages, skip, labels, out, variant):
    pdfmetrics.registerFont(TTFont('PlexNum', str(ROOT / 'fonts' / 'ttf' / 'IBMPlexSansArabic-Latin-Regular.ttf')))
    cv = canvas.Canvas(str(out), pagesize=A4, initialFontName='PlexNum', initialFontSize=9)
    for n in range(n_pages):
        if n not in skip and labels[n] is not None:
            cv.setFont('PlexNum', 9); cv.setFillGray(0.35 if variant == 'print' else 0.45)
            cv.drawCentredString(A4[0] / 2, 20, str(labels[n]))
        cv.showPage()
    cv.save()


def overlay(base_pdf, stamp_pdf, out):
    b = PdfReader(str(base_pdf)); s = PdfReader(str(stamp_pdf)); w = PdfWriter(clone_from=b)
    for i, p in enumerate(w.pages):
        p.merge_page(s.pages[i], over=True)
    w.write(str(out))


def set_page_labels(w, first_numbered):
    """viewer page labels: the cover (digital edition) is labelled 'Cover', then 1, 2, 3 ..."""
    nums = ArrayObject()
    if first_numbered:
        nums += [NumberObject(0), DictionaryObject({NameObject('/P'): TextStringObject(META.COVER_LABEL)})]
    nums += [NumberObject(first_numbered), DictionaryObject({NameObject('/S'): NameObject('/D'), NameObject('/St'): NumberObject(1)})]
    w._root_object[NameObject('/PageLabels')] = DictionaryObject({NameObject('/Nums'): nums})


# ---------------------------------------------------------------- main build
def build(lang, variant):
    L = META.LANG[lang]
    B = ROOT / 'build' / lang / variant  # rendered pages live two levels below book/, like src/<lang>/
    B.mkdir(parents=True, exist_ok=True)
    W = Path(tempfile.mkdtemp(prefix=f'nt_{lang}_{variant}_'))
    terms = json.loads((ROOT / 'data' / 'terms.json').read_text(encoding='utf8'))
    print(f'== {lang} / {variant}')

    def prepare(name, text=None, index_terms=False, chap=None):
        if text is None:
            text = (ROOT / 'src' / lang / f'{name}.html').read_text(encoding='utf8')
        if index_terms:
            text = mark_terms(text, lang, terms, chap)
        text = render_math(text)
        if variant == 'print':
            text = META.to_gray(text)
        f = B / f'{name}.html'
        # pages in build/<lang>/<variant>/ are one level deeper than src/<lang>/: fix the relative links
        text = text.replace('href="../../', 'href="../../../')
        f.write_text(text, encoding='utf8')
        return f

    def gen(name, body, css=''):
        return prepare(name, page_html(lang, body, css))

    # ---- static parts
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME) if CHROME else pw.chromium.launch()
        pg = br.new_page()
        parts = {}
        if variant == 'digital':
            f = gen('cover', META.cover_body(lang), META.COVER_CSS)
            pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
            pg.pdf(path=str(W / 'cover.pdf'), prefer_css_page_size=True, print_background=True)
            parts['cover'] = 1
        for name in ('title', 'preface'):
            f = prepare(name)
            _, n, _ = print_pdf(pg, f, W / f'{name}.pdf', variant, newpage=True, fill=(name != 'title'))
            parts[name] = n
        for k in L['parts']:
            f = gen(f'part{k}', META.divider_body(lang, k), META.DIVIDER_CSS)
            _, n, _ = print_pdf(pg, f, W / f'part{k}.pdf', variant)
            assert n == 1, ('divider must be one page', k, n)
        info, dests = {}, {}
        for i, (part, c, title, newpage) in enumerate(L['chapters']):
            print('  chapter', c)
            f = prepare(c, index_terms=True, chap=c)
            heads, n, d = print_pdf(pg, f, W / f'{c}.pdf', variant, newpage=bool(newpage), nohead=False, key=L['key'], ans=L['ans'])
            info[c] = (heads, n); dests[c] = d
        # the glossary and the references are printed as one flow, so that the references fill the glossary's last page
        gl = (ROOT / 'src' / lang / 'glossary.html').read_text(encoding='utf8')
        rf = (ROOT / 'src' / lang / 'references.html').read_text(encoding='utf8')
        body = rf[rf.index('<main class="wrap">') + len('<main class="wrap">'):rf.index('</main>')]
        gl = gl.replace('</main>', body + '</main>', 1)
        f = prepare('glossary', text=gl)
        heads, n, _ = print_pdf(pg, f, W / 'glossary.pdf', variant, newpage=False)
        assert len(heads) == 2, heads
        info['glossary'] = (heads, n); info['references'] = ([], 0)
        ref_offset = heads[1][1]

        # ---- the visual guide: its contents page and overview plates open Part One, each unit ends with its plates,
        # and the review plates close Part Two. Every plate is exactly one page, so the counts are known before rendering.
        GG = GUIDE.book_groups(lang)
        gsize = {u: len(ts) for u, ts in GG}
        g_after = {'part1': 0, 'c01': 1, 'c02': 2, 'c03': 3, 'c04': 4, 'c05': 5, 'c09': 9}
        assert sorted(gsize) == sorted(g_after.values()), gsize

        # ---- front matter (contents) and index: iterate until the page numbers are stable
        front_pages, index_pages = 1, 1
        for it in range(6):
            offset = 1 + (1 if variant == 'digital' else 0)  # page number of the first interior page = 1
            # physical page index (0-based) of every part
            seq, starts = [], {}
            p = 0
            def add(key, n):
                nonlocal p
                starts[key] = p; seq.append(key); p += n
            if variant == 'digital': add('cover', 1)
            add('title', parts['title']); add('preface', parts['preface']); add('front', front_pages)
            for k in L['parts']:
                add(f'part{k}', 1)
                if f'part{k}' in g_after: add(f"g{g_after[f'part{k}']}", gsize[g_after[f'part{k}']])
                for part, c, title, _ in L['chapters']:
                    if part == k:
                        add(c, info[c][1])
                        if c in g_after: add(f'g{g_after[c]}', gsize[g_after[c]])
            add('glossary', info['glossary'][1]); add('references', 0); add('index', index_pages)
            starts['references'] = starts['glossary'] + ref_offset
            first = 1 if variant == 'digital' else 0
            num = lambda phys: phys - first + 1  # printed page number of a physical page
            # contents table
            rows = []
            def guide_rows(u):
                rows.append((1, GUIDE.guide_heading(lang, u), num(starts[f'g{u}'])))
                for i, t in enumerate(dict(GG)[u]):
                    rows.append((2, t, num(starts[f'g{u}'] + i)))
            rows.append((0, L['bm_preface'], num(starts['preface'])))
            for k in L['parts']:
                rows.append((0, f"{L['parts'][k][0]}: {L['parts'][k][1]}", num(starts[f'part{k}'])))
                if f'part{k}' in g_after: guide_rows(g_after[f'part{k}'])
                for part, c, title, _ in L['chapters']:
                    if part != k: continue
                    rows.append((1, title, num(starts[c])))
                    for h, off in info[c][0]:
                        rows.append((2, h, num(starts[c] + off)))
                    if c in g_after: guide_rows(g_after[c])
            rows.append((0, L['bm_glossary'], num(starts['glossary'])))
            rows.append((0, L['bm_references'], num(starts['references'])))
            rows.append((0, L['bm_index'], num(starts['index'])))
            front_src = (ROOT / 'src' / lang / 'front.html').read_text(encoding='utf8')
            front_src = front_src.replace('<!--TOC-->', META.toc_rows(lang, rows))
            # the contents table and the study plan start on a new page; the shorter sections after them flow on
            front_src = front_src.replace('</head>', '<style>#i2,#i3{break-before:page}</style></head>', 1)
            f = prepare('front', front_src)
            _, n_front, _ = print_pdf(pg, f, W / 'front.pdf', variant, newpage=False)
            # index
            entries = {}
            for c, d in dests.items():
                for aid, pidx in d.items():
                    tid = aid[3:].rsplit('-', 2)[0]
                    entries.setdefault(tid, set()).add(num(starts[c] + pidx))
            f = gen('index', META.index_body(lang, terms, entries), META.INDEX_CSS)
            heads, n_index, _ = print_pdf(pg, f, W / 'index.pdf', variant)
            print(f'  pass {it + 1}: front {n_front} pages, index {n_index} pages')
            if n_front == front_pages and n_index == index_pages:
                break
            front_pages, index_pages = n_front, n_index
        else:
            raise SystemExit('front matter length does not settle')
        # ---- render the guide with this edition's page numbers
        pagenos, i = {}, 0
        for u, ts in GG:
            for j in range(len(ts)):
                pagenos[i] = num(starts[f'g{u}'] + j); i += 1
        g_files = GUIDE.render_book(
            pg, lang, variant, GUIDE.lessons_from_rows(rows, lang),
            {c: num(starts[c]) for c in ('c06', 'c07', 'c08', 'c09', 'c10', 'c11')}, pagenos, W,
            total=p, chap_pages={c: info[c][1] for _, c, _, _ in L['chapters']},
            gray=META._gray if variant == 'print' else None)
        br.close()

    # ---- merge
    files = {'cover': W / 'cover.pdf', 'title': W / 'title.pdf', 'preface': W / 'preface.pdf', 'front': W / 'front.pdf',
             'glossary': W / 'glossary.pdf', 'references': W / 'references.pdf', 'index': W / 'index.pdf'}
    for k in L['parts']: files[f'part{k}'] = W / f'part{k}.pdf'
    for _, c, _, _ in L['chapters']: files[c] = W / f'{c}.pdf'
    for u in gsize: files[f'g{u}'] = g_files[u]
    mw = PdfWriter()
    for key in seq:
        if key == 'references':
            continue  # printed together with the glossary
        mw.append(str(files[key]), import_outline=False)
    merged = W / 'merged.pdf'; mw.write(str(merged))
    total = len(PdfReader(str(merged)).pages)
    assert total == p, (total, p)

    # ---- page numbers: none on the cover, the title and copyright pages, and the part dividers
    labels = [num(i) if i >= first else None for i in range(total)]
    skip = {starts['title'] + i for i in range(parts['title'])} | {starts[f'part{k}'] for k in L['parts']}
    if variant == 'digital':
        skip.add(0)
        # the landscape plates carry the page number in their own footer
        skip |= {starts[f'g{u}'] + j for u in gsize for j in range(gsize[u])}
    stamps = W / 'nums.pdf'; numbered = W / 'numbered.pdf'
    stamp_numbers(total, skip, labels, stamps, variant)
    overlay(merged, stamps, numbered)

    # ---- bookmarks (plain Unicode: ordₘ(a), 2ᵏ − 1 ...)
    w = PdfWriter(clone_from=str(numbered))
    if variant == 'digital': w.add_outline_item(L['bm_cover'], 0, fit=Fit.fit())
    w.add_outline_item(L['bm_title'], starts['title'], fit=Fit.fit())
    w.add_outline_item(L['bm_preface'], starts['preface'], fit=Fit.fit())
    w.add_outline_item(L['bm_front'], starts['front'], fit=Fit.fit())
    bm = []
    def guide_bm(u, par):
        head = GUIDE.guide_heading(lang, u)
        node = w.add_outline_item(head, starts[f'g{u}'], parent=par, fit=Fit.fit())
        bm.append((head, starts[f'g{u}']))
        for j, t in enumerate(dict(GG)[u]):
            w.add_outline_item(text_with_math_to_unicode(t), starts[f'g{u}'] + j, parent=node, fit=Fit.fit())
            bm.append((t, starts[f'g{u}'] + j))
    for k in L['parts']:
        par = w.add_outline_item(f"{L['parts'][k][0]}: {L['parts'][k][1]}", starts[f'part{k}'], fit=Fit.fit())
        bm.append((f"{L['parts'][k][0]}: {L['parts'][k][1]}", starts[f'part{k}']))
        if f'part{k}' in g_after: guide_bm(g_after[f'part{k}'], par)
        for part, c, title, _ in L['chapters']:
            if part != k: continue
            node = w.add_outline_item(text_with_math_to_unicode(title), starts[c], parent=par, fit=Fit.fit())
            bm.append((title, starts[c]))
            for h, off in info[c][0]:
                w.add_outline_item(text_with_math_to_unicode(h), starts[c] + off, parent=node, fit=Fit.fit())
                bm.append((h, starts[c] + off))
            if c in g_after: guide_bm(g_after[c], par)
    w.add_outline_item(L['bm_glossary'], starts['glossary'], fit=Fit.fit())
    w.add_outline_item(L['bm_references'], starts['references'], fit=Fit.fit())
    w.add_outline_item(L['bm_index'], starts['index'], fit=Fit.fit())
    set_page_labels(w, first)
    w.add_metadata({'/Title': L['title'], '/Author': L['author'], '/Subject': L['subtitle'], '/Lang': lang})
    w._root_object[NameObject('/Lang')] = TextStringObject(lang)
    w.page_mode = '/UseOutlines'
    tmp = W / 'outlined.pdf'
    with open(tmp, 'wb') as fh: w.write(fh)

    # ---- repair the Arabic text layer (pdftotext / copy-paste) and save
    out = ROOT.parent / 'dist' / META.OUTNAME[(lang, variant)]
    out.parent.mkdir(parents=True, exist_ok=True)
    fix_text_layer(str(tmp), str(out))
    # a map for the checks: bookmarks, contents rows and their pages
    (ROOT / 'build' / f'{lang}_{variant}_map.json').write_text(json.dumps(
        {'total': total, 'first_numbered': first, 'starts': starts, 'rows': rows, 'bookmarks': bm,
         'skip': sorted(skip), 'dividers': [starts[f'part{k}'] for k in L['parts']],
         'guide': sorted(starts[f'g{u}'] + j for u in gsize for j in range(gsize[u]))}, ensure_ascii=False, indent=1), encoding='utf8')
    print('done:', out, total, 'pages')
    return out


if __name__ == '__main__':
    a = sys.argv[1:] or ['all']
    jobs = [(l, v) for l in ('ar', 'en') for v in ('digital', 'print')] if a[0] == 'all' else [(a[0], a[1] if len(a) > 1 else 'digital')]
    for l, v in jobs:
        build(l, v)
