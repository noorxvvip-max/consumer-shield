"""The twelve exams of Part Three (4 solved sample finals + 8 practice exams), written for this edition.

Each question: statement (English, shown in both editions as in the rest of the book), marks, a full
solution in English and Arabic, a final answer for the answer manifest, and SymPy checks.
Computational questions are solved by the engine; proofs are written out, and each proof ends with a
numerical spot check that is computed and asserted here.
"""
import re
from math import factorial, gcd
from sympy import isprime, totient, divisor_sigma, divisor_count, divisors, factorint, n_order, primerange
from engine import (Sol, m, check, q_crt, q_legendre, q_primroot_test, q_all_primroots, q_nested, q_phi_value,
                    shapes, smallest_with_shape, prime_proof, power_chain)

TEX = re.compile(r'\\\((.*?)\\\)', re.S)


def mt(s):
    """wrap \\( .. \\) in the math span"""
    return TEX.sub(lambda x: m(x.group(1)), s)


def proof(en, ar):
    """a proof given as two lists of paragraphs"""
    S = Sol()
    for e, a in zip(en, ar):
        S.t(mt(e), mt(a))
    assert len(en) == len(ar)
    return S


def Q(tag, marks, stmt, S, answer, title=None):
    return {'tag': tag, 'marks': marks, 'q': mt(stmt), 'S': S, 'answer': answer}


def join(*sols):
    S = Sol()
    for x in sols: S.extend(x)
    return S


def part(label_en, label_ar, S):
    H = Sol(); H.h(label_en, label_ar); return H.extend(S)


# ---------------------------------------------------------------- reusable proof blocks
def euclid_perfect(k_deduce):
    q = 2 ** k_deduce - 1
    check(isprime(q), f'2^{k_deduce}-1 prime')
    n = 2 ** (k_deduce - 1) * q
    check(int(divisor_sigma(n)) == 2 * n, f'{n} perfect')
    en = [r"(a) Put \(q=2^k-1\) (a prime) and \(n=2^{k-1}q\).",
          r"The divisors of \(2^{k-1}\) are \(1,2,\dots,2^{k-1}\), so \(\sigma(2^{k-1})=1+2+\dots+2^{k-1}=2^k-1=q\) (a geometric sum).",
          r"\(q\) is prime, so its divisors are \(1\) and \(q\): \(\sigma(q)=q+1=2^k\).",
          r"\(q\) is odd, so \(\gcd(2^{k-1},q)=1\); \(\sigma\) is multiplicative, hence \(\sigma(n)=\sigma(2^{k-1})\,\sigma(q)=q\cdot2^k=2\cdot2^{k-1}q=2n\).",
          r"So \(n\) is perfect. \(\blacksquare\)",
          rf"(b) Take \(k={k_deduce}\): \(2^{{{k_deduce}}}-1={q}\) is prime (given), so by (a) \(2^{{{k_deduce - 1}}}\cdot{q}={n}\) is perfect."]
    ar = [r"(a) نضع \(q=2^k-1\) (عدد أولي) و \(n=2^{k-1}q\).",
          r"قواسم \(2^{k-1}\) هي \(1,2,\dots,2^{k-1}\)، إذن \(\sigma(2^{k-1})=1+2+\dots+2^{k-1}=2^k-1=q\) (متتالية هندسية).",
          r"\(q\) أولي، فقاسماه \(1\) و \(q\): \(\sigma(q)=q+1=2^k\).",
          r"\(q\) فردي، إذن \(\gcd(2^{k-1},q)=1\)؛ و \(\sigma\) ضربية، إذن \(\sigma(n)=\sigma(2^{k-1})\,\sigma(q)=q\cdot2^k=2\cdot2^{k-1}q=2n\).",
          r"إذن \(n\) عدد تام. \(\blacksquare\)",
          rf"(b) نأخذ \(k={k_deduce}\): العدد \(2^{{{k_deduce}}}-1={q}\) أولي (معطى)، إذن حسب (a) العدد \(2^{{{k_deduce - 1}}}\cdot{q}={n}\) تام."]
    return proof(en, ar), n


def mod6_perfect():
    for p in (3, 5, 7, 13):
        n = 2 ** (p - 1) * (2 ** p - 1)
        check(n % 6 == 4, f'{n} = 4 mod 6')
    en = [r"By the Euclid–Euler theorem, an even perfect number is \(n=2^{p-1}(2^p-1)\) with \(2^p-1\) prime, and then \(p\) is prime.",
          r"\(n>6\) means \(p\ne2\), so \(p\) is odd and \(p-1\) is even.",
          r"Modulo 3: \(2\equiv-1\), so \(2^{p-1}\equiv(-1)^{p-1}=1\) and \(2^p-1\equiv(-1)^p-1=-2\equiv1\pmod 3\). Hence \(n\equiv1\cdot1=1\pmod 3\).",
          r"Also \(n\) is even: \(n\equiv0\pmod 2\).",
          r"The numbers \(0\le r<6\) with \(r\equiv0\pmod 2\) and \(r\equiv1\pmod 3\): only \(r=4\). Since \(\gcd(2,3)=1\), \(n\equiv4\pmod 6\). \(\blacksquare\)",
          r"Check: \(28=4\times6+4\), \(496=82\times6+4\), \(8128=1354\times6+4\) ✓"]
    ar = [r"حسب مبرهنة إقليدس–أويلر، العدد التام الزوجي هو \(n=2^{p-1}(2^p-1)\) حيث \(2^p-1\) أولي، وعندها \(p\) أولي.",
          r"\(n>6\) يعني \(p\ne2\)، إذن \(p\) فردي و \(p-1\) زوجي.",
          r"بالمقياس 3: \(2\equiv-1\)، إذن \(2^{p-1}\equiv(-1)^{p-1}=1\) و \(2^p-1\equiv(-1)^p-1=-2\equiv1\pmod 3\). إذن \(n\equiv1\cdot1=1\pmod 3\).",
          r"و \(n\) زوجي: \(n\equiv0\pmod 2\).",
          r"العدد الوحيد \(0\le r<6\) الذي يحقق \(r\equiv0\pmod 2\) و \(r\equiv1\pmod 3\) هو \(r=4\). وبما أن \(\gcd(2,3)=1\) فإن \(n\equiv4\pmod 6\). \(\blacksquare\)",
          r"تحقق: \(28=4\times6+4\)، \(496=82\times6+4\)، \(8128=1354\times6+4\) ✓"]
    return proof(en, ar)


