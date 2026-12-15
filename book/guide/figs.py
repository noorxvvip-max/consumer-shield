"""Computed figures (charts, grids, circles). Every number drawn is computed here; claims typed by hand are
checked with SymPy (check)."""
import math
from sympy import isprime, gcd, divisor_count, divisor_sigma, totient, primefactors, legendre_symbol, n_order, factorint
from sympy.ntheory import primerange
from lib import Svg

CHECKS = []


def check(cond, what):
    if not cond:
        raise AssertionError('check failed: ' + what)
    CHECKS.append(what)


def mix(c1, c2='#ffffff', t=0.85):
    """t = share of c2"""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x * (1 - t) + y * t):02x}' for x, y in zip(a, b))


def tr(lang, ar, en):
    return ar if lang == 'ar' else en


INK, MUTE, GRID = '#1b1f24', '#5b6470', '#d7dce2'


# ---------------------------------------------------------------- Unit 1
def euclid_tiles(lang, a, b, col):
    """the rectangle a x b cut into squares: each step of Euclid's algorithm is one size of square"""
    s = Svg(780, 640, lang, mirror=False)
    steps, x, y = [], a, b
    while y:
        steps.append((x, y, x // y, x % y)); x, y = y, x % y
    g = x
    check(g == gcd(a, b), f'gcd({a},{b})={g}')
    sc = min(720 / a, 290 / b)
    ox, oy = (780 - a * sc) / 2, 14
    pal = [col, '#b45309', '#1d4ed8', '#be123c', '#6d28d9', '#0f766e']
    # tile
    X, Y, w, h, k = 0, 0, a, b, 0
    while w and h:
        c = pal[k % len(pal)]
        if w >= h:
            q = w // h
            for i in range(q):
                s.rect(ox + (X + i * h) * sc, oy + Y * sc, h * sc, h * sc, mix(c, t=.78), c, 1.6)
                if h * sc > 26:
                    s.text(ox + (X + i * h + h / 2) * sc, oy + (Y + h / 2) * sc, str(h), 15 if h * sc > 40 else 11, weight=700, fill=c)
            X += q * h; w -= q * h
        else:
            q = h // w
            for i in range(q):
                s.rect(ox + X * sc, oy + (Y + i * w) * sc, w * sc, w * sc, mix(c, t=.78), c, 1.6)
                if w * sc > 26:
                    s.text(ox + (X + w / 2) * sc, oy + (Y + i * w + w / 2) * sc, str(w), 15 if w * sc > 40 else 11, weight=700, fill=c)
            Y += q * w; h -= q * w
        k += 1
    s.rect(ox, oy, a * sc, b * sc, 'none', INK, 2.2)
    s.text(ox + a * sc / 2, oy + b * sc + 16, f'{a}', 14, weight=700, fill=MUTE)
    s.text(ox - 16, oy + b * sc / 2, f'{b}', 14, weight=700, fill=MUTE)
    # the steps
    y0 = oy + b * sc + 52
    s.label(200, y0 - 4, 380, 30, tr(lang, 'خطوات الخوارزمية', 'The steps'), 'lb b', mirror=False)
    for i, (p, q_, qq, r) in enumerate(steps):
        c = pal[i % len(pal)]
        s.label(200, y0 + 32 + i * 40, 380, 36, rf'<span style="color:{c}">\({p}={qq}\times{q_}+{r}\)</span>', 'lb', mirror=False)
    # back substitution (computed)
    x0, y0b = _bezout(a, b)
    check(a * x0 + b * y0b == g, 'bezout')
    s.label(590, y0 - 4, 380, 30, tr(lang, 'بالتعويض العكسي', 'Back-substitution'), 'lb b', mirror=False)
    r1 = steps[-2][3] if len(steps) > 1 else g
    lines = [rf'\(\gcd({a},{b})={g}\)', rf'\({g}={a}\cdot({x0})+{b}\cdot({y0b})\)',
             rf'\(={a * x0}{b * y0b:+d}\)']
    for i, L in enumerate(lines):
        s.label(590, y0 + 32 + i * 40, 380, 36, L, 'lb', mirror=False)
    return s.render(), steps, g, (x0, y0b)


def _bezout(a, b):
    if b == 0:
        return 1, 0
    x, y = _bezout(b, a % b)
    return y, x - (a // b) * y


def sieve(lang, col):
    s = Svg(660, 740, lang, mirror=False)
    cs = {2: '#0f766e', 3: '#b45309', 5: '#6d28d9', 7: '#be123c'}
    cell, ox, oy = 62, 20, 10
    primes = [n for n in range(1, 101) if isprime(n)]
    check(len(primes) == 25, '25 primes below 100')
    for n in range(1, 101):
        r, c = (n - 1) // 10, (n - 1) % 10
        x, y = ox + c * cell, oy + r * cell
        if n == 1:
            s.rect(x + 2, y + 2, cell - 4, cell - 4, '#f1f3f5', '#cfd4da', 1, 7); s.text(x + cell / 2, y + cell / 2, '1', 18, fill='#9aa3ad')
        elif isprime(n):
            s.rect(x + 2, y + 2, cell - 4, cell - 4, col, col, 1, 7); s.text(x + cell / 2, y + cell / 2, str(n), 20, weight=700, fill='#fff')
        else:
            p = min(primefactors(n)); c2 = cs[p]
            s.rect(x + 2, y + 2, cell - 4, cell - 4, mix(c2, t=.86), mix(c2, t=.5), 1, 7)
            s.text(x + cell / 2, y + cell / 2, str(n), 17, fill=mix(c2, INK, .35))
    # legend
    ly = oy + 10 * cell + 22
    items = [(col, tr(lang, 'عدد أولي', 'prime'), True)] + [(cs[p], tr(lang, f'أصغر عامل أولي {p}', f'smallest prime factor {p}'), False) for p in (2, 3, 5, 7)]
    for i, (c, t, solid) in enumerate(items):
        x = ox + (i % 3) * 215; y = ly + (i // 3) * 34
        s.rect(x, y - 11, 22, 22, c if solid else mix(c, t=.86), c, 1.4, 5)
        s.label(x + 120, y, 190, 30, t, 'lb s', mirror=False)
    return s.render(), primes


def venn(lang, a, b, col):
    fa, fb = factorint(a), factorint(b)
    ps = sorted(set(fa) | set(fb))
    both = []; only_a = []; only_b = []
    for p in ps:
        ea, eb = fa.get(p, 0), fb.get(p, 0)
        both += [p] * min(ea, eb); only_a += [p] * (ea - min(ea, eb)); only_b += [p] * (eb - min(ea, eb))
    g = math.prod(both); l = math.prod(both + only_a + only_b)
    check(g == gcd(a, b) and l * g == a * b, 'gcd/lcm venn')
    s = Svg(780, 640, lang, mirror=False)
    ca, cb = col, '#b45309'
    s.circle(300, 210, 175, mix(ca, t=.85), ca, 2.5, ' fill-opacity=".9"')
    s.circle(480, 210, 175, mix(cb, t=.85), cb, 2.5, ' fill-opacity=".55"')
    s.text(210, 22, str(a), 26, weight=700, fill=ca); s.text(570, 22, str(b), 26, weight=700, fill=cb)

    def put(xs, x, c):
        for i, p in enumerate(xs):
            s.text(x, 210 + (i - (len(xs) - 1) / 2) * 46, str(p), 30, weight=700, fill=c)
    put(only_a, 215, ca); put(both, 390, INK); put(only_b, 565, cb)
    s.label(390, 410, 300, 34, r'\(\gcd=' + '\\times'.join(map(str, both)) + rf'={g}\)', 'lb b', mirror=False)
    # exponent table
    oy, cw = 460, 92
    heads = ['', *[str(p) for p in ps]]
    rows = [(str(a), [fa.get(p, 0) for p in ps], ca), (str(b), [fb.get(p, 0) for p in ps], cb),
            ('min → gcd', [min(fa.get(p, 0), fb.get(p, 0)) for p in ps], INK),
            ('max → lcm', [max(fa.get(p, 0), fb.get(p, 0)) for p in ps], INK)]
    ox = (780 - cw * (len(ps) + 1.6)) / 2
    s.text(ox + cw * .8, oy, tr(lang, 'الأس', 'exponent'), 13, fill=MUTE)
    for j, p in enumerate(ps):
        s.text(ox + cw * 1.6 + j * cw + cw / 2, oy, f'p = {p}', 14, weight=700)
    for i, (lab, vals, c) in enumerate(rows):
        y = oy + 30 + i * 32
        if i == 2:
            s.line(ox, y - 16, ox + cw * (len(ps) + 1.6), y - 16, '#94a3b8', 1)
        s.text(ox + cw * .8, y, lab, 14, weight=700, fill=c)
        for j, v in enumerate(vals):
            s.text(ox + cw * 1.6 + j * cw + cw / 2, y, str(v), 15, weight=700 if i >= 2 else 400, fill=c)
    return s.render(), g, l, (both, only_a, only_b)


def dioph(lang, a, b, c, col):
    d = gcd(a, b)
    check(c % d == 0 and (c + 1) % d != 0, 'dioph solvable / unsolvable')
    x0, y0 = 2, 3
    check(a * x0 + b * y0 == c, 'particular solution')
    s = Svg(780, 640, lang, mirror=False)
    X0, X1, Y0, Y1 = -6, 13, -5, 8
    ox, oy, sc = 40, 20, 38
    px = lambda x: ox + (x - X0) * sc
    py = lambda y: oy + (Y1 - y) * sc
    for x in range(X0, X1 + 1):
        s.line(px(x), py(Y0), px(x), py(Y1), '#e5e7eb' if x else '#64748b', 1 if x else 1.6)
    for y in range(Y0, Y1 + 1):
        s.line(px(X0), py(y), px(X1), py(y), '#e5e7eb' if y else '#64748b', 1 if y else 1.6)
    for x in range(X0, X1 + 1, 2):
        s.text(px(x), py(0) + 13, str(x), 11, fill=MUTE)
    for y in range(Y0, Y1 + 1, 2):
        if y:
            s.text(px(0) - 12, py(y), str(y), 11, fill=MUTE)
    # the dashed line c+1: no integer points
    def seg(cc, stroke, dash):
        pts = []
        for x in (X0, X1):
            pts.append((px(x), py((cc - a * x) / b)))
        s.line(*pts[0], *pts[1], stroke, 2.4, f' stroke-dasharray="{dash}"' if dash else '')
    seg(c + 1, '#9aa3ad', '8 6'); seg(c, col, None)
    sols = []
    for t in range(-3, 5):
        x, y = x0 + (b // d) * t, y0 - (a // d) * t
        if X0 <= x <= X1 and Y0 <= y <= Y1:
            check(a * x + b * y == c, 'lattice point'); sols.append((t, x, y))
    for i, (t, x, y) in enumerate(sols):
        if i:
            s.arrow(px(sols[i - 1][1]) + 6, py(sols[i - 1][2]) + 4, px(x) - 6, py(y) - 3, '#b45309', 1.8, mirror=False)
        s.circle(px(x), py(y), 8 if t == 0 else 6.5, col if t else '#b45309', '#fff', 2)
        s.text(px(x) + 12, py(y) - 14, f'({x},{y})', 12.5, anchor='start', weight=700 if t == 0 else 400, fill=INK)
    s.label(560, 560, 400, 40, rf'<span style="color:{col}">\({a}x+{b}y={c}\)</span> ' + tr(lang, '(نقاط صحيحة)', '(integer points)'), 'lb b', mirror=False)
    s.label(560, 600, 400, 40, rf'<span style="color:#7b8794">\({a}x+{b}y={c + 1}\)</span> ' + tr(lang, '(لا نقاط صحيحة)', '(no integer points)'), 'lb', mirror=False)
    return s.render(), sols, d


# ---------------------------------------------------------------- Unit 2
def clock(lang, m, cls, col):
    s = Svg(780, 640, lang, mirror=False)
    cx, cy = 300, 320
    rings = [(130, 0), (200, m), (270, 2 * m)]
    s.circle(cx, cy, 285, '#fbfcfd', '#e3e6ea', 1)
    ang = lambda k: -math.pi / 2 + 2 * math.pi * k / m
    a0 = ang(cls)
    # the highlighted sector
    w = math.pi / m
    p1 = (cx + 300 * math.cos(a0 - w), cy + 300 * math.sin(a0 - w)); p2 = (cx + 300 * math.cos(a0 + w), cy + 300 * math.sin(a0 + w))
    s.path(f'M{cx},{cy} L{p1[0]:.1f},{p1[1]:.1f} A300,300 0 0 1 {p2[0]:.1f},{p2[1]:.1f} Z', 'none', 0, mix(col, t=.82))
    for r, base in rings:
        s.circle(cx, cy, r, 'none', '#d7dce2', 1, ' stroke-dasharray="3 4"')
        for k in range(m):
            n = base + k; a_ = ang(k)
            hi = k == cls
            s.text(cx + r * math.cos(a_), cy + r * math.sin(a_), str(n), 19 if hi else 15, weight=700 if hi else 400,
                   fill=col if hi else INK)
    s.circle(cx, cy, 46, col, 'none'); s.text(cx, cy - 8, f'mod {m}', 16, weight=700, fill='#fff')
    s.text(cx, cy + 14, tr(lang, 'دورة كاملة', 'one turn'), 11, fill='#fff')
    members = [cls - m, cls, cls + m, cls + 2 * m]
    for v in members:
        check((v - cls) % m == 0, 'class member')
    s.label(680, 250, 190, 40, tr(lang, f'صف العدد {cls}', f'The class of {cls}'), 'lb b', mirror=False)
    s.label(680, 290, 190, 40, rf'\({members[0]},\ {members[1]},\ {members[2]},\ {members[3]},\ \dots\)', 'lb', mirror=False)
    s.label(680, 350, 190, 40, rf'\({members[3]}-({members[0]})={members[3] - members[0]}={m}\times{(members[3] - members[0]) // m}\)', 'lb s', mirror=False)
    return s.render(), members


def cycles(lang, col):
    s = Svg(780, 640, lang, mirror=False)

    def ring(cx, cy, r, a, m, title):
        seq = []; v = a % m
        while True:
            seq.append(v)
            if v == 1:
                break
            v = v * a % m
        n = len(seq)
        check(n == n_order(a, m), f'ord {a} mod {m}')
        pts = [(cx + r * math.cos(-math.pi / 2 + 2 * math.pi * i / n), cy + r * math.sin(-math.pi / 2 + 2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
            s.arrow(x1 + dx / L * 30, y1 + dy / L * 30, x2 - dx / L * 32, y2 - dy / L * 32, col, 2.2, mirror=False)
        for i, (x, y) in enumerate(pts):
            s.circle(x, y, 26, col if seq[i] == 1 else '#fff', col, 2.4)
            s.text(x, y, str(seq[i]), 19, weight=700, fill='#fff' if seq[i] == 1 else INK)
            ox = (x - cx) / r * 48; oy = (y - cy) / r * 44
            s.label(x + ox, y + oy, 80, 26, rf'\(k={i + 1}\)', 'lb s', mirror=False)
        s.label(cx, cy, 160, 60, title, 'lb b', mirror=False)
        return seq
    a = ring(190, 230, 120, 7, 10, rf'\(7^k \bmod 10\)')
    b = ring(570, 230, 135, 2, 9, rf'\(2^k \bmod 9\)')
    e = 2026
    check(pow(7, e, 10) == a[e % 4 - 1], '7^2026 last digit')
    check(pow(2, 100, 9) == b[100 % 6 - 1], '2^100 mod 9')
    s.label(390, 470, 760, 40, rf'\(2026=4\times506+2\ \Rightarrow\ 7^{{2026}}\equiv7^2\equiv{pow(7, e, 10)}\pmod{{10}}\)', 'lb', mirror=False)
    s.label(390, 520, 760, 40, rf'\(100=6\times16+4\ \Rightarrow\ 2^{{100}}\equiv2^4\equiv{pow(2, 100, 9)}\pmod{{9}}\)', 'lb', mirror=False)
    s.label(390, 580, 760, 50, tr(lang, 'القاعدة: اقسم الأس على طول الدورة، والباقي يحدد الموضع.',
                                  'The rule: divide the exponent by the cycle length; the remainder gives the position.'), 'lb s', mirror=False)
    return s.render(), a, b


def crt_grid(lang, col):
    s = Svg(780, 640, lang, mirror=False)

    def grid(ox, oy, m1, m2, cell, hi=None, title=''):
        L = m1 * m2 // gcd(m1, m2)
        tab = {}
        for n in range(L):
            tab[(n % m1, n % m2)] = n
        for r in range(m1):
            s.text(ox - 22, oy + r * cell + cell / 2, str(r), 14, weight=700, fill=MUTE)
        for c in range(m2):
            s.text(ox + c * cell + cell / 2, oy - 16, str(c), 14, weight=700, fill=MUTE)
        for r in range(m1):
            for c in range(m2):
                x, y = ox + c * cell, oy + r * cell
                if (r, c) in tab:
                    h = tab[(r, c)] == hi
                    s.rect(x + 2, y + 2, cell - 4, cell - 4, col if h else mix(col, t=.88), col, 1.4, 7)
                    s.text(x + cell / 2, y + cell / 2, str(tab[(r, c)]), 20, weight=700, fill='#fff' if h else INK)
                else:
                    s.rect(x + 2, y + 2, cell - 4, cell - 4, '#f8f9fa', '#d7dce2', 1, 7, ' stroke-dasharray="4 3"')
                    s.text(x + cell / 2, y + cell / 2, '×', 18, fill='#b0b7c0')
        s.label(ox - 22, oy - 40, 160, 26, rf'\(x \bmod {m1}\ \downarrow\)', 'lb s', mirror=False)
        s.label(ox + m2 * cell / 2, oy - 42, 200, 26, rf'\(x \bmod {m2}\ \rightarrow\)', 'lb s', mirror=False)
        s.label(ox + m2 * cell / 2, oy + m1 * cell + 30, 520, 34, title, 'lb b', mirror=False)
        return tab
    t1 = grid(150, 70, 3, 5, 82, hi=8, title=tr(lang, 'المقياسان 3 و 5 أوليان فيما بينهما: كل خانة لها عدد واحد',
                                                  '3 and 5 are coprime: every cell has exactly one number'))
    check(len(t1) == 15 and t1[(2, 3)] == 8, 'crt 3x5')
    t2 = grid(250, 430, 2, 4, 66, title=tr(lang, 'المقياسان 2 و 4 ليسا أوليين فيما بينهما: نصف الخانات فارغة',
                                            '2 and 4 are not coprime: half of the cells are empty'))
    check(len(t2) == 4 and (0, 1) not in t2, 'crt 2x4 gaps')
    return s.render()


# ---------------------------------------------------------------- Unit 3
def fermat_heat(lang, p, col):
    s = Svg(780, 640, lang, mirror=False)
    cell, ox, oy = 70, 120, 70
    for k in range(1, p):
        s.label(ox + (k - 1) * cell + cell / 2, oy - 28, 70, 30, rf'\(k={k}\)', 'lb s', mirror=False)
    s.text(ox + (p - 1) * cell + cell / 2 + 22, oy - 28, 'ord', 14, weight=700, fill=col)
    orders = {}
    for a in range(1, p):
        y = oy + (a - 1) * cell
        s.label(ox - 50, y + cell / 2, 70, 30, rf'\(a={a}\)', 'lb', mirror=False)
        o = n_order(a, p); orders[a] = o
        for k in range(1, p):
            v = pow(a, k, p); x = ox + (k - 1) * cell
            one = v == 1
            last = k == p - 1
            s.rect(x + 2, y + 2, cell - 4, cell - 4, col if one else mix(col, t=.93 - .06 * v / p), col if last else '#d7dce2',
                   2.6 if last else 1, 7)
            s.text(x + cell / 2, y + cell / 2, str(v), 20, weight=700 if one else 400, fill='#fff' if one else INK)
        s.text(ox + (p - 1) * cell + cell / 2 + 22, y + cell / 2, str(o), 18, weight=700, fill=col)
        check(pow(a, p - 1, p) == 1 and (p - 1) % o == 0, f'fermat {a}')
    s.label(ox + (p - 1) * cell / 2, oy + (p - 1) * cell + 36, 640, 40,
            tr(lang, rf'العمود الأخير كله 1: \(a^{{{p - 1}}}\equiv1\pmod{{{p}}}\)', rf'The last column is all 1: \(a^{{{p - 1}}}\equiv1\pmod{{{p}}}\)'),
            'lb b', mirror=False)
    return s.render(), orders


def wilson(lang, p, col):
    s = Svg(780, 640, lang, mirror=False)
    cx, cy, r = 300, 300, 230
    pos = {k: (cx + r * math.cos(-math.pi / 2 + 2 * math.pi * (k - 1) / (p - 1)), cy + r * math.sin(-math.pi / 2 + 2 * math.pi * (k - 1) / (p - 1)))
           for k in range(1, p)}
    pairs = []
    for a in range(2, p - 1):
        b = pow(a, -1, p)
        if a < b:
            pairs.append((a, b))
    pal = ['#0f766e', '#1d4ed8', '#b45309', '#6d28d9', '#be123c', '#0f5f7a', '#4d7c0f']
    for i, (a, b) in enumerate(pairs):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        s.path(f'M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}', pal[i % 7], 3, extra=' opacity=".85"')
    for k, (x, y) in pos.items():
        self_inv = k in (1, p - 1)
        s.circle(x, y, 24, col if self_inv else '#fff', col, 2.4)
        s.text(x, y, str(k), 18, weight=700, fill='#fff' if self_inv else INK)
    check(all(a * b % p == 1 for a, b in pairs) and len(pairs) == (p - 3) // 2, 'wilson pairs')
    check(math.factorial(p - 1) % p == p - 1, f'wilson {p}')
    lines = [rf'\({a}\times{b}={a * b}\equiv1\)' for a, b in pairs]
    for i, L in enumerate(lines):
        s.label(650, 90 + i * 44, 230, 40, f'<span style="color:{pal[i % 7]}">{L}</span>', 'lb', mirror=False)
    s.label(650, 90 + len(lines) * 44 + 20, 260, 60,
            tr(lang, rf'\(1\) و \({p - 1}\) يعكسان نفسيهما', rf'\(1\) and \({p - 1}\) are their own inverses'), 'lb s', mirror=False)
    s.label(390, 600, 760, 44, rf'\({p - 1}!\equiv1\cdot{p - 1}\cdot\underbrace{{1\cdots1}}_{{{len(pairs)}}}\equiv-1\pmod{{{p}}}\)', 'lb', mirror=False)
    return s.render(), pairs


def divisor_grid(lang, col):
    s = Svg(780, 640, lang, mirror=False)
    n = 72; e2, e3 = 3, 2
    check(factorint(n) == {2: e2, 3: e3}, '72 = 2^3 3^2')
    cell, ox, oy = 112, 150, 80
    for i in range(e2 + 1):
        s.label(ox + i * cell + cell / 2, oy - 30, 90, 30, rf'\(2^{i}\)', 'lb b', mirror=False)
    for j in range(e3 + 1):
        s.label(ox - 44, oy + j * cell + cell / 2, 80, 30, rf'\(3^{j}\)', 'lb b', mirror=False)
    tot = 0
    for j in range(e3 + 1):
        for i in range(e2 + 1):
            v = 2 ** i * 3 ** j; tot += v
            x, y = ox + i * cell, oy + j * cell
            s.rect(x + 3, y + 3, cell - 6, cell - 6, mix(col, t=.9 - .1 * (i + j) / 5), col, 1.6, 9)
            s.text(x + cell / 2, y + cell / 2, str(v), 26, weight=700, fill=INK)
        s.text(ox + (e2 + 1) * cell + 46, oy + j * cell + cell / 2, f'Σ = {sum(2 ** i * 3 ** j for i in range(e2 + 1))}', 15, fill=MUTE)
    check(tot == divisor_sigma(n) == 195 and divisor_count(n) == 12, 'sigma(72)=195, d(72)=12')
    y = oy + (e3 + 1) * cell + 40
    s.label(390, y, 760, 40, rf'\(d(72)=(3+1)(2+1)=4\times3=12\)', 'lb', mirror=False)
    s.label(390, y + 50, 760, 40, rf'\(\sigma(72)=(1+2+4+8)(1+3+9)=15\times13=195\)', 'lb', mirror=False)
    s.label(390, y + 100, 760, 40, tr(lang, 'كل قاسم يختار أس 2 (عمود) وأس 3 (صف) بشكل مستقل.',
                                      'Every divisor picks a power of 2 (column) and a power of 3 (row) independently.'), 'lb s', mirror=False)
    return s.render()


def bar_axes(s, ox, oy, w, h, xmin, xmax, ymin, ymax, yticks, xticks, xlab, ylab):
    px = lambda x: ox + (x - xmin + .5) / (xmax - xmin + 1) * w
    py = lambda y: oy + h - (y - ymin) / (ymax - ymin) * h
    for t in yticks:
        s.line(ox, py(t), ox + w, py(t), '#e5e7eb' if t else '#64748b', 1 if t else 1.4)
        s.text(ox - 10, py(t), str(t), 12, anchor='end', fill=MUTE)
    for t in xticks:
        s.text(px(t), oy + h + 16, str(t), 12, fill=MUTE)
    s.label(ox + w / 2, oy + h + 44, 300, 26, xlab, 'lb s', mirror=False)
    s.label(ox - 10, oy - 22, 160, 26, ylab, 'lb s', mirror=False)
    return px, py


def d_bars(lang, col):
    s = Svg(780, 640, lang, mirror=False)
    N = 40
    px, py = bar_axes(s, 60, 40, 690, 470, 1, N, 0, 9, range(0, 10), [1, 5, 10, 15, 20, 25, 30, 35, 40],
                      r'\(n\)', r'\(d(n)\)')
    bw = 690 / N * .72
    for n in range(1, N + 1):
        d = int(divisor_count(n)); sq = int(math.isqrt(n)) ** 2 == n
        check((d % 2 == 1) == sq, f'd({n}) odd iff square')
        c = col if sq else ('#9aa3ad' if isprime(n) else mix(col, '#cbd5e1', .7))
        s.rect(px(n) - bw / 2, py(d), bw, py(0) - py(d), c, 'none')
        if sq:
            s.text(px(n), py(d) - 12, str(n), 12, weight=700, fill=col)
    lx = 90
    for i, (c, t) in enumerate([(col, tr(lang, 'مربع كامل: d(n) فردي', 'perfect square: d(n) odd')),
                                (mix(col, '#cbd5e1', .7), tr(lang, 'غير مربع: d(n) زوجي', 'not a square: d(n) even')),
                                ('#9aa3ad', tr(lang, 'عدد أولي: d(p) = 2', 'prime: d(p) = 2'))]):
        x = lx + i * 230
        s.rect(x, 590, 18, 18, c, 'none', 1, 3)
        s.label(x + 115, 599, 200, 26, t, 'lb s', mirror=False)
    return s.render()


# ---------------------------------------------------------------- Unit 4
def abundance(lang, col):
    s = Svg(780, 640, lang, mirror=False)
    N = 60
    vals = {n: int(divisor_sigma(n)) - 2 * n for n in range(1, N + 1)}
    lo, hi = min(vals.values()), max(vals.values())
    check(lo == -58 and hi == 48 and [n for n in vals if vals[n] == 0] == [6, 28], 'abundance range and perfect numbers')
    px, py = bar_axes(s, 60, 40, 690, 470, 1, N, -60, 50, range(-60, 51, 10), [1, 10, 20, 30, 40, 50, 60],
                      r'\(n\)', r'\(\sigma(n)-2n\)')
    bw = 690 / N * .72
    for n, v in vals.items():
        c = '#b45309' if v > 0 else ('#94a3b8' if v < 0 else col)
        y1, y2 = sorted([py(v), py(0)])
        s.rect(px(n) - bw / 2, y1, bw, max(y2 - y1, 1), c, 'none')
    for n in (6, 28):
        s.circle(px(n), py(0), 7, col, '#fff', 2)
        s.text(px(n), py(0) - 20, str(n), 14, weight=700, fill=col)
    for i, (c, t) in enumerate([('#b45309', tr(lang, 'زائد: σ(n) > 2n', 'abundant: σ(n) > 2n')),
                                (col, tr(lang, 'تام: σ(n) = 2n', 'perfect: σ(n) = 2n')),
                                ('#94a3b8', tr(lang, 'ناقص: σ(n) < 2n', 'deficient: σ(n) < 2n'))]):
        x = 90 + i * 230
        s.rect(x, 590, 18, 18, c, 'none', 1, 3)
        s.label(x + 115, 599, 200, 26, t, 'lb s', mirror=False)
    return s.render(), vals


def mersenne(lang, col):
    s = Svg(780, 640, lang, mirror=False)
    ks = [2, 3, 5, 7, 11, 13, 17, 19]
    heads = [r'\(k\)', r'\(2^k-1\)', tr(lang, 'أولي؟', 'prime?'), r'\(2^{k-1}(2^k-1)\)', tr(lang, 'آخر رقم', 'last digit')]
    xs = [70, 210, 360, 545, 715]
    for x, h in zip(xs, heads):
        s.label(x, 30, 200, 34, h, 'lb b', mirror=False)
    s.line(20, 52, 760, 52, '#94a3b8', 1.4)
    rows = []
    for i, k in enumerate(ks):
        y = 82 + i * 56
        M = 2 ** k - 1; pr = isprime(M); P = 2 ** (k - 1) * M
        if pr:
            check(divisor_sigma(P) == 2 * P, f'perfect {P}')
        rows.append((k, M, pr, P))
        s.rect(20, y - 24, 740, 48, mix(col, t=.93) if pr else '#f6f7f8', 'none', 1, 8)
        s.text(xs[0], y, str(k), 18, weight=700)
        s.text(xs[1], y, f'{M:,}' if M < 10 ** 4 else f'{M:,}', 17)
        if pr:
            s.circle(xs[2], y, 13, col, 'none'); s.text(xs[2], y, '✓', 15, weight=700, fill='#fff')
            s.text(xs[3], y, f'{P:,}', 17, weight=700, fill=col)
            s.text(xs[4], y, str(P % 10), 18, weight=700, fill=col)
        else:
            f = factorint(M); fs = ' × '.join(str(p) for p in f)
            s.text(xs[2], y, '✗', 18, weight=700, fill='#b91c1c')
            s.text(xs[3], y, f'{M} = {fs}', 15, fill='#b91c1c')
            s.text(xs[4], y, '—', 16, fill=MUTE)
    check([r[0] for r in rows if not r[2]] == [11], 'only k=11 fails below 20')
    check(all(r[3] % 10 in (6, 8) for r in rows if r[2]), 'perfect ends in 6 or 8')
    y = 82 + len(ks) * 56 + 10
    s.label(390, y, 760, 40, tr(lang, rf'\(k\) مركب ← \(2^k-1\) مركب، مثلاً \(2^4-1=15=3\times5\). العكس غير صحيح: \(k=11\).',
                                rf'\(k\) composite ⇒ \(2^k-1\) composite, e.g. \(2^4-1=15=3\times5\). The converse fails: \(k=11\).'), 'lb s', mirror=False)
    check(2 ** 11 - 1 == 23 * 89, '2047 = 23 x 89')
    return s.render(), rows


def phi_scatter(lang, col):
    s = Svg(780, 640, lang, mirror=False)
    N = 100
    ox, oy, w, h = 60, 30, 690, 500
    px = lambda x: ox + x / N * w
    py = lambda y: oy + h - y / N * h
    for t in range(0, N + 1, 10):
        s.line(ox, py(t), ox + w, py(t), '#eef0f3', 1); s.text(ox - 10, py(t), str(t), 12, anchor='end', fill=MUTE)
        s.line(px(t), oy, px(t), oy + h, '#eef0f3', 1); s.text(px(t), oy + h + 16, str(t), 12, fill=MUTE)
    s.line(px(0), py(-1), px(N), py(N - 1), mix(col, t=.5), 1.6, ' stroke-dasharray="6 5"')
    s.line(px(0), py(0), px(N), py(N / 2), mix('#b45309', t=.4), 1.6, ' stroke-dasharray="6 5"')
    for n in range(1, N + 1):
        f = int(totient(n))
        if isprime(n):
            check(f == n - 1, 'phi(p)=p-1'); c, r = col, 5
        elif n > 1 and n & (n - 1) == 0:
            check(2 * f == n, 'phi(2^k)=n/2'); c, r = '#b45309', 5
        else:
            c, r = '#94a3b8', 3.6
        s.circle(px(n), py(f), r, c, '#fff', 1)
    s.label(px(80), py(92), 200, 30, rf'<span style="color:{col}">\(\phi(p)=p-1\)</span>', 'lb b', mirror=False)
    s.label(px(88), py(36), 200, 30, rf'<span style="color:#b45309">\(\phi(2^k)=n/2\)</span>', 'lb b', mirror=False)
    s.label(ox + w / 2, oy + h + 44, 200, 26, r'\(n\)', 'lb s', mirror=False)
    s.label(ox - 6, oy - 16, 120, 26, r'\(\phi(n)\)', 'lb s', mirror=False)
    s.label(390, 612, 760, 30, tr(lang, 'الأعداد الأولية على الخط الأعلى؛ قوى 2 على خط النصف؛ لا نقطة فوق الخط الأعلى.',
                                  'Primes lie on the top line; powers of 2 on the half line; no point is above the top line.'), 'lb s', mirror=False)
    return s.render()


def gauss_sum(lang, col, n=12):
    from fractions import Fraction
    s = Svg(780, 640, lang, mirror=False)
    ds = [d for d in range(1, n + 1) if n % d == 0]
    groups = {d: [] for d in ds}
    for k in range(1, n + 1):
        f = Fraction(k, n); groups[f.denominator].append(f)
    check(all(len(groups[d]) == totient(d) for d in ds) and sum(len(v) for v in groups.values()) == n, 'gauss sum 12')
    cw = 760 / len(ds)
    for i, d in enumerate(ds):
        x = 10 + i * cw + cw / 2
        s.rect(x - cw / 2 + 6, 20, cw - 12, 470, mix(col, t=.94), mix(col, t=.6), 1.2, 10)
        s.label(x, 50, cw - 12, 30, rf'\(d={d}\)', 'lb b', mirror=False)
        for j, f in enumerate(groups[d]):
            s.label(x, 110 + j * 70, cw - 12, 60, rf'\(\dfrac{{{f.numerator}}}{{{f.denominator}}}\)', 'lb', mirror=False)
        s.label(x, 455, cw - 12, 34, rf'\(\phi({d})={int(totient(d))}\)', 'lb b', mirror=False)
    s.label(390, 530, 760, 40, rf'\(\tfrac1{{12}},\tfrac2{{12}},\dots,\tfrac{{12}}{{12}}\)' + tr(lang, ' بعد الاختزال، مجمّعة حسب المقام', ' in lowest terms, grouped by denominator'), 'lb s', mirror=False)
    s.label(390, 580, 760, 40, r'\(\phi(1)+\phi(2)+\phi(3)+\phi(4)+\phi(6)+\phi(12)=1+1+2+2+2+4=12\)', 'lb', mirror=False)
    return s.render()


# ---------------------------------------------------------------- Unit 5
def power_table(lang, p, col):
    s = Svg(780, 640, lang, mirror=False)
    cell = 52; ox, oy = 120, 56
    roots = []
    for k in range(1, p):
        s.text(ox + (k - 1) * cell + cell / 2, oy - 18, str(k), 13, weight=700, fill=MUTE)
    s.label(ox + (p - 1) * cell / 2, oy - 44, 200, 24, rf'\(k\rightarrow\)', 'lb s', mirror=False)
    s.text(ox + (p - 1) * cell + 34, oy - 18, 'ord', 13, weight=700, fill=col)
    for a in range(1, p):
        o = int(n_order(a, p)); pr = o == p - 1
        if pr:
            roots.append(a)
        y = oy + (a - 1) * cell
        s.text(ox - 26, y + cell / 2, str(a), 16, weight=700, fill=col if pr else INK)
        if pr:
            s.rect(ox - 2, y + 1, (p - 1) * cell + 4, cell - 2, 'none', col, 2.6, 9)
        for k in range(1, p):
            v = pow(a, k, p)
            x = ox + (k - 1) * cell
            s.rect(x + 3, y + 3, cell - 6, cell - 6, col if v == 1 else mix(col, t=.95), 'none', 1, 6)
            s.text(x + cell / 2, y + cell / 2, str(v), 15, weight=700 if v == 1 else 400, fill='#fff' if v == 1 else INK)
        s.text(ox + (p - 1) * cell + 34, y + cell / 2, str(o), 16, weight=700, fill=col if pr else INK)
    check(roots == [2, 6, 7, 8] and len(roots) == totient(p - 1), 'primitive roots mod 11')
    s.label(390, oy + (p - 1) * cell + 34, 760, 36,
            tr(lang, rf'الصفوف المؤطّرة جذور أولية: \(2,6,7,8\)، وعددها \(\phi(10)=4\)', rf'Framed rows are primitive roots: \(2,6,7,8\); there are \(\phi(10)=4\) of them'), 'lb b', mirror=False)
    return s.render(), roots


def star_cycles(lang, col):
    s = Svg(780, 640, lang, mirror=False)

    def ring(cx, cy, r, a, m, title):
        pts = {k: (cx + r * math.cos(-math.pi / 2 + 2 * math.pi * (k - 1) / (m - 1)), cy + r * math.sin(-math.pi / 2 + 2 * math.pi * (k - 1) / (m - 1)))
               for k in range(1, m)}
        seq = [pow(a, k, m) for k in range(1, int(n_order(a, m)) + 1)]
        for i in range(len(seq)):
            (x1, y1), (x2, y2) = pts[seq[i]], pts[seq[(i + 1) % len(seq)]]
            dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
            s.arrow(x1 + dx / L * 25, y1 + dy / L * 25, x2 - dx / L * 27, y2 - dy / L * 27, col, 2.4, mirror=False)
        for k, (x, y) in pts.items():
            on = k in seq
            s.circle(x, y, 21, col if on else '#fff', col if on else '#c7cdd4', 2.2)
            s.text(x, y, str(k), 17, weight=700, fill='#fff' if on else '#9aa3ad')
        s.label(cx, cy + r + 52, 340, 34, title, 'lb b', mirror=False)
        s.label(cx, cy + r + 90, 340, 34, r'\(' + r'\to'.join(map(str, seq)) + r'\)', 'lb s', mirror=False)
        return seq
    xa, xb = (585, 195) if lang == 'ar' else (195, 585)
    a = ring(xa, 230, 150, 3, 7, tr(lang, r'قوى \(3\) بالمقياس \(7\): تمر بالكل', r'Powers of \(3\) mod \(7\): visit all'))
    b = ring(xb, 230, 150, 2, 7, tr(lang, r'قوى \(2\) بالمقياس \(7\): ثلاثة فقط', r'Powers of \(2\) mod \(7\): only three'))
    check(len(a) == 6 and len(b) == 3, 'orders mod 7')
    return s.render()


def qr_circle(lang, p, col):
    s = Svg(780, 640, lang, mirror=False)
    cx, cy, r = 300, 290, 230
    sq = sorted({x * x % p for x in range(1, p)})
    check(sq == [1, 3, 4, 9, 10, 12] and all(legendre_symbol(a, p) == (1 if a in sq else -1) for a in range(1, p)), 'QR mod 13')
    pos = {k: (cx + r * math.cos(-math.pi / 2 + 2 * math.pi * (k - 1) / (p - 1)), cy + r * math.sin(-math.pi / 2 + 2 * math.pi * (k - 1) / (p - 1)))
           for k in range(1, p)}
    for k, (x, y) in pos.items():
        q = k in sq
        s.circle(x, y, 25, col if q else '#fff', col, 2.4)
        s.text(x, y, str(k), 18, weight=700, fill='#fff' if q else INK)
    for k in range(1, p):
        x, y = pos[k]
        lab = r'\(-1\)' if k == p - 1 else (r'\(2\)' if k == 2 else None)
        if k == p - 1 or k == 2:
            s.label(x + (x - cx) / r * 58, y + (y - cy) / r * 50, 80, 28, f'<span style="color:{col}">{lab}</span>', 'lb s', mirror=False)
    # table of squares
    ox, oy = 600, 70
    s.label(ox + 80, oy - 30, 200, 30, tr(lang, 'المربعات', 'The squares'), 'lb b', mirror=False)
    for i, x in enumerate(range(1, (p - 1) // 2 + 1)):
        y = oy + i * 44
        s.label(ox + 80, y + 10, 220, 36, rf'\((\pm{x})^2={x * x}\equiv\mathbf{{{x * x % p}}}\)', 'lb', mirror=False)
    s.label(390, 590, 760, 40, tr(lang, rf'6 رواسب (ملوّنة) و6 غير رواسب: \((-1|13)=1\) و \((2|13)=-1\)',
                                  rf'6 residues (filled) and 6 non-residues: \((-1|13)=1\), \((2|13)=-1\)'), 'lb', mirror=False)
    check(legendre_symbol(-1 % 13, 13) == 1 and legendre_symbol(2, 13) == -1, '(-1|13), (2|13)')
    return s.render()


def mod8(lang, col):
    s = Svg(780, 640, lang, mirror=False)
    ps = list(primerange(3, 110))
    heads = [r'\(p \bmod 8\)', r'\((-1|p)\)', r'\((2|p)\)', tr(lang, 'أمثلة', 'examples')]
    xs = [70, 185, 300, 560]
    for x, h in zip(xs, heads):
        s.label(x, 30, 220 if x == 560 else 120, 30, h, 'lb b', mirror=False)
    s.line(10, 52, 770, 52, '#94a3b8', 1.4)
    for i, r in enumerate([1, 3, 5, 7]):
        y = 110 + i * 112
        m1 = 1 if r % 4 == 1 else -1
        t2 = 1 if r in (1, 7) else -1
        ex = [p for p in ps if p % 8 == r]
        for p in ex:
            check(legendre_symbol(p - 1, p) == m1 and legendre_symbol(2, p) == t2, f'mod8 {p}')
        s.rect(10, y - 46, 760, 92, mix(col, t=.94) if i % 2 == 0 else '#fafbfc', 'none', 1, 8)
        s.text(xs[0], y, str(r), 24, weight=700)
        for x, v in ((xs[1], m1), (xs[2], t2)):
            s.circle(x, y, 22, col if v == 1 else '#fff', col, 2.2)
            s.text(x, y, '+1' if v == 1 else '−1', 16, weight=700, fill='#fff' if v == 1 else col)
        s.label(xs[3], y, 400, 80, '<span dir="ltr">' + ', '.join(map(str, ex)) + '</span>', 'lb', mirror=False)
    s.label(390, 560, 760, 40, tr(lang, rf'\((-1|p)=1\iff p\equiv1\pmod4\)  ·  \((2|p)=1\iff p\equiv\pm1\pmod8\)',
                                  rf'\((-1|p)=1\iff p\equiv1\pmod4\)  ·  \((2|p)=1\iff p\equiv\pm1\pmod8\)'), 'lb b', mirror=False)
    s.label(390, 605, 760, 34, tr(lang, 'الأعداد الأولية الفردية حتى 109', 'odd primes up to 109'), 'lb s', mirror=False)
    return s.render()


def recip_grid(lang, col):
    s = Svg(780, 640, lang, mirror=False)
    ps = list(primerange(3, 44))
    n = len(ps); cell = 520 / n; ox, oy = 150, 60
    for i, p in enumerate(ps):
        c3 = p % 4 == 3
        s.text(ox - 18, oy + i * cell + cell / 2, str(p), 13, weight=700, fill='#b91c1c' if c3 else INK)
        s.text(ox + i * cell + cell / 2, oy - 16, str(p), 13, weight=700, fill='#b91c1c' if c3 else INK)
    flips = 0
    for i, p in enumerate(ps):
        for j, q in enumerate(ps):
            x, y = ox + j * cell, oy + i * cell
            if p == q:
                s.rect(x + 1, y + 1, cell - 2, cell - 2, '#e5e7eb', 'none', 1, 3); continue
            v = legendre_symbol(p, q)  # row p on top, column q below
            w = legendre_symbol(q, p)
            both3 = p % 4 == 3 and q % 4 == 3
            check((v == -w) == both3, f'reciprocity {p},{q}')
            flips += both3
            s.rect(x + 1, y + 1, cell - 2, cell - 2, col if v == 1 else '#fff', col if not both3 else '#b91c1c', 2 if both3 else 1, 3)
            s.text(x + cell / 2, y + cell / 2, '+' if v == 1 else '−', 15, weight=700, fill='#fff' if v == 1 else col)
    s.label(ox - 70, oy - 40, 200, 26, r'\((p|q):\ p\downarrow,\ q\rightarrow\)', 'lb s', mirror=False)
    s.label(390, oy + n * cell + 34, 760, 40,
            tr(lang, r'الجدول متماثل حول القطر، إلا الخانات ذات الإطار الأحمر: هناك يكون \(p\equiv q\equiv3\pmod4\) فتنقلب الإشارة.',
               r'The table is symmetric about the diagonal, except in the red-framed cells: there \(p\equiv q\equiv3\pmod4\) and the sign flips.'),
            'lb s', mirror=False)
    s.label(390, oy + n * cell + 78, 760, 30, tr(lang, r'الأعداد الحمراء: الأعداد الأولية التي تحقق \(p\equiv3\pmod4\)',
                                                 r'Red labels: primes with \(p\equiv3\pmod4\)'), 'lb s', mirror=False)
    return s.render(), ps


# ---------------------------------------------------------------- cover art: the multiplication circle
def times_circle(N=180, k=2):
    s = Svg(1123, 794, 'en', mirror=False)
    s.rect(0, 0, 1123, 794, '#0f2a35')
    cx, cy, r = 830, 420, 300
    pt = lambda i: (cx + r * math.cos(2 * math.pi * i / N - math.pi / 2), cy + r * math.sin(2 * math.pi * i / N - math.pi / 2))
    s.circle(cx, cy, r, 'none', '#2b5566', 2)
    for i in range(N):
        (x1, y1), (x2, y2) = pt(i), pt(i * k % N)
        hue = ['#f3d48a', '#7fd1c7', '#9fb8ff'][i % 3]
        s.line(x1, y1, x2, y2, hue, .9, ' opacity=".55"')
    for i in range(0, N, 5):
        x, y = pt(i); s.circle(x, y, 2.2, '#f3d48a')
    return s.render()
