"""Build the visual guide (الدليل المصوّر): one landscape A4 plate per page, in Arabic and English.

python3 guide/make_guide.py            -> dist/NumberTheory_VisualGuide_AR.pdf, dist/NumberTheory_VisualGuide_EN.pdf
"""
import html as H
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'scripts'))
from lib import Svg, UNIT, CSS, page, mind_map  # noqa: E402
import figs as F  # noqa: E402
from figs import check, tr, mix  # noqa: E402
from fix_text_layer import fix_text_layer  # noqa: E402

DIST = ROOT.parent / 'dist'
OUT = {'ar': DIST / 'NumberTheory_VisualGuide_AR.pdf', 'en': DIST / 'NumberTheory_VisualGuide_EN.pdf'}
CHROME = os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
MATH = re.compile(r'\\\((.*?)\\\)', re.S)


def render_math(text):
    found = list({H.unescape(m.group(1)): None for m in MATH.finditer(text)})
    if not found:
        return text
    out = subprocess.run(['node', str(ROOT / 'scripts' / 'render_math.js')], input=json.dumps([[t, 0] for t in found]).encode(),
                         capture_output=True, cwd=ROOT)
    if out.returncode:
        raise SystemExit(out.stderr.decode())
    rendered = dict(zip(found, json.loads(out.stdout)))
    return MATH.sub(lambda m: '<span class="m" dir="ltr">' + rendered[H.unescape(m.group(1))] + '</span>', text)


# ---------------------------------------------------------------- page numbers in the book (digital edition)
def lessons_from_rows(rows, lang):
    """printed page of every lesson, from the rows of the book's contents table"""
    lessons, u = {}, 0
    for lvl, text, pg in rows:
        if lvl == 1 and re.match(r'(الوحدة|Unit)', text):
            u += 1
        elif lvl == 2 and u:
            m = re.match(r'(?:الدرس|Lesson) (\d+):', text)
            if m and (u, int(m.group(1))) not in lessons:
                lessons[(u, int(m.group(1)))] = pg
    check(sorted(lessons) == sorted((uu, k) for uu, n in zip(range(1, 6), (11, 9, 8, 9, 8)) for k in range(1, n + 1)),
          f'45 lesson pages found ({lang})')
    return lessons


def book_pages(lang):
    d = json.loads((ROOT / 'build' / f'{lang}_digital_map.json').read_text(encoding='utf8'))
    # digital edition: the cover is physical page 0 and is unnumbered, so a physical index equals the printed number
    return lessons_from_rows(d['rows'], lang), d['starts'], d['total']


UNIT_NAME = {'ar': {1: 'الأعداد الصحيحة', 2: 'التطابق', 3: 'فيرما، ويلسون، والقواسم', 4: 'الأعداد التامة ودالة أويلر',
                    5: 'الجذور الأولية والرواسب التربيعية'},
             'en': {1: 'The Integers', 2: 'Congruences', 3: 'Fermat, Wilson and Divisor Functions',
                    4: "Perfect Numbers and Euler's Function", 5: 'Primitive Roots and Quadratic Residues'}}
ORD_AR = {1: 'الأولى', 2: 'الثانية', 3: 'الثالثة', 4: 'الرابعة', 5: 'الخامسة'}
CHAP = {'ar': {'c06': 'ملخص المراجعة النهائي', 'c07': 'أهم الإثباتات', 'c08': 'قوالب الإجابة', 'c09': 'ورقة القوانين',
               'c10': 'نماذج اختبارات نهائية محلولة', 'c11': 'اختبارات تجريبية'},
        'en': {'c06': 'Final Review Summary', 'c07': 'Key Proofs', 'c08': 'Answer Templates', 'c09': 'Formula Sheet',
               'c10': 'Solved Sample Final Exams', 'c11': 'Practice Exams'}}


class Guide:
    def __init__(self, lang, lessons=None, starts=None, inbook=False, variant='digital', pagenos=None, total=0, chap_pages=None):
        """standalone guide: page references from the digital edition's map.
        inside the book (inbook=True): lessons and starts are printed page numbers of this edition, and pagenos[i] is the
        printed page of the i-th page of the guide (0 = its contents page, then the plates)."""
        self.L = lang
        self.inbook, self.variant = inbook, variant
        self.pagenos = pagenos or {}
        if lessons is None:
            self.lessons, self.starts, self.total = book_pages(lang)
        else:
            self.lessons, self.starts, self.total = lessons, starts, total
        self.chap_pages = chap_pages
        self.plates = []  # (group, title, html)

    def t(self, ar, en):
        return ar if self.L == 'ar' else en

    def kicker(self, u):
        if u in UNIT_NAME[self.L]:
            return self.t(f'الوحدة {ORD_AR[u]} · {UNIT_NAME["ar"][u]}', f'Unit {u} · {UNIT_NAME["en"][u]}')
        return {0: self.t('نظرة عامة', 'Overview'), 9: self.t('المراجعة والاختبارات', 'Review and exams')}[u]

    def R(self, u, k):
        return (self.t(f'الوحدة {u} · الدرس {k}', f'Unit {u} · Lesson {k}'), self.t(f'ص {self.lessons[(u, k)]}', f'p. {self.lessons[(u, k)]}'))

    def RC(self, c):
        return (CHAP[self.L][c], self.t(f'ص {self.starts[c]}', f'p. {self.starts[c]}'))

    def plate(self, u, title, fig, notes, refs, layout='side'):
        n = len(self.plates) + (1 if self.inbook else 3)  # standalone: page 1 is the cover, page 2 the contents
        no = self.t(f'لوحة {n}', f'Plate {n}')
        nh = f'<h3>{self.t("ماذا ترى؟", "What you see")}</h3><ul>' + ''.join(f'<li>{x}</li>' for x in notes) + '</ul>'
        foot = self.t('الدليل المصوّر · نظرية الأعداد', 'Visual Guide · Number Theory')
        self.plates.append((u, title, page(self.L, UNIT[u], self.kicker(u), title, no, fig, nh, refs, layout, foot,
                                           self.footno(len(self.plates) + 1, n))))

    def footno(self, i, plate_no):
        """the number in the footer: the plate number (standalone), the book's page number (digital edition),
        nothing in the print edition (the book stamps its page number upright under the turned plate)"""
        if not self.inbook:
            return str(plate_no)
        return str(self.pagenos.get(i, '')) if self.variant == 'digital' else '\u00a0'
# ---------------------------------------------------------------- generic flowchart: steps with a worked example beside them
def flow(g, steps, example, col, W=800, H=660, sw=400, ew=300):
    """steps: list of (body, kind); example: list of html (same length). Arabic mirrors the layout."""
    s = Svg(W, H, g.L)
    n = len(steps)
    gap = (H - 20) / n
    hgt = min(78, gap - 22)
    xs, xe = 20 + sw / 2, W - 10 - ew / 2
    for i, ((body, kind), ex) in enumerate(zip(steps, example)):
        y = 10 + gap * (i + .5)
        s.node(f's{i}', xs, y, sw, hgt, body, kind, col)
        if ex:
            s.node(f'e{i}', xe, y, ew, hgt, ex, 'app', '#64748b')
            X1, _, w1, _ = s.nodes[f's{i}']; X2, _, w2, _ = s.nodes[f'e{i}']
            a, b = (X1 + w1 / 2, X2 - w2 / 2) if X1 < X2 else (X1 - w1 / 2, X2 + w2 / 2)
            s.line(a, y, b, y, '#b8c0ca', 1.4, ' stroke-dasharray="3 4"')
        if i:
            s.edge(f's{i - 1}', f's{i}', col)
    s.label(xe, 6, ew, 22, g.t('مثال', 'Example'), 'lb s')
    return s.render()