# ---------------------------------------------------------------- the exams
def exams():
    E = []

    # ============================== Sample Final Exam A
    qs = []
    S, ans = q_legendre(1409, 2 * 3 * 5 * 11)
    qs.append(Q('leg', [2, 4, 1], r"Let \(p=1409\). (a) Prove that \(p\) is prime. (b) Compute the Legendre symbol \((330|1409)\). (c) Decide whether the congruence \(x^2\equiv330\pmod{1409}\) is solvable; you need not solve it.", S, ans[0]))
    # Wilson numeric
    check(factorial(97) % 101 == 17, '97! mod 101 = 17')
    S = proof([r"101 is prime, so Wilson's theorem gives \(100!\equiv-1\pmod{101}\).",
               r"Write \(100!=100\cdot99\cdot98\cdot97!\) and use \(101-k\equiv-k\): \(100\equiv-1,\ 99\equiv-2,\ 98\equiv-3\).",
               r"So \(100!\equiv(-1)(-2)(-3)\,97!=-6\cdot97!\pmod{101}\), hence \(-6\cdot97!\equiv-1\), i.e. \(6\cdot97!\equiv1\pmod{101}\).",
               r"The inverse of 6 modulo 101: \(6\times17=102=101+1\), so \(6^{-1}\equiv17\).",
               r"Therefore \(97!\equiv17\pmod{101}\): <strong>the remainder is 17</strong>."],
              [r"101 أولي، إذن مبرهنة ويلسون تعطي \(100!\equiv-1\pmod{101}\).",
               r"نكتب \(100!=100\cdot99\cdot98\cdot97!\) ونستخدم \(101-k\equiv-k\): \(100\equiv-1,\ 99\equiv-2,\ 98\equiv-3\).",
               r"إذن \(100!\equiv(-1)(-2)(-3)\,97!=-6\cdot97!\pmod{101}\)، ومنه \(-6\cdot97!\equiv-1\)، أي \(6\cdot97!\equiv1\pmod{101}\).",
               r"معكوس 6 بالمقياس 101: \(6\times17=102=101+1\)، إذن \(6^{-1}\equiv17\).",
               r"إذن \(97!\equiv17\pmod{101}\): <strong>الباقي 17</strong>."])
    qs.append(Q('wil', [5], r"Use Wilson's theorem to find the remainder when \(97!\) is divided by \(101\).", S, '97! ≡ 17 (mod 101)'))
    st, S, ans = q_crt([(5, 3, 12), (1, 7, 13), (3, 4, 17)])
    qs.append(Q('crt', [7], rf"Find every integer \(x\) that satisfies the three congruences \({st}\).", S, ans[0]))
    S1, v, fac = q_phi_value(70560)
    S = join(part('(a)', '(a)', proof([r"\(\phi(n)\) is the number of integers \(x\) with \(1\le x\le n\) and \(\gcd(x,n)=1\)."],
                                      [r"\(\phi(n)\) هو عدد الأعداد الصحيحة \(x\) التي تحقق \(1\le x\le n\) و \(\gcd(x,n)=1\)."])),
             part('(b)', '(b)', S1))
    qs.append(Q('phi', [1, 4], r"(a) Give the definition of Euler's function \(\phi(n)\). (b) Evaluate \(\phi(70560)\).", S, f'φ(70560) = {v}'))
    qs.append(Q('perf', [5], r"Prove that every even perfect number \(n>6\) leaves remainder 4 when divided by 6.", mod6_perfect(), 'n ≡ 4 (mod 6)'))
    # 20 has no primitive root
    units20 = [a for a in range(1, 21) if gcd(a, 20) == 1]
    check(all(pow(a, 4, 20) == 1 for a in units20) and int(totient(20)) == 8, 'a^4=1 mod 20')
    S = proof([r"\(\phi(20)=\phi(4)\phi(5)=2\times4=8\). A primitive root would need order 8.",
               r"Let \(\gcd(a,20)=1\). Then \(a\) is odd, so \(a^2\equiv1\pmod 4\) (an odd square is \(\equiv1\pmod 8\), hence mod 4), and therefore \(a^4\equiv1\pmod 4\).",
               r"Also \(5\nmid a\), so Fermat gives \(a^4\equiv1\pmod 5\).",
               r"\(\gcd(4,5)=1\), so \(a^4\equiv1\pmod{20}\). Hence \(\mathrm{ord}_{20}(a)\mid4\), so \(\mathrm{ord}_{20}(a)\le4<8\).",
               r"No unit has order 8: <strong>20 has no primitive root</strong>. \(\blacksquare\)",
               r"Check: the units \(1,3,7,9,11,13,17,19\) have orders \(1,4,4,2,2,4,4,2\)."],
              [r"\(\phi(20)=\phi(4)\phi(5)=2\times4=8\). الجذر الأولي يجب أن تكون رتبته 8.",
               r"ليكن \(\gcd(a,20)=1\). إذن \(a\) فردي، فـ \(a^2\equiv1\pmod 4\) (مربع العدد الفردي \(\equiv1\pmod 8\)، فهو كذلك بالمقياس 4)، ومنه \(a^4\equiv1\pmod 4\).",
               r"و \(5\nmid a\)، إذن مبرهنة فيرما تعطي \(a^4\equiv1\pmod 5\).",
               r"\(\gcd(4,5)=1\)، إذن \(a^4\equiv1\pmod{20}\). ومنه \(\mathrm{ord}_{20}(a)\mid4\)، أي \(\mathrm{ord}_{20}(a)\le4<8\).",
               r"لا توجد وحدة رتبتها 8: <strong>العدد 20 ليس له جذر أولي</strong>. \(\blacksquare\)",
               r"تحقق: رتب الوحدات \(1,3,7,9,11,13,17,19\) هي \(1,4,4,2,2,4,4,2\)."])
    check([n_order(a, 20) for a in units20] == [1, 4, 4, 2, 2, 4, 4, 2], 'orders mod 20')
    qs.append(Q('root', [4], r"Prove that there is no primitive root modulo 20.", S, 'no primitive root mod 20'))
    S, ans = q_nested(7, 9, 11)
    qs.append(Q('nest', [5], r"What are the last two digits of \(7^{9^{11}}\)?", S, f'last two digits {ans:02d}'))
    check(7 * (5 * 1 + 3) - 5 * (7 * 1 + 4) == 1, '7(5n+3)-5(7n+4)=1')
    S = proof([r"Let \(d=\gcd(5n+3,\,7n+4)\). Then \(d\) divides every integer combination of the two numbers.",
               r"\(7(5n+3)-5(7n+4)=35n+21-35n-20=1\).",
               r"So \(d\mid1\), and \(d=1\). \(\blacksquare\)"],
              [r"ليكن \(d=\gcd(5n+3,\,7n+4)\). إذن \(d\) يقسم كل تركيب خطي صحيح للعددين.",
               r"\(7(5n+3)-5(7n+4)=35n+21-35n-20=1\).",
               r"إذن \(d\mid1\)، أي \(d=1\). \(\blacksquare\)"])
    qs.append(Q('unit1', [3], r"Show that \(\gcd(5n+3,\,7n+4)=1\) for every integer \(n\).", S, 'gcd = 1'))
    E.append({'id': 'A', 'kind': 'sample', 'time': 100, 'bonus': None, 'qs': qs})

    # ============================== Sample Final Exam B
    qs = []
    S, n = euclid_perfect(17)
    qs.append(Q('perf', [4, 2], r"(a) Show that if \(2^k-1\) is prime, then \(n=2^{k-1}(2^k-1)\) is a perfect number. (b) It is known that \(131071=2^{17}-1\) is prime. What does (a) tell you about \(2^{16}\cdot131071\)?", S, f'{n} is perfect'))
    st, S, ans = q_crt([(4, 1, 9), (3, 7, 10), (1, 2, 7)])
    qs.append(Q('crt', [6], rf"Solve the system \({st}\).", S, ans[0]))
    S1, ph = q_primroot_test(29, 2)
    S2, roots = q_all_primroots(29, 2)
    qs.append(Q('root', [3, 4], r"(a) Using the primitive-root test, show that 2 is a primitive root modulo 29. (b) Deduce the complete list of primitive roots modulo 29.",
                join(part('(a)', '(a)', S1), part('(b)', '(b)', S2)), 'primitive roots mod 29: ' + ', '.join(map(str, roots))))
    S, ans = q_legendre(1153, 3 * 7 * 13)
    qs.append(Q('leg', [1, 4, 1], r"(a) Verify that 1153 is prime. (b) Find \((273|1153)\). (c) Does \(x^2\equiv273\pmod{1153}\) have a solution?", S, ans[0]))
    check(pow(factorial(14), 2, 29) == 28 and factorial(14) % 29 == 12, '14!^2 = -1 mod 29')
    S = proof([r"(a) Let \(h=\frac{p-1}2\). By Wilson, \(-1\equiv(p-1)!=\big[1\cdot2\cdots h\big]\cdot\big[(h+1)\cdots(p-1)\big]\pmod p\).",
               r"In the second bracket write each factor as \(p-j\equiv-j\) for \(j=1,\dots,h\): the bracket is \(\equiv(-1)^h\,h!\).",
               r"So \(-1\equiv(-1)^h(h!)^2\). If \(p\equiv1\pmod4\), \(h\) is even, so \((h!)^2\equiv-1\pmod p\). \(\blacksquare\)",
               r"(b) \(29\equiv1\pmod4\) and \(h=14\), so \(x=14!\) is a solution. Reduce it modulo 29:",
               r"\(1\cdot2\cdot3\cdot4=24\equiv-5\); \(\times5\equiv-25\equiv4\); \(\times6=24\equiv-5\); \(\times7=-35\equiv-6\); \(\times8=-48\equiv10\); \(\times9=90\equiv3\); \(\times10=30\equiv1\); \(\times11\equiv11\); \(\times12=132\equiv16\); \(\times13=208\equiv5\); \(\times14=70\equiv12\).",
               r"So \(x=12\): check \(12^2=144=5\times29-1\equiv-1\pmod{29}\) ✓. (The other solution is \(29-12=17\).)"],
              [r"(a) ليكن \(h=\frac{p-1}2\). حسب ويلسون: \(-1\equiv(p-1)!=\big[1\cdot2\cdots h\big]\cdot\big[(h+1)\cdots(p-1)\big]\pmod p\).",
               r"في القوس الثاني نكتب كل عامل على الصورة \(p-j\equiv-j\) حيث \(j=1,\dots,h\): القوس \(\equiv(-1)^h\,h!\).",
               r"إذن \(-1\equiv(-1)^h(h!)^2\). وإذا كان \(p\equiv1\pmod4\) فإن \(h\) زوجي، ومنه \((h!)^2\equiv-1\pmod p\). \(\blacksquare\)",
               r"(b) \(29\equiv1\pmod4\) و \(h=14\)، إذن \(x=14!\) حل. نختزله بالمقياس 29:",
               r"\(1\cdot2\cdot3\cdot4=24\equiv-5\)؛ \(\times5\equiv-25\equiv4\)؛ \(\times6=24\equiv-5\)؛ \(\times7=-35\equiv-6\)؛ \(\times8=-48\equiv10\)؛ \(\times9=90\equiv3\)؛ \(\times10=30\equiv1\)؛ \(\times11\equiv11\)؛ \(\times12=132\equiv16\)؛ \(\times13=208\equiv5\)؛ \(\times14=70\equiv12\).",
               r"إذن \(x=12\): تحقق \(12^2=144=5\times29-1\equiv-1\pmod{29}\) ✓. (الحل الآخر \(29-12=17\).)"])
    qs.append(Q('wil', [4, 3], r"(a) Let \(p\) be a prime with \(p\equiv1\pmod4\). Use Wilson's theorem to show that \(\left[\left(\frac{p-1}2\right)!\right]^2\equiv-1\pmod p\). (b) Use (a) to find an integer \(x\) with \(x^2\equiv-1\pmod{29}\).", S, 'x = 12 (or 17)'))
    for nn in (10, 25, 7, 35, 50):
        check(int(totient(5 * nn)) == (5 if nn % 5 == 0 else 4) * int(totient(nn)), f'phi(5*{nn})')
    S = proof([r"<strong>Case \(5\nmid n\).</strong> Then \(\gcd(5,n)=1\) and \(\phi\) is multiplicative: \(\phi(5n)=\phi(5)\phi(n)=4\phi(n)\).",
               r"<strong>Case \(5\mid n\).</strong> Write \(n=5^km\) with \(k\ge1\) and \(5\nmid m\). Then \(5n=5^{k+1}m\) with \(\gcd(5^{k+1},m)=1\), so \(\phi(5n)=\phi(5^{k+1})\phi(m)=5^k\cdot4\cdot\phi(m)\).",
               r"Also \(5\phi(n)=5\,\phi(5^k)\phi(m)=5\cdot5^{k-1}\cdot4\cdot\phi(m)=5^k\cdot4\cdot\phi(m)\).",
               r"The two values agree: \(\phi(5n)=5\phi(n)\). \(\blacksquare\)",
               r"Check: \(\phi(35)=24=4\phi(7)\) and \(\phi(250)=100=5\phi(50)=5\times20\) ✓"],
              [r"<strong>الحالة \(5\nmid n\).</strong> إذن \(\gcd(5,n)=1\) و \(\phi\) ضربية: \(\phi(5n)=\phi(5)\phi(n)=4\phi(n)\).",
               r"<strong>الحالة \(5\mid n\).</strong> نكتب \(n=5^km\) حيث \(k\ge1\) و \(5\nmid m\). إذن \(5n=5^{k+1}m\) و \(\gcd(5^{k+1},m)=1\)، ومنه \(\phi(5n)=\phi(5^{k+1})\phi(m)=5^k\cdot4\cdot\phi(m)\).",
               r"و \(5\phi(n)=5\,\phi(5^k)\phi(m)=5\cdot5^{k-1}\cdot4\cdot\phi(m)=5^k\cdot4\cdot\phi(m)\).",
               r"القيمتان متساويتان: \(\phi(5n)=5\phi(n)\). \(\blacksquare\)",
               r"تحقق: \(\phi(35)=24=4\phi(7)\) و \(\phi(250)=100=5\phi(50)=5\times20\) ✓"])
    check(int(totient(250)) == 100 and int(totient(35)) == 24, 'phi checks')
    qs.append(Q('phi', [5], r"Prove that \(\phi(5n)=4\phi(n)\) when \(5\nmid n\), and \(\phi(5n)=5\phi(n)\) when \(5\mid n\).", S, 'proof'))
    S = dn_question(12)
    qs.append(Q('dn', [4], r"Describe all positive integers \(n\) with exactly 12 positive divisors, and find the smallest of them.", S, 'n = p^11, p^5q, p^3q^2, p^2qr; smallest 60'))
    for nn in range(1, 40):
        v = nn ** 4 + 324
        check(v == (nn * nn + 6 * nn + 18) * (nn * nn - 6 * nn + 18) and nn * nn - 6 * nn + 18 > 1, f'n^4+324 n={nn}')
    S = proof([r"Complete the square: \(n^4+324=n^4+36n^2+324-36n^2=(n^2+18)^2-(6n)^2\).",
               r"\(=(n^2+6n+18)(n^2-6n+18)\).",
               r"Both factors exceed 1: \(n^2+6n+18\ge25\) and \(n^2-6n+18=(n-3)^2+9\ge9\).",
               r"So \(n^4+324\) is composite for every positive integer \(n\). \(\blacksquare\) (Example: \(n=1\): \(325=25\times13\).)"],
              [r"نكمل المربع: \(n^4+324=n^4+36n^2+324-36n^2=(n^2+18)^2-(6n)^2\).",
               r"\(=(n^2+6n+18)(n^2-6n+18)\).",
               r"كلا العاملين أكبر من 1: \(n^2+6n+18\ge25\) و \(n^2-6n+18=(n-3)^2+9\ge9\).",
               r"إذن \(n^4+324\) مركّب لكل عدد صحيح موجب \(n\). \(\blacksquare\) (مثال: \(n=1\): \(325=25\times13\).)"])
    qs.append(Q('unit1', [3], r"Show that \(n^4+324\) is composite for every positive integer \(n\).", S, 'composite'))
    E.append({'id': 'B', 'kind': 'sample', 'time': 120, 'bonus': len(qs) - 1, 'qs': qs})

    # ============================== Sample Final Exam C
    qs = []
    S = phi_equals(12)
    qs.append(Q('phi', [6], r"Find all positive integers \(n\) with \(\phi(n)=12\), and prove that your list is complete.", S, 'n = 13, 21, 26, 28, 36, 42'))
    S, ans = q_legendre(1597, 2 * 5 * 7 * 13)
    qs.append(Q('leg', [1, 4, 1], r"The number 1597 is prime (prove it). Evaluate \((910|1597)\) and say whether 910 is a quadratic residue modulo 1597.", S, ans[0]))
    st, S, ans = q_crt([(2, 5, 9), (7, 1, 11), (1, 3, 14)])
    qs.append(Q('crt', [6], rf"Find the least positive integer \(x\) with \({st}\).", S, ans[0]))
    check(6 * factorial(25) % 29 == 1 and factorial(25) % 29 == 5, '25! mod 29 = 5')
    for p in (5, 7, 11, 13, 29):
        check(6 * factorial(p - 4) % p == 1, f'6(p-4)! = 1 mod {p}')
    S = proof([r"(a) Wilson: \((p-1)!\equiv-1\pmod p\). Write \((p-1)!=(p-1)(p-2)(p-3)\cdot(p-4)!\).",
               r"Since \(p-k\equiv-k\): \((p-1)(p-2)(p-3)\equiv(-1)(-2)(-3)=-6\).",
               r"So \(-6\,(p-4)!\equiv-1\), that is \(6\,(p-4)!\equiv1\pmod p\). \(\blacksquare\) (We need \(p\ge5\) so that \(p-4\ge1\).)",
               r"(b) With \(p=29\): \(6\cdot25!\equiv1\pmod{29}\). The inverse of 6 mod 29: \(6\times5=30\equiv1\). So \(25!\equiv5\pmod{29}\): <strong>remainder 5</strong>."],
              [r"(a) ويلسون: \((p-1)!\equiv-1\pmod p\). نكتب \((p-1)!=(p-1)(p-2)(p-3)\cdot(p-4)!\).",
               r"وبما أن \(p-k\equiv-k\): \((p-1)(p-2)(p-3)\equiv(-1)(-2)(-3)=-6\).",
               r"إذن \(-6\,(p-4)!\equiv-1\)، أي \(6\,(p-4)!\equiv1\pmod p\). \(\blacksquare\) (نحتاج \(p\ge5\) حتى يكون \(p-4\ge1\).)",
               r"(b) مع \(p=29\): \(6\cdot25!\equiv1\pmod{29}\). معكوس 6 بالمقياس 29: \(6\times5=30\equiv1\). إذن \(25!\equiv5\pmod{29}\): <strong>الباقي 5</strong>."])
    qs.append(Q('wil', [3, 2], r"(a) Let \(p\ge5\) be prime. Prove that \(6\cdot(p-4)!\equiv1\pmod p\). (b) Find the remainder of \(25!\) modulo 29.", S, '25! ≡ 5 (mod 29)'))
    m23 = 2 ** 23 - 1
    check(m23 == 47 * 178481 and isprime(47) and isprime(178481), '2^23-1 = 47*178481')
    S = proof([r"(a) Suppose \(k\) is composite: \(k=ab\) with \(1<a,b<k\). Using \(x^b-1=(x-1)(x^{b-1}+\dots+x+1)\) with \(x=2^a\):",
               r"\(2^k-1=(2^a)^b-1=(2^a-1)\big(2^{a(b-1)}+2^{a(b-2)}+\dots+2^a+1\big)\).",
               r"Here \(2^a-1\ge3\) and the second factor is greater than 1, so \(2^k-1\) is composite. Hence if \(2^k-1\) is prime, \(k\) is prime. \(\blacksquare\)",
               r"(b) \(2^{23}-1=8388607=47\times178481\) is not prime. An even perfect number must be \(2^{p-1}(2^p-1)\) with \(2^p-1\) <em>prime</em> (Euclid–Euler), and \(2^{22}(2^{23}-1)\) is not of that kind: <strong>it is not perfect</strong>."],
              [r"(a) نفرض أن \(k\) مركّب: \(k=ab\) حيث \(1<a,b<k\). نستخدم \(x^b-1=(x-1)(x^{b-1}+\dots+x+1)\) مع \(x=2^a\):",
               r"\(2^k-1=(2^a)^b-1=(2^a-1)\big(2^{a(b-1)}+2^{a(b-2)}+\dots+2^a+1\big)\).",
               r"هنا \(2^a-1\ge3\) والعامل الثاني أكبر من 1، إذن \(2^k-1\) مركّب. إذن إذا كان \(2^k-1\) أولياً فإن \(k\) أولي. \(\blacksquare\)",
               r"(b) \(2^{23}-1=8388607=47\times178481\) ليس أولياً. العدد التام الزوجي لا بد أن يكون \(2^{p-1}(2^p-1)\) مع \(2^p-1\) <em>أولي</em> (إقليدس–أويلر)، والعدد \(2^{22}(2^{23}-1)\) ليس كذلك: <strong>ليس تاماً</strong>."])
    check(int(divisor_sigma(2 ** 22 * m23)) != 2 * 2 ** 22 * m23, '2^22(2^23-1) not perfect')
    qs.append(Q('perf', [4, 2], r"(a) Prove that if \(2^k-1\) is prime then \(k\) is prime. (b) Given \(2^{23}-1=47\times178481\), decide whether \(2^{22}(2^{23}-1)\) is perfect.", S, 'not perfect'))
    S1, ph = q_primroot_test(31, 3)
    S = S1.t(f'The number of primitive roots modulo 31 is ' + m(r'\phi(30)=\phi(2)\phi(3)\phi(5)=8') + '.',
             'عدد الجذور الأولية بالمقياس 31 هو ' + m(r'\phi(30)=\phi(2)\phi(3)\phi(5)=8') + '.')
    check(int(totient(30)) == 8, 'phi(30)=8')
    qs.append(Q('root', [4, 1], r"(a) Show that 3 is a primitive root modulo 31. (b) How many primitive roots does 31 have?", S, '3 is a primitive root; 8 roots'))
    S, ans = q_nested(2, 3, 2027, 25)
    qs.append(Q('nest', [5], r"Find the remainder of \(2^{3^{2027}}\) on division by 25.", S, f'remainder {ans}'))
    E.append({'id': 'C', 'kind': 'sample', 'time': 90, 'bonus': None, 'qs': qs})

    # ============================== Sample Final Exam D
    qs = []
    st, S, ans = q_crt([(5, 2, 7), (3, 5, 11), (2, 7, 15)])
    qs.append(Q('crt', [6], rf"Solve: \({st}\).", S, ans[0]))
    N = 7 * 8128
    check(int(divisor_sigma(N)) > 2 * N, '56896 abundant')
    S = proof([r"(a) As \(d\) runs through the divisors of \(n\), so does \(n/d\) (they pair up as \(d,\ n/d\)). Hence \(\sigma(n)=\sum_{d\mid n}d=\sum_{d\mid n}\frac nd=n\sum_{d\mid n}\frac1d\).",
               r"So \(\sigma(n)=2n\iff\sum_{d\mid n}\frac1d=2\). \(\blacksquare\)",
               r"(b) 8128 is perfect, so \(\sum_{d\mid8128}\frac1d=2\). Every divisor of 8128 also divides \(56896=7\times8128\), and \(56896\) itself divides 56896 but not 8128.",
               r"So \(\sum_{d\mid56896}\frac1d\ge2+\frac1{56896}>2\): <strong>56896 is not perfect</strong>. (Directly: \(\sigma(56896)=\sigma(2^6)\sigma(7)\sigma(127)=127\times8\times128=130048\ne113792\).)"],
              [r"(a) عندما يمر \(d\) على قواسم \(n\) يمر \(n/d\) عليها أيضاً (تتزاوج \(d,\ n/d\)). إذن \(\sigma(n)=\sum_{d\mid n}d=\sum_{d\mid n}\frac nd=n\sum_{d\mid n}\frac1d\).",
               r"إذن \(\sigma(n)=2n\iff\sum_{d\mid n}\frac1d=2\). \(\blacksquare\)",
               r"(b) العدد 8128 تام، إذن \(\sum_{d\mid8128}\frac1d=2\). كل قاسم لـ 8128 يقسم \(56896=7\times8128\)، والعدد \(56896\) نفسه يقسم 56896 ولا يقسم 8128.",
               r"إذن \(\sum_{d\mid56896}\frac1d\ge2+\frac1{56896}>2\): <strong>56896 ليس تاماً</strong>. (مباشرة: \(\sigma(56896)=\sigma(2^6)\sigma(7)\sigma(127)=127\times8\times128=130048\ne113792\).)"])
    check(int(divisor_sigma(56896)) == 130048 and 2 * 56896 == 113792, 'sigma(56896)')
    qs.append(Q('perf', [3, 3], r"(a) Prove that \(n\) is perfect if and only if \(\sum_{d\mid n}\frac1d=2\). (b) Is \(56896=7\times8128\) perfect? Justify.", S, '56896 is not perfect'))
    S, ans = q_legendre(1879, 2 * 3 * 5 * 7)
    qs.append(Q('leg', [1, 4, 1], r"(a) Prove that 1879 is prime. (b) Compute \((210|1879)\). (c) Is \(x^2\equiv210\pmod{1879}\) solvable?", S, ans[0]))
    S1 = proof([r"(a) Let \(t=\mathrm{ord}_m(a)\); then \(t\mid\phi(m)\). Suppose \(a\) is not a primitive root, so \(t<\phi(m)\) and \(\phi(m)=tk\) with \(k>1\).",
                r"Let \(q\) be a prime factor of \(k\). Then \(q\mid\phi(m)\) and \(\frac{\phi(m)}q=t\cdot\frac kq\) is a multiple of \(t\), so \(a^{\phi(m)/q}=(a^t)^{k/q}\equiv1\pmod m\).",
                r"This contradicts the hypothesis. So \(t=\phi(m)\): \(a\) is a primitive root. \(\blacksquare\)"],
               [r"(a) ليكن \(t=\mathrm{ord}_m(a)\)؛ إذن \(t\mid\phi(m)\). نفرض أن \(a\) ليس جذراً أولياً، أي \(t<\phi(m)\) و \(\phi(m)=tk\) حيث \(k>1\).",
                r"ليكن \(q\) عاملاً أولياً لـ \(k\). إذن \(q\mid\phi(m)\) و \(\frac{\phi(m)}q=t\cdot\frac kq\) من مضاعفات \(t\)، ومنه \(a^{\phi(m)/q}=(a^t)^{k/q}\equiv1\pmod m\).",
                r"وهذا يناقض الفرض. إذن \(t=\phi(m)\): \(a\) جذر أولي. \(\blacksquare\)"])
    S2, _ = q_primroot_test(50, 3)
    qs.append(Q('root', [3, 3], r"(a) Let \(\gcd(a,m)=1\) and suppose \(a^{\phi(m)/q}\not\equiv1\pmod m\) for every prime \(q\mid\phi(m)\). Prove that \(a\) is a primitive root modulo \(m\). (b) Use (a) to show that 3 is a primitive root modulo 50.",
                join(S1, part('(b)', '(b)', S2)), '3 is a primitive root mod 50'))
    for p in (3, 5, 7, 11, 13, 17, 19, 23):
        T = p * (p - 1) // 2
        check(factorial(p - 1) % T == (p - 1) % T, f'(p-1)! = p-1 mod {T}')
    S = proof([r"Let \(T=1+2+\dots+(p-1)=\frac{p(p-1)}2=p\cdot h\) where \(h=\frac{p-1}2\ge1\). Since \(h<p\) and \(p\) is prime, \(\gcd(p,h)=1\).",
               r"Modulo \(p\): Wilson gives \((p-1)!\equiv-1\equiv p-1\pmod p\).",
               r"Modulo \(h\): \(h\le p-1\), so \(h\) is one of the factors of \((p-1)!\): \((p-1)!\equiv0\). Also \(p-1=2h\equiv0\pmod h\). So \((p-1)!\equiv p-1\pmod h\).",
               r"\(p\) and \(h\) are coprime and both divide \((p-1)!-(p-1)\), so their product \(T\) divides it: \((p-1)!\equiv p-1\pmod T\). \(\blacksquare\)",
               r"Check (\(p=7\)): \(T=21\), \(6!=720=34\times21+6\equiv6=p-1\) ✓"],
              [r"ليكن \(T=1+2+\dots+(p-1)=\frac{p(p-1)}2=p\cdot h\) حيث \(h=\frac{p-1}2\ge1\). بما أن \(h<p\) و \(p\) أولي فإن \(\gcd(p,h)=1\).",
               r"بالمقياس \(p\): ويلسون يعطي \((p-1)!\equiv-1\equiv p-1\pmod p\).",
               r"بالمقياس \(h\): \(h\le p-1\)، إذن \(h\) أحد عوامل \((p-1)!\): \((p-1)!\equiv0\). وكذلك \(p-1=2h\equiv0\pmod h\). إذن \((p-1)!\equiv p-1\pmod h\).",
               r"\(p\) و \(h\) أوليان فيما بينهما وكلاهما يقسم \((p-1)!-(p-1)\)، إذن حاصل ضربهما \(T\) يقسمه: \((p-1)!\equiv p-1\pmod T\). \(\blacksquare\)",
               r"تحقق (\(p=7\)): \(T=21\)، \(6!=720=34\times21+6\equiv6=p-1\) ✓"])
    qs.append(Q('wil', [6], r"Let \(p\) be an odd prime. Prove that \((p-1)!\equiv p-1\pmod{1+2+\dots+(p-1)}\).", S, 'proof'))
    for (a, b) in [(4, 12), (6, 18), (5, 25), (9, 36), (10, 30), (7, 49)]:
        check(int(totient(b)) % int(totient(a)) == 0, f'phi({a}) | phi({b})')
    S = proof([r"Write \(n=\prod p^{\beta_p}\). Since \(m\mid n\), \(m=\prod p^{\alpha_p}\) with \(0\le\alpha_p\le\beta_p\) (unique factorization).",
               r"By the product formula, \(\phi(m)=\prod_{\alpha_p\ge1}p^{\alpha_p-1}(p-1)\) and \(\phi(n)=\prod_{\beta_p\ge1}p^{\beta_p-1}(p-1)\).",
               r"Every factor \(p^{\alpha_p-1}(p-1)\) of \(\phi(m)\) divides the factor \(p^{\beta_p-1}(p-1)\) of \(\phi(n)\), because \(\alpha_p-1\le\beta_p-1\); the factors for different primes are separate.",
               r"So \(\phi(m)\mid\phi(n)\). \(\blacksquare\) Check: \(m=6\mid n=18\): \(\phi(6)=2\mid\phi(18)=6\) ✓"],
              [r"نكتب \(n=\prod p^{\beta_p}\). بما أن \(m\mid n\) فإن \(m=\prod p^{\alpha_p}\) حيث \(0\le\alpha_p\le\beta_p\) (التحليل الوحيد).",
               r"حسب صيغة الضرب: \(\phi(m)=\prod_{\alpha_p\ge1}p^{\alpha_p-1}(p-1)\) و \(\phi(n)=\prod_{\beta_p\ge1}p^{\beta_p-1}(p-1)\).",
               r"كل عامل \(p^{\alpha_p-1}(p-1)\) في \(\phi(m)\) يقسم العامل \(p^{\beta_p-1}(p-1)\) في \(\phi(n)\) لأن \(\alpha_p-1\le\beta_p-1\)؛ وعوامل الأعداد الأولية المختلفة منفصلة.",
               r"إذن \(\phi(m)\mid\phi(n)\). \(\blacksquare\) تحقق: \(m=6\mid n=18\): \(\phi(6)=2\mid\phi(18)=6\) ✓"])
    qs.append(Q('phi', [5], r"Prove that if \(m\mid n\) then \(\phi(m)\mid\phi(n)\).", S, 'proof'))
    S, ans = q_nested(13, 17, 19)
    qs.append(Q('nest', [5], r"Find the last two digits of \(13^{17^{19}}\).", S, f'last two digits {ans:02d}'))
    S = dn_list(9, 500)
    qs.append(Q('dn', [5], r"Find all positive integers \(n<500\) with exactly 9 positive divisors.", S, 'n = 36, 100, 196, 225, 256, 441, 484'))
    for nn in range(-10, 30):
        check((nn ** 5 - nn) % 30 == 0, f'30 | n^5-n ({nn})')
    S = proof([r"\(30=2\cdot3\cdot5\) with pairwise coprime factors, so it is enough to show \(2\), \(3\) and \(5\) divide \(n^5-n\).",
               r"Fermat for \(p=5\): \(n^5\equiv n\pmod5\) (true also when \(5\mid n\)).",
               r"\(p=3\): \(n^3\equiv n\), so \(n^5=n^3\cdot n^2\equiv n\cdot n^2=n^3\equiv n\pmod3\).",
               r"\(p=2\): \(n^5\) and \(n\) have the same parity, so \(n^5\equiv n\pmod2\).",
               r"Hence \(30\mid n^5-n\). \(\blacksquare\)"],
              [r"\(30=2\cdot3\cdot5\) وعوامله أولية فيما بينها مثنى مثنى، إذن يكفي أن نثبت أن \(2\) و \(3\) و \(5\) تقسم \(n^5-n\).",
               r"فيرما مع \(p=5\): \(n^5\equiv n\pmod5\) (صحيحة أيضاً إذا كان \(5\mid n\)).",
               r"\(p=3\): \(n^3\equiv n\)، إذن \(n^5=n^3\cdot n^2\equiv n\cdot n^2=n^3\equiv n\pmod3\).",
               r"\(p=2\): \(n^5\) و \(n\) لهما نفس الزوجية، إذن \(n^5\equiv n\pmod2\).",
               r"إذن \(30\mid n^5-n\). \(\blacksquare\)"])
    qs.append(Q('unit1', [3], r"Prove that \(30\mid n^5-n\) for every integer \(n\).", S, 'proof'))
    E.append({'id': 'D', 'kind': 'sample', 'time': 150, 'bonus': len(qs) - 1, 'qs': qs})

    E += practice_exams()
    return E


