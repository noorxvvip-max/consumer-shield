"""Regenerate the engine-made worked examples inside the lesson chapters (after an engine change), in place.
They are found by their labels; everything else in the chapters is left untouched."""
import os, re
import fix_review as FR
from fix_lessons import we3
from engine import q_nested, m

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = FR.build()


def replace_section(s, label_re, new):
    ms = list(re.finditer(r'<section class="box ex"><div class="lab">' + label_re + r'.*?</section>', s, re.S))
    assert len(ms) == 1, (label_re, len(ms))
    return s[:ms[0].start()] + new + s[ms[0].end():]


for lang in ('en', 'ar'):
    # c08 and c06: the examples written by fix_review.py
    for c, items in B.items():
        p = f'{ROOT}/src/{lang}/{c}.html'; s = open(p, encoding='utf-8').read()
        for it in items:
            title = it[0] if lang == 'en' else it[1]
            lab = ('Worked example' if lang == 'en' else 'مثال محلول') + f' <b>{re.escape(title)}</b></div>'
            s = replace_section(s, lab, FR.sec(lang, *it))
        open(p, 'w', encoding='utf-8').write(s)
    # c05: worked example 3 of Lesson 8
    p = f'{ROOT}/src/{lang}/c05.html'; s = open(p, encoding='utf-8').read()
    ms = [x for x in re.finditer(r'(<section class="box ex"><div class="lab">[^<]*<b>3 </b></div>)(<div class="in">.*?</section>)', s, re.S)
          if '1987' in x.group(2)]
    assert len(ms) == 1
    s = s[:ms[0].start(2)] + we3(lang) + s[ms[0].end(2):]
    open(p, 'w', encoding='utf-8').write(s)
    # c04: the nested-exponent example
    p = f'{ROOT}/src/{lang}/c04.html'; s = open(p, encoding='utf-8').read()
    ms = list(re.finditer(r'(<section class="box ex"><div class="lab">[^<]*<b>[^<]*<span class="m" dir="ltr">\\\(23\^\{3\^\{70\}\}\\\)</span>\.</b></div>)(<div class="in">.*?</section>)', s, re.S))
    assert len(ms) == 1
    S, ans = q_nested(23, 3, 70)
    lines = S.en if lang == 'en' else S.ar
    tail = (f'<span class="st"><strong>The last two digits are {ans:02d}.</strong></span>' if lang == 'en'
            else f'<span class="st"><strong>آخر رقمين: <bdi dir="ltr">{ans:02d}</bdi>.</strong></span>')
    s = s[:ms[0].start(2)] + f'<div class="in"><p>{"".join(lines)}{tail}</p>\n</div></section>' + s[ms[0].end(2):]
    open(p, 'w', encoding='utf-8').write(s)
print('regenerated')
