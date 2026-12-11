"""Engine for the exam chapters: bilingual question/solution builders with step-by-step working.

Every number that appears in a solution is computed here, and every final answer is checked with SymPy
(`check(...)` raises if anything disagrees), so the printed answers cannot drift from the mathematics.
"""
import re
from math import gcd, isqrt
from sympy import isprime, factorint, totient, divisor_sigma, divisor_count, legendre_symbol, primerange, n_order
from sympy.ntheory.modular import crt
from sympy.ntheory import primitive_root, is_primitive_root

CHECKS = []  # (exam, question, description, value) for the verification report


def check(cond, what):
    if not cond:
        raise AssertionError('SymPy check failed: ' + what)
    CHECKS.append(what)


# ------------------------------------------------------------------ text helpers
def m(tex):
    """inline math"""
    return f'<span class="m" dir="ltr">\\({tex}\\)</span>'


def mod(x):
    return f'\\pmod{{{x}}}' if len(str(x)) > 1 else f'\\pmod {x}'


AR_RUN = re.compile(r'([\u0600-\u06FF](?:[\u0600-\u06FF\s]*[\u0600-\u06FF])?|[؛،:])')


def bidi_ar(text):
    """Arabic text mixed with formulas typed as plain text, e.g. 'لأن 1409 ≡ 1 (mod 8)': every Latin/number run
    becomes one left-to-right isolate, so that the run is not reordered inside the right-to-left sentence"""
    out = []
    for seg in AR_RUN.split(text):
        if not seg or AR_RUN.fullmatch(seg) or not re.search(r'[0-9A-Za-z]', seg):
            out.append(seg); continue
        lead = seg[:len(seg) - len(seg.lstrip())]; trail = seg[len(seg.rstrip()):]; core = seg.strip()
        pre = post = ''
        while True:
            if core and core[-1] in '.,:;':
                core, post = core[:-1].rstrip(), core[-1] + post
            elif core.count(')') > core.count('(') and core.endswith(')'):
                core, post = core[:-1].rstrip(), ')' + post
            elif core.count('(') > core.count(')') and core.startswith('('):
                core, pre = core[1:].lstrip(), pre + '('
            else:
                break
        lab = re.match(r'(\(\d+\))\s+(.+)$', core) if not pre else None
        if lab:  # a leading item label '(3)' stays first in the right-to-left reading order
            out.append(f'{lead}<bdi dir="ltr">{lab.group(1)}</bdi> <bdi dir="ltr">{lab.group(2)}</bdi>{post}{trail}')
            continue
        out.append(f'{lead}{pre}<bdi dir="ltr">{core}</bdi>{post}{trail}')
    return ''.join(out)



def ar_text_fix(html):
    """apply bidi_ar to the plain-text parts of an Arabic line (tags and TeX are left alone)"""
    if 'bdi dir="ltr"' in html:
        return html
    toks = re.split(r'(<[^>]+>|\\\(.*?\\\))', html)
    return ''.join(t if (t.startswith('<') or t.startswith('\\(')) else bidi_ar(t) for t in toks)


WHY = re.compile(r'<span class="why">\(([^<]*)\)</span>')


def fix_ar_tail(t):
    """wrap an Arabic reason in a right-to-left isolate, with its formulas as left-to-right isolates"""
    if not re.search(r'[\u0600-\u06FF]', t):
        return t
    return WHY.sub(lambda mm: f'<span class="why"><bdi dir="rtl">({bidi_ar(mm.group(1))})</bdi></span>', t)


