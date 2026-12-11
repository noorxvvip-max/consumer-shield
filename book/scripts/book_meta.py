"""Book-wide settings: titles, chapter list, margins, generated pages (cover, dividers, contents, index)."""
import re, html as H, unicodedata
from cover_art import front_svg

OUTNAME = {('ar', 'digital'): 'NumberTheory_AR_digital.pdf', ('ar', 'print'): 'NumberTheory_AR_print.pdf',
           ('en', 'digital'): 'NumberTheory_EN_digital.pdf', ('en', 'print'): 'NumberTheory_EN_print.pdf'}
COVER_LABEL = 'Cover'

# top, bottom, left, right. The print edition has equal (mirror-symmetric) side margins of 20 mm, so the
# inner margin is >= 0.75 in (19.05 mm) on every page whichever side the binding is on.
MARGINS = {'digital': ('14mm', '16mm', '12mm', '12mm'), 'print': ('16mm', '18mm', '20mm', '20mm')}

LANG = {
    'ar': {
        'title': 'نظرية الأعداد', 'subtitle': '[دليل الطالب العربي لمقرر نظرية الأعداد]', 'author': '[اسم المؤلف]',
        'publisher': '[الناشر]',
        'chapters': [(1, 'c01', 'الوحدة الأولى: الأعداد الصحيحة', 1), (1, 'c02', 'الوحدة الثانية: التطابق', 1),
                     (1, 'c03', 'الوحدة الثالثة: فيرما، ويلسون، والقواسم', 1), (1, 'c04', 'الوحدة الرابعة: الأعداد التامة ودالة أويلر', 1),
                     (1, 'c05', 'الوحدة الخامسة: الجذور الأولية والرواسب التربيعية', 1), (2, 'c06', 'ملخص المراجعة النهائي', 0),
                     (2, 'c07', 'أهم الإثباتات', 0), (2, 'c08', 'قوالب الإجابة', 0), (2, 'c09', 'ورقة القوانين', 0),
                     (3, 'c10', 'نماذج اختبارات نهائية محلولة', 0), (3, 'c11', 'اختبارات تجريبية', 0)],
        'parts': {1: ('الجزء الأول', 'الوحدات الخمس', '45 درساً، مع خريطة ذهنية واختبار قصير في آخر كل درس وكل وحدة'),
                  2: ('الجزء الثاني', 'المراجعة', 'الملخص، وأهم الإثباتات، وقوالب الإجابة، وورقة القوانين'),
                  3: ('الجزء الثالث', 'الاختبارات', 'أربعة نماذج اختبارات نهائية محلولة، وثمانية اختبارات تجريبية')},
        'key': 'مفتاح الإجابات', 'ans': 'الإجابة: ',
        'bm_cover': 'الغلاف', 'bm_title': 'صفحة العنوان وحقوق النشر', 'bm_preface': 'مقدمة المؤلف',
        'bm_front': 'كيف تستخدم الكتاب والمحتويات', 'bm_glossary': 'مسرد المصطلحات (عربي–إنجليزي)',
        'bm_references': 'المراجع', 'bm_index': 'فهرس المصطلحات',
        'toc_head': ('الموضوع', 'الصفحة'),
        'cover_tag': 'شرح مبسّط · أمثلة محلولة خطوة بخطوة<br>اختبارات وتمارين مع الإجابات',
        'cover_foot': 'من القسمة وخوارزمية إقليدس إلى الجذور الأولية وقانون التبادل التربيعي',
        'index_title': 'فهرس المصطلحات', 'index_note': 'الأرقام أرقام الصفحات. الرقم الأول غالباً موضع التعريف أو أول ظهور للمصطلح.',
    },
    'en': {
        'title': 'Number Theory', 'subtitle': '[A Student’s Guide to the Number Theory Course]', 'author': '[Author name]',
        'publisher': '[Publisher]',
        'chapters': [(1, 'c01', 'Unit 1: The Integers', 1), (1, 'c02', 'Unit 2: Congruences', 1),
                     (1, 'c03', 'Unit 3: Fermat, Wilson and Divisor Functions', 1), (1, 'c04', "Unit 4: Perfect Numbers and Euler's Function", 1),
                     (1, 'c05', 'Unit 5: Primitive Roots and Quadratic Residues', 1), (2, 'c06', 'Final Review Summary', 0),
                     (2, 'c07', 'Key Proofs', 0), (2, 'c08', 'Answer Templates', 0), (2, 'c09', 'Formula Sheet', 0),
                     (3, 'c10', 'Solved Sample Final Exams', 0), (3, 'c11', 'Practice Exams', 0)],
        'parts': {1: ('Part One', 'The Five Units', '45 lessons, each unit with a mind map, and a short quiz at the end of every lesson and every unit'),
                  2: ('Part Two', 'Review', 'The summary, the key proofs, the answer templates and the formula sheet'),
                  3: ('Part Three', 'Exams', 'Four solved sample final exams and eight practice exams')},
        'key': 'Answer key', 'ans': 'Answer: ',
        'bm_cover': 'Cover', 'bm_title': 'Title and copyright', 'bm_preface': 'Preface',
        'bm_front': 'How to Use This Book and Contents', 'bm_glossary': 'Glossary (Arabic–English)',
        'bm_references': 'References', 'bm_index': 'Index',
        'toc_head': ('Topic', 'Page'),
        'cover_tag': 'Clear explanations · Step-by-step worked examples<br>Quizzes and exercises with answers',
        'cover_foot': 'From divisibility and the Euclidean algorithm to primitive roots and quadratic reciprocity',
        'index_title': 'Index', 'index_note': 'Numbers are page numbers. The first page is usually where the term is defined or first used.',
    },
}