# ================================================================ plates
def build_plates(g):
    L, t = g.L, g.t

    # ------------------------------------------------ overview: the book at a glance
    order = ['c01', 'c02', 'c03', 'c04', 'c05', 'c06', 'c07', 'c08', 'c09', 'c10', 'c11']
    if g.chap_pages is not None:  # inside the book: the length of each chapter's own text (without the plates)
        pages = {c: g.chap_pages.get(c, 1) for c in order}
    else:
        keys = sorted(g.starts.items(), key=lambda kv: kv[1])
        nxt = {k: keys[i + 1][1] for i, (k, _) in enumerate(keys[:-1])}
        nxt[keys[-1][0]] = g.total
        pages = {c: nxt[c] - g.starts[c] for c in order}
    names = {c: (t(f'الوحدة {i + 1}: {UNIT_NAME["ar"][i + 1]}', f'Unit {i + 1}: {UNIT_NAME["en"][i + 1]}') if i < 5 else CHAP[L][c])
             for i, c in enumerate(order)}
    cols = {c: UNIT[i + 1][0] if i < 5 else (UNIT[0][0] if c in ('c06', 'c07', 'c08', 'c09') else UNIT[9][0]) for i, c in enumerate(order)}
    s = Svg(800, 660, L)
    mx = max(pages.values())
    for i, c in enumerate(order):
        y = 30 + i * 56
        if i in (5, 9):
            s.line(10, y - 28, 790, y - 28, '#cbd5e1', 1, ' stroke-dasharray="4 4"')
        s.label(150, y, 290, 44, names[c], 'lb s')
        w = pages[c] / mx * 430
        s.rect(305, y - 17, w, 34, cols[c], 'none', 1, 6, mirror=True)
        s.label(305 + w + 34, y, 70, 30, f'<b>{pages[c]}</b>', 'lb s')
    u_pages = sum(pages[c] for c in order[:5])
    share = round(100 * u_pages / max(g.total, 1))
    if g.inbook:
        ed = t('النسخة الرقمية', 'digital edition') if g.variant == 'digital' else t('النسخة المطبوعة', 'print edition')
        s.label(560, 640, 520, 30, t(f'طول كل فصل بالصفحات، دون اللوحات ({ed}، {g.total} صفحة)', f'Length of each chapter in pages, without the plates ({ed}, {g.total} pages)'), 'lb s')
    else:
        s.label(560, 640, 470, 30, t(f'طول كل فصل بالصفحات (النسخة الرقمية، {g.total} صفحة)', f'Length of each chapter in pages (digital edition, {g.total} pages)'), 'lb s')
    g.plate(0, t('الكتاب في لمحة', 'The book at a glance'), s.render(), [
        t(f'الجزء الأول (الوحدات الخمس) هو قلب الكتاب: {u_pages} صفحة، نحو {share}% منه.',
          f'Part One (the five units) is the core: {u_pages} pages, about {share}% of the book.'),
        t('45 درساً: 11 ثم 9 ثم 8 ثم 9 ثم 8 دروس في الوحدات من الأولى إلى الخامسة.',
          '45 lessons: 11, 9, 8, 9 and 8 lessons in Units 1 to 5.'),
        t('الجزء الثاني للمراجعة السريعة، والجزء الثالث 4 نماذج اختبارات محلولة و8 اختبارات تجريبية.',
          'Part Two is for quick review; Part Three has 4 solved sample exams and 8 practice exams.')],
        [g.RC('c06'), g.RC('c10')])

    # ------------------------------------------------ overview: the big map
    W, Hh = 1120, 560
    s = Svg(W, Hh, L)
    xs = [112, 336, 560, 784, 1008]
    for i, x in enumerate(xs):
        s.rect(s.mx(x) - 106, 4, 212, Hh - 8, mix(UNIT[i + 1][0], t=.95), 'none', 1, 14)
        s.label(x, 22, 210, 30, f'<b style="color:{UNIT[i + 1][0]}">{t("الوحدة", "Unit")} {i + 1}</b>', 'lb')
    c1, c2, c3, c4, c5 = (UNIT[i][0] for i in range(1, 6))
    nw, nh = 196, 58
    N = lambda k, u, y, body, kind='thm': s.node(k, xs[u - 1], y, nw, nh, body, kind, UNIT[u][0])
    N('div', 1, 82, t('خوارزمية القسمة', 'Division algorithm'), 'def')
    N('euc', 1, 170, t('خوارزمية إقليدس', "Euclid's algorithm"), 'met')
    N('bez', 1, 258, r'\(\gcd(a,b)=ax+by\)')
    N('dio', 1, 346, r'\(ax+by=c\)', 'app')
    N('lem', 1, 434, t('تمهيدية إقليدس', "Euclid's lemma"))
    N('fta', 1, 515, t('التحليل الوحيد', 'Unique factorization'))
    N('con', 2, 82, r'\(a\equiv b\pmod m\)', 'def')
    N('pow', 2, 170, t('بواقي القوى', 'Remainders of powers'), 'met')
    N('inv', 2, 258, t('المعكوس بالمقياس', 'Inverse mod m'), 'def')
    N('lin', 2, 346, r'\(ax\equiv b\pmod m\)')
    N('crt', 2, 434, t('الباقي الصينية', 'CRT'))
    N('fer', 3, 82, t('فيرما الصغرى', "Fermat's little theorem"))
    N('wil', 3, 258, t('ويلسون', "Wilson's theorem"))
    N('ds', 3, 515, r'\(d(n),\ \sigma(n)\)', 'def')
    N('phi', 4, 170, r'\(\phi(n)\)', 'def')
    N('eul', 4, 258, t('مبرهنة أويلر', "Euler's theorem"))
    N('nes', 4, 346, t('الأسس المتداخلة', 'Nested exponents'), 'app')
    N('per', 4, 515, t('الأعداد التامة', 'Perfect numbers'), 'def')
    N('ord', 5, 82, r'\(\mathrm{ord}_m(a)\)', 'def')
    N('pr', 5, 170, t('الجذور الأولية', 'Primitive roots'))
    N('ec', 5, 258, t('معيار أويلر', "Euler's criterion"))
    N('leg', 5, 346, r'\((a|p)\)', 'def')
    N('qr', 5, 434, t('التبادل التربيعي', 'Reciprocity'), 'nop')
    E = s.edge
    E('div', 'euc', c1); E('euc', 'bez', c1); E('bez', 'dio', c1)
    E('bez', 'lem', c1, bend=.32); E('lem', 'fta', c1)
    E('div', 'con', c2, t('الباقي', 'remainder'), lbw=90)
    E('con', 'pow', c2); E('bez', 'inv', c2, r'\(ax+my=1\)', lbw=110); E('inv', 'lin', c2); E('lin', 'crt', c2)
    E('con', 'fer', c3, bend=-.18); E('inv', 'wil', c3, t('الأزواج', 'pairs'), lbw=70); E('fta', 'ds', c3)
    E('fer', 'eul', c4, t('تعميم', 'generalized'), lbw=90); E('phi', 'eul', c4); E('crt', 'phi', c4, t('φ ضربية', 'φ multiplicative'), lbw=120)
    E('eul', 'nes', c4); E('ds', 'per', c4, r'\(\sigma(n)=2n\)', lbw=110)
    E('eul', 'ord', c5, r'\(\mathrm{ord}\mid\phi\)', lbw=90); E('ord', 'pr', c5); E('fer', 'ec', c5, bend=.12); E('ec', 'leg', c5); E('leg', 'qr', c5)
    g.plate(0, t('الخريطة الكبرى: كيف تتصل الأفكار عبر الوحدات', 'The big map: how the ideas connect across the units'), s.render(), [
        t('كل عمود وحدة، ولكل وحدة لونها في الكتاب وفي هذا الدليل.', 'Each column is a unit, in the same colour as in the book.'),
        t('السهم يعني «تُستخدم في»: خوارزمية القسمة تُبنى عليها خوارزمية إقليدس، وهكذا.', 'An arrow means “is used in”: the division algorithm feeds Euclid’s algorithm, and so on.'),
        t('أهم جسرين: التركيب الخطي يعطي المعكوس (الوحدة 2)، وفيرما يعطي أويلر ومعيار أويلر.',
          'The two main bridges: the linear combination gives inverses (Unit 2), and Fermat leads to Euler and to Euler’s criterion.'),
        t('الإطار المتقطع: نتيجة يستخدمها الكتاب دون برهان.', 'Dashed frame: a result the book uses without proof.'),
        t('اقرأ الخريطة من أعلى العمود الأول، وتابع الأسهم قبل أن تبدأ أي وحدة.', 'Start at the top of the first column and follow the arrows before you begin a unit.')],
        [], layout='full')

    # ------------------------------------------------ overview: how to study with the book
    steps = [(t('<b>الدرس</b><small>شرح ثم أمثلة محلولة خطوة بخطوة</small>', '<b>Lesson</b><small>explanation, then worked examples</small>'), 'def'),
             (t('<b>اختبار الدرس القصير</b><small>إجاباته في مفتاح الإجابات</small>', '<b>Lesson quiz</b><small>answers in the answer key</small>'), 'met'),
             (t('<b>خريطة الوحدة واختبارها</b><small>في آخر كل وحدة</small>', '<b>Unit mind map and quiz</b><small>at the end of each unit</small>'), 'met'),
             (t('<b>المراجعة</b><small>الملخص، أهم الإثباتات، ورقة القوانين</small>', '<b>Review</b><small>summary, key proofs, formula sheet</small>'), 'thm'),
             (t('<b>قوالب الإجابة</b><small>خطوات مكتوبة لكل نوع سؤال</small>', '<b>Answer templates</b><small>written steps for each question type</small>'), 'thm'),
             (t('<b>الاختبارات</b><small>4 نماذج محلولة ثم 8 اختبارات تجريبية</small>', '<b>Exams</b><small>4 solved samples, then 8 practice exams</small>'), 'app')]
    ex = [t('اقرأ ثم أعد حل مثال دون النظر', 'read, then redo one example without looking'), t('صحّح نفسك بالمفتاح', 'mark yourself with the key'),
          t('ارسم الخريطة من ذاكرتك', 'redraw the map from memory'), t('هذا الدليل يساعدك هنا', 'this guide helps here'),
          t('تدرّب على كتابة الحل كاملاً', 'practise writing full solutions'), t('خطأ؟ ارجع إلى الدرس', 'a mistake? go back to the lesson')]
    fig = flow(g, steps, ex, UNIT[0][0])
    g.plate(0, t('طريقة الدراسة بالكتاب', 'How to study with the book'), fig, [
        t('الكتاب مبني على دورة: تعلّم ثم اختبر نفسك ثم راجع.', 'The book is built on a cycle: learn, test yourself, review.'),
        t('العمود الثاني نصيحة عملية لكل مرحلة.', 'The second column is a practical tip for each stage.'),
        t('استخدم لوحات هذا الدليل قبل الوحدة للتهيئة، وبعدها للمراجعة.', 'Use the plates of this guide before a unit to prepare, and after it to review.')],
        [g.RC('c06'), g.RC('c08'), g.RC('c09'), g.RC('c11')])

    unit_plates_1(g); unit_plates_2(g); unit_plates_3(g); unit_plates_4(g); unit_plates_5(g); review_plates(g)


def mm(g, u, items):
    """mind map of a unit: items = [(ar title, en title, key)]"""
    col = UNIT[u][0]
    center = g.t(f'الوحدة {ORD_AR[u]}<br><span style="font-size:15px;font-weight:600">{UNIT_NAME["ar"][u]}</span>',
                 f'Unit {u}<br><span style="font-size:15px;font-weight:600">{UNIT_NAME["en"][u]}</span>')
    it = [(g.t(a, e), k if isinstance(k, str) else g.t(*k)) for a, e, k in items]
    fig = mind_map(g.L, center, it, col)
    n = len(items)
    g.plate(u, g.t(f'خريطة ذهنية للوحدة {ORD_AR[u]}', f'Mind map of Unit {u}'), fig, [
        g.t(f'الوحدة في صفحة: {n} دروس، ولكل درس فكرته الأساسية في سطر.', f'The unit on one page: {n} lessons, each with its key idea in one line.'),
        g.t('الأرقام هي أرقام الدروس في الكتاب، بالترتيب.', 'The numbers are the lesson numbers in the book, in order.'),
        g.t('جرّب: غطِّ السطر الثاني في كل بطاقة واكتبه من ذاكرتك.', 'Try this: cover the second line of each card and write it from memory.')],
        [g.R(u, 1), g.R(u, n)], layout='full')