class Sol:
    """solution lines in both languages"""

    def __init__(self):
        self.en, self.ar = [], []

    def t(self, en, ar):  # a line of text (may contain m(...))
        self.en.append(f'<span class="st">{en}</span>'); self.ar.append(f'<span class="st">{ar_text_fix(ar)}</span>')
        return self

    def h(self, en, ar):  # a bold step heading
        return self.t(f'<strong>{en}</strong>', f'<strong>{ar}</strong>')

    def x(self, tex, arrow=False, en_tail='', ar_tail=''):  # a line of math (left to right)
        a = '<span class="ar">⇒</span>' if arrow else ''
        self.en.append(f'<span class="st ml" dir="ltr">{a}{m(tex)}{en_tail}</span>')
        self.ar.append(f'<span class="st ml" dir="ltr">{a}{m(tex)}{fix_ar_tail(ar_tail)}</span>')
        return self

    def xs(self, *texs):  # several short math items on one line
        s = ' &nbsp; '.join(m(t) for t in texs)
        self.en.append(f'<span class="st ml" dir="ltr">{s}</span>'); self.ar.append(f'<span class="st ml" dir="ltr">{s}</span>')
        return self

    def extend(self, other):
        self.en += other.en; self.ar += other.ar
        return self


def why(en, ar):
    return (f' <span class="why">({en})</span>', f' <span class="why">({ar})</span>')