# ---------------------------------------------------------------- d(n) and phi(n) = k helpers
def dn_question(k):
    S = Sol()
    S.t(mt(r"If \(n=p_1^{a_1}\cdots p_r^{a_r}\) then \(d(n)=(a_1+1)\cdots(a_r+1)\). So we write " + f"{k}" + r" as a product of factors greater than 1:"),
        mt(r"إذا كان \(n=p_1^{a_1}\cdots p_r^{a_r}\) فإن \(d(n)=(a_1+1)\cdots(a_r+1)\). إذن نكتب " + f"{k}" + r" حاصل ضرب عوامل أكبر من 1:"))
    letters = 'pqrstu'
    best = None
    for sh in shapes(k):
        form = ''.join(f'{letters[i]}^{{{f - 1}}}' if f > 2 else letters[i] for i, f in enumerate(sh))
        small = smallest_with_shape(sh)
        best = small if best is None else min(best, small)
        S.x(r'\times'.join(map(str, sh)) + r'\ \Rightarrow\ n=' + form + rf'\qquad(\text{{smallest: }}{small})')
        check(int(divisor_count(small)) == k, f'd({small})={k}')
    S.t('where p, q, r, … are distinct primes. The smallest such number is ' + m(str(best)) + '.',
        'حيث p, q, r, … أعداد أولية مختلفة. وأصغر عدد من هذه الأعداد هو ' + m(str(best)) + '.')
    check(best == min(x for x in range(1, 10 ** 6) if divisor_count(x) == k), f'smallest with d={k}')
    return S