# ---------------------------------------------------------------- Unit 1
def unit_plates_1(g):
    t, u, col = g.t, 1, UNIT[1][0]
    mm(g, u, [
        ('القسمة', 'Divisibility', r'\(a\mid b\iff b=ak\) ' + t('لعدد صحيح', 'for an integer') + r' \(k\)'),
        ('خوارزمية القسمة', 'The division algorithm', r'\(a=bq+r,\quad 0\le r<b\)'),
        ('gcd وخوارزمية إقليدس', "gcd and Euclid's algorithm", r'\(\gcd(a,b)=\gcd(b,r)\)'),
        ('gcd تركيباً خطياً', 'gcd as a linear combination', r'\(\gcd(a,b)=ax+by\)'),
        ('المضاعف المشترك الأصغر', 'The lcm', r'\(\gcd(a,b)\cdot\mathrm{lcm}(a,b)=ab\quad(a,b>0)\)'),
        ('أوليان فيما بينهما', 'Relatively prime', r'\(\gcd(a,b)=1\iff ax+by=1\)'),
        ('الأعداد الأولية والمركبة', 'Primes and composites', (r'\(n\) مركب ← له قاسم أولي \(p\le\sqrt n\)', r'\(n\) composite ⇒ a prime divisor \(p\le\sqrt n\)')),
        ('التحليل الوحيد', 'Unique factorization', r'\(n=p_1^{a_1}p_2^{a_2}\cdots p_k^{a_k}\)'),
        ('المربع الكامل', 'Perfect squares', (r'\(n\) مربع كامل ⟺ كل الأسس زوجية', r'\(n\) a square ⟺ all exponents even')),
        ('المعادلة الديوفانتية', 'Diophantine equations', (r'\(ax+by=c\) لها حل ⟺ \(\gcd(a,b)\mid c\)', r'\(ax+by=c\) solvable ⟺ \(\gcd(a,b)\mid c\)')),
        ('gcd لأكثر من عددين', 'gcd of several numbers', r'\(\gcd(a,b,c)=\gcd(\gcd(a,b),c)\)')])

    s = Svg(800, 660, g.L)
    s.node('wop', 140, 60, 240, 70, t('<b>مبدأ الترتيب الحسن</b><small>لكل مجموعة غير خالية من الأعداد الطبيعية أصغر عنصر</small>',
                                      '<b>Well-ordering</b><small>every non-empty set of naturals has a least element</small>'), 'def', col)
    s.node('div', 420, 60, 260, 70, t('<b>خوارزمية القسمة</b>', '<b>Division algorithm</b>') + r'<small>\(a=bq+r,\ 0\le r<b\)</small>', 'thm', col)
    s.node('euc', 420, 175, 260, 70, t('<b>خوارزمية إقليدس</b>', "<b>Euclid's algorithm</b>") + r'<small>\(\gcd(a,b)=\gcd(b,r)\)</small>', 'met', col)
    s.node('bez', 420, 295, 270, 70, t('<b>gcd تركيب خطي</b>', '<b>gcd is a linear combination</b>') + r'<small>\(\gcd(a,b)=ax+by\)</small>', 'thm', col)
    s.node('cop', 140, 295, 230, 70, t('<b>أوليان فيما بينهما</b>', '<b>Relatively prime</b>') + r'<small>\(ax+by=1\)</small>', 'def', col)
    s.node('lcm', 680, 175, 210, 70, '<b>lcm</b>' + r'<small>\(\gcd\cdot\mathrm{lcm}=ab\)</small>', 'def', col)
    s.node('dio', 680, 295, 210, 70, r'<b>\(ax+by=c\)</b>' + t(r'<small>حل ⟺ \(d\mid c\)</small>', r'<small>solvable ⟺ \(d\mid c\)</small>'), 'app', col)
    s.node('lem', 420, 415, 270, 70, t('<b>تمهيدية إقليدس</b>', "<b>Euclid's lemma</b>") + t(r'<small>\(p\mid ab\Rightarrow p\mid a\) أو \(p\mid b\)</small>', r'<small>\(p\mid ab\Rightarrow p\mid a\) or \(p\mid b\)</small>'), 'thm', col)
    s.node('pri', 140, 530, 240, 70, t('<b>الأعداد الأولية</b>', '<b>Primes</b>') + t(r'<small>اختبر القواسم حتى \(\sqrt n\)</small>', r'<small>test divisors up to \(\sqrt n\)</small>'), 'def', col)
    s.node('fta', 420, 530, 270, 70, t('<b>التحليل الوحيد</b>', '<b>Unique factorization</b>') + r'<small>\(n=p_1^{a_1}\cdots p_k^{a_k}\)</small>', 'thm', col)
    s.node('sq', 680, 530, 210, 70, t('<b>المربع الكامل، gcd و lcm</b><small>بمقارنة الأسس</small>', '<b>Squares, gcd, lcm</b><small>by comparing exponents</small>'), 'app', col)
    E = s.edge
    E('wop', 'div', col, t('يبرهن', 'proves'), lbw=70); E('div', 'euc', col, t('كرّرها', 'repeat it'), lbw=80)
    E('euc', 'bez', col, t('عوّض عكسياً', 'back-substitute'), lbw=110); E('bez', 'cop', col, r'\(d=1\)', lbw=60)
    E('bez', 'dio', col); E('euc', 'lcm', col); E('bez', 'lem', col); E('lem', 'fta', col, t('الوحدانية', 'uniqueness'), lbw=90)
    E('pri', 'fta', col, t('لبنات البناء', 'building blocks'), lbw=110); E('fta', 'sq', col)
    g.plate(u, t('خريطة مفاهيم: من القسمة إلى التحليل الوحيد', 'Concept map: from division to unique factorization'), s.render(), [
        t('الخط الرئيسي عمودي: القسمة ← إقليدس ← التركيب الخطي ← تمهيدية إقليدس ← التحليل الوحيد.',
          'The main line runs down: division → Euclid → linear combination → Euclid’s lemma → unique factorization.'),
        t('التركيب الخطي هو مفتاح الوحدة: منه تأتي الأعداد الأولية فيما بينها، والمعادلات الديوفانتية، وتمهيدية إقليدس.',
          'The linear combination is the key of the unit: coprime numbers, Diophantine equations and Euclid’s lemma all come from it.'),
        t('البطاقة المستديرة طريقة حساب، والمتقطعة نوع مسألة.', 'A rounded card is a method; a dashed card is a type of problem.')],
        [g.R(1, 2), g.R(1, 3), g.R(1, 4), g.R(1, 8)])

    fig, steps, gg, (x0, y0) = F.euclid_tiles(g.L, 105, 39, col)
    g.plate(u, t('خوارزمية إقليدس بالمربعات', "Euclid's algorithm with squares"), fig, [
        t(rf'المستطيل {105}×{39} نقصّ منه أكبر مربعات ممكنة. كل حجم مربع خطوة قسمة.', rf'From the {105}×{39} rectangle we cut the largest possible squares. Each square size is one division step.'),
        t(rf'المربع الأخير الذي يملأ ما تبقى تماماً ضلعه {gg} = gcd.', rf'The last square, which fills what is left exactly, has side {gg} = the gcd.'),
        t('عدد المربعات من كل حجم هو خارج القسمة في تلك الخطوة.', 'The number of squares of each size is the quotient of that step.'),
        t('التعويض العكسي يكتب gcd تركيباً خطياً من العددين.', 'Back-substitution writes the gcd as a linear combination of the two numbers.')],
        [g.R(1, 3), g.R(1, 4)])

    fig, primes = F.sieve(g.L, col)
    g.plate(u, t('غربال إراتوستينس حتى 100', 'The sieve of Eratosthenes up to 100'), fig, [
        t(r'يكفي شطب مضاعفات 2 و 3 و 5 و 7، لأن \(\sqrt{100}=10\).', r'Crossing out multiples of 2, 3, 5 and 7 is enough, because \(\sqrt{100}=10\).'),
        t('لون كل عدد مركّب هو لون أصغر عامل أولي له.', 'Each composite number has the colour of its smallest prime factor.'),
        t(f'يبقى {len(primes)} عدداً أولياً (الخانات الملوّنة بالكامل).', f'{len(primes)} primes remain (the solid cells).'),
        t('العدد 1 ليس أولياً ولا مركّباً.', '1 is neither prime nor composite.')],
        [g.R(1, 7)])

    fig, gv, lv, _ = F.venn(g.L, 84, 90, col)
    g.plate(u, t('gcd و lcm من التحليل إلى عوامل أولية', 'gcd and lcm from prime factorization'), fig, [
        t('العوامل المشتركة (في التقاطع) تعطي gcd: نأخذ أصغر أس لكل عدد أولي.', 'The shared factors (the overlap) give the gcd: take the smaller exponent of each prime.'),
        t(f'كل العوامل في الدائرتين معاً تعطي lcm = {lv}: نأخذ أكبر أس.', f'All the factors in both circles give lcm = {lv}: take the larger exponent.'),
        t(rf'التحقق: \({gv}\times{lv}=84\times90={84 * 90}\).', rf'Check: \({gv}\times{lv}=84\times90={84 * 90}\).')],
        [g.R(1, 5), g.R(1, 8)])

    fig, sols, d = F.dioph(g.L, 4, 6, 26, col)
    g.plate(u, t('حلول المعادلة الديوفانتية على المستوى', 'Solutions of a Diophantine equation on the plane'), fig, [
        t(rf'\(\gcd(4,6)=2\) يقسم 26، فللمعادلة \(4x+6y=26\) حلول لا نهائية.', rf'\(\gcd(4,6)=2\) divides 26, so \(4x+6y=26\) has infinitely many solutions.'),
        t(r'من الحل \((2,3)\) ننتقل بخطوة ثابتة: \(x=2+3t,\ y=3-2t\).', r'From the solution \((2,3)\) we move by a fixed step: \(x=2+3t,\ y=3-2t\).'),
        t(r'الخطوة \((\tfrac b d,-\tfrac a d)=(3,-2)\)، لذلك النقاط متساوية البعد.', r'The step is \((\tfrac b d,-\tfrac a d)=(3,-2)\), so the points are equally spaced.'),
        t(r'المستقيم \(4x+6y=27\) لا يمر بأي نقطة صحيحة لأن 2 لا يقسم 27.', r'The line \(4x+6y=27\) meets no integer point, because 2 does not divide 27.')],
        [g.R(1, 10)])


# ---------------------------------------------------------------- Unit 2
def unit_plates_2(g):
    t, u, col = g.t, 2, UNIT[2][0]
    for n in range(0, 12):
        check((3 ** (2 * n + 1) + 2 ** (n + 2)) % 7 == 0, '7 | 3^(2n+1)+2^(n+2)')
        check(n * n % 4 in (0, 1), 'n^2 mod 4')
    mm(g, u, [
        ('تعريف التطابق', 'Definition', r'\(a\equiv b\pmod m\iff m\mid a-b\)'),
        ('خواص التطابق', 'Properties', r'\(a\equiv b\Rightarrow ac\equiv bc,\ \ a^k\equiv b^k\)'),
        ('بواقي القوى الكبيرة', 'Remainders of large powers', (r'ابحث عن قوة \(\equiv\pm1\) ثم قسّم الأس', r'find a power \(\equiv\pm1\), then split the exponent')),
        ('قابلية القسمة لكل n', 'Divisibility for every n', (r'مثال: \(7\mid3^{2n+1}+2^{n+2}\)', r'e.g. \(7\mid3^{2n+1}+2^{n+2}\)')),
        ('البرهان بالحالات', 'Proof by cases', (r'\(n^2\equiv0\) أو \(1\pmod4\)', r'\(n^2\equiv0\) or \(1\pmod4\)')),
        ('القسمة على 9', 'Divisibility by 9', (r'\(n\equiv\) مجموع أرقامه \(\pmod9\)', r'\(n\equiv\) its digit sum \(\pmod9\)')),
        ('الاختصار والتطابق بمقياس lcm', 'Cancellation, lcm modulus', r'\(ca\equiv cb\pmod m\Rightarrow a\equiv b\ (\mathrm{mod}\ \tfrac{m}{\gcd(c,m)})\)'),
        ('التطابق الخطي', 'Linear congruences', (r'\(ax\equiv b\): حل ⟺ \(d\mid b\)، وعدد الحلول \(d\)', r'\(ax\equiv b\): solvable ⟺ \(d\mid b\); \(d\) solutions')),
        ('مبرهنة الباقي الصينية', 'Chinese Remainder Theorem', (r'حل وحيد بالمقياس \(m_1m_2\cdots m_k\)', r'one solution modulo \(m_1m_2\cdots m_k\)'))])

    s = Svg(800, 660, g.L)
    s.node('def', 400, 55, 330, 66, t('<b>التطابق</b>', '<b>Congruence</b>') + r'<small>\(a\equiv b\pmod m\iff m\mid a-b\)</small>', 'def', col)
    s.node('cls', 130, 170, 220, 70, t('<b>صفوف البواقي</b>', '<b>Residue classes</b>') + r'<small>\(0,1,\dots,m-1\)</small>', 'def', col)
    s.node('pro', 400, 170, 250, 70, t('<b>خواص التطابق</b><small>جمع، ضرب، رفع لقوة</small>', '<b>Properties</b><small>add, multiply, raise to a power</small>'), 'thm', col)
    s.node('pow', 670, 170, 220, 70, t('<b>بواقي القوى</b>', '<b>Powers</b>') + t(r'<small>قوة \(\equiv\pm1\)</small>', r'<small>a power \(\equiv\pm1\)</small>'), 'met', col)
    s.node('cas', 130, 295, 220, 70, t('<b>البرهان بالحالات</b>', '<b>Proof by cases</b>') + r'<small>\(n^2\equiv0,1\pmod4\)</small>', 'met', col)
    s.node('dvs', 400, 295, 250, 70, t('<b>قابلية القسمة</b><small>لكل n، والقسمة على 9</small>', '<b>Divisibility</b><small>for every n; by 9</small>'), 'app', col)
    s.node('can', 670, 295, 230, 70, t('<b>الاختصار</b>', '<b>Cancellation</b>') + r'<small>\(ca\equiv cb\Rightarrow a\equiv b\ (\mathrm{mod}\ \tfrac md)\)</small>', 'thm', col)
    s.node('inv', 130, 430, 230, 76, t('<b>المعكوس بالمقياس m</b>', '<b>Inverse mod m</b>') + t(r'<small>من \(ax+my=1\) (الوحدة 1)</small>', r'<small>from \(ax+my=1\) (Unit 1)</small>'), 'def', col)
    s.node('lin', 400, 430, 260, 76, t('<b>التطابق الخطي</b>', '<b>Linear congruence</b>') + t(r'<small>\(ax\equiv b\): حل ⟺ \(d\mid b\)</small>', r'<small>\(ax\equiv b\): solvable ⟺ \(d\mid b\)</small>'), 'thm', col)
    s.node('lcm', 670, 430, 230, 76, t('<b>التطابق بمقياس lcm</b>', '<b>Modulo an lcm</b>') + r'<small>\(a\equiv b\ (m),\ (n)\Rightarrow (\mathrm{lcm})\)</small>', 'thm', col)
    s.node('crt', 400, 580, 320, 80, t('<b>مبرهنة الباقي الصينية</b><small>مقاييس أولية فيما بينها مثنى مثنى ← حل وحيد</small>',
                                       '<b>Chinese Remainder Theorem</b><small>pairwise coprime moduli ⇒ exactly one solution</small>'), 'thm', col)
    E = s.edge
    E('def', 'cls', col); E('def', 'pro', col); E('pro', 'pow', col); E('pro', 'cas', col); E('pro', 'dvs', col); E('pro', 'can', col)
    E('inv', 'lin', col, t('اضرب فيه', 'multiply by it'), lbw=100); E('can', 'lin', col, t('اقسم على d', 'divide by d'), lbw=100)
    E('lin', 'crt', col, t('لكل تطابق', 'for each one'), lbw=100); E('inv', 'crt', col, r'\(M_ib_i\equiv1\)', lbw=100); E('lcm', 'crt', col, t('الوحدانية', 'uniqueness'), lbw=90)
    g.plate(u, t('خريطة مفاهيم: الحساب بالمقياس m', 'Concept map: arithmetic modulo m'), s.render(), [
        t('التعريف في الأعلى، وكل شيء بعده يُبنى على أن التطابق يحترم الجمع والضرب.', 'The definition is at the top; everything after it rests on congruence respecting addition and multiplication.'),
        t('النصف السفلي هو طريق حل الأنظمة: المعكوس ← التطابق الخطي ← مبرهنة الباقي الصينية.', 'The lower half is the road to systems: inverse → linear congruence → CRT.'),
        t(r'المعكوس يأتي من الوحدة الأولى: إذا \(ax+my=1\) فإن \(x\) معكوس \(a\).', r'The inverse comes from Unit 1: if \(ax+my=1\) then \(x\) is an inverse of \(a\).')],
        [g.R(2, 1), g.R(2, 2), g.R(2, 8), g.R(2, 9)])

    fig, members = F.clock(g.L, 12, 5, col)
    g.plate(u, t('التطابق ساعة: الأعداد تلتف حول المقياس', 'Congruence is a clock: numbers wrap around the modulus'), fig, [
        t('كل دورة كاملة 12 خطوة، فالأعداد في الشعاع نفسه متطابقة بالمقياس 12.', 'One full turn is 12 steps, so numbers on the same ray are congruent mod 12.'),
        t(rf'\(5\equiv17\equiv29\equiv-7\pmod{{12}}\): الفرق بين أي اثنين منها مضاعف لـ 12.', rf'\(5\equiv17\equiv29\equiv-7\pmod{{12}}\): the difference of any two is a multiple of 12.'),
        t('الأعداد السالبة تدور في الاتجاه المعاكس: −7 تقع عند 5.', 'Negative numbers go the other way: −7 lands on 5.'),
        t('صفوف البواقي بالمقياس 12 هي الأشعة الـ 12.', 'The residue classes mod 12 are the 12 rays.')],
        [g.R(2, 1), g.R(2, 2)])

    fig, a, b = F.cycles(g.L, col)
    g.plate(u, t('القوى تدور في دورات', 'Powers go round in cycles'), fig, [
        t(r'بواقي \(7^k\) بالمقياس 10 (آخر رقم) تتكرر كل 4 خطوات: 7، 9، 3، 1.', r'The remainders of \(7^k\) mod 10 (the last digit) repeat every 4 steps: 7, 9, 3, 1.'),
        t(r'بواقي \(2^k\) بالمقياس 9 تتكرر كل 6 خطوات.', r'The remainders of \(2^k\) mod 9 repeat every 6 steps.'),
        t('متى وصلنا إلى 1 بدأت الدورة من جديد، وهذا أساس حساب القوى الكبيرة.', 'Once we reach 1 the cycle starts again: this is how large powers are computed.'),
        t('في الوحدة 5 يُسمى طول هذه الدورة «الرتبة».', 'In Unit 5 the length of this cycle is called the “order”.')],
        [g.R(2, 3), g.R(5, 1)])

    fig = F.crt_grid(g.L, col)
    g.plate(u, t('لماذا تعمل مبرهنة الباقي الصينية؟', 'Why the Chinese Remainder Theorem works'), fig, [
        t(r'الصف هو \(x \bmod 3\) والعمود \(x \bmod 5\). الأعداد من 0 إلى 14 تملأ الخانات الـ 15 كلها، كل خانة مرة واحدة.',
          r'The row is \(x \bmod 3\) and the column \(x \bmod 5\). The numbers 0 to 14 fill all 15 cells, each exactly once.'),
        t(r'مثال: \(x\equiv2\pmod3\) و \(x\equiv3\pmod5\) خانة واحدة: \(x\equiv8\pmod{15}\).', r'Example: \(x\equiv2\pmod3\) and \(x\equiv3\pmod5\) is one cell: \(x\equiv8\pmod{15}\).'),
        t('مع 2 و 4 تبقى خانات فارغة: بعض الأنظمة بلا حل، لذلك نشترط أن تكون المقاييس أولية فيما بينها.',
          'With 2 and 4 some cells stay empty: some systems have no solution. This is why the moduli must be coprime.')],
        [g.R(2, 9), g.RC('c08')])

    for x in range(15):
        check(((6 * x - 9) % 15 == 0) == (x in (4, 9, 14)), '6x = 9 mod 15')
    steps = [(r'\(ax\equiv b\pmod m\)', 'def'),
             (t(r'احسب \(d=\gcd(a,m)\)', r'compute \(d=\gcd(a,m)\)'), 'met'),
             (t(r'هل \(d\mid b\)؟ إذا لا: لا حل', r'does \(d\mid b\)? if not: no solution'), 'met'),
             (t(r'اقسم على \(d\): \(\tfrac ad x\equiv\tfrac bd\pmod{\tfrac md}\)', r'divide by \(d\): \(\tfrac ad x\equiv\tfrac bd\pmod{\tfrac md}\)'), 'met'),
             (t(r'اضرب في معكوس \(\tfrac ad\) لتحصل على \(x_0\)', r'multiply by the inverse of \(\tfrac ad\) to get \(x_0\)'), 'met'),
             (t(r'الحلول: \(x_0+k\tfrac md,\ k=0,\dots,d-1\)', r'solutions: \(x_0+k\tfrac md,\ k=0,\dots,d-1\)'), 'thm')]
    ex = [r'\(6x\equiv9\pmod{15}\)', r'\(d=\gcd(6,15)=3\)', t(r'\(3\mid9\) ✓', r'\(3\mid9\) ✓'), r'\(2x\equiv3\pmod5\)',
          r'\(2^{-1}\equiv3:\ x\equiv9\equiv4\pmod5\)', r'\(x\equiv4,\ 9,\ 14\pmod{15}\)']
    g.plate(u, t('حل التطابق الخطي خطوة بخطوة', 'Solving a linear congruence step by step'), flow(g, steps, ex, col), [
        t(r'الطريقة كلها تعتمد على \(d=\gcd(a,m)\): هو الذي يقرر وجود الحل وعدد الحلول.', r'The whole method depends on \(d=\gcd(a,m)\): it decides whether there are solutions and how many.'),
        t(r'بعد القسمة على \(d\) يصبح المعامل أولياً مع المقياس، فله معكوس.', r'After dividing by \(d\) the coefficient is coprime to the modulus, so it has an inverse.'),
        t(r'في المثال \(d=3\)، فهناك 3 حلول بالمقياس 15.', r'In the example \(d=3\), so there are 3 solutions modulo 15.')],
        [g.R(2, 7), g.R(2, 8)])