# ------------------------------------------------------------------ modular helpers
def solve_linear_line(S, a, c, n):
    """turn a*x = c (mod n) into x = r, showing 'c = c + k n' so that a divides it. returns r"""
    if a % n == 1:
        S.x(f'x\\equiv{c % n}{mod(n)}')
        return c % n
    check(gcd(a, n) == 1, f'gcd({a},{n})=1')
    k = next(k for k in range(a) if (c + k * n) % a == 0)
    C = c + k * n
    r = (C // a) % n
    if k == 0:
        S.x(f'{a}x\\equiv{c}{mod(n)}')
    else:
        add = f'{n}' if k == 1 else f'{k}\\times{n}'
        S.x(f'{a}x\\equiv{c}\\equiv{c}+{add}={C}{mod(n)}')
    S.x(f'x\\equiv{C // a}' + (f'\\equiv{r}' if C // a != r else '') + mod(n), arrow=True,
        en_tail=f' <span class="why">(divide by {a}: gcd({a},{n}) = 1)</span>', ar_tail=f' <span class="why">(نقسم على {a} لأن gcd({a},{n}) = 1)</span>')
    check((a * r - c) % n == 0, f'{a}*{r} = {c} mod {n}')
    return r


def inverse_line(S, s, n, name):
    """solve s*b = 1 (mod n) and show it. returns b"""
    s %= n
    if s == 1:
        S.x(f'{name}\\equiv1', arrow=True); return 1
    if s == n - 1:
        S.x(f'{s}\\equiv-1{mod(n)}', arrow=True); S.x(f'-{name}\\equiv1', arrow=True); S.x(f'{name}\\equiv-1\\equiv{n - 1}', arrow=True)
        return n - 1
    k = next(k for k in range(s) if (1 + k * n) % s == 0)
    b = (1 + k * n) // s
    S.x(f'{s}{name}\\equiv1' + (f'\\equiv{1 + k * n}' if k else '') + mod(n), arrow=True)
    S.x(f'{name}\\equiv{b}', arrow=True)
    check((s * b) % n == 1, f'inverse of {s} mod {n} is {b}')
    return b


def divmod_tex(a, b):
    q, r = divmod(a, b)
    return f'{a}={q}\\times{b}+{r}' if r else f'{a}={q}\\times{b}'


def power_chain(S, g, exps, n):
    """show g^e mod n for every e in exps by repeated squaring and products; return dict e->value"""
    need = set(exps)
    vals = {1: g % n}
    e = 1
    top = max(need)
    lines = []
    while e * 2 <= top:
        v = vals[e] * vals[e] % n
        raw = vals[e] * vals[e]
        lines.append((2 * e, f'{g}^{{{2 * e}}}\\equiv{vals[e]}^2={raw}' + (f'\\equiv{v}' if raw != v else '')))
        vals[2 * e] = v; e *= 2
    for x in sorted(need):
        if x in vals: continue
        # binary decomposition from the largest available power
        parts, r = [], x
        for p in sorted(vals, reverse=True):
            if p <= r and bin(p).count('1') == 1:
                parts.append(p); r -= p
            if r == 0: break
        v = 1
        for p in parts: v = v * vals[p] % n
        prod_tex = '\\cdot'.join(f'{g}^{{{p}}}' for p in parts)
        valtex = '\\times'.join(str(vals[p]) for p in parts)
        raw = 1
        for p in parts: raw *= vals[p]
        lines.append((x, f'{g}^{{{x}}}={prod_tex}\\equiv{valtex}={raw}' + (f'\\equiv{v}' if raw != v else '')))
        vals[x] = v
    for _, l in sorted(lines):
        S.x(l + mod(n) if l.count('pmod') == 0 else l)
    for x in need:
        check(pow(g, x, n) == vals[x], f'{g}^{x} mod {n} = {vals[x]}')
    return vals


# ------------------------------------------------------------------ generators
def q_crt(eqs):
    """eqs: [(a, c, m), ...] meaning a x = c (mod m). returns (statement_tex_list, Sol, answer)"""
    S = Sol()
    S.h('Step 1: write each congruence as x ≡ r.', 'الخطوة 1: نكتب كل تطابق على الصورة x ≡ r.')
    rs = []
    for a, c, n in eqs:
        rs.append(solve_linear_line(S, a, c, n))
    ms = [n for _, _, n in eqs]
    S.h('Step 2: check that the moduli are pairwise coprime.', 'الخطوة 2: نتحقق أن المقاييس أولية فيما بينها مثنى مثنى.')
    S.x(',\\ '.join(f'\\gcd({ms[i]},{ms[j]})=1' for i in range(3) for j in range(i + 1, 3)))
    for i in range(3):
        for j in range(i + 1, 3):
            check(gcd(ms[i], ms[j]) == 1, f'gcd({ms[i]},{ms[j]})=1')
    M = ms[0] * ms[1] * ms[2]
    S.t('so the Chinese Remainder Theorem applies.', 'إذن تنطبق مبرهنة الباقي الصينية.')
    S.h(f'Step 3: the numbers {m("M")} and {m("M_i")}.', f'الخطوة 3: العددان {m("M")} و {m("M_i")}.')
    S.x(f'M={ms[0]}\\times{ms[1]}\\times{ms[2]}={M}')
    Ms = [M // n for n in ms]
    S.x(',\\quad '.join(f'M_{i + 1}={Ms[i]}' for i in range(3)))
    S.h(f'Step 4: the inverses {m("b_i")} with {m(r"M_ib_i\equiv1\pmod{m_i}")}.',
        f'الخطوة 4: المعكوسات {m("b_i")} بحيث {m(r"M_ib_i\equiv1\pmod{m_i}")}.')
    bs = []
    for i in range(3):
        S.x(divmod_tex(Ms[i], ms[i]))
        bs.append(inverse_line(S, Ms[i] % ms[i], ms[i], f'b_{i + 1}'))
    S.h(f'Step 5: the sum {m(r"\sum M_ib_ir_i")}.', f'الخطوة 5: المجموع {m(r"\sum M_ib_ir_i")}.')
    terms = [Ms[i] * bs[i] * rs[i] for i in range(3)]
    for i in range(3):
        S.x(f'{Ms[i]}\\times{bs[i]}\\times{rs[i]}={terms[i]}')
    tot = sum(terms)
    x0 = tot % M
    S.x(f'{"+".join(map(str, terms))}={tot}' + (f'={tot // M}\\times{M}+{x0}' if tot >= M else ''))
    S.x(f'x\\equiv{x0}{mod(M)}', arrow=True)
    S.h('Check:', 'التحقق:')
    for a, c, n in eqs:
        v = a * x0
        S.x(f'{"" if a == 1 else str(a) + chr(92) + "times"}{x0}={v}={divmod(v, n)[0]}\\times{n}+{v % n}' + '\\ \\checkmark')
        check(v % n == c % n, f'{a}*{x0} = {c} mod {n}')
    sol = crt(ms, rs)
    check(sol is not None and sol[0] == x0 and sol[1] == M, f'CRT solution {x0} mod {M}')
    stmt = ',\\ '.join(f'{"" if a == 1 else a}x\\equiv{c}{mod(n)}' for a, c, n in eqs)
    return stmt, S, (f'x ≡ {x0} (mod {M})', x0, M)


def prime_proof(S, p):
    s = isqrt(p)
    check(isprime(p), f'{p} is prime')
    S.x(f'{s}^2={s * s}<{p}<{(s + 1) ** 2}={s + 1}^2')
    S.t(f'So it is enough to try the primes up to {s}.', f'إذن يكفي أن نجرّب الأعداد الأولية حتى {s}.')
    ds = sum(map(int, str(p)))
    S.t(f'2: {p} is odd. &nbsp;3: the digit sum is {ds}, not a multiple of 3. &nbsp;5: the last digit is {p % 10}.',
        f'2: العدد {p} فردي. &nbsp;3: مجموع أرقامه {ds} ليس من مضاعفات 3. &nbsp;5: آخر رقم فيه {p % 10}.')
    items = [divmod_tex(p, q) for q in primerange(7, s + 1)]
    for i in range(0, len(items), 3):
        S.xs(*items[i:i + 3])
    S.t(f'No remainder is 0, so <strong>{p} is prime</strong>.', f'لا يوجد باقٍ يساوي 0، إذن <strong>{p} أولي</strong>.')


def _leg(S, a, p, depth=0):
    """evaluate (a|p) for prime a (or a = -1) and odd prime p, writing the steps; return value"""
    if a == 2:
        v = 1 if p % 8 in (1, 7) else -1
        S.x(f'(2|{p})={v}', en_tail=f' <span class="why">(since {p}\\equiv{p % 8}\\pmod 8)</span>'.replace('\\equiv', ' ≡ ').replace('\\pmod 8', ' (mod 8)'),
            ar_tail=f' <span class="why">(لأن {p} ≡ {p % 8} (mod 8))</span>')
        check(legendre_symbol(2, p) == v, f'(2|{p})={v}'); return v
    if a == p - 1 or a == -1:
        v = 1 if p % 4 == 1 else -1
        S.x(f'(-1|{p})={v}', en_tail=f' <span class="why">(since {p} ≡ {p % 4} (mod 4))</span>', ar_tail=f' <span class="why">(لأن {p} ≡ {p % 4} (mod 4))</span>')
        check(legendre_symbol(p - 1, p) == v, f'(-1|{p})'); return v
    if a == 1:
        return 1
    # a odd prime: reciprocity
    sign = -1 if (a % 4 == 3 and p % 4 == 3) else 1
    r = p % a
    if sign == 1:
        why_en = f'{a} ≡ 1 (mod 4)' if a % 4 == 1 else f'{p} ≡ 1 (mod 4)'
        why_ar = f'لأن {a} ≡ 1 (mod 4)' if a % 4 == 1 else f'لأن {p} ≡ 1 (mod 4)'
        S.x(f'({a}|{p})=({p}|{a})=({r}|{a})', en_tail=f' <span class="why">(reciprocity: {why_en}; {p} = {p // a}×{a} + {r})</span>',
            ar_tail=f' <span class="why">(التبادل: {why_ar}؛ {p} = {p // a}×{a} + {r})</span>')
    else:
        S.x(f'({a}|{p})=-({p}|{a})=-({r}|{a})', en_tail=f' <span class="why">(reciprocity with a minus sign: {a} ≡ {p} ≡ 3 (mod 4); {p} = {p // a}×{a} + {r})</span>',
            ar_tail=f' <span class="why">(التبادل بإشارة سالبة: {a} ≡ {p} ≡ 3 (mod 4)؛ {p} = {p // a}×{a} + {r})</span>')
    v = sign * _leg_small(S, r, a)
    check(legendre_symbol(a, p) == v, f'({a}|{p})={v}')
    return v


def _leg_small(S, r, q):
    """(r|q) for 1 <= r < q, q odd prime"""
    if r == 1:
        return 1
    if r == 2:
        return _leg(S, 2, q)
    if r == q - 1:
        S.x(f'({r}|{q})=(-1|{q})')
        return _leg(S, -1, q)
    if isqrt(r) ** 2 == r:
        S.x(f'({r}|{q})=1', en_tail=f' <span class="why">({r} is a square)</span>', ar_tail=f' <span class="why">({r} مربع كامل)</span>')
        return 1
    f = factorint(r)
    odd = [pr for pr, e in f.items() if e % 2]
    if len(f) > 1 or any(e > 1 for e in f.values()):
        fac = '\\cdot'.join(f'{pr}^{{{e}}}' if e > 1 else str(pr) for pr, e in sorted(f.items()))
        S.x(f'({r}|{q})=' + ''.join(f'({pr}|{q})' for pr in odd), en_tail=f' <span class="why">({r} = {fac.replace(chr(92) + "cdot", "·").replace("^{", "^").replace("}", "")}; squares drop out)</span>' if any(e > 1 for e in f.values()) else f' <span class="why">({r} = {"×".join(map(str, sorted(f)))})</span>',
            ar_tail=f' <span class="why">({r} = {"×".join(f"{pr}^{e}" if e > 1 else str(pr) for pr, e in sorted(f.items()))}' + ('؛ المربعات تساوي 1' if any(e > 1 for e in f.values()) else '') + ')</span>')
    v = 1
    for pr in odd:
        v *= _leg(S, pr, q)
    check(legendre_symbol(r, q) == v, f'({r}|{q})={v}')
    return v


def q_legendre(p, a, part_prime=True):
    """(1) prove p prime (2) evaluate (a|p) (3) solvability of x^2 = a (mod p)"""
    S = Sol()
    if part_prime:
        S.h(f'(1) {p} is prime.', f'(1) العدد {p} أولي.')
        prime_proof(S, p)
    S.h(f'({2 if part_prime else 1}) The value of ({a}|{p}).', f'({2 if part_prime else 1}) قيمة ({a}|{p}).')
    f = factorint(a)
    check(all(e == 1 for e in f.values()), f'{a} squarefree')
    ps = sorted(f)
    S.x(f'{a}=' + '\\times'.join(map(str, ps)), arrow=False)
    S.x(f'({a}|{p})=' + ''.join(f'({q}|{p})' for q in ps), en_tail=' <span class="why">(the symbol is multiplicative)</span>', ar_tail=' <span class="why">(الرمز ضربي)</span>')
    S.x(f'{p}={p // 4}\\times4+{p % 4}\\equiv{p % 4}\\pmod 4,\\qquad {p}={p // 8}\\times8+{p % 8}\\equiv{p % 8}\\pmod 8')
    vals = []
    for q in ps:
        vals.append(_leg(S, q, p))
    v = 1
    for x in vals: v *= x
    S.x(f'({a}|{p})=' + ''.join(f'({x})' for x in vals) + f'=\\mathbf{{{v}}}')
    check(legendre_symbol(a, p) == v, f'({a}|{p})={v}')
    k = 3 if part_prime else 2
    if v == 1:
        S.h(f'({k}) ({a}|{p}) = 1 and {p} ∤ {a}, so {a} is a quadratic residue: <u>the congruence has a solution</u>.',
            f'({k}) ({a}|{p}) = 1 و {p} ∤ {a}، إذن {a} راسب تربيعي: <u>التطابق له حل</u>.')
    else:
        S.h(f'({k}) ({a}|{p}) = −1, so {a} is not a quadratic residue: <u>the congruence has no solution</u>.',
            f'({k}) ({a}|{p}) = −1، إذن {a} ليس راسباً تربيعياً: <u>التطابق ليس له حل</u>.')
    return S, (f'({a}|{p}) = {v}; ' + ('solvable' if v == 1 else 'not solvable'), v)


def q_primroot_test(n, g):
    """show g is a primitive root mod n with the test"""
    S = Sol()
    ph = int(totient(n))
    qs = sorted(factorint(ph))
    fac = '\\times'.join(f'{q}^{{{e}}}' if e > 1 else str(q) for q, e in sorted(factorint(ph).items()))
    S.x(f'\\gcd({g},{n})=1,\\qquad\\phi({n})={ph}' + (f'={fac}' if fac != str(ph) else ''))
    S.t('By the primitive-root test it is enough to check ' + ', '.join(m(f'{g}^{{{ph}/{q}}}={g}^{{{ph // q}}}') for q in qs) + '.',
        'حسب اختبار الجذر الأولي يكفي أن نفحص ' + ' و '.join(m(f'{g}^{{{ph}/{q}}}={g}^{{{ph // q}}}') for q in qs) + '.')
    vals = power_chain(S, g, [ph // q for q in qs], n)
    S.t('None of them is ≡ 1, so ' + m(f'\\mathrm{{ord}}_{{{n}}}({g})={ph}') + f': <strong>{g} is a primitive root modulo {n}</strong>.',
        'لا يساوي أيٌّ منها 1، إذن ' + m(f'\\mathrm{{ord}}_{{{n}}}({g})={ph}') + f': <strong>{g} جذر أولي بالمقياس {n}</strong>.')
    for q in qs:
        check(vals[ph // q] != 1, f'{g}^{ph // q} != 1 mod {n}')
    check(is_primitive_root(g, n), f'{g} primitive root mod {n}')
    return S, ph


def q_all_primroots(n, g):
    S = Sol()
    ph = int(totient(n))
    ks = [k for k in range(1, ph) if gcd(k, ph) == 1]
    S.t(m(f'{g}^k') + ' is a primitive root exactly when ' + m(f'\\gcd(k,{ph})=1') + ':',
        m(f'{g}^k') + ' جذر أولي إذا وفقط إذا ' + m(f'\\gcd(k,{ph})=1') + ':')
    S.x('k=' + ',\\,'.join(map(str, ks)))
    # walk through the k's, multiplying by g^gap
    g2 = pow(g, 2, n)
    prev = None
    vals = []
    for k in ks:
        v = pow(g, k, n)
        if prev is None:
            S.x(f'{g}^{{{k}}}\\equiv{v}')
        else:
            gap = k - prev[0]
            gv = pow(g, gap, n)
            raw = prev[1] * gv
            S.x(f'{g}^{{{k}}}={g}^{{{prev[0]}}}\\cdot{g}^{{{gap}}}\\equiv{prev[1]}\\times{gv}={raw}' + (f'\\equiv{v}' if raw != v else ''))
        prev = (k, v); vals.append(v)
    roots = sorted(vals)
    S.t(f'<strong>The primitive roots modulo {n}:</strong> ' + m(',\\ '.join(map(str, roots))) + f' (there are φ({ph}) = {len(roots)} of them ✓).',
        f'<strong>الجذور الأولية بالمقياس {n}:</strong> ' + m(',\\ '.join(map(str, roots))) + f' (عددها φ({ph}) = {len(roots)} ✓).')
    true = sorted(a for a in range(1, n) if gcd(a, n) == 1 and n_order(a, n) == ph)
    check(true == roots, f'primitive roots mod {n} = {roots}')
    check(len(roots) == int(totient(ph)), 'count of primitive roots')
    # helper line for the g^gap values used
    return S, roots


def q_nested(a, b, c, N=100):
    """a^(b^c) mod N"""
    S = Sol()
    ph = int(totient(N))
    check(gcd(a, N) == 1, f'gcd({a},{N})=1')
    S.h('Step 1 (Euler):', 'الخطوة 1 (أويلر):')
    S.x(f'\\gcd({a},{N})=1,\\quad\\phi({N})={ph}', arrow=False)
    S.x(f'{a}^{{{ph}}}\\equiv1{mod(N)}', arrow=True, en_tail=' ...(1)', ar_tail=' ...(1)')
    S.h(f'Step 2 (the exponent modulo {ph}):', f'الخطوة 2 (الأس بالمقياس {ph}):')
    check(gcd(b, ph) == 1, f'gcd({b},{ph})=1')
    t = n_order(b, ph)
    # show b^t = 1 mod ph by a short chain
    vals = power_chain(S, b, [t], ph) if t > 1 else {1: b % ph}
    S.x(f'{b}^{{{t}}}\\equiv1{mod(ph)}', arrow=True)
    q, r = divmod(c, t)
    e = pow(b, c, ph)
    S.x(divmod_tex(c, t), arrow=False)
    if r:
        S.x(f'{b}^{{{c}}}=({b}^{{{t}}})^{{{q}}}\\cdot{b}^{{{r}}}\\equiv{b}^{{{r}}}' + (f'\\equiv{e}' if b ** r != e else '') + mod(ph), arrow=True)
    else:
        S.x(f'{b}^{{{c}}}=({b}^{{{t}}})^{{{q}}}\\equiv1{mod(ph)}', arrow=True)
    S.x(f'{b}^{{{c}}}={ph}k+{e}', arrow=True, en_tail=' ...(2)', ar_tail=' ...(2)')
    S.h('Step 3: from (1) and (2)', 'الخطوة 3: من (1) و (2)')
    S.x(f'{a}^{{{b}^{{{c}}}}}=\\left({a}^{{{ph}}}\\right)^k\\cdot{a}^{{{e}}}\\equiv{a}^{{{e}}}{mod(N)}')
    S.h(f'Step 4: compute {m(f"{a}^{{{e}}}")} modulo {N}.', f'الخطوة 4: نحسب {m(f"{a}^{{{e}}}")} بالمقياس {N}.')
    if e == 0:
        ans = 1
    elif e == 1:
        ans = a % N
        S.x(f'{a}^1\\equiv{ans}')
    else:
        v = power_chain(S, a, [e], N); ans = v[e]
    true = pow(a, pow(b, c), N) if c < 60 else pow(a, pow(b, c, ph) + ph, N)
    check(ans == true, f'{a}^({b}^{c}) mod {N} = {ans}')
    return S, ans


def q_phi_value(N):
    S = Sol()
    f = factorint(N)
    fac = '\\cdot'.join(f'{p}^{{{e}}}' if e > 1 else str(p) for p, e in sorted(f.items()))
    S.x(f'{N}={fac}')
    parts = '\\,'.join(f'\\phi({p}^{{{e}}})' if e > 1 else f'\\phi({p})' for p, e in sorted(f.items()))
    S.x(f'\\phi({N})={parts}', en_tail=' <span class="why">(φ is multiplicative)</span>', ar_tail=' <span class="why">(φ ضربية)</span>')
    vals = [p ** e - p ** (e - 1) for p, e in sorted(f.items())]
    S.x('=' + '\\,'.join(f'({p ** e}-{p ** (e - 1)})' if e > 1 else f'({p}-1)' for p, e in sorted(f.items())))
    v = 1
    for x in vals: v *= x
    S.x('=' + '\\times'.join(map(str, vals)) + f'=\\mathbf{{{v}}}')
    check(int(totient(N)) == v, f'phi({N})={v}')
    return S, v, fac


def shapes(k):
    """ordered factorizations of k into factors > 1, non-increasing"""
    out = []
    def rec(rem, mx, cur):
        if rem == 1:
            out.append(cur[:]); return
        for d in range(min(rem, mx), 1, -1):
            if rem % d == 0:
                cur.append(d); rec(rem // d, d, cur); cur.pop()
    rec(k, k, [])
    return out


def smallest_with_shape(sh):
    ps = list(primerange(2, 40))
    n = 1
    for p, f in zip(ps, sh):
        n *= p ** (f - 1)
    return n