def dn_list(k, bound):
    S = dn_question(k)
    found = sorted(x for x in range(1, bound) if divisor_count(x) == k)
    S.t(f'Now list the numbers below {bound} of each shape:', f'نعدّ الآن الأعداد الأقل من {bound} من كل شكل:')
    for sh in shapes(k):
        if sh == [k]:
            S.t(mt(rf"\(p^{{{k - 1}}}\ge2^{{{k - 1}}}={2 ** (k - 1)}\)") + (' — too large.' if 2 ** (k - 1) >= bound else ''),
                mt(rf"\(p^{{{k - 1}}}\ge2^{{{k - 1}}}={2 ** (k - 1)}\)") + (' — أكبر من الحد.' if 2 ** (k - 1) >= bound else ''))
    S.t('Answer: ' + m(',\\ '.join(map(str, found))) + '.', 'الجواب: ' + m(',\\ '.join(map(str, found))) + '.')
    check(all(divisor_count(x) == k for x in found), 'dn list')
    return S


def phi_equals(k):
    sols = sorted(n for n in range(1, 10 * k + 10) if totient(n) == k)
    ps = [p for p in primerange(2, k + 2) if k % (p - 1) == 0]
    S = Sol()
    S.t(mt(r"If a prime \(p\) divides \(n\), then \(p-1\mid\phi(n)\). The primes with \(p-1\mid" + str(k) + r"\) are \(" + ','.join(map(str, ps)) + r"\)."),
        mt(r"إذا كان العدد الأولي \(p\) يقسم \(n\) فإن \(p-1\mid\phi(n)\). الأعداد الأولية التي تحقق \(p-1\mid" + str(k) + r"\) هي \(" + ','.join(map(str, ps)) + r"\)."))
    # exponent bounds
    lines_en, lines_ar = [], []
    for p in ps:
        e = 1
        while (p ** e - p ** (e - 1)) <= k and k % (p ** e - p ** (e - 1)) == 0:
            e += 1
        lines_en.append(rf"\({p}\): exponent at most {e - 1}"); lines_ar.append(rf"\({p}\): الأس لا يزيد على {e - 1}")
    S.t(mt('The power of each prime is limited, because \\(\\phi(p^a)=p^{a-1}(p-1)\\) must divide ' + str(k) + ': ' + '; '.join(lines_en) + '.'),
        mt('أس كل عدد أولي محدود لأن \\(\\phi(p^a)=p^{a-1}(p-1)\\) يجب أن يقسم ' + str(k) + ': ' + '؛ '.join(lines_ar) + '.'))
    S.t(mt(r"Trying the products of these prime powers whose \(\phi\) is " + str(k) + r" gives exactly: \(" + ',\\ '.join(f'{n}' for n in sols) + r"\)."),
        mt(r"بتجربة حواصل ضرب هذه القوى التي قيمة \(\phi\) لها " + str(k) + r" نحصل بالضبط على: \(" + ',\\ '.join(f'{n}' for n in sols) + r"\)."))
    for n in sols:
        f = factorint(n)
        fac = '\\cdot'.join(f'{p}^{{{e}}}' if e > 1 else str(p) for p, e in sorted(f.items()))
        val = '\\cdot'.join(f'\\phi({p}^{{{e}}})' if e > 1 else f'\\phi({p})' for p, e in sorted(f.items()))
        nums = '\\cdot'.join(str(p ** e - p ** (e - 1)) for p, e in sorted(f.items()))
        S.x(f'\\phi({n})=\\phi({fac})=' + (val + '=' if len(f) > 1 or list(f.values())[0] > 1 else '') + nums + f'={k}')
        check(int(totient(n)) == k, f'phi({n})={k}')
    check(sols == sorted(n for n in range(1, 2000) if totient(n) == k), f'phi(n)={k} complete')
    return S