# ---------------------------------------------------------------- Unit 3
def unit_plates_3(g):
    t, u, col = g.t, 3, UNIT[3][0]
    for p in (5, 7, 11, 13):
        check(__import__('math').factorial(p - 2) % p == 1, '(p-2)! = 1')
    mm(g, u, [
        ('تمهيدية البواقي', 'The residue lemma', (r'\(p\nmid a\): بواقي \(a,2a,\dots,(p-1)a\) هي \(1,\dots,p-1\)', r'\(p\nmid a\): \(a,2a,\dots,(p-1)a\) leave \(1,\dots,p-1\)')),
        ('مبرهنة فيرما الصغرى', "Fermat's little theorem", r'\(p\nmid a\Rightarrow a^{p-1}\equiv1\pmod p\)'),
        ('براهين باستخدام فيرما', 'Proofs using Fermat', (r'\(a^p\equiv a\pmod p\) لكل \(a\)', r'\(a^p\equiv a\pmod p\) for every \(a\)')),
        (r'\(U(p)\) ومبرهنة ويلسون', r"\(U(p)\) and Wilson's theorem", r'\((p-1)!\equiv-1\pmod p\)'),
        ('تطبيقات ويلسون', "Applications of Wilson", r'\((p-2)!\equiv1\pmod p\)'),
        (r'\(d(n)\) و \(\sigma(n)\)', r'\(d(n)\) and \(\sigma(n)\)', r'\(d(n)=(a_1+1)\cdots(a_k+1)\)'),
        ('الدوال الضربية', 'Multiplicative functions', r'\(\gcd(m,n)=1\Rightarrow f(mn)=f(m)f(n)\)'),
        (r'مسائل \(d\) و \(\sigma\)', r'Problems on \(d\) and \(\sigma\)', (r'\(d(n)\) فردي ⟺ \(n\) مربع كامل', r'\(d(n)\) odd ⟺ \(n\) a perfect square'))])

    s = Svg(800, 660, g.L)
    s.node('crs', 420, 55, 280, 66, t('<b>نظام البواقي الكامل</b><small>(الوحدة 2)</small>', '<b>Complete residue system</b><small>(Unit 2)</small>'), 'def', col)
    s.node('lem', 420, 170, 300, 76, t('<b>تمهيدية البواقي 3.1</b>', '<b>Residue lemma 3.1</b>') + t(r'<small>\(a,2a,\dots,(p-1)a\) ترتيب آخر لـ \(1,\dots,p-1\)</small>', r'<small>\(a,2a,\dots,(p-1)a\) rearrange \(1,\dots,p-1\)</small>'), 'thm', col)
    s.node('fer', 420, 295, 280, 70, t('<b>فيرما الصغرى</b>', "<b>Fermat's little theorem</b>") + r'<small>\(a^{p-1}\equiv1\pmod p\)</small>', 'thm', col)
    s.node('afe', 680, 295, 220, 70, t('<b>براهين وبواقي</b>', '<b>Proofs, remainders</b>') + r'<small>\(a^p\equiv a\pmod p\)</small>', 'app', col)
    s.node('inv', 135, 55, 230, 66, t('<b>المعكوسات</b><small>(الوحدة 2)</small>', '<b>Inverses</b><small>(Unit 2)</small>'), 'def', col)
    s.node('x21', 135, 170, 230, 70, r'<b>\(x^2\equiv1\pmod p\)</b>' + r'<small>\(\Rightarrow x\equiv\pm1\)</small>', 'thm', col)
    s.node('wil', 135, 295, 240, 70, t('<b>ويلسون</b>', "<b>Wilson's theorem</b>") + r'<small>\((p-1)!\equiv-1\pmod p\)</small>', 'thm', col)
    s.node('awi', 135, 420, 230, 66, t('<b>تطبيقات ويلسون</b>', '<b>Applications</b>') + r'<small>\((p-2)!\equiv1\pmod p\)</small>', 'app', col)
    s.node('fta', 680, 445, 220, 66, t('<b>التحليل الوحيد</b><small>(الوحدة 1)</small>', '<b>Unique factorization</b><small>(Unit 1)</small>'), 'def', col)
    s.node('mul', 420, 445, 260, 70, t('<b>دالة ضربية</b>', '<b>Multiplicative function</b>') + r'<small>\(f(mn)=f(m)f(n)\)</small>', 'thm', col)
    s.node('ds', 420, 575, 300, 76, r'<b>\(d(n)\), \(\sigma(n)\)</b>' + r'<small>\(\sigma(p^a)=\tfrac{p^{a+1}-1}{p-1}\)</small>', 'thm', col)
    s.node('pro', 135, 575, 230, 70, t('<b>المسائل</b>', '<b>Problems</b>') + t(r'<small>\(d(n)\) فردي ⟺ مربع</small>', r'<small>\(d(n)\) odd ⟺ square</small>'), 'app', col)
    E = s.edge
    E('crs', 'lem', col); E('lem', 'fer', col, t('اضرب الكل', 'multiply all'), lbw=100); E('fer', 'afe', col)
    E('inv', 'x21', col); E('x21', 'wil', col, t('زاوج كل عدد بمعكوسه', 'pair each number with its inverse'), lbw=150)
    E('wil', 'awi', col); E('fta', 'ds', col); E('mul', 'ds', col, t('يكفي حساب p^a', 'compute p^a only'), lbw=130); E('ds', 'pro', col)
    g.plate(u, t('خريطة مفاهيم: فيرما، ويلسون، والقواسم', 'Concept map: Fermat, Wilson and divisors'), s.render(), [
        t('الوحدة ثلاثة خطوط شبه مستقلة: فيرما، وويلسون، ودوال القواسم.',
          'The unit has three almost separate lines: Fermat, Wilson, and the divisor functions.'),
        t(r'فيرما: نضرب الأعداد \(1,\dots,p-1\) في \(a\) فلا يتغير حاصل ضربها بالمقياس \(p\).', r'Fermat: multiplying \(1,\dots,p-1\) by \(a\) does not change their product mod \(p\).'),
        t(r'ويلسون: كل عدد يُلغى مع معكوسه، إلا 1 و \(p-1\).', r'Wilson: each number cancels with its inverse, except 1 and \(p-1\).'),
        t('دوال القواسم ضربية، فيكفي حسابها لقوى الأعداد الأولية.', 'The divisor functions are multiplicative, so prime powers are enough.')],
        [g.R(3, 1), g.R(3, 2), g.R(3, 4), g.R(3, 7)])

    fig, orders = F.fermat_heat(g.L, 7, col)
    g.plate(u, t('جدول القوى بالمقياس 7: فيرما بالعين', 'Powers modulo 7: Fermat at a glance'), fig, [
        t(r'الخانة في الصف \(a\) والعمود \(k\) هي باقي \(a^k\) بالمقياس 7.', r'The cell in row \(a\), column \(k\) is \(a^k\) mod 7.'),
        t(r'العمود \(k=6\) كله 1: هذه مبرهنة فيرما لـ \(p=7\).', r'Column \(k=6\) is all 1: this is Fermat’s theorem for \(p=7\).'),
        t('بعض الصفوف تصل إلى 1 قبل ذلك. العمود الأخير (ord) أول موضع للعدد 1، وهو دائماً يقسم 6.',
          'Some rows reach 1 earlier. The last column (ord) is where 1 first appears; it always divides 6.'),
        t('الصفان 3 و 5 يمران بكل البواقي: سنسميهما جذوراً أولية في الوحدة 5.', 'Rows 3 and 5 pass through every remainder: Unit 5 calls them primitive roots.')],
        [g.R(3, 2), g.R(5, 1)])

    fig, pairs = F.wilson(g.L, 13, col)
    g.plate(u, t('مبرهنة ويلسون: كل عدد مع معكوسه', "Wilson's theorem: each number with its inverse"), fig, [
        t(r'الأعداد من 1 إلى 12 على الدائرة، وكل خط يصل عدداً بمعكوسه بالمقياس 13.', r'The numbers 1 to 12 are on the circle; each chord joins a number to its inverse mod 13.'),
        t(r'حاصل ضرب كل زوج \(\equiv1\)، فتختفي الأزواج من \(12!\).', r'Each pair multiplies to \(\equiv1\), so the pairs disappear from \(12!\).'),
        t(r'يبقى 1 و 12 فقط لأن \(x^2\equiv1\) له الحلان \(\pm1\) فقط، إذن \(12!\equiv12\equiv-1\).', r'Only 1 and 12 remain, because \(x^2\equiv1\) has only the solutions \(\pm1\); so \(12!\equiv12\equiv-1\).')],
        [g.R(3, 4), g.R(3, 5)])

    fig = F.divisor_grid(g.L, col)
    g.plate(u, t('قواسم 72 في شبكة', 'The divisors of 72 in a grid'), fig, [
        t(r'\(72=2^3\cdot3^2\): كل قاسم \(2^i3^j\) مع \(0\le i\le3\) و \(0\le j\le2\).', r'\(72=2^3\cdot3^2\): every divisor is \(2^i3^j\) with \(0\le i\le3\), \(0\le j\le2\).'),
        t(r'عدد الخانات \(4\times3=12\): هذه صيغة \(d(n)=\prod(a_i+1)\).', r'There are \(4\times3=12\) cells: this is \(d(n)=\prod(a_i+1)\).'),
        t('مجموع كل الخانات = حاصل ضرب مجموع الصف الأول في مجموع العمود الأول، ولهذا σ ضربية.',
          'The sum of all cells is the product of a row sum and a column sum: this is why σ is multiplicative.')],
        [g.R(3, 6), g.R(3, 7)])

    fig = F.d_bars(g.L, col)
    g.plate(u, t(r'عدد القواسم \(d(n)\) من 1 إلى 40', r'The number of divisors \(d(n)\) for 1 to 40'), fig, [
        t(r'القواسم تأتي أزواجاً \(k\) و \(n/k\)، فعددها زوجي في العادة.', r'Divisors come in pairs \(k\) and \(n/k\), so there is usually an even number of them.'),
        t(r'في المربع الكامل يقترن \(\sqrt n\) بنفسه، فيصبح العدد فردياً (الأعمدة الملوّنة).', r'In a perfect square \(\sqrt n\) pairs with itself, so the count is odd (the coloured bars).'),
        t('الأعداد الأولية لها قاسمان فقط، وهي أقصر الأعمدة بعد 1.', 'Primes have exactly two divisors: the shortest bars after 1.')],
        [g.R(3, 6), g.R(3, 8)])