# ---------------------------------------------------------------- cover (digital edition, front only)
COVER_CSS = """@page{size:A4;margin:0} html,body{margin:0}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;font-family:'IBM Plex Sans Arabic',sans-serif;color:#fff}
.art{position:absolute;inset:0} .art svg{width:210mm;height:297mm;display:block}
.t{position:absolute;top:30mm;left:0;right:0;text-align:center}
.t1{font-size:66pt;font-weight:700;color:#f3d48a;line-height:1.2}
.sec{font-weight:600;letter-spacing:.4em;font-size:13pt;color:#d9e6ea;margin-top:4mm}
.bar{width:46mm;height:1.2mm;background:#d8b25c;margin:8mm auto 7mm;border-radius:1mm}
.t2{font-size:16pt;color:#e9f1f3;line-height:1.9}
.sub{font-size:13pt;color:#cfe0e6;margin-top:5mm}
.au{position:absolute;bottom:30mm;left:0;right:0;text-align:center;font-size:20pt;font-weight:600;color:#f3d48a}
.b{position:absolute;bottom:14mm;left:18mm;right:18mm;text-align:center;font-size:11.5pt;color:#e3edf0}"""


def cover_body(lang, inner=False):
    L = LANG[lang]
    second = 'NUMBER THEORY' if lang == 'ar' else 'A COMPLETE STUDY GUIDE'
    return (f'<section class="pg"><div class="art">{front_svg()}</div><div class="t"><div class="t1">{L["title"]}</div>'
            f'<div class="sec">{second}</div><div class="bar"></div><div class="t2">{L["cover_tag"]}</div>'
            f'<div class="sub">{L["subtitle"]}</div></div><div class="au">{L["author"]}</div><div class="b">{L["cover_foot"]}</div></section>')


DIVIDER_CSS = """body{font-family:'IBM Plex Sans Arabic',sans-serif;margin:0}
.pg{height:250mm;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:0 10mm}
.p{font-size:20px;color:var(--mute)} .n{font-size:46px;font-weight:700;color:var(--thm);margin:6px 0 14px} .d{font-size:17px;max-width:130mm;line-height:1.9}"""


def divider_body(lang, k):
    a, b, c = LANG[lang]['parts'][k]
    return f'<main class="wrap"><section class="pg"><div class="p">{a}</div><div class="n">{b}</div><div class="d">{c}</div></section></main>'


# ---------------------------------------------------------------- contents table
LATIN = re.compile(r'(?<![\\\w])([A-Za-z0-9][A-Za-z0-9 ,.:+\-−=≡|/²ⁿ’\']*[A-Za-z0-9²ⁿ])(?![^\\(]*\\\))')