# ---------------------------------------------------------------- practice exams
def wilson_shift(p, k):
    """(p-1)! = (p-1)...(k+1) * k!  ->  k! mod p, shown step by step"""
    j = p - 1 - k  # number of factors removed
    from math import factorial as F
    jf = F(j)
    sign = (-1) ** j
    c = (sign * jf) % p
    inv = pow(c, -1, p)
    ans = (-inv) % p
    check(F(k) % p == ans, f'{k}! mod {p} = {ans}')
    fac = '\\cdot'.join(str(p - i) for i in range(1, j + 1))
    neg = ''.join(f'(-{i})' for i in range(1, j + 1))
    en = [rf"{p} is prime, so by Wilson \({p - 1}!\equiv-1\pmod{{{p}}}\).",
          rf"\({p - 1}!={fac}\cdot{k}!\equiv{neg}\cdot{k}!=(-1)^{{{j}}}\,{j}!\cdot{k}!\pmod{{{p}}}\), using \({p}-i\equiv-i\).",
          rf"\({j}!={jf}\equiv{jf % p}\), so \((-1)^{{{j}}}{j}!\equiv{c}\pmod{{{p}}}\). Hence \({c}\cdot{k}!\equiv-1\)."]
    ar = [rf"{p} أولي، إذن حسب ويلسون \({p - 1}!\equiv-1\pmod{{{p}}}\).",
          rf"\({p - 1}!={fac}\cdot{k}!\equiv{neg}\cdot{k}!=(-1)^{{{j}}}\,{j}!\cdot{k}!\pmod{{{p}}}\)، لأن \({p}-i\equiv-i\).",
          rf"\({j}!={jf}\equiv{jf % p}\)، إذن \((-1)^{{{j}}}{j}!\equiv{c}\pmod{{{p}}}\). ومنه \({c}\cdot{k}!\equiv-1\)."]
    if c == p - 1:
        en.append(rf"\(-{k}!\equiv-1\), so \({k}!\equiv1\pmod{{{p}}}\)." if ans == 1 else rf"So \(-{k}!\equiv-1\): \({k}!\equiv1\).")
        ar.append(rf"\(-{k}!\equiv-1\)، إذن \({k}!\equiv1\pmod{{{p}}}\).")
    elif c == 1:
        en.append(rf"So \({k}!\equiv-1\equiv{p - 1}\pmod{{{p}}}\).")
        ar.append(rf"إذن \({k}!\equiv-1\equiv{p - 1}\pmod{{{p}}}\).")
    else:
        en.append(rf"The inverse of {c} modulo {p} is {inv} (\({c}\times{inv}={c * inv}\equiv1\)), so \({k}!\equiv-{inv}\equiv{ans}\pmod{{{p}}}\).")
        ar.append(rf"معكوس {c} بالمقياس {p} هو {inv} (\({c}\times{inv}={c * inv}\equiv1\))، إذن \({k}!\equiv-{inv}\equiv{ans}\pmod{{{p}}}\).")
    return proof(en, ar), ans


def no_primroot(n, a_exp_en, a_exp_ar, parts, e):
    """n = product of coprime parts; every unit satisfies a^e = 1 mod each part; e < phi(n)"""
    ph = int(totient(n))
    units = [a for a in range(1, n) if gcd(a, n) == 1]
    check(all(pow(a, e, n) == 1 for a in units) and e < ph, f'a^{e}=1 mod {n}')
    en = [rf"\(\phi({n})={ph}\), so a primitive root would have order {ph}. Let \(\gcd(a,{n})=1\)."] + a_exp_en + \
         [rf"The moduli are coprime, so \(a^{{{e}}}\equiv1\pmod{{{n}}}\) for every unit \(a\). Hence \(\mathrm{{ord}}_{{{n}}}(a)\le{e}<{ph}\): <strong>{n} has no primitive root</strong>. \(\blacksquare\)"]
    ar = [rf"\(\phi({n})={ph}\)، إذن الجذر الأولي رتبته {ph}. ليكن \(\gcd(a,{n})=1\)."] + a_exp_ar + \
         [rf"المقاييس أولية فيما بينها، إذن \(a^{{{e}}}\equiv1\pmod{{{n}}}\) لكل وحدة \(a\). ومنه \(\mathrm{{ord}}_{{{n}}}(a)\le{e}<{ph}\): <strong>العدد {n} ليس له جذر أولي</strong>. \(\blacksquare\)"]
    return proof(en, ar)