# ---------------------------------------------------------------- Unit 4
def unit_plates_4(g):
    t, u, col = g.t, 4, UNIT[4][0]
    from sympy import totient
    check(all(int(totient(n)) % 2 == 0 for n in range(3, 200)), 'phi even for n >= 3')
    mm(g, u, [
        ('الأعداد التامة', 'Perfect numbers', r'\(\sigma(n)=2n:\ \ 6,\ 28,\ 496,\ 8128\)'),
        ('إقليدس وأعداد ميرسين', 'Euclid and Mersenne numbers', (r'\(2^k-1\) أولي ← \(2^{k-1}(2^k-1)\) تام', r'\(2^k-1\) prime ⇒ \(2^{k-1}(2^k-1)\) perfect')),
        ('العدد التام الزوجي', 'Even perfect numbers', (r'\(n=2^{k-1}(2^k-1)\)، وآخره 6 أو 8', r'\(n=2^{k-1}(2^k-1)\); it ends in 6 or 8')),
        (r'دالة أويلر \(\phi(n)\)', r"Euler's function \(\phi(n)\)", r'\(\phi(p^k)=p^k-p^{k-1}\)'),
        (r'\(\phi\) ضربية', r'\(\phi\) is multiplicative', r'\(\phi(n)=n\prod_{p\mid n}\left(1-\tfrac1p\right)\)'),
        ('خواص إضافية', 'More properties', (r'\(\phi(n)\) زوجي لكل \(n\ge3\)', r'\(\phi(n)\) is even for \(n\ge3\)')),
        ('الزمر ومبرهنة أويلر', "Groups and Euler's theorem", r'\(\gcd(a,m)=1\Rightarrow a^{\phi(m)}\equiv1\pmod m\)'),
        ('نظام البواقي المختزل', 'Reduced residue system', ('البرهان الثاني لمبرهنة أويلر', "the second proof of Euler's theorem")),
        ('تطبيقات أويلر', "Applications of Euler", ('آخر رقمين، والأسس المتداخلة', 'last two digits, nested exponents'))])

    s = Svg(800, 660, g.L)
    s.node('sig', 135, 55, 230, 62, r'<b>\(\sigma(n)\)</b>' + t('<small>(الوحدة 3)</small>', '<small>(Unit 3)</small>'), 'def', col)
    s.node('per', 135, 170, 230, 66, t('<b>عدد تام</b>', '<b>Perfect number</b>') + r'<small>\(\sigma(n)=2n\)</small>', 'def', col)
    s.node('e68', 135, 290, 230, 66, t('<b>آخره 6 أو 8</b>', '<b>Ends in 6 or 8</b>'), 'app', col)
    s.node('mer', 410, 55, 250, 66, t('<b>عدد ميرسين</b>', '<b>Mersenne number</b>') + t(r'<small>\(2^k-1\) أولي ← \(k\) أولي</small>', r'<small>\(2^k-1\) prime ⇒ \(k\) prime</small>'), 'def', col)
    s.node('euc', 410, 170, 260, 70, t('<b>إقليدس</b>', '<b>Euclid</b>') + r'<small>\(2^{k-1}(2^k-1)\)</small>', 'thm', col)
    s.node('eue', 410, 290, 260, 70, t('<b>أويلر</b><small>كل تام زوجي بهذا الشكل</small>', '<b>Euler</b><small>every even perfect number has this form</small>'), 'thm', col)
    s.node('phd', 670, 55, 230, 70, r'<b>\(\phi(n)\)</b>' + t(r'<small>عدد \(1\le x\le n\) مع \(\gcd(x,n)=1\)</small>', r'<small>count of \(1\le x\le n\), \(\gcd(x,n)=1\)</small>'), 'def', col)
    s.node('php', 670, 170, 230, 66, r'<b>\(\phi(p^k)=p^k-p^{k-1}\)</b>', 'thm', col)
    s.node('phm', 670, 290, 240, 70, t(r'<b>\(\phi\) ضربية</b>', r'<b>\(\phi\) multiplicative</b>') + r'<small>\(\phi(n)=n\prod(1-\tfrac1p)\)</small>', 'thm', col)
    s.node('gau', 410, 430, 250, 66, r'<b>\(\sum_{d\mid n}\phi(d)=n\)</b>', 'thm', col)
    s.node('grp', 135, 430, 240, 70, t(r'<b>الزمرة \(U(m)\)</b><small>ولاغرانج</small>', r"<b>The group \(U(m)\)</b><small>and Lagrange</small>"), 'def', col)
    s.node('rrs', 670, 430, 250, 70, t('<b>نظام البواقي المختزل</b>', '<b>Reduced residue system</b>') + r'<small>\(\phi(m)\) ' + t('عنصراً', 'elements') + '</small>', 'def', col)
    s.node('eul', 300, 575, 300, 76, t('<b>مبرهنة أويلر</b>', "<b>Euler's theorem</b>") + r'<small>\(a^{\phi(m)}\equiv1\pmod m\)</small>', 'thm', col)
    s.node('app', 670, 575, 230, 76, t(r'<b>التطبيقات</b><small>آخر رقمين، أسس متداخلة؛ وفيرما حالة \(m=p\)</small>', r'<b>Applications</b><small>last digits, nested powers; Fermat is \(m=p\)</small>'), 'app', col)
    E = s.edge
    E('sig', 'per', col); E('mer', 'euc', col, t('إذا كان أولياً', 'if prime'), lbw=90); E('euc', 'per', col, t('يولّد', 'gives'), lbw=60)
    E('per', 'eue', col, t('زوجي', 'even'), lbw=60); E('eue', 'e68', col)
    E('phd', 'php', col); E('php', 'phm', col, t('مع CRT', 'with CRT'), lbw=80); E('phm', 'gau', col)
    E('phm', 'rrs', col); E('grp', 'eul', col, t('البرهان الأول', 'first proof'), lbw=100); E('rrs', 'eul', col, t('البرهان الثاني', 'second proof'), lbw=110)
    E('eul', 'app', col)
    g.plate(u, t('خريطة مفاهيم: الأعداد التامة ودالة أويلر', "Concept map: perfect numbers and Euler's function"), s.render(), [
        t('العمودان الأولان عن الأعداد التامة: σ ثم ميرسين ثم إقليدس–أويلر.',
          'The first two columns are about perfect numbers: σ, then Mersenne, then Euclid–Euler.'),
        t(r'العمود الآخر عن \(\phi\): التعريف ثم القوى الأولية ثم الصيغة العامة.', r'The other column is about \(\phi\): the definition, prime powers, then the general formula.'),
        t('الخطان يلتقيان في مبرهنة أويلر، ولها برهانان في الكتاب.', 'The two lines meet at Euler’s theorem, which the book proves in two ways.')],
        [g.R(4, 1), g.R(4, 4), g.R(4, 7), g.R(4, 8)])

    fig, vals = F.abundance(g.L, col)
    g.plate(u, t('تام أم زائد أم ناقص؟ من 1 إلى 60', 'Perfect, abundant or deficient? 1 to 60'), fig, [
        t(r'الارتفاع \(\sigma(n)-2n\): فوق الصفر عدد زائد، وتحته عدد ناقص.', r'The height is \(\sigma(n)-2n\): above zero is abundant, below is deficient.'),
        t('العددان التامان الوحيدان حتى 60 هما 6 و 28 (على خط الصفر).', 'The only perfect numbers up to 60 are 6 and 28 (on the zero line).'),
        t(r'الأعداد الأولية أعمق الأعمدة: \(\sigma(p)-2p=1-p\).', r'Primes give the deepest bars: \(\sigma(p)-2p=1-p\).')],
        [g.R(4, 1)])

    fig, rows = F.mersenne(g.L, col)
    g.plate(u, t('من أعداد ميرسين إلى الأعداد التامة', 'From Mersenne numbers to perfect numbers'), fig, [
        t(r'كل عدد ميرسين أولي \(2^k-1\) يعطي عدداً تاماً زوجياً (إقليدس)، وكل عدد تام زوجي يأتي هكذا (أويلر).',
          r'Every Mersenne prime \(2^k-1\) gives an even perfect number (Euclid), and every even perfect number arises this way (Euler).'),
        t('الأعداد التامة في الجدول تنتهي بـ 6 أو 8.', 'The perfect numbers in the table end in 6 or 8.'),
        t(r'يُعرف حتى الآن 52 عدداً تاماً، آخرها مرتبط بعدد ميرسين \(2^{136279841}-1\) المكتشف في أكتوبر 2024.',
          r'Fifty-two perfect numbers are known so far; the latest comes from the Mersenne prime \(2^{136279841}-1\), found in October 2024.')],
        [g.R(4, 2), g.R(4, 3)])

    fig = F.phi_scatter(g.L, col)
    g.plate(u, t(r'قيم \(\phi(n)\) من 1 إلى 100', r'The values of \(\phi(n)\) for 1 to 100'), fig, [
        t(r'\(\phi(n)\) عدد الأعداد \(1\le x\le n\) التي تحقق \(\gcd(x,n)=1\).', r'\(\phi(n)\) counts the \(x\) with \(1\le x\le n\) and \(\gcd(x,n)=1\).'),
        t(r'أعلى خط: \(\phi(p)=p-1\)، فكل عدد أولي فيه.', r'Top line: \(\phi(p)=p-1\); every prime is on it.'),
        t(r'خط النصف: \(\phi(2^k)=2^{k-1}\).', r'Half line: \(\phi(2^k)=2^{k-1}\).'),
        t('كلما كثرت العوامل الأولية الصغيرة نزلت النقطة.', 'The more small prime factors, the lower the point.')],
        [g.R(4, 4), g.R(4, 5), g.R(4, 6)])

    fig = F.gauss_sum(g.L, col)
    g.plate(u, t(r'لماذا يساوي مجموع \(\phi(d)\) على قواسم n العدد n؟', r'Why the sum of \(\phi(d)\) over the divisors of n is n'), fig, [
        t(r'نكتب الكسور \(\tfrac{k}{12}\) لكل \(k=1,\dots,12\) في أبسط صورة.', r'Write the fractions \(\tfrac{k}{12}\), \(k=1,\dots,12\), in lowest terms.'),
        t(r'مقام كل كسر قاسم \(d\) لـ 12، والبسوط الممكنة هي الأعداد الأولية مع \(d\): عددها \(\phi(d)\).',
          r'Each denominator is a divisor \(d\) of 12, and the possible numerators are the numbers coprime to \(d\): there are \(\phi(d)\).'),
        t('العدد الكلي للكسور 12، إذن مجموع الأعمدة 12.', 'There are 12 fractions in all, so the columns add up to 12.')],
        [g.R(4, 5)])

    check(pow(7, 5, 40) == 7 and pow(3, 7, 100) == 87 and pow(3, 7 ** 5, 100) == 87, '3^(7^5) mod 100')
    steps = [(r'\(a^{b^c}\bmod N\), \(\gcd(a,N)=1\)', 'def'),
             (t(r'احسب \(\phi(N)\)', r'compute \(\phi(N)\)'), 'met'),
             (t(r'اختزل الأس: \(b^c\equiv e\pmod{\phi(N)}\)', r'reduce the exponent: \(b^c\equiv e\pmod{\phi(N)}\)'), 'met'),
             (t(r'أويلر: \(a^{b^c}\equiv a^e\pmod N\)', r"Euler: \(a^{b^c}\equiv a^e\pmod N\)"), 'thm'),
             (t(r'احسب \(a^e\bmod N\)', r'compute \(a^e\bmod N\)'), 'met')]
    ex = [r'\(3^{7^5}\bmod 100\)', r'\(\phi(100)=40\)', r'\(7^4\equiv1\Rightarrow7^5\equiv7\pmod{40}\)', r'\(3^{7^5}\equiv3^7\pmod{100}\)',
          r'\(3^7=2187\equiv87\)']
    g.plate(u, t('الأسس المتداخلة: آخر رقمين', 'Nested exponents: the last two digits'), flow(g, steps, ex, col), [
        t(r'السر أن الأس يُختزل بالمقياس \(\phi(N)\) لا بالمقياس \(N\).', r'The key: the exponent is reduced modulo \(\phi(N)\), not modulo \(N\).'),
        t(r'آخر رقمين = الباقي بالمقياس 100، و \(\phi(100)=40\).', r'The last two digits are the remainder mod 100, and \(\phi(100)=40\).'),
        t(r'في المثال آخر رقمين للعدد \(3^{7^5}\) هما 87.', r'In the example the last two digits of \(3^{7^5}\) are 87.')],
        [g.R(4, 9), g.RC('c08')])


