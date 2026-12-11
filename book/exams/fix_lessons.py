"""Remove the remaining uses of the old exam questions from the lesson chapters (worked examples, quiz items,
cross-references), replacing them with new numbers checked by SymPy."""
import os, re
from sympy import isprime, totient, factorint, legendre_symbol
from engine import q_legendre, q_nested, m, Sol

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assert isprime(1033) and 32 ** 2 < 1033 < 33 ** 2 and isprime(1987) and 1987 % 4 == 3
assert factorint(52920) == {2: 3, 3: 3, 5: 1, 7: 2} and totient(52920) == 12096 == 4 * 18 * 4 * 42
assert legendre_symbol(910, 1597) == -1 and legendre_symbol(385, 1987) == -1
assert pow(7, 4, 10) == 1 and all((n ** 5 - n) % 30 == 0 for n in range(60))
for n in range(60):
    assert n ** 4 + 324 == (n * n + 18) ** 2 - (6 * n) ** 2

R = {  # file -> list of (old, new, count) ; applied to both languages unless the text is language-specific
 'c01': [('1031', '1033', 2)],
 'c02': [(r'17^{3^{50}}\bmod100', r'7^{9^{11}}\bmod100', 1), (r'10\mid3^{4n}+9', r'30\mid n^5-n', 1),
         ('the exam bonus questions (Sample B: ', 'short divisibility proofs (Sample D Bonus: ', 1),
         ('Bonus الاختبارات (النموذج ب: ', 'براهين قابلية القسمة القصيرة (النموذج د Bonus: ', 1)],
 'c03': [('(Sample A Q2: <span class="m" dir="ltr">\\(d(n)=18\\)', '(Sample B Q7: <span class="m" dir="ltr">\\(d(n)=12\\)', 1),
         ('Sample A Q2 (<span class="m" dir="ltr">\\(d(n)=18\\)', 'Sample B Q7 (<span class="m" dir="ltr">\\(d(n)=12\\)', 1),
         ('(النموذج أ Q2: <span class="m" dir="ltr">\\(d(n)=18\\)', '(النموذج ب Q7: <span class="m" dir="ltr">\\(d(n)=12\\)', 1),
         ('النموذج أ Q2 (<span class="m" dir="ltr">\\(d(n)=18\\)', 'النموذج ب Q7 (<span class="m" dir="ltr">\\(d(n)=12\\)', 1)],
 'c04': [('the Sample B Q2 question', 'Sample B Q1', 1), ('سؤال النموذج ب Q2', 'سؤال النموذج ب Q1', 1),
         ('Sample A Q5 (<span class="m" dir="ltr">\\(n\\equiv1\\pmod9\\)', 'Sample A Q5 (<span class="m" dir="ltr">\\(n\\equiv4\\pmod6\\)', 1),
         ('النموذج أ Q5 (<span class="m" dir="ltr">\\(n\\equiv1\\pmod9\\)', 'النموذج أ Q5 (<span class="m" dir="ltr">\\(n\\equiv4\\pmod6\\)', 1),
         (r'\(\phi(54936)\)', r'\(\phi(70560)\)', 1),
         ('Sample A Q7 and Sample B Bonus', 'Samples A, C and D (Q7)', None),
         ('النموذج أ Q7 و النموذج ب Bonus', 'النماذج أ و ج و د (Q7)', None),
         (r'10\mid3^{4n}+9', r'10\mid7^{4n}+9', None), (r'3^4\equiv1\pmod{10}', r'7^4\equiv1\pmod{10}', None),
         (r'3^{4n}=(3^4)', r'7^{4n}=(7^4)', None)],
 'c05': [('Sample B Q3 (proof + application, 6 marks)', 'Sample D Q4 (proof + application, 6 marks)', 1),
         ('النموذج ب Q3 (البرهان + التطبيق، 6 درجات)', 'النموذج د Q4 (البرهان + التطبيق، 6 درجات)', 1),
         (r'\((255\mid1013)\)', r'\((910\mid1597)\)', 1), ('1999', '1987', None), ('(1013, 2129)', '(1409, 1597)', 1), ('(1013، 2129)', '(1409، 1597)', 1)],
 'c06': [(r'\(1031\equiv3\pmod4\)', r'\(1987\equiv3\pmod4\)', 1),
         (r'\(\phi(54936)\)', r'\(\phi(52920)\)', 1),
         (r'\(=\phi(2^3)\phi(3^2)\phi(7)\phi(109)\)', r'\(=\phi(2^3)\phi(3^3)\phi(5)\phi(7^2)\)', 1),
         (r'\(=4\cdot6\cdot6\cdot108=15552\)', r'\(=4\cdot18\cdot4\cdot42=12096\)', 1),
         (r'n^4+64=(n^2+8)^2-(4n)^2', r'n^4+324=(n^2+18)^2-(6n)^2', 1)],
 'c08': [(r'\(54936=2^3\cdot3^2\cdot7\cdot109\)', r'\(52920=2^3\cdot3^3\cdot5\cdot7^2\)', 1),
         (r'\(\phi=4\cdot6\cdot6\cdot108=15552\)', r'\(\phi=4\cdot18\cdot4\cdot42=12096\)', 1),
         ('under it is a worked example from a sample exam or from the lessons', 'under it is a worked example', None)],
}


def we3(lang):
    """Unit 5 Lesson 8, worked example 3, regenerated for p = 1987"""
    S, _ = q_legendre(1987, 385, part_prime=False)
    q = (f'Decide whether {m(r"x^2\equiv385\pmod{1987}")} has solutions ({m("1987")} prime).' if lang == 'en'
         else f'هل للتطابق {m(r"x^2\equiv385\pmod{1987}")} حلول؟ ({m("1987")} أولي).')
    lines = S.en if lang == 'en' else S.ar
    return f'<div class="in"><p><span class="st">{q}</span></p>\n<p>{"".join(lines)}</p>\n</div></section>'


DONE = {'c01', 'c02', 'c03', 'c04'}  # applied in earlier runs (the script stopped part-way)
DONE_FILES = {('c03', 'en')}


def main():
    for c, reps in R.items():
        if c in DONE:
            continue
        for lang in ('en', 'ar'):
            if (c, lang) in DONE_FILES:
                continue
            p = f'{ROOT}/src/{lang}/{c}.html'
            s = open(p, encoding='utf-8').read()
            if c == 'c05':
                ms = [x for x in re.finditer(r'(<section class="box ex"><div class="lab">[^<]*<b>3 </b></div>)(<div class="in">.*?</section>)', s, re.S) if '1999' in x.group(2)]
                assert len(ms) == 1 or (not ms and 'x^2\\equiv385\\pmod{1987}' in s), lang
                if ms:
                    mm = ms[0]
                    s = s[:mm.start(2)] + we3(lang) + s[mm.end(2):]
            for old, new, cnt in reps:
                arabic = any('\u0600' <= ch <= '\u06ff' for ch in old)
                prose_en = (not arabic) and ('Sample' in old or 'under it' in old or old == '(1013, 2129)')
                if (arabic and lang == 'en') or (prose_en and lang == 'ar'):
                    continue
                k = s.count(old)
                if k == 0 and new in s:
                    continue  # already applied in an earlier run
                assert k >= 1 and (cnt is None or k == cnt), (c, lang, old, k)
                s = s.replace(old, new)
            open(p, 'w', encoding='utf-8').write(s)
    print('ok')


if __name__ == '__main__':
    main()
