"""Replace the worked examples in c06/c08 that reused the old exam questions with new examples
generated (and SymPy-checked) by the exam engine."""
import os, re
from engine import q_crt, q_legendre, q_primroot_test, q_all_primroots, q_nested, Sol, m

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sec(lang, title_en, title_ar, S, stmt=None):
    lab = f'Worked example <b>{title_en}</b>' if lang == 'en' else f'مثال محلول <b>{title_ar}</b>'
    lines = S.en if lang == 'en' else S.ar
    head = f'<span class="st ml" dir="ltr">{m(stmt)}</span>' if stmt else ''
    return f'<section class="box ex"><div class="lab">{lab}</div><div class="in"><p>{head}{"".join(lines)}</p>\n</div></section>'


def leg():
    S, a = q_legendre(1453, 2 * 3 * 7 * 13, part_prime=False)
    return S


def build():
    st, Scrt, _ = q_crt([(3, 2, 8), (1, 4, 9), (2, 5, 11)])
    Sl = leg()
    S1, _ = q_primroot_test(17, 3)
    S2, _ = q_all_primroots(17, 3)
    Sr = Sol(); Sr.h('Is 3 a primitive root modulo 17? Find all the primitive roots.', 'هل 3 جذر أولي بالمقياس 17؟ أوجد كل الجذور الأولية.')
    Sr.extend(S1).extend(S2)
    Sn, _ = q_nested(11, 7, 100)
    return {
        'c08': [('Example: a CRT system', 'مثال: نظام تطابقات', Scrt, st),
                ('Example: a Legendre symbol', 'مثال: رمز ليجندر', q_legendre(1483, 2 * 5 * 7 * 11, part_prime=False)[0], r'(770|1483)'),
                ('Example: primitive roots', 'مثال: الجذور الأولية', Sr, None),
                ('Example: nested exponents', 'مثال: الأسس المتداخلة', Sn, r'11^{7^{100}}\bmod100')],
        'c06': [('Example: a Legendre symbol', 'مثال: رمز ليجندر', Sl, r'(546|1453)')],
    }


def main():
    B = build()
    pat = re.compile(r'<section class="box ex"><div class="lab">[^<]*<b>[^<]*\((?:Sample [A-D]|النموذج [أبجد])\)</b></div>.*?</section>', re.S)
    for c, items in B.items():
        for lang in ('en', 'ar'):
            p = f'{ROOT}/src/{lang}/{c}.html'
            s = open(p, encoding='utf-8').read()
            found = list(pat.finditer(s))
            assert len(found) == len(items), (c, lang, len(found))
            for mm, it in reversed(list(zip(found, items))):
                s = s[:mm.start()] + sec(lang, *it) + s[mm.end():]
            if c == 'c06':
                rep = [('(it came up in full in Sample B)', '(Sample D Q4 asks for it in full)'),
                       ('the upper half ⇒ minus the lower half (Sample B)', 'the upper half ⇒ minus the lower half'),
                       ('النصف الأعلى ← سالب النصف الأدنى (النموذج ب)', 'النصف الأعلى ← سالب النصف الأدنى')]
                for a, b in rep:
                    s = s.replace(a, b)
            open(p, 'w', encoding='utf-8').write(s)
    print('ok')


if __name__ == '__main__':
    main()