# ---------------------------------------------------------------- Unit 5
def unit_plates_5(g):
    t, u, col = g.t, 5, UNIT[5][0]
    mm(g, u, [
        ('رتبة العدد', 'The order of a number', r'\(\mathrm{ord}_m(a)\mid\phi(m)\)'),
        ('الجذور الأولية', 'Primitive roots', r'\(\mathrm{ord}_m(g)=\phi(m)\)'),
        ('اختبار الجذر الأولي', 'The primitive-root test', (r'\(g^{\phi(m)/q}\not\equiv1\) لكل أولي \(q\mid\phi(m)\)', r'\(g^{\phi(m)/q}\not\equiv1\) for each prime \(q\mid\phi(m)\)')),
        ('التطابقات التربيعية', 'Quadratic congruences', r'\((2Ax+B)^2\equiv B^2-4AC\pmod p\)'),
        ('معيار أويلر', "Euler's criterion", r'\(a^{(p-1)/2}\equiv(a|p)\pmod p\)'),
        ('رمز ليجندر', 'The Legendre symbol', r'\((ab|p)=(a|p)(b|p)\)'),
        (r'\((-1|p)\) و \((2|p)\)', r'\((-1|p)\) and \((2|p)\)', r'\((-1|p)=1\iff p\equiv1\pmod4\)'),
        ('قانون التبادل التربيعي', 'Quadratic reciprocity', r'\((p|q)(q|p)=(-1)^{\frac{p-1}{2}\cdot\frac{q-1}{2}}\)')])

    s = Svg(800, 660, g.L)
    s.node('eul', 135, 55, 230, 62, t('<b>مبرهنة أويلر</b><small>(الوحدة 4)</small>', "<b>Euler's theorem</b><small>(Unit 4)</small>"), 'def', col)
    s.node('ord', 135, 175, 240, 70, t('<b>الرتبة</b>', '<b>Order</b>') + r'<small>\(\mathrm{ord}_m(a)\mid\phi(m)\)</small>', 'def', col)
    s.node('pr', 135, 295, 250, 70, t('<b>جذر أولي</b>', '<b>Primitive root</b>') + r'<small>\(\mathrm{ord}_m(g)=\phi(m)\)</small>', 'def', col)
    s.node('tst', 135, 415, 250, 70, t('<b>اختبار الجذر الأولي</b>', '<b>Primitive-root test</b>') + r'<small>\(g^{\phi(m)/q}\not\equiv1\)</small>', 'met', col)
    s.node('ex', 135, 560, 250, 80, t('<b>وجود جذر أولي بالمقياس p</b><small>يُستخدم دون برهان</small>', '<b>A primitive root mod p exists</b><small>used without proof</small>'), 'nop', col)
    s.node('fer', 665, 55, 230, 62, t('<b>فيرما</b><small>(الوحدة 3)</small>', '<b>Fermat</b><small>(Unit 3)</small>'), 'def', col)
    s.node('qc', 405, 55, 240, 66, t('<b>التطابق التربيعي</b>', '<b>Quadratic congruence</b>') + r'<small>\(Ax^2+Bx+C\equiv0\)</small>', 'def', col)
    s.node('sq', 405, 175, 240, 70, t('<b>إكمال المربع</b>', '<b>Complete the square</b>') + r'<small>\(x^2\equiv a\pmod p\)</small>', 'met', col)
    s.node('ec', 665, 175, 240, 70, t('<b>معيار أويلر</b>', "<b>Euler's criterion</b>") + r'<small>\(a^{\frac{p-1}2}\equiv\pm1\)</small>', 'thm', col)
    s.node('leg', 535, 300, 260, 70, t(r'<b>رمز ليجندر \((a|p)\)</b>', r'<b>Legendre symbol \((a|p)\)</b>') + r'<small>\((ab|p)=(a|p)(b|p)\)</small>', 'def', col)
    s.node('m1', 405, 430, 220, 70, r'<b>\((-1|p)\)</b><small>\(p\equiv1\pmod4\)</small>', 'thm', col)
    s.node('two', 665, 430, 220, 70, r'<b>\((2|p)\)</b><small>\(p\equiv\pm1\pmod8\)</small>', 'nop', col)
    s.node('qr', 535, 565, 300, 80, t('<b>قانون التبادل التربيعي</b>', '<b>Quadratic reciprocity</b>') + r'<small>\((p|q)(q|p)=(-1)^{\frac{p-1}2\frac{q-1}2}\)</small>', 'nop', col)
    E = s.edge
    E('eul', 'ord', col); E('ord', 'pr', col, t('أكبر رتبة', 'largest order'), lbw=100); E('pr', 'tst', col); E('ex', 'tst', col, t('يضمن', 'guarantees'), lbw=80, dash=True)
    E('qc', 'sq', col); E('sq', 'leg', col, t('هل a راسب؟', 'is a a residue?'), lbw=110); E('fer', 'ec', col); E('ec', 'leg', col)
    E('leg', 'm1', col); E('leg', 'two', col); E('leg', 'qr', col, bend=.0); E('ec', 'm1', col, bend=-.25)
    g.plate(u, t('خريطة مفاهيم: الجذور الأولية والرواسب التربيعية', 'Concept map: primitive roots and quadratic residues'), s.render(), [
        t('الوحدة طريقان: الرتبة والجذور الأولية، ثم الرواسب التربيعية ورمز ليجندر.', 'The unit has two roads: order and primitive roots, then quadratic residues and the Legendre symbol.'),
        t(r'البطاقات المتقطعة الثلاث نتائج يذكرها الكتاب دون برهان: \((2|p)\)، وقانون التبادل، ووجود الجذور الأولية.',
          r'The three dashed cards are results the book states without proof: \((2|p)\), reciprocity, and the existence of primitive roots.'),
        t(r'\((-1|p)\) مبرهنة لأنها تأتي مباشرة من معيار أويلر.', r'\((-1|p)\) is proved: it comes straight from Euler’s criterion.')],
        [g.R(5, 1), g.R(5, 2), g.R(5, 5), g.R(5, 8)])

    fig, roots = F.power_table(g.L, 11, col)
    g.plate(u, t('جدول القوى بالمقياس 11: الرتب والجذور الأولية', 'Powers modulo 11: orders and primitive roots'), fig, [
        t(r'العمود ord هو أول \(k\) يجعل \(a^k\equiv1\)، وكل قيمه تقسم \(\phi(11)=10\): 1، 2، 5، 10.', r'The ord column is the first \(k\) with \(a^k\equiv1\); its values all divide \(\phi(11)=10\): 1, 2, 5, 10.'),
        t('الجذر الأولي صف يمر بكل البواقي من 1 إلى 10 قبل أن يعود إلى 1.', 'A primitive root is a row that passes through every remainder 1 to 10 before returning to 1.'),
        t(r'اختبار سريع لـ \(g\): يكفي أن \(g^{5}\not\equiv1\) و \(g^{2}\not\equiv1\) (لأن \(10=2\cdot5\)).', r'Quick test for \(g\): it is enough that \(g^{5}\not\equiv1\) and \(g^{2}\not\equiv1\) (since \(10=2\cdot5\)).')],
        [g.R(5, 1), g.R(5, 2), g.R(5, 3)])
    check(all((pow(gg, 5, 11) != 1 and pow(gg, 2, 11) != 1) == (gg in roots) for gg in range(1, 11)), 'test mod 11')

    fig = F.star_cycles(g.L, col)
    g.plate(u, t('جذر أولي يزور كل البواقي', 'A primitive root visits every remainder'), fig, [
        t(r'قوى 3 بالمقياس 7 تمر بالأعداد الستة كلها: \(\mathrm{ord}_7(3)=6=\phi(7)\)، فالعدد 3 جذر أولي.', r'The powers of 3 mod 7 visit all six numbers: \(\mathrm{ord}_7(3)=6=\phi(7)\), so 3 is a primitive root.'),
        t(r'قوى 2 تزور ثلاثة فقط: \(\mathrm{ord}_7(2)=3\)، فالعدد 2 ليس جذراً أولياً.', r'The powers of 2 visit only three: \(\mathrm{ord}_7(2)=3\), so 2 is not a primitive root.'),
        t('طول الدورة يقسم 6 دائماً.', 'The length of a cycle always divides 6.')],
        [g.R(5, 1), g.R(5, 2)])

    fig = F.qr_circle(g.L, 13, col)
    g.plate(u, t('الرواسب التربيعية بالمقياس 13', 'Quadratic residues modulo 13'), fig, [
        t(r'الراسب التربيعي عدد يساوي مربعاً بالمقياس 13. نصف البواقي فقط رواسب: \((13-1)/2=6\).', r'A quadratic residue is a number that is a square mod 13. Exactly half are residues: \((13-1)/2=6\).'),
        t(r'\(x\) و \(-x\) لهما المربع نفسه، لذلك يكفي تربيع 1 إلى 6.', r'\(x\) and \(-x\) have the same square, so squaring 1 to 6 is enough.'),
        t(r'\(-1\equiv12\) راسب لأن \(13\equiv1\pmod4\)، و 2 غير راسب لأن \(13\equiv5\pmod8\).', r'\(-1\equiv12\) is a residue because \(13\equiv1\pmod4\); 2 is not, because \(13\equiv5\pmod8\).')],
        [g.R(5, 4), g.R(5, 6), g.R(5, 7)])

    fig = F.mod8(g.L, col)
    g.plate(u, t(r'\((-1|p)\) و \((2|p)\) يحددهما باقي p بالمقياس 8', r'\((-1|p)\) and \((2|p)\) depend only on p mod 8'), fig, [
        t('كل صف يجمع الأعداد الأولية التي لها الباقي نفسه بالمقياس 8.', 'Each row collects the primes with the same remainder mod 8.'),
        t(r'\((-1|p)\) يعتمد على الباقي بالمقياس 4 فقط: الصفان 1 و 5 موجبان.', r'\((-1|p)\) depends only on the remainder mod 4: rows 1 and 5 are positive.'),
        t(r'\((2|p)\) موجب في الصفين 1 و 7، أي \(p\equiv\pm1\pmod8\).', r'\((2|p)\) is positive in rows 1 and 7, that is \(p\equiv\pm1\pmod8\).')],
        [g.R(5, 7)])

    fig, ps = F.recip_grid(g.L, col)
    g.plate(u, t('قانون التبادل التربيعي في جدول', 'Quadratic reciprocity in a table'), fig, [
        t(r'الخانة في الصف \(p\) والعمود \(q\) هي \((p|q)\): هل \(p\) مربع بالمقياس \(q\)؟', r'The cell in row \(p\), column \(q\) is \((p|q)\): is \(p\) a square mod \(q\)?'),
        t(r'قلب الرمز \((p|q)\to(q|p)\) هو الانعكاس حول القطر.', r'Flipping the symbol \((p|q)\to(q|p)\) is a reflection in the diagonal.'),
        t(r'الإشارة لا تتغير إلا إذا كان \(p\equiv q\equiv3\pmod4\).', r'The sign changes only when \(p\equiv q\equiv3\pmod4\).')],
        [g.R(5, 8)])

    from sympy import legendre_symbol
    check(legendre_symbol(30, 43) == -1 and legendre_symbol(2, 43) == -1 and legendre_symbol(3, 43) == -1 and legendre_symbol(5, 43) == -1, '(30|43)')
    steps = [(r'\((a|p)\)', 'def'),
             (t(r'اختزل: \(a\to a\bmod p\)', r'reduce: \(a\to a\bmod p\)'), 'met'),
             (t(r'حلّل \(a\) واستخدم \((ab|p)=(a|p)(b|p)\)', r'factor \(a\) and use \((ab|p)=(a|p)(b|p)\)'), 'met'),
             (t(r'\((2|p)\): انظر إلى \(p\bmod8\)', r'\((2|p)\): look at \(p\bmod8\)'), 'met'),
             (t(r'\((q|p)\): اقلب، والإشارة سالبة إذا \(p\equiv q\equiv3\pmod4\)', r'\((q|p)\): flip; minus if \(p\equiv q\equiv3\pmod4\)'), 'met'),
             (t('كرّر حتى يصبح الرمز سهلاً، ثم اضرب', 'repeat until each symbol is easy, then multiply'), 'thm')]
    ex = [r'\((30|43)\)', t('30 < 43 ✓', '30 < 43 ✓'), r'\((2|43)(3|43)(5|43)\)', r'\(43\equiv3\pmod 8\Rightarrow(2|43)=-1\)',
          r'\((3|43)=-(43|3)=-(1|3)=-1\)<br>\((5|43)=(43|5)=(3|5)=-1\)', r'\((30|43)=(-1)(-1)(-1)=-1\)']
    g.plate(u, t('حساب رمز ليجندر خطوة بخطوة', 'Computing a Legendre symbol step by step'), flow(g, steps, ex, col, sw=360, ew=360), [
        t('نصغّر البسط باستمرار: اختزال، ثم تحليل، ثم قلب.', 'Keep making the top smaller: reduce, factor, flip.'),
        t(r'في المثال \(43\equiv3\pmod4\) و \(3\equiv3\pmod4\)، فالقلب يغيّر الإشارة.', r'In the example \(43\equiv3\pmod4\) and \(3\equiv3\pmod4\), so flipping changes the sign.'),
        t(r'النتيجة \(-1\): التطابق \(x^2\equiv30\pmod{43}\) لا حل له.', r'The result is \(-1\): \(x^2\equiv30\pmod{43}\) has no solution.')],
        [g.R(5, 6), g.R(5, 8), g.RC('c08')])