def isolate_latin(s):
    """in Arabic text, wrap every Latin run in <bdi dir="ltr"> so the bidi algorithm cannot reorder it"""
    out, pos = [], 0
    for m in re.finditer(r'\\\(.*?\\\)', s):
        out.append(_iso(s[pos:m.start()])); out.append('<bdi dir="ltr">' + m.group(0) + '</bdi>'); pos = m.end()
    out.append(_iso(s[pos:]))
    return ''.join(out)


def _iso(t):
    return re.sub(r'[A-Za-z][A-Za-z0-9 ,.+\-−=≡|/²ⁿ’\']*[A-Za-z0-9²ⁿ]|[A-Za-z]|\d+(?:[.,]\d+)?',
                  lambda m: '<bdi dir="ltr">' + m.group(0) + '</bdi>', t)


def toc_rows(lang, rows):
    out = []
    for lvl, text, page in rows:
        t = isolate_latin(text) if lang == 'ar' else text
        if lvl < 2:
            out.append(f'<tr class="toc{lvl}"><td><strong>{t}</strong></td><td><strong>{page}</strong></td></tr>')
        else:
            out.append(f'<tr class="toc2"><td>{t}</td><td>{page}</td></tr>')
    return '\n'.join(out)


# ---------------------------------------------------------------- index
INDEX_CSS = """.ixw{columns:2;column-gap:9mm;font-size:12.5px;line-height:1.55}
.ixl{break-inside:avoid;margin:0 0 3px}.ixl .o{color:var(--mute);font-size:11px}
.ixh{break-after:avoid;font-weight:700;color:var(--thm);font-size:15px;margin:10px 0 4px;border-bottom:1px solid var(--line)}
.ixn{color:var(--mute);font-size:12px;margin:0 0 8px}"""

AR_ORDER = 'ابتثجحخدذرزسشصضطظعغفقكلمنهوي'


def _ar_key(t):
    t = re.sub(r'<[^>]+>|\\\(.*?\\\)', '', t).strip()
    t = re.sub(r'^(ال)', '', t)
    t = t.translate(str.maketrans('أإآءؤئىة', 'اااايييه'))
    return [AR_ORDER.find(c) if c in AR_ORDER else 100 + ord(c) for c in t]


def _ar_letter(t):
    t = re.sub(r'<[^>]+>|\\\(.*?\\\)', '', t).strip()
    t = re.sub(r'^(ال)', '', t)
    return t[:1].translate(str.maketrans('أإآ', 'ااا'))


def index_body(lang, terms, entries):
    L = LANG[lang]
    other = 'en' if lang == 'ar' else 'ar'
    items = [t for t in terms if t['id'] in entries]
    if lang == 'ar':
        items.sort(key=lambda t: _ar_key(t['ar'])); letter = lambda t: _ar_letter(t['ar'])
    else:
        items.sort(key=lambda t: re.sub(r'[^a-z0-9 ]', '', re.sub(r'\\\(.*?\\\)', '', t['en']).lower())); letter = lambda t: re.sub(r'\\\(.*?\\\)', '', t['en']).strip()[:1].upper()
    out, cur = [], None
    for t in items:
        lt = letter(t)
        if lt != cur:
            cur = lt; out.append(f'<div class="ixh">{lt}</div>')
        pages = sorted(entries[t['id']])
        main = t[lang] if lang == 'en' else isolate_latin(t[lang])
        o = t[other] if other == 'en' else t[other]
        out.append(f'<div class="ixl">{main} <span class="o">({"<bdi dir=\"ltr\">" + o + "</bdi>" if lang == "ar" else "<bdi dir=\"rtl\" lang=\"ar\">" + o + "</bdi>"})</span>: {", ".join(map(str, pages))}</div>')
    return (f'<main class="wrap"><h2 id="ix">{L["index_title"]}</h2><p class="ixn">{L["index_note"]}</p>'
            f'<div class="ixw">{"".join(out)}</div></main>')


# ---------------------------------------------------------------- black-and-white edition
def _gray(hexcol):
    h = hexcol.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    y = round(0.2126 * r + 0.7152 * g + 0.0722 * b)
    return '#{0:02x}{0:02x}{0:02x}'.format(y)


def to_gray(text):
    """turn every colour written inside a tag (SVG figures, inline styles) into the grey of the same lightness"""
    def tag(m):
        return re.sub(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b', lambda c: _gray(c.group(0)), m.group(0))
    return re.sub(r'<[^<>]+>', tag, text)