def sigma_value(n):
    f = factorint(n)
    fac = '\\cdot'.join(f'{p}^{{{e}}}' if e > 1 else str(p) for p, e in sorted(f.items()))
    parts = [(p, e, (p ** (e + 1) - 1) // (p - 1)) for p, e in sorted(f.items())]
    S = Sol()
    S.x(f'{n}={fac}')
    S.x(f'\\sigma({n})=' + ''.join(f'\\sigma({p}^{{{e}}})' if e > 1 else f'\\sigma({p})' for p, e, _ in parts),
        en_tail=' <span class="why">(σ is multiplicative)</span>', ar_tail=' <span class="why">(σ ضربية)</span>')
    S.x('=' + '\\cdot'.join(f'\\frac{{{p}^{{{e + 1}}}-1}}{{{p}-1}}' if e > 1 else f'({p}+1)' for p, e, _ in parts))
    v = 1
    for *_, s in parts: v *= s
    S.x('=' + '\\times'.join(str(s) for *_, s in parts) + f'=\\mathbf{{{v}}}')
    check(int(divisor_sigma(n)) == v, f'sigma({n})={v}')
    return S, v


def practice_exams():
    E = []
    # ------------------------------------------------ Practice 1
    qs = []
    st, S, a = q_crt([(3, 4, 5), (2, 3, 7), (5, 1, 9)])
    qs.append(Q('crt', [6], rf"Solve the system \({st}\).", S, a[0]))
    S, a = q_legendre(1061, 2 * 3 * 7)
    qs.append(Q('leg', [1, 3, 1], r"(a) Show that 1061 is prime. (b) Evaluate \((42|1061)\). (c) Is 42 a square modulo 1061?", S, a[0]))
    S1, _ = q_primroot_test(37, 2)
    qs.append(Q('root', [5], r"Prove that 2 is a primitive root modulo 37.", S1, '2 is a primitive root mod 37'))
    for n in range(1, 200):
        check(int(totient(n * n)) == n * int(totient(n)), 'phi(n^2)')
    S = proof([r"Let \(n=p_1^{a_1}\cdots p_r^{a_r}\). The product formula gives \(\phi(n)=n\prod_{i}\left(1-\frac1{p_i}\right)\).",
               r"\(n^2=p_1^{2a_1}\cdots p_r^{2a_r}\) has exactly the same prime factors, so \(\phi(n^2)=n^2\prod_{i}\left(1-\frac1{p_i}\right)=n\cdot n\prod_i\left(1-\frac1{p_i}\right)=n\,\phi(n)\). \(\blacksquare\)",
               r"(For \(n=1\) both sides equal 1.) Check: \(\phi(144)=48=12\,\phi(12)=12\times4\) ✓"],
              [r"ليكن \(n=p_1^{a_1}\cdots p_r^{a_r}\). صيغة الضرب تعطي \(\phi(n)=n\prod_{i}\left(1-\frac1{p_i}\right)\).",
               r"العدد \(n^2=p_1^{2a_1}\cdots p_r^{2a_r}\) له نفس العوامل الأولية تماماً، إذن \(\phi(n^2)=n^2\prod_{i}\left(1-\frac1{p_i}\right)=n\cdot n\prod_i\left(1-\frac1{p_i}\right)=n\,\phi(n)\). \(\blacksquare\)",
               r"(عند \(n=1\) الطرفان يساويان 1.) تحقق: \(\phi(144)=48=12\,\phi(12)=12\times4\) ✓"])
    qs.append(Q('phi', [4], r"Prove that \(\phi(n^2)=n\,\phi(n)\) for every positive integer \(n\).", S, 'proof'))
    S = proof([r"Wilson: \((p-1)!\equiv-1\pmod p\). Also \((p-1)!=(p-1)\cdot(p-2)!\) and \(p-1\equiv-1\).",
               r"So \(-(p-2)!\equiv-1\), i.e. \((p-2)!\equiv1\pmod p\). \(\blacksquare\)",
               r"(b) With \(p=37\): \(35!\equiv1\pmod{37}\), so the remainder is <strong>1</strong>."],
              [r"ويلسون: \((p-1)!\equiv-1\pmod p\). و \((p-1)!=(p-1)\cdot(p-2)!\) و \(p-1\equiv-1\).",
               r"إذن \(-(p-2)!\equiv-1\)، أي \((p-2)!\equiv1\pmod p\). \(\blacksquare\)",
               r"(b) مع \(p=37\): \(35!\equiv1\pmod{37}\)، إذن الباقي <strong>1</strong>."])
    check(factorial(35) % 37 == 1, '35! mod 37')
    qs.append(Q('wil', [3, 1], r"(a) Show that \((p-2)!\equiv1\pmod p\) for every prime \(p\). (b) Find \(35!\bmod 37\).", S, '35! ≡ 1 (mod 37)'))
    S, ans = q_nested(3, 7, 2026)
    qs.append(Q('nest', [5], r"Find the last two digits of \(3^{7^{2026}}\).", S, f'last two digits {ans:02d}'))
    E.append({'id': 1, 'kind': 'practice', 'time': 90, 'bonus': None, 'qs': qs})

    # ------------------------------------------------ Practice 2
    qs = []
    S1, v, _ = q_phi_value(75600)
    qs.append(Q('phi', [4], r"Compute \(\phi(75600)\).", S1, f'φ(75600) = {v}'))
    S, a = q_legendre(1489, 3 * 5 * 11)
    qs.append(Q('leg', [2, 4], r"1489 is prime (prove it). Then decide, using the Legendre symbol, whether \(x^2\equiv165\pmod{1489}\) has a solution.", S, a[0]))
    S = no_primroot(35, [r"Fermat modulo 5: \(a^4\equiv1\), so \(a^{12}=(a^4)^3\equiv1\pmod5\).",
                         r"Fermat modulo 7: \(a^6\equiv1\), so \(a^{12}=(a^6)^2\equiv1\pmod7\)."],
                    [r"فيرما بالمقياس 5: \(a^4\equiv1\)، إذن \(a^{12}=(a^4)^3\equiv1\pmod5\).",
                     r"فيرما بالمقياس 7: \(a^6\equiv1\)، إذن \(a^{12}=(a^6)^2\equiv1\pmod7\)."], [5, 7], 12)
    qs.append(Q('root', [5], r"Show that no integer is a primitive root modulo 35.", S, 'no primitive root mod 35'))
    st, S, a = q_crt([(2, 1, 9), (4, 3, 5), (3, 2, 13)])
    qs.append(Q('crt', [7], rf"Find all solutions of \({st}\).", S, a[0]))
    S = dn_question(10)
    qs.append(Q('dn', [4], r"What is the smallest positive integer with exactly 10 positive divisors? Justify.", S, 'smallest 48'))
    S, ans = q_nested(9, 11, 13, 1000)
    qs.append(Q('nest', [5], r"Find the last three digits of \(9^{11^{13}}\).", S, f'last three digits {ans:03d}'))
    E.append({'id': 2, 'kind': 'practice', 'time': 110, 'bonus': None, 'qs': qs})

    # ------------------------------------------------ Practice 3
    qs = []
    for n in (4, 6, 8, 9, 10, 12, 15):
        check((factorial(n - 1) + 1) % n != 0, f'converse Wilson {n}')
    S = proof([r"Suppose \(n>1\) is composite, so \(n=ab\) with \(1<a<n\).",
               r"\(a\le n-1\), so \(a\) is one of the factors of \((n-1)!\): \(a\mid(n-1)!\).",
               r"If \(n\mid(n-1)!+1\), then \(a\mid(n-1)!+1\) as well, and so \(a\mid\big[(n-1)!+1\big]-(n-1)!=1\). This is impossible since \(a>1\).",
               r"So \((n-1)!\not\equiv-1\pmod n\) for composite \(n\): the congruence holds only for primes. \(\blacksquare\)"],
              [r"نفرض أن \(n>1\) مركّب، أي \(n=ab\) حيث \(1<a<n\).",
               r"\(a\le n-1\)، إذن \(a\) أحد عوامل \((n-1)!\): \(a\mid(n-1)!\).",
               r"إذا كان \(n\mid(n-1)!+1\) فإن \(a\mid(n-1)!+1\) أيضاً، ومنه \(a\mid\big[(n-1)!+1\big]-(n-1)!=1\). وهذا مستحيل لأن \(a>1\).",
               r"إذن \((n-1)!\not\equiv-1\pmod n\) لكل \(n\) مركّب: التطابق لا يتحقق إلا للأعداد الأولية. \(\blacksquare\)"])
    qs.append(Q('wil', [4], r"Prove the converse of Wilson's theorem: if \(n>1\) and \((n-1)!\equiv-1\pmod n\), then \(n\) is prime.", S, 'proof'))
    for p in (2, 3, 5, 7, 13):
        n = 2 ** (p - 1) * (2 ** p - 1); M = 2 ** p - 1
        check(n == M * (M + 1) // 2, f'{n} triangular')
    S = proof([r"By the Euclid–Euler theorem \(n=2^{p-1}(2^p-1)\) where \(2^p-1\) is prime. Put \(M=2^p-1\), so \(2^{p-1}=\frac{M+1}2\).",
               r"Then \(n=\frac{M+1}2\cdot M=\frac{M(M+1)}2=1+2+\dots+M\), a triangular number. \(\blacksquare\)",
               r"Examples: \(6=1+2+3\), \(28=1+\dots+7\), \(496=1+\dots+31\)."],
              [r"حسب مبرهنة إقليدس–أويلر \(n=2^{p-1}(2^p-1)\) حيث \(2^p-1\) أولي. نضع \(M=2^p-1\)، إذن \(2^{p-1}=\frac{M+1}2\).",
               r"إذن \(n=\frac{M+1}2\cdot M=\frac{M(M+1)}2=1+2+\dots+M\)، وهو عدد مثلثي. \(\blacksquare\)",
               r"أمثلة: \(6=1+2+3\)، \(28=1+\dots+7\)، \(496=1+\dots+31\)."])
    qs.append(Q('perf', [4], r"Show that every even perfect number is a triangular number, that is, of the form \(1+2+\dots+M\).", S, 'proof'))
    S1, _ = q_primroot_test(22, 7)
    S2, roots = q_all_primroots(22, 7)
    qs.append(Q('root', [3, 3], r"(a) Show that 7 is a primitive root modulo 22. (b) List all primitive roots modulo 22.",
                join(part('(a)', '(a)', S1), part('(b)', '(b)', S2)), 'primitive roots mod 22: ' + ', '.join(map(str, roots))))
    S, a = q_legendre(1621, 2 * 5 * 13)
    qs.append(Q('leg', [1, 4, 1], r"(a) Prove that 1621 is prime. (b) Find \((130|1621)\). (c) Is \(x^2\equiv130\pmod{1621}\) solvable?", S, a[0]))
    st, S, a = q_crt([(1, 6, 8), (2, 7, 9), (3, 5, 11)])
    qs.append(Q('crt', [6], rf"Solve \({st}\).", S, a[0]))
    E.append({'id': 3, 'kind': 'practice', 'time': 120, 'bonus': None, 'qs': qs})

    # ------------------------------------------------ Practice 4
    qs = []
    st, S, a = q_crt([(4, 3, 7), (1, 9, 10), (5, 2, 13)])
    qs.append(Q('crt', [6], rf"Find the least positive solution of \({st}\).", S, a[0]))
    S1, _ = q_primroot_test(34, 3)
    S2, roots = q_all_primroots(34, 3)
    qs.append(Q('root', [3, 4], r"(a) Prove that 3 is a primitive root modulo 34. (b) Find all primitive roots modulo 34.",
                join(part('(a)', '(a)', S1), part('(b)', '(b)', S2)), 'primitive roots mod 34: ' + ', '.join(map(str, roots))))
    check(pow(factorial(50), 2, 101) == 100, '50!^2 mod 101')
    S = proof([r"Let \(p=101\) and \(h=50\). Wilson: \(-1\equiv100!=\big[1\cdot2\cdots50\big]\cdot\big[51\cdots100\big]\pmod{101}\).",
               r"Each factor of the second bracket is \(101-j\equiv-j\) for \(j=1,\dots,50\), so the bracket is \(\equiv(-1)^{50}\,50!=50!\).",
               r"So \(-1\equiv(50!)^2\pmod{101}\): \((50!)^2\equiv-1\equiv100\). <strong>The remainder is 100.</strong>"],
              [r"ليكن \(p=101\) و \(h=50\). ويلسون: \(-1\equiv100!=\big[1\cdot2\cdots50\big]\cdot\big[51\cdots100\big]\pmod{101}\).",
               r"كل عامل في القوس الثاني هو \(101-j\equiv-j\) حيث \(j=1,\dots,50\)، إذن القوس \(\equiv(-1)^{50}\,50!=50!\).",
               r"إذن \(-1\equiv(50!)^2\pmod{101}\): \((50!)^2\equiv-1\equiv100\). <strong>الباقي 100.</strong>"])
    qs.append(Q('wil', [5], r"Find the remainder when \((50!)^2\) is divided by 101.", S, '(50!)^2 ≡ 100 (mod 101)'))
    S, v = sigma_value(120)
    check(v == 3 * 120, 'sigma(120)=360')
    S.t(mt(r"So \(\sigma(120)=360=3\times120\): the divisors of 120 add up to three times 120, so 120 is <strong>not</strong> perfect (it is abundant)."),
        mt(r"إذن \(\sigma(120)=360=3\times120\): مجموع قواسم 120 ثلاثة أمثاله، فالعدد 120 <strong>ليس</strong> تاماً (بل زائد)."))
    qs.append(Q('perf', [4], r"Compute \(\sigma(120)\) and use it to decide whether 120 is perfect.", S, 'σ(120) = 360; not perfect'))
    S, a = q_legendre(1747, 3 * 11 * 13)
    qs.append(Q('leg', [1, 4, 1], r"(a) Verify that 1747 is prime. (b) Compute \((429|1747)\). (c) Decide whether 429 is a quadratic residue modulo 1747.", S, a[0]))
    E.append({'id': 4, 'kind': 'practice', 'time': 100, 'bonus': None, 'qs': qs})

    # ------------------------------------------------ Practice 5
    qs = []
    for k in range(3, 9):
        check(all(pow(a, 2 ** (k - 2), 2 ** k) == 1 for a in range(1, 2 ** k, 2)), f'a^(2^(k-2)) mod 2^{k}')
    S = proof([r"\(\phi(2^k)=2^{k-1}\). We show by induction on \(k\ge3\) that \(a^{2^{k-2}}\equiv1\pmod{2^k}\) for every odd \(a\).",
               r"\(k=3\): \(a=2t+1\) gives \(a^2=4t(t+1)+1\), and \(t(t+1)\) is even, so \(a^2\equiv1\pmod8\).",
               r"Step: if \(a^{2^{k-2}}=1+2^kc\), then \(a^{2^{k-1}}=\big(1+2^kc\big)^2=1+2^{k+1}c+2^{2k}c^2\equiv1\pmod{2^{k+1}}\).",
               r"So every unit modulo \(2^k\) has order at most \(2^{k-2}<2^{k-1}\): <strong>there is no primitive root modulo \(2^k\) for \(k\ge3\)</strong>. \(\blacksquare\)"],
              [r"\(\phi(2^k)=2^{k-1}\). نثبت بالاستقراء على \(k\ge3\) أن \(a^{2^{k-2}}\equiv1\pmod{2^k}\) لكل \(a\) فردي.",
               r"\(k=3\): \(a=2t+1\) يعطي \(a^2=4t(t+1)+1\)، و \(t(t+1)\) زوجي، إذن \(a^2\equiv1\pmod8\).",
               r"الخطوة: إذا كان \(a^{2^{k-2}}=1+2^kc\) فإن \(a^{2^{k-1}}=\big(1+2^kc\big)^2=1+2^{k+1}c+2^{2k}c^2\equiv1\pmod{2^{k+1}}\).",
               r"إذن رتبة كل وحدة بالمقياس \(2^k\) لا تزيد على \(2^{k-2}<2^{k-1}\): <strong>لا يوجد جذر أولي بالمقياس \(2^k\) عندما \(k\ge3\)</strong>. \(\blacksquare\)"])
    qs.append(Q('root', [6], r"Let \(k\ge3\). Prove that \(a^{2^{k-2}}\equiv1\pmod{2^k}\) for every odd \(a\), and deduce that \(2^k\) has no primitive root.", S, 'proof'))
    S1, v1 = wilson_shift(71, 63)
    S2, v2 = wilson_shift(71, 61)
    qs.append(Q('wil', [3, 3], r"Find the remainders of (a) \(63!\) and (b) \(61!\) on division by 71.",
                join(part('(a)', '(a)', S1), part('(b)', '(b)', S2)), f'63! ≡ {v1}, 61! ≡ {v2} (mod 71)'))
    S = proof([r"Suppose \(\sqrt3=\frac ab\) with integers \(a,b>0\) and \(\gcd(a,b)=1\). Then \(a^2=3b^2\).",
               r"So \(3\mid a^2\); 3 is prime, so by Euclid's lemma (Lemma 1.7) \(3\mid a\). Write \(a=3c\).",
               r"Then \(9c^2=3b^2\), i.e. \(b^2=3c^2\), so in the same way \(3\mid b\).",
               r"Now \(3\mid\gcd(a,b)=1\), a contradiction. So \(\sqrt3\) is irrational. \(\blacksquare\)"],
              [r"نفرض أن \(\sqrt3=\frac ab\) حيث \(a,b>0\) صحيحان و \(\gcd(a,b)=1\). إذن \(a^2=3b^2\).",
               r"إذن \(3\mid a^2\)؛ و 3 أولي، فحسب تمهيدية إقليدس (التمهيدية 1.7) \(3\mid a\). نكتب \(a=3c\).",
               r"إذن \(9c^2=3b^2\)، أي \(b^2=3c^2\)، وبنفس الطريقة \(3\mid b\).",
               r"إذن \(3\mid\gcd(a,b)=1\)، تناقض. إذن \(\sqrt3\) غير نسبي. \(\blacksquare\)"])
    qs.append(Q('unit1', [3], r"Prove that \(\sqrt3\) is irrational.", S, 'proof'))
    S, a = q_legendre(1777, 2 * 7 * 11)
    qs.append(Q('leg', [1, 4, 1], r"(a) Show that 1777 is prime. (b) Evaluate \((154|1777)\). (c) Does \(x^2\equiv154\pmod{1777}\) have a solution?", S, a[0]))
    st, S, a = q_crt([(2, 3, 5), (3, 4, 8), (1, 10, 21)])
    qs.append(Q('crt', [6], rf"Solve \({st}\).", S, a[0]))
    E.append({'id': 5, 'kind': 'practice', 'time': 120, 'bonus': None, 'qs': qs})

    # ------------------------------------------------ Practice 6
    qs = []
    for p in (2, 3, 5, 7, 13):
        n = 2 ** (p - 1) * (2 ** p - 1)
        check(8 * n + 1 == (2 ** (p + 1) - 1) ** 2, f'8n+1 square {n}')
    S = proof([r"Write \(n=2^{p-1}(2^p-1)\) (Euclid–Euler). Then \(8n=2^{p+2}(2^p-1)=2^{2p+2}-2^{p+2}\).",
               r"So \(8n+1=2^{2p+2}-2\cdot2^{p+1}+1=\big(2^{p+1}-1\big)^2\), a perfect square. \(\blacksquare\)",
               r"Check: \(8\times28+1=225=15^2\) and \(8\times496+1=3969=63^2\) ✓"],
              [r"نكتب \(n=2^{p-1}(2^p-1)\) (إقليدس–أويلر). إذن \(8n=2^{p+2}(2^p-1)=2^{2p+2}-2^{p+2}\).",
               r"إذن \(8n+1=2^{2p+2}-2\cdot2^{p+1}+1=\big(2^{p+1}-1\big)^2\)، وهو مربع كامل. \(\blacksquare\)",
               r"تحقق: \(8\times28+1=225=15^2\) و \(8\times496+1=3969=63^2\) ✓"])
    qs.append(Q('perf', [4], r"Prove that if \(n\) is an even perfect number, then \(8n+1\) is a perfect square.", S, 'proof'))
    S1, _ = q_primroot_test(43, 3)
    S1.t(mt(r"The number of primitive roots modulo 43 is \(\phi(42)=\phi(2)\phi(3)\phi(7)=12\)."),
         mt(r"عدد الجذور الأولية بالمقياس 43 هو \(\phi(42)=\phi(2)\phi(3)\phi(7)=12\)."))
    check(int(totient(42)) == 12, 'phi(42)')
    qs.append(Q('root', [4, 1], r"(a) Prove that 3 is a primitive root modulo 43. (b) How many primitive roots modulo 43 are there?", S1, '3 is a primitive root; 12 roots'))
    pairs = [(2, 7), (3, 9), (4, 10), (5, 8), (6, 11)]
    check(all(a * b % 13 == 1 for a, b in pairs) and factorial(12) % 13 == 12, 'pairs mod 13')
    S = proof([r"(a) \(2\times7=14\), \(3\times9=27\), \(4\times10=40\), \(5\times8=40\), \(6\times11=66\); each is \(\equiv1\pmod{13}\) (\(14=13+1,\ 27=2\cdot13+1,\ 40=3\cdot13+1,\ 66=5\cdot13+1\)).",
               r"(b) Group the factors of \(12!\): \(12!=1\cdot12\cdot(2\cdot7)(3\cdot9)(4\cdot10)(5\cdot8)(6\cdot11)\equiv1\cdot12\cdot1^5=12\equiv-1\pmod{13}\).",
               r"This is Wilson's theorem for \(p=13\): only 1 and 12 are their own inverses, and all other factors cancel in pairs."],
              [r"(a) \(2\times7=14\)، \(3\times9=27\)، \(4\times10=40\)، \(5\times8=40\)، \(6\times11=66\)؛ وكلها \(\equiv1\pmod{13}\) (\(14=13+1,\ 27=2\cdot13+1,\ 40=3\cdot13+1,\ 66=5\cdot13+1\)).",
               r"(b) نجمّع عوامل \(12!\): \(12!=1\cdot12\cdot(2\cdot7)(3\cdot9)(4\cdot10)(5\cdot8)(6\cdot11)\equiv1\cdot12\cdot1^5=12\equiv-1\pmod{13}\).",
               r"وهذه مبرهنة ويلسون مع \(p=13\): العددان 1 و 12 فقط معكوسا نفسيهما، وبقية العوامل تتلاشى أزواجاً."])
    qs.append(Q('wil', [2, 3], r"(a) Pair each of \(2,3,4,5,6\) with its inverse modulo 13. (b) Use the pairs to show that \(12!\equiv-1\pmod{13}\) without computing \(12!\).", S, '12! ≡ −1 (mod 13)'))
    S, ans = q_nested(7, 3, 2026, 1000)
    qs.append(Q('nest', [6], r"Find the last three digits of \(7^{3^{2026}}\).", S, f'last three digits {ans:03d}'))
    S, a = q_legendre(1951, 3 * 5 * 7)
    qs.append(Q('leg', [1, 4, 1], r"(a) Prove that 1951 is prime. (b) Compute \((105|1951)\). (c) Is \(x^2\equiv105\pmod{1951}\) solvable?", S, a[0]))
    E.append({'id': 6, 'kind': 'practice', 'time': 120, 'bonus': None, 'qs': qs})

    # ------------------------------------------------ Practice 7
    qs = []
    for n in range(3, 120):
        check(sum(x for x in range(1, n + 1) if gcd(x, n) == 1) * 2 == n * int(totient(n)), f'sum coprime {n}')
    S = proof([r"Let \(A\) be the set of \(x\) with \(1\le x\le n\) and \(\gcd(x,n)=1\); it has \(\phi(n)\) elements.",
               r"\(\gcd(x,n)=\gcd(n-x,n)\), so \(x\in A\iff n-x\in A\). Also \(x\ne n-x\): otherwise \(n=2x\) and \(\gcd(x,n)=x=1\), so \(n=2\).",
               r"So for \(n>2\) the elements of \(A\) split into \(\frac{\phi(n)}2\) pairs \(\{x,\,n-x\}\), each with sum \(n\).",
               r"Hence \(\sum_{x\in A}x=\frac{n\,\phi(n)}2\). \(\blacksquare\) Check (\(n=10\)): \(1+3+7+9=20=\frac{10\times4}2\) ✓"],
              [r"لتكن \(A\) مجموعة الأعداد \(x\) التي تحقق \(1\le x\le n\) و \(\gcd(x,n)=1\)؛ عدد عناصرها \(\phi(n)\).",
               r"\(\gcd(x,n)=\gcd(n-x,n)\)، إذن \(x\in A\iff n-x\in A\). و \(x\ne n-x\): وإلا فإن \(n=2x\) و \(\gcd(x,n)=x=1\)، أي \(n=2\).",
               r"إذن عندما \(n>2\) تنقسم عناصر \(A\) إلى \(\frac{\phi(n)}2\) زوجاً \(\{x,\,n-x\}\)، مجموع كل زوج \(n\).",
               r"إذن \(\sum_{x\in A}x=\frac{n\,\phi(n)}2\). \(\blacksquare\) تحقق (\(n=10\)): \(1+3+7+9=20=\frac{10\times4}2\) ✓"])
    qs.append(Q('phi', [5], r"Let \(n>2\). Prove that the sum of the integers \(x\) with \(1\le x\le n\) and \(\gcd(x,n)=1\) equals \(\frac{n\,\phi(n)}2\).", S, 'proof'))
    S, v = sigma_value(2016)
    S.t(mt(r"\(\sigma(2016)=6552\ne4032=2\times2016\), so 2016 is not perfect."),
        mt(r"\(\sigma(2016)=6552\ne4032=2\times2016\)، إذن 2016 ليس تاماً."))
    qs.append(Q('perf', [4], r"Compute \(\sigma(2016)\). Is 2016 a perfect number?", S, 'σ(2016) = 6552; not perfect'))
    S, a = q_legendre(2003, 2 * 3 * 11)
    qs.append(Q('leg', [1, 4, 1], r"(a) Verify that 2003 is prime. (b) Compute \((66|2003)\). (c) Is 66 a quadratic residue modulo 2003?", S, a[0]))
    st, S, a = q_crt([(3, 1, 4), (2, 5, 9), (4, 6, 7)])
    qs.append(Q('crt', [6], rf"Solve \({st}\).", S, a[0]))
    S1, _ = q_primroot_test(47, 5)
    qs.append(Q('root', [5], r"Show that 5 is a primitive root modulo 47.", S1, '5 is a primitive root mod 47'))
    S1, v1 = wilson_shift(41, 37)
    qs.append(Q('wil', [4], r"Find the remainder of \(37!\) modulo 41.", S1, f'37! ≡ {v1} (mod 41)'))
    E.append({'id': 7, 'kind': 'practice', 'time': 120, 'bonus': None, 'qs': qs})

    # ------------------------------------------------ Practice 8
    qs = []
    for n in range(1, 300):
        P = 1
        for d in divisors(n): P *= d
        check(P * P == n ** int(divisor_count(n)), f'prod divisors {n}')
    S = proof([r"(a) Let \(P=\prod_{d\mid n}d\). As \(d\) runs through the divisors of \(n\), so does \(\frac nd\), so also \(P=\prod_{d\mid n}\frac nd\).",
               r"Multiplying: \(P^2=\prod_{d\mid n}\left(d\cdot\frac nd\right)=n^{d(n)}\), so \(P=n^{d(n)/2}\). \(\blacksquare\)",
               r"(b) \(d(n)=2p\), so the product of the divisors is \(n^{2p/2}=n^p\).",
               r"Check (\(n=12\), \(d=6\), \(p=3\)): \(1\cdot2\cdot3\cdot4\cdot6\cdot12=1728=12^3\) ✓"],
              [r"(a) ليكن \(P=\prod_{d\mid n}d\). عندما يمر \(d\) على قواسم \(n\) يمر \(\frac nd\) عليها أيضاً، إذن \(P=\prod_{d\mid n}\frac nd\) كذلك.",
               r"بالضرب: \(P^2=\prod_{d\mid n}\left(d\cdot\frac nd\right)=n^{d(n)}\)، إذن \(P=n^{d(n)/2}\). \(\blacksquare\)",
               r"(b) \(d(n)=2p\)، إذن حاصل ضرب القواسم \(n^{2p/2}=n^p\).",
               r"تحقق (\(n=12\)، \(d=6\)، \(p=3\)): \(1\cdot2\cdot3\cdot4\cdot6\cdot12=1728=12^3\) ✓"])
    qs.append(Q('dn', [3, 1], r"(a) Prove that the product of all positive divisors of \(n\) is \(n^{d(n)/2}\). (b) If \(d(n)=2p\) with \(p\) prime, what is that product?", S, 'n^p'))
    for n in range(6, 200):
        if not isprime(n):
            check(factorial(n - 1) % n == 0, f'(n-1)! = 0 mod {n}')
    check(factorial(3) % 4 == 2, '3! mod 4')
    S = proof([r"Write \(n=ab\) with \(1<a\le b<n\).",
               r"<strong>Case \(a<b\).</strong> \(a\) and \(b\) are two different numbers in \(\{1,\dots,n-1\}\), so \(ab=n\) divides \((n-1)!\).",
               r"<strong>Case \(a=b\).</strong> Then \(n=a^2\), and \(n>4\) gives \(a>2\), so \(2a<a^2=n\). Now \(a\) and \(2a\) are different factors of \((n-1)!\), so \(a\cdot2a=2n\) divides \((n-1)!\).",
               r"In both cases \((n-1)!\equiv0\pmod n\). \(\blacksquare\) (For \(n=4\): \(3!=6\equiv2\pmod4\), so the condition \(n>4\) is needed.)"],
              [r"نكتب \(n=ab\) حيث \(1<a\le b<n\).",
               r"<strong>الحالة \(a<b\).</strong> \(a\) و \(b\) عددان مختلفان في \(\{1,\dots,n-1\}\)، إذن \(ab=n\) يقسم \((n-1)!\).",
               r"<strong>الحالة \(a=b\).</strong> إذن \(n=a^2\)، و \(n>4\) يعطي \(a>2\)، ومنه \(2a<a^2=n\). إذن \(a\) و \(2a\) عاملان مختلفان في \((n-1)!\)، فـ \(a\cdot2a=2n\) يقسم \((n-1)!\).",
               r"في الحالتين \((n-1)!\equiv0\pmod n\). \(\blacksquare\) (عند \(n=4\): \(3!=6\equiv2\pmod4\)، فالشرط \(n>4\) ضروري.)"])
    qs.append(Q('wil', [5], r"Prove that \((n-1)!\equiv0\pmod n\) for every composite \(n>4\).", S, 'proof'))
    S1, _ = q_primroot_test(18, 5)
    S2, roots = q_all_primroots(18, 5)
    qs.append(Q('root', [2, 3], r"(a) Show that 5 is a primitive root modulo 18. (b) Find every primitive root modulo 18.",
                join(part('(a)', '(a)', S1), part('(b)', '(b)', S2)), 'primitive roots mod 18: ' + ', '.join(map(str, roots))))
    for n in range(0, 40):
        check((3 ** (2 * n + 1) + 2 ** (n + 2)) % 7 == 0, f'7 | ... n={n}')
    S = proof([r"\(3^{2n+1}=3\cdot9^n\) and \(9\equiv2\pmod7\), so \(3^{2n+1}\equiv3\cdot2^n\pmod7\).",
               r"\(2^{n+2}=4\cdot2^n\).",
               r"So \(3^{2n+1}+2^{n+2}\equiv3\cdot2^n+4\cdot2^n=7\cdot2^n\equiv0\pmod7\). \(\blacksquare\)"],
              [r"\(3^{2n+1}=3\cdot9^n\) و \(9\equiv2\pmod7\)، إذن \(3^{2n+1}\equiv3\cdot2^n\pmod7\).",
               r"\(2^{n+2}=4\cdot2^n\).",
               r"إذن \(3^{2n+1}+2^{n+2}\equiv3\cdot2^n+4\cdot2^n=7\cdot2^n\equiv0\pmod7\). \(\blacksquare\)"])
    qs.append(Q('unit1', [3], r"Prove that \(7\mid3^{2n+1}+2^{n+2}\) for every integer \(n\ge0\).", S, 'proof'))
    S, a = q_legendre(2083, 2 * 3 * 5 * 7)
    qs.append(Q('leg', [1, 4, 1], r"(a) Show that 2083 is prime. (b) Evaluate \((210|2083)\). (c) Decide whether \(x^2\equiv210\pmod{2083}\) is solvable.", S, a[0]))
    st, S, a = q_crt([(5, 3, 6), (2, 9, 11), (3, 1, 7)])
    qs.append(Q('crt', [6], rf"Find all integers \(x\) with \({st}\).", S, a[0]))
    E.append({'id': 8, 'kind': 'practice', 'time': 120, 'bonus': None, 'qs': qs})
    return E