# ---------------------------------------------------------------- review and exams
TYPES = [('leg', (r'هل للتطابق \(x^2\equiv a\pmod p\) حل؟', r'Is \(x^2\equiv a\pmod p\) solvable?'), ('رمز ليجندر + التبادل', 'Legendre symbol + reciprocity'), 5),
         ('root', ('جذور أولية ورتب', 'Primitive roots and orders'), (r'\(\mathrm{ord}\mid\phi(m)\) + اختبار الجذر', r'\(\mathrm{ord}\mid\phi(m)\) + the test'), 5),
         ('wil', ('باقي مضروب بمقياس أولي', 'A factorial modulo a prime'), ('ويلسون + المعكوسات', 'Wilson + inverses'), 3),
         ('crt', ('نظام تطابقات', 'A system of congruences'), ('مبرهنة الباقي الصينية', 'Chinese Remainder Theorem'), 2),
         ('perf', ('برهان عن الأعداد التامة', 'A proof about perfect numbers'), (r'\(n=2^{k-1}(2^k-1)\)', r'\(n=2^{k-1}(2^k-1)\)'), 4),
         ('phi', (r'حساب \(\phi(n)\) أو حل \(\phi(n)=k\)', r'Compute \(\phi(n)\) or solve \(\phi(n)=k\)'), ('التحليل + صيغة الضرب', 'factorization + product formula'), 4),
         ('nest', ('آخر رقمين لأسس متداخلة', 'Last digits of a tower'), ('أويلر مرتين', 'Euler twice'), 4),
         ('unit1', ('برهان قابلية قسمة أو gcd', 'A divisibility or gcd proof'), ('التطابق، فيرما، الحالات', 'congruences, Fermat, cases'), 1),
         ('dn', (r'أعداد لها \(k\) قاسماً', r'Numbers with \(k\) divisors'), (r'\(d(n)=\prod(a_i+1)\)', r'\(d(n)=\prod(a_i+1)\)'), 3)]


def review_plates(g):
    t = g.t
    d = json.loads((ROOT / 'exams' / 'answers.json').read_text(encoding='utf8'))
    exams = d['exams']
    types_seen = {q['type'] for e in exams for q in e['questions']}
    check(types_seen == {k for k, *_ in TYPES}, 'question types match the exams')
    col = UNIT[9][0]
    s = Svg(800, 660, g.L)
    n = len(TYPES)
    gap = 640 / n
    s.label(160, 10, 300, 22, t('نوع السؤال', 'Question type'), 'lb s'); s.label(560, 10, 300, 22, t('الأداة', 'The tool'), 'lb s')
    for i, (k, q, tool, u) in enumerate(TYPES):
        y = 34 + gap * (i + .5) - 6
        s.node(f'q{i}', 175, y, 330, gap - 16, t(*q), 'def', UNIT[u][0])
        s.node(f't{i}', 590, y, 300, gap - 16, t(*tool) + f'<small>{t("الوحدة", "Unit")} {u}</small>', 'thm', UNIT[u][0])
        s.edge(f'q{i}', f't{i}', UNIT[u][0])
    g.plate(9, t('أي أداة لأي سؤال؟', 'Which tool for which question?'), s.render(), [
        t('هذه أنواع الأسئلة التسعة في الاختبارات الاثني عشر في الكتاب، مرتبة من الأكثر ظهوراً.',
          'These are the nine question types in the book’s twelve exams, most frequent first.'),
        t('لون البطاقة لون الوحدة التي تتعلم فيها الأداة.', 'The card colour is the unit where the tool is taught.'),
        t('لكل نوع قالب إجابة مكتوب في فصل «قوالب الإجابة».', 'Each type has a written answer template in the “Answer Templates” chapter.')],
        [g.RC('c08'), g.RC('c10'), g.RC('c11')])

    # heat map of marks: types x exams
    s = Svg(800, 660, g.L, mirror=False)
    cols_ = [('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')] + [(f'{i}', f'{i}') for i in range(1, 9)]
    ox, oy = 250, 70; cw, ch = 44, 56
    labels = {k: t(*q) for k, q, _, _ in TYPES}
    short = {'leg': ('ليجندر', 'Legendre'), 'root': ('جذور أولية', 'Primitive roots'), 'wil': ('ويلسون', 'Wilson'), 'crt': ('الباقي الصينية', 'CRT'),
             'perf': ('أعداد تامة', 'Perfect numbers'), 'phi': (r'\(\phi(n)\)', r'\(\phi(n)\)'), 'nest': ('أسس متداخلة', 'Nested exponents'),
             'unit1': ('براهين الوحدة 1', 'Unit 1 proofs'), 'dn': (r'\(d(n)=k\)', r'\(d(n)=k\)')}
    mxm = 0; grid = {}
    for j, e in enumerate(exams):
        for q in e['questions']:
            grid[(q['type'], j)] = grid.get((q['type'], j), 0) + sum(q['marks']); mxm = max(mxm, grid[(q['type'], j)])
    s.label(ox + 2 * cw, oy - 46, 4 * cw, 26, t('نماذج محلولة', 'Solved samples'), 'lb s', mirror=False)
    s.label(ox + 8 * cw, oy - 46, 8 * cw, 26, t('اختبارات تجريبية', 'Practice exams'), 'lb s', mirror=False)
    for j, (a, b) in enumerate(cols_):
        x = ox + j * cw + (12 if j >= 4 else 0)
        s.text(x + cw / 2, oy - 16, a, 14, weight=700, fill='#1b1f24')
    for i, (k, *_r) in enumerate(TYPES):
        y = oy + i * ch
        u = _r[2]
        s.label(120, y + ch / 2, 230, ch - 6, f'<span style="color:{UNIT[u][0]};font-weight:700">{t(*short[k])}</span>', 'lb', mirror=False)
        for j in range(len(exams)):
            x = ox + j * cw + (12 if j >= 4 else 0)
            v = grid.get((k, j), 0)
            c = UNIT[u][0]
            s.rect(x + 2, y + 2, cw - 4, ch - 4, mix(c, t=1 - .25 - .75 * v / mxm) if v else '#f4f5f7', 'none', 1, 5)
            if v:
                s.text(x + cw / 2, y + ch / 2, str(v), 13, weight=700, fill='#fff' if v / mxm > .45 else '#1b1f24')
    cnt = {k: sum(1 for j in range(len(exams)) if (k, j) in grid) for k, *_ in TYPES}
    check(sum(1 for k in cnt if all((k, j) in grid for j in range(4))) == 6, 'six types in all four samples')
    s.label(400, oy + n * ch + 40, 760, 34, t('الرقم في الخانة: درجات النوع في ذلك الاختبار. الخانة الرمادية: النوع غير موجود.',
                                              'The number in a cell: the marks for that type in that exam. Grey: the type does not appear.'), 'lb s', mirror=False)
    g.plate(9, t('خريطة الاختبارات: أين يظهر كل نوع؟', 'Exam map: where does each type appear?'), s.render(), [
        t('ستة أنواع تظهر في النماذج الأربعة كلها: ليجندر، الجذور الأولية، ويلسون، الباقي الصينية، الأعداد التامة، و φ.',
          'Six types appear in all four samples: Legendre, primitive roots, Wilson, CRT, perfect numbers and φ.'),
        t(f'ليجندر والجذور الأولية في الاختبارات الاثني عشر كلها.', 'Legendre and primitive roots are in all twelve exams.'),
        t('ابدأ المراجعة بالأنواع الأكثر ظهوراً، ثم أكمل الباقي.', 'Start your review with the most frequent types, then do the rest.')],
        [g.RC('c10'), g.RC('c11')])
    check(cnt['leg'] == 12 and cnt['root'] == 12, 'leg and root in all exams')


# ---------------------------------------------------------------- cover, contents, legend
def cover(g):
    t = g.t
    art = F.times_circle()
    return (f'<section class="pg cov"><div class="art">{art}</div><div class="ct">'
            f'<div class="k2" style="margin:0 0 3mm;color:#7fd1c7;font-weight:600">{t("دليل مصاحب لكتاب", "A companion to the book")}</div>'
            f'<h1>{t("نظرية الأعداد", "Number Theory")}</h1>'
            f'<div class="k1">{t("الدليل المصوّر", "The Visual Guide")}</div>'
            f'<div class="k2">{t("الكتاب كله في خرائط ذهنية، وخرائط مفاهيم، ورسوم بيانية", "The whole book in mind maps, concept maps and diagrams")}</div>'
            f'<div class="k2" style="margin-top:2mm">{t("[دليل الطالب العربي لمقرر نظرية الأعداد]", "[A Student’s Guide to the Number Theory Course]")}</div></div>'
            f'<div class="au">{t("[اسم المؤلف]", "[Author name]")}</div></section>')


