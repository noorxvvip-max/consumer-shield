"""Unit 4 Lesson 9: replace the two worked examples that reused old exam questions."""
import os, re
from math import gcd
from engine import q_nested, m

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assert gcd(7, 10) == 1 and pow(7, 4, 10) == 1
for lang in ('en', 'ar'):
    p = f'{ROOT}/src/{lang}/c04.html'
    s = open(p, encoding='utf-8').read()
    for a, b in [(r'\(3^{4n}+9\equiv10\equiv0\)', r'\(7^{4n}+9\equiv10\equiv0\)'), (r'\(\gcd(3,10)=1\)</span>', r'\(\gcd(7,10)=1\)</span>')]:
        if a in s:
            s = s.replace(a, b, 1)
    pat = re.compile(r'(<section class="box ex"><div class="lab">[^<]*<b>)([^<]*)<span class="m" dir="ltr">\\\(17\^\{3\^\{50\}\}\\\)</span>(\.</b></div>)(<div class="in">.*?</section>)', re.S)
    mm = pat.search(s)
    if mm:
        S, ans = q_nested(23, 3, 70)
        lines = S.en if lang == 'en' else S.ar
        tail = (f'<span class="st"><strong>The last two digits are {ans:02d}.</strong></span>' if lang == 'en'
                else f'<span class="st"><strong>آخر رقمين: {ans:02d}.</strong></span>')
        s = (s[:mm.start()] + mm.group(1) + mm.group(2) + m('23^{3^{70}}') + mm.group(3)
             + f'<div class="in"><p>{"".join(lines)}{tail}</p>\n</div></section>' + s[mm.end():])
    open(p, 'w', encoding='utf-8').write(s)
    print(lang, '17^{3^{50}}' in s, '3^{4n}' in s)
