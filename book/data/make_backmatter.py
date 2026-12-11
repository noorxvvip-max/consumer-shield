"""Build data/terms.json (index terms with their search patterns) and the glossary and references pages
src/{ar,en}/glossary.html and src/{ar,en}/references.html from data/terms_src.py."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts'))
from terms_src import TERMS
from book_meta import _ar_key

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = 'ء-ي'
# match whole Arabic words only (a one-letter prefix و ب ل ف ك is allowed), so that an index anchor never splits a word
wrap_ar = lambda p: rf'(?<![{AR}])(?:[وبلفك])?(?:{p})(?![{AR}])'

terms = [{'id': i, 'ar': ar, 'en': en, 're_en': ren or re.escape(en), 're_ar': wrap_ar(rar) if rar else None}
         for i, ar, en, ren, rar in TERMS]
json.dump(terms, open(f'{ROOT}/data/terms.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

HEAD = '''<!DOCTYPE html>
<html dir="{dir}" lang="{lang}" data-theme="light"><head><meta charset="utf-8"/><title>{title}</title>
<link rel="stylesheet" href="../../fonts/fonts.css"><link rel="stylesheet" href="../../assets/katex/katex.min.css"><link rel="stylesheet" href="../../css/style.css"><link rel="stylesheet" href="../../css/covers.css"><link rel="stylesheet" href="../../css/book.css">
</head><body>
<main class="wrap">
'''
TAIL = '</main>\n</body></html>\n'


def glossary(lang):
    if lang == 'ar':
        items = sorted(TERMS, key=lambda t: _ar_key(t[1]))
        rows = ''.join(f'<tr><td>{t[1]}</td><td class="en">{t[2]}</td></tr>\n' for t in items)
        body = ('<h2 id="gl">مسرد المصطلحات (عربي – إنجليزي)</h2>\n'
                '<p>المصطلحات الأساسية في الكتاب مرتبة ترتيباً هجائياً، مع المقابل الإنجليزي المستخدم في الصيغ الرسمية.</p>\n'
                f'<table class="gl"><thead><tr><th>المصطلح</th><th>English</th></tr></thead><tbody>\n{rows}</tbody></table>\n')
        return HEAD.format(dir='rtl', lang='ar', title='مسرد المصطلحات') + body + TAIL
    key = lambda t: re.sub(r'[^a-z0-9 ]', '', re.sub(r'\\\(.*?\\\)', '', t[2]).lower())
    items = sorted(TERMS, key=key)
    rows = ''.join(f'<tr><td>{t[2]}</td><td dir="rtl" lang="ar">{t[1]}</td></tr>\n' for t in items)
    body = ('<h2 id="gl">Glossary (English – Arabic)</h2>\n'
            '<p>The main terms of the book in alphabetical order, with the Arabic term used in the Arabic edition.</p>\n'
            f'<table class="gl"><thead><tr><th>Term</th><th dir="rtl" lang="ar">العربية</th></tr></thead><tbody>\n{rows}</tbody></table>\n')
    return HEAD.format(dir='ltr', lang='en', title='Glossary') + body + TAIL


REFS = [
    ('David M. Burton', '<i>Elementary Number Theory</i>, 7th edition, McGraw-Hill, 2011.',
     'A classic first course; close to this book in level and order.', 'مرجع كلاسيكي لمقرر أول؛ قريب من مستوى هذا الكتاب وترتيبه.'),
    ('Kenneth H. Rosen', '<i>Elementary Number Theory and Its Applications</i>, 6th edition, Pearson, 2011.',
     'Many worked examples and exercises, with applications.', 'أمثلة محلولة وتمارين كثيرة، مع تطبيقات.'),
    ('Ivan Niven, Herbert S. Zuckerman, Hugh L. Montgomery', '<i>An Introduction to the Theory of Numbers</i>, 5th edition, Wiley, 1991.',
     'A deeper text: complete proofs of quadratic reciprocity and of the existence of primitive roots, and the topics this book leaves out (Jacobi symbol, Hensel lifting, continued fractions, Pell equations, Möbius inversion).',
     'كتاب أعمق: فيه البراهين الكاملة لقانون التبادل التربيعي ولوجود الجذور الأولية، والموضوعات التي لا يغطيها هذا الكتاب (رمز جاكوبي، رفع هنزل، الكسور المستمرة، معادلة بل، انعكاس موبيوس).'),
    ('William Stein', '<i>Elementary Number Theory: Primes, Congruences, and Secrets</i>, Springer, 2009. A free version is available from the author\'s website.',
     'Free; also shows how to check computations by computer.', 'مجاني؛ ويعرض أيضاً كيف تتحقق من الحسابات بالحاسوب.'),
]


def references(lang):
    if lang == 'ar':
        lis = ''.join(f'<li><bdi dir="ltr">{a}, {b}</bdi><br/>{ar}</li>\n' for a, b, en, ar in REFS)
        body = ('<h2 id="refs">المراجع</h2>\n<p>للتوسع وللبراهين التي ذُكرت دون برهان في هذا الكتاب:</p>\n'
                f'<ol class="refs">\n{lis}</ol>\n')
        return HEAD.format(dir='rtl', lang='ar', title='المراجع') + body + TAIL
    lis = ''.join(f'<li>{a}, {b}<br/>{en}</li>\n' for a, b, en, ar in REFS)
    body = ('<h2 id="refs">References</h2>\n<p>For further reading, and for the proofs this book states without proof:</p>\n'
            f'<ol class="refs">\n{lis}</ol>\n')
    return HEAD.format(dir='ltr', lang='en', title='References') + body + TAIL


for lang in ('ar', 'en'):
    open(f'{ROOT}/src/{lang}/glossary.html', 'w', encoding='utf-8').write(glossary(lang))
    open(f'{ROOT}/src/{lang}/references.html', 'w', encoding='utf-8').write(references(lang))
print(len(terms), 'terms')