def contents(g):
    t = g.t
    groups = []
    cur = None
    for i, (u, title, _) in enumerate(g.plates):
        if u != cur:
            groups.append((u, [])); cur = u
        groups[-1][1].append((title, g.pagenos.get(i + 1, '') if g.inbook else i + 3))  # standalone: cover = 1, contents = 2
    toc = ''.join(f'<div class="g" style="--gc:{UNIT[u][0]}"><h4>{g.kicker(u)}</h4>' +
                  ''.join(f'<div class="r"><span class="t">{tt}</span><span class="p">{p}</span></div>' for tt, p in items) + '</div>'
                  for u, items in groups)

    if g.inbook:
        note = t('الأرقام بجانب العناوين أرقام صفحات هذا الكتاب. كل عدد في الرسوم محسوب ومتحقق منه برمجياً.',
                 'The numbers beside the titles are page numbers of this book. Every number in the figures is computed and checked by program.')
    else:
        note = t('أرقام الصفحات في خانة «في الكتاب» من النسخة الرقمية من الكتاب. كل عدد في الرسوم محسوب ومتحقق منه برمجياً.',
                 'The page numbers under “In the book” are those of the digital edition of the book. Every number in the figures is computed and checked by program.')

    def sw(kind, txt, c='#334155'):
        return f'<div class="sw"><div class="nd {kind}" style="--c:{c}">{txt}</div></div>'
    leg = (f'<h3>{t("مفتاح الرسوم", "Key to the diagrams")}</h3><div class="leg">'
           f'<div class="it">{sw("def", t("تعريف", "Definition"))}<span>{t("تعريف أو مفهوم", "a definition or idea")}</span></div>'
           f'<div class="it">{sw("thm", t("<b>مبرهنة</b>", "<b>Theorem</b>"))}<span>{t("مبرهنة أو قاعدة مبرهنة", "a proved theorem or rule")}</span></div>'
           f'<div class="it">{sw("met", t("طريقة", "Method"))}<span>{t("طريقة حساب", "a method of computing")}</span></div>'
           f'<div class="it">{sw("app", t("تطبيق", "Application"))}<span>{t("نوع مسألة أو تطبيق", "a type of problem")}</span></div>'
           f'<div class="it">{sw("nop", t("بلا برهان", "No proof"))}<span>{t("نتيجة يستخدمها الكتاب دون برهان", "a result the book uses without proof")}</span></div>'
           f'<div class="it"><svg width="110" height="20" viewBox="0 0 110 20"><defs><marker id="lgk" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#334155"/></marker></defs>'
           f'<line x1="4" y1="10" x2="100" y2="10" stroke="#334155" stroke-width="2.2" marker-end="url(#lgk)"/></svg><span>{t("«تُستخدم في» أو «تؤدي إلى»", "“is used in” or “leads to”")}</span></div></div>'
           f'<h3 style="margin-top:3.5mm">{t("ألوان الوحدات", "Unit colours")}</h3><div class="leg">' +
           ''.join(f'<div class="it"><span style="width:6mm;height:6mm;border-radius:1.5mm;background:{UNIT[u][0]};display:inline-block"></span>'
                   f'<span>{t("الوحدة", "Unit")} {u}: {UNIT_NAME[g.L][u]}</span></div>' for u in range(1, 6)) + '</div>'
           f'<p style="font-size:9pt;color:#5b6470;margin:3mm 0 0;line-height:1.5">'
           f'{note}</p>')
    return (f'<section class="pg" style="--u:#334155;--ub:#eef1f5"><header class="ph"><div class="tx"><div class="kick">{t("الدليل المصوّر", "The Visual Guide")}</div>'
            f'<h2>{t("محتويات الدليل ومفتاح الرسوم", "Contents and key to the diagrams")}</h2></div></header>'
            f'<div class="body"><div class="fig" style="display:block;font-size:10pt"><div class="toc2">{toc}</div></div>'
            f'<aside class="notes" style="width:92mm">{leg}</aside></div>'
            f'<footer class="pf"><span>{t("الدليل المصوّر · نظرية الأعداد", "Visual Guide · Number Theory")}</span><span>{g.footno(0, 2)}</span></footer></section>')


def document(g):
    body = ('' if g.inbook else cover(g)) + contents(g) + ''.join(h for _, _, h in g.plates)
    d = 'rtl' if g.L == 'ar' else 'ltr'
    extra = '.m{display:inline-block;direction:ltr;unicode-bidi:isolate;white-space:nowrap}'
    return (f'<!DOCTYPE html><html lang="{g.L}" dir="{d}"><head><meta charset="utf-8"><title>{g.t("الدليل المصوّر – نظرية الأعداد", "Visual Guide – Number Theory")}</title>'
            '<link rel="stylesheet" href="../../fonts/fonts.css"><link rel="stylesheet" href="../../assets/katex/katex.min.css">'
            f'<style>{CSS}{extra}</style></head><body>{render_math(body)}</body></html>')


def add_bookmarks(g, src, out):
    """one bookmark per page, grouped by unit (Chromium's own outline reverses Arabic word order)"""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import Fit
    from tex2uni import text_with_math_to_unicode as uni
    w = PdfWriter(clone_from=str(src))
    w.add_outline_item(g.t('الغلاف', 'Cover'), 0, fit=Fit.fit())
    w.add_outline_item(g.t('محتويات الدليل ومفتاح الرسوم', 'Contents and key to the diagrams'), 1, fit=Fit.fit())
    cur, parent = None, None
    for i, (u, title, _) in enumerate(g.plates):
        if u != cur:
            parent = w.add_outline_item(g.kicker(u), i + 2, fit=Fit.fit()); cur = u
        w.add_outline_item(uni(title), i + 2, parent=parent, fit=Fit.fit())
    w.add_metadata({'/Title': g.t('الدليل المصوّر – نظرية الأعداد', 'The Visual Guide – Number Theory'), '/Author': g.t('[اسم المؤلف]', '[Author name]')})
    w.page_mode = '/UseOutlines'
    w.write(str(out))


# ================================================================ the guide inside the book (scripts/build.py)
def book_groups(lang):
    """[(group, [titles])] in book order; group 0 starts with the guide's contents page. Page numbers do not change the
    layout of a plate, so dummy page numbers are enough to count the pages."""
    from collections import defaultdict
    g = Guide(lang, defaultdict(int), defaultdict(int), inbook=True, total=1, chap_pages={})
    build_plates(g)
    groups = [(0, [g.t('محتويات الدليل ومفتاح الرسوم', 'Contents and key to the diagrams')])]
    for u, title, _ in g.plates:
        if u != groups[-1][0]:
            groups.append((u, []))
        groups[-1][1].append(title)
    return groups


def guide_heading(lang, u):
    """the contents row and bookmark of one group of plates"""
    g = Guide(lang, {}, {}, inbook=True)
    return g.t('الدليل المصوّر: ', 'Visual Guide: ') + g.kicker(u)


# print edition: the margins of a turned plate (mm) and the part of the plate that is kept (inside its own padding)
PRINT_MARGIN = {'top': 16, 'bottom': 18, 'side': 20}
CROP = (12, 7, 297 - 12, 210 - 9)  # x0, y0, x1, y1 in mm, PDF coordinates (from the bottom left)
MM = 72 / 25.4


def turn_onto_portrait(src, out):
    """print edition (KDP needs one trim size): turn each landscape plate a quarter turn (its top to the left edge of the
    page) and scale it into the print margins of an A4 portrait page"""
    from pypdf import PdfReader, PdfWriter, Transformation
    from pypdf import PageObject
    r = PdfReader(str(src)); w = PdfWriter()
    x0, y0, x1, y1 = (v * MM for v in CROP)
    cw, ch = x1 - x0, y1 - y0
    PW, PH = 210 * MM, 297 * MM
    aw = PW - 2 * PRINT_MARGIN['side'] * MM
    ah = PH - (PRINT_MARGIN['top'] + PRINT_MARGIN['bottom']) * MM
    sc = min(aw / ch, ah / cw)  # after the turn, the plate's height lies across the page
    tx = (PW - sc * ch) / 2
    ty = PRINT_MARGIN['bottom'] * MM + (ah - sc * cw) / 2
    for pg in r.pages:
        pg.mediabox.lower_left = (x0, y0); pg.mediabox.upper_right = (x1, y1)
        np = PageObject.create_blank_page(width=PW, height=PH)
        t = Transformation().translate(-x0, -y0).rotate(90).translate(ch, 0).scale(sc, sc).translate(tx, ty)
        np.merge_transformed_page(pg, t, over=True)
        w.add_page(np)
    w.write(str(out))
    return sc


def render_book(pg, lang, variant, lessons, starts, pagenos, workdir, total, chap_pages, gray=None):
    """render the guide's pages for one edition of the book. lessons/starts: printed page numbers of the lessons and of
    the chapters c06..c11; pagenos: {i: printed page} for the guide's pages (0 = contents page). Returns {group: pdf}."""
    from pypdf import PdfReader, PdfWriter
    g = Guide(lang, lessons, starts, inbook=True, variant=variant, pagenos=pagenos, total=total, chap_pages=chap_pages)
    build_plates(g)
    html = document(g)
    if gray:
        html = re.sub(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b', lambda c: gray(c.group(0)), html)
    workdir = Path(workdir)
    src = ROOT / 'build' / 'guide' / f'book_{lang}_{variant}.html'
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(html, encoding='utf8')
    raw = workdir / 'guide_raw.pdf'
    pg.goto(src.as_uri()); pg.wait_for_load_state('load'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
    pg.pdf(path=str(raw), width='297mm', height='210mm', print_background=True, outline=False,
           margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
    n = len(PdfReader(str(raw)).pages)
    check(n == len(g.plates) + 1, f'one page per plate in the book ({lang} {variant}: {n})')
    if variant == 'print':
        # repair the Arabic text layer before turning: pypdf rewrites the content streams when it turns a page, and the
        # book's own repair pass (scripts/fix_text_layer.py) no longer recognizes them afterwards
        fixed = workdir / 'guide_fixed.pdf'
        fix_text_layer(str(raw), str(fixed))
        turned = workdir / 'guide_turned.pdf'
        turn_onto_portrait(fixed, turned)
        raw = turned
    r = PdfReader(str(raw))
    out, i = {}, 0
    groups = [(0, 1 + sum(1 for u, _, _ in g.plates if u == 0))] + [(u, sum(1 for v, _, _ in g.plates if v == u))
                                                                      for u in dict.fromkeys(u for u, _, _ in g.plates if u)]
    for u, k in groups:
        w = PdfWriter()
        for j in range(i, i + k):
            w.add_page(r.pages[j])
        out[u] = workdir / f'guide_{u}.pdf'
        w.write(str(out[u])); i += k
    check(i == n, 'every guide page placed')
    return out


def build(lang):
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader
    g = Guide(lang)
    build_plates(g)
    out_dir = ROOT / 'build' / 'guide'; out_dir.mkdir(parents=True, exist_ok=True)
    src = out_dir / f'guide_{lang}.html'
    src.write_text(document(g), encoding='utf8')
    tmp = out_dir / f'guide_{lang}_raw.pdf'
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page()
        pg.goto(src.as_uri()); pg.wait_for_load_state('load'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
        overflow = pg.evaluate("""() => [...document.querySelectorAll('.nd .nb, .lb, .el > span, .notes')].filter(e => {
              const n = e.classList.contains('notes') ? e : e.closest('foreignObject') ? e.parentElement : e;
              return e.scrollHeight > n.clientHeight + 2 || e.scrollWidth > n.clientWidth + 2; }).map(e => e.textContent.slice(0, 60))""")
        pg.pdf(path=str(tmp), width='297mm', height='210mm', print_background=True, outline=False, tagged=True,
               margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
        b.close()
    fixed = out_dir / f'guide_{lang}_fixed.pdf'
    fix_text_layer(str(tmp), str(fixed))
    add_bookmarks(g, fixed, OUT[lang])
    n = len(PdfReader(str(OUT[lang])).pages)
    check(n == len(g.plates) + 2, f'one page per plate ({lang}: {n})')
    return n, overflow


if __name__ == '__main__':
    for lang in (sys.argv[1:] or ['ar', 'en']):
        n, over = build(lang)
        print(f'{lang}: {n} pages -> {OUT[lang]}')
        if over:
            print('  overflowing boxes:', len(over)); [print('   ', o) for o in over[:40]]
    print(f'{len(F.CHECKS)} checks passed')
