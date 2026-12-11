"""Rewrite the 22 in-lesson boxes "In the sample exams" (Units 1-5, both languages) so that they point to the
new exams of Part Three. Every number quoted here is re-checked with SymPy before anything is written."""
import os, re
from math import factorial, gcd, isqrt
from sympy import totient, divisor_sigma, divisor_count, legendre_symbol, is_primitive_root, factorint
from sympy.ntheory.modular import crt
from engine import m

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ok(c, what):
    if not c:
        raise AssertionError(what)


def mt(s):
    return re.sub(r'\\\((.*?)\\\)', lambda x: m(x.group(1)), s)


# ---- checks of every number quoted below
ok(7 * (5 * 3 + 3) - 5 * (7 * 3 + 4) == 1, 'gcd comb')
for p in (1409, 1153, 1597, 1879):
    ok(isqrt(p) in (37, 33, 39, 43), f'isqrt {p}')
ok(isqrt(1409) == 37 and isqrt(1153) == 33 and isqrt(1597) == 39 and isqrt(1879) == 43, 'roots')
ok(5 * 3 % 12 == 3 and 3 * 7 % 17 == 4 and 4 * 7 % 9 == 1 and 3 * 9 % 10 == 7 and 2 * 7 % 9 == 5 and 7 * 8 % 11 == 1
   and 5 * 6 % 7 == 2 and 3 * 9 % 11 == 5 and 2 * 11 % 15 == 7, 'linear steps')
SYS = {'A': ([3, 7, 7], [12, 13, 17], 891, 2652), 'B': ([7, 9, 2], [9, 10, 7], 79, 630),
       'C': ([7, 8, 3], [9, 11, 14], 745, 1386), 'D': ([6, 9, 11], [7, 11, 15], 251, 1155)}
for k, (r, n, x, M) in SYS.items():
    ok(tuple(crt(n, r)) == (x, M), f'crt {k}')
ok(factorial(97) % 101 == 17 and factorial(14) % 29 == 12 and factorial(25) % 29 == 5, 'wilson values')
ok(factorial(63) % 71 == 70 and factorial(61) % 71 == 70, '71')
ok(sorted(n for n in range(1, 500) if divisor_count(n) == 9) == [36, 100, 196, 225, 256, 441, 484], 'd=9')
ok(min(n for n in range(1, 1000) if divisor_count(n) == 12) == 60, 'd=12')
ok(divisor_sigma(120) == 360 and divisor_sigma(2016) == 6552 and divisor_sigma(56896) == 130048, 'sigma')
ok(2 ** 23 - 1 == 47 * 178481 and 2 ** 17 - 1 == 131071, 'mersenne')
ok(factorint(70560) == {2: 5, 3: 2, 5: 1, 7: 2} and totient(70560) == 16128 and totient(75600) == 17280, 'phi')
ok(sorted(n for n in range(1, 200) if totient(n) == 12) == [13, 21, 26, 28, 36, 42], 'phi=12')
ok(pow(7, 9 ** 11, 100) == 7 and pow(2, pow(3, 2027, 20) + 20, 25) == 3 and pow(13, pow(17, 19, 40) + 40, 100) == 53, 'nested')
ok(pow(9, 2, 40) == 1 and pow(7, 4, 100) == 1 and pow(3, 4, 20) == 1, 'nested steps')
ok(pow(9, pow(11, 13, 400) + 400, 1000) == 809 and pow(7, pow(3, 2026, 400) + 400, 1000) == 607, 'mod 1000')
ok(all(is_primitive_root(g, n) for g, n in [(2, 29), (3, 31), (3, 50), (2, 37), (5, 47), (3, 43), (7, 22), (3, 34), (5, 18)]), 'roots')
ok(sorted(pow(2, k, 29) for k in range(1, 28) if gcd(k, 28) == 1) == [2, 3, 8, 10, 11, 14, 15, 18, 19, 21, 26, 27], 'roots 29')
ok(pow(3, 10, 50) != 1 and pow(3, 4, 50) != 1 and pow(3, 15, 31) != 1 and pow(3, 10, 31) != 1 and pow(3, 6, 31) != 1, 'test')
ok(legendre_symbol(330, 1409) == -1 and legendre_symbol(455, 1153) == 1 and legendre_symbol(910, 1597) == -1
   and legendre_symbol(286, 1879) == 1, 'legendre')
ok(all((n ** 4 + 324) == (n * n + 6 * n + 18) * (n * n - 6 * n + 18) for n in range(50)), 'n^4+324')
ok(all((n ** 5 - n) % 30 == 0 for n in range(50)) and all((3 ** (2 * n + 1) + 2 ** (n + 2)) % 7 == 0 for n in range(40)), 'div')

L = lambda en, ar: (en, ar)
BOXES = {
 'c01': [
  ([r"<strong>Sample A Q8:</strong> show that \(\gcd(5n+3,\,7n+4)=1\). The whole proof is the rule of this lesson: if \(d\mid a\) and \(d\mid b\), then \(d\) divides every combination \(xa+yb\). Here \(7(5n+3)-5(7n+4)=1\), so \(d\mid1\).",
    r"<strong>Practice Exam 8 Q4:</strong> \(7\mid3^{2n+1}+2^{n+2}\). Divisibility is rewritten as a congruence (Unit 2) and then checked."],
   [r"<strong>النموذج أ Q8:</strong> أثبت أن \(\gcd(5n+3,\,7n+4)=1\). البرهان كله هو قاعدة هذا الدرس: إذا كان \(d\mid a\) و \(d\mid b\) فإن \(d\) يقسم كل تركيب \(xa+yb\). وهنا \(7(5n+3)-5(7n+4)=1\)، إذن \(d\mid1\).",
    r"<strong>الاختبار التجريبي 8 Q4:</strong> \(7\mid3^{2n+1}+2^{n+2}\). تُكتب قابلية القسمة على صورة تطابق (الوحدة 2) ثم يُتحقق منها."]),
  ([r"<strong>Sample A Q5:</strong> every even perfect number \(n>6\) satisfies \(n\equiv4\pmod6\). The proof works with remainders: \(2\equiv-1\pmod3\), and \(p\) is odd, so \(n\equiv1\pmod3\) and \(n\equiv0\pmod2\).",
    r"<strong>Sample A Q6:</strong> 20 has no primitive root. One step is a cases-by-remainder fact: an odd \(a=2t+1\) has \(a^2=4t(t+1)+1\equiv1\pmod4\)."],
   [r"<strong>النموذج أ Q5:</strong> كل عدد تام زوجي \(n>6\) يحقق \(n\equiv4\pmod6\). البرهان يعتمد على البواقي: \(2\equiv-1\pmod3\) و \(p\) فردي، إذن \(n\equiv1\pmod3\) و \(n\equiv0\pmod2\).",
    r"<strong>النموذج أ Q6:</strong> العدد 20 ليس له جذر أولي. إحدى الخطوات حقيقة من نوع «الحالات حسب الباقي»: العدد الفردي \(a=2t+1\) يحقق \(a^2=4t(t+1)+1\equiv1\pmod4\)."]),
  ([r"The Euclidean algorithm is rarely asked on its own. It is the tool behind every inverse modulo a large number, which is a step of each CRT question (Sample A Q3, B Q2, C Q3, D Q1)."],
   [r"خوارزمية إقليدس نادراً ما تُطلب وحدها. لكنها أداة إيجاد المعكوس بمقياس كبير، وهذه خطوة في كل سؤال عن مبرهنة الباقي الصينية (النموذج أ Q3، ب Q2، ج Q3، د Q1)."]),
  ([r"<strong>Sample A Q8 (3 marks):</strong> \(\gcd(5n+3,\,7n+4)=1\). <strong>In short:</strong> the combination \(7(5n+3)-5(7n+4)=1\) is found by making the \(n\)-terms cancel; once a combination equals 1, the gcd is 1.",
    r"The same idea gives the inverse in a linear congruence: \(ax+my=1\) means \(ax\equiv1\pmod m\)."],
   [r"<strong>النموذج أ Q8 (3 درجات):</strong> \(\gcd(5n+3,\,7n+4)=1\). <strong>باختصار:</strong> نجد التركيب \(7(5n+3)-5(7n+4)=1\) بجعل حدود \(n\) تتلاشى؛ وإذا ساوى تركيبٌ العدد 1 فإن القاسم المشترك الأكبر 1.",
    r"والفكرة نفسها تعطي المعكوس في التطابق الخطي: \(ax+my=1\) يعني \(ax\equiv1\pmod m\)."]),
  ([r"Every Legendre question in Part Three starts by proving that \(p\) is prime, by trying the primes up to \(\sqrt p\):",
    r"<strong>Sample A Q1:</strong> 1409 (\(37^2=1369<1409<1444=38^2\), so the primes up to 37). <strong>Sample B Q4:</strong> 1153 (up to 33). <strong>Sample C Q2:</strong> 1597 (up to 39). <strong>Sample D Q3:</strong> 1879 (up to 43). Write every division with its remainder.",
    r"<strong>Practice Exam 5 Q3:</strong> \(\sqrt3\) is irrational; the key step is Lemma 1.7 (\(3\mid a^2\Rightarrow3\mid a\))."],
   [r"كل سؤال عن رمز ليجندر في الجزء الثالث يبدأ بإثبات أن \(p\) أولي، بتجربة الأعداد الأولية حتى \(\sqrt p\):",
    r"<strong>النموذج أ Q1:</strong> 1409 (\(37^2=1369<1409<1444=38^2\)، إذن الأعداد الأولية حتى 37). <strong>النموذج ب Q4:</strong> 1153 (حتى 33). <strong>النموذج ج Q2:</strong> 1597 (حتى 39). <strong>النموذج د Q3:</strong> 1879 (حتى 43). اكتب كل قسمة مع باقيها.",
    r"<strong>الاختبار التجريبي 5 Q3:</strong> \(\sqrt3\) غير نسبي؛ والخطوة الأساسية التمهيدية 1.7 (\(3\mid a^2\Rightarrow3\mid a\))."]),
  ([r"<strong>Sample B Bonus:</strong> \(n^4+324\) is composite for every \(n\ge1\). <strong>In short:</strong> \(n^4+324=(n^2+18)^2-(6n)^2=(n^2+6n+18)(n^2-6n+18)\), and \(n^2-6n+18=(n-3)^2+9>1\).",
    r"<strong>Practice Exam 6 Q1:</strong> if \(n\) is an even perfect number, then \(8n+1=(2^{p+1}-1)^2\) is a perfect square."],
   [r"<strong>النموذج ب Bonus:</strong> \(n^4+324\) مركّب لكل \(n\ge1\). <strong>باختصار:</strong> \(n^4+324=(n^2+18)^2-(6n)^2=(n^2+6n+18)(n^2-6n+18)\)، و \(n^2-6n+18=(n-3)^2+9>1\).",
    r"<strong>الاختبار التجريبي 6 Q1:</strong> إذا كان \(n\) عدداً تاماً زوجياً فإن \(8n+1=(2^{p+1}-1)^2\) مربع كامل."]),
  ([r"A linear congruence is a Diophantine equation in disguise: \(5x\equiv3\pmod{12}\) (Sample A Q3) is \(5x-12y=3\), and \(x=3,\ y=1\) is a solution."],
   [r"التطابق الخطي معادلة ديوفانتية في الحقيقة: \(5x\equiv3\pmod{12}\) (النموذج أ Q3) هو \(5x-12y=3\)، و \(x=3,\ y=1\) حل لها."]),
  ([r"Equations in more than two variables do not appear in Part Three. The Unit 1 items that do: a short gcd proof (Sample A Q8), a factoring trick (Sample B Bonus), divisibility for every \(n\) (Sample D Bonus, Practice Exam 8 Q4), and an irrationality proof (Practice Exam 5 Q3)."],
   [r"المعادلات في أكثر من متغيرين لا تظهر في الجزء الثالث. أما ما يظهر من الوحدة 1 فهو: برهان قصير عن القاسم المشترك الأكبر (النموذج أ Q8)، وحيلة تحليل (النموذج ب Bonus)، وقابلية القسمة لكل \(n\) (النموذج د Bonus، والاختبار التجريبي 8 Q4)، وبرهان عدم نسبية (الاختبار التجريبي 5 Q3)."]),
 ],
 'c02': [
  ([r"<strong>Sample A Q7:</strong> the last two digits of \(7^{9^{11}}\) (answer 07). <strong>Sample C Q7:</strong> \(2^{3^{2027}}\bmod25\) (answer 3). <strong>Sample D Q7:</strong> \(13^{17^{19}}\bmod100\) (answer 53).",
    r"They use Euler's theorem (Unit 4), but the method is this lesson's: (1) find a power that is \(\equiv1\), (2) divide the exponent by it, (3) keep only the remainder."],
   [r"<strong>النموذج أ Q7:</strong> آخر رقمين من \(7^{9^{11}}\) (الجواب 07). <strong>النموذج ج Q7:</strong> \(2^{3^{2027}}\bmod25\) (الجواب 3). <strong>النموذج د Q7:</strong> \(13^{17^{19}}\bmod100\) (الجواب 53).",
    r"تحتاج إلى مبرهنة أويلر (الوحدة 4)، لكن الطريقة طريقة هذا الدرس: (1) نجد قوة \(\equiv1\)، (2) نقسم الأس عليها، (3) نحتفظ بالباقي فقط."]),
  ([r"<strong>Sample D Bonus:</strong> \(30\mid n^5-n\). <strong>In short:</strong> \(30=2\cdot3\cdot5\); show \(n^5\equiv n\) modulo 2, 3 and 5 separately (Fermat), then combine.",
    r"<strong>Practice Exam 8 Q4:</strong> \(7\mid3^{2n+1}+2^{n+2}\). <strong>In short:</strong> \(9\equiv2\pmod7\), so \(3^{2n+1}=3\cdot9^n\equiv3\cdot2^n\), and the sum is \(\equiv7\cdot2^n\equiv0\)."],
   [r"<strong>النموذج د Bonus:</strong> \(30\mid n^5-n\). <strong>باختصار:</strong> \(30=2\cdot3\cdot5\)؛ نثبت \(n^5\equiv n\) بالمقاييس 2 و 3 و 5 كلٌّ على حدة (فيرما)، ثم نجمع.",
    r"<strong>الاختبار التجريبي 8 Q4:</strong> \(7\mid3^{2n+1}+2^{n+2}\). <strong>باختصار:</strong> \(9\equiv2\pmod7\)، إذن \(3^{2n+1}=3\cdot9^n\equiv3\cdot2^n\)، والمجموع \(\equiv7\cdot2^n\equiv0\)."]),
  ([r"Each CRT question in the sample exams starts with linear congruences:",
    r"<strong>Sample A:</strong> \(5x\equiv3\pmod{12}\Rightarrow x\equiv3\); \(3x\equiv4\pmod{17}\Rightarrow x\equiv7\). <strong>Sample B:</strong> \(4x\equiv1\pmod9\Rightarrow x\equiv7\). <strong>Sample C:</strong> \(7x\equiv1\pmod{11}\Rightarrow x\equiv8\). <strong>Sample D:</strong> \(2x\equiv7\pmod{15}\Rightarrow x\equiv11\).",
    r"The method: add multiples of the modulus to the right-hand side until it is divisible by the coefficient, then divide (allowed because the coefficient is coprime to the modulus)."],
   [r"كل سؤال عن مبرهنة الباقي الصينية في النماذج يبدأ بتطابقات خطية:",
    r"<strong>النموذج أ:</strong> \(5x\equiv3\pmod{12}\Rightarrow x\equiv3\)؛ \(3x\equiv4\pmod{17}\Rightarrow x\equiv7\). <strong>النموذج ب:</strong> \(4x\equiv1\pmod9\Rightarrow x\equiv7\). <strong>النموذج ج:</strong> \(7x\equiv1\pmod{11}\Rightarrow x\equiv8\). <strong>النموذج د:</strong> \(2x\equiv7\pmod{15}\Rightarrow x\equiv11\).",
    r"الطريقة: نضيف مضاعفات المقياس إلى الطرف الأيمن حتى يقبل القسمة على المعامل، ثم نقسم (وهذا مسموح لأن المعامل أولي مع المقياس)."]),
  ([r"A CRT system appears in all four sample exams:",
    r"<strong>Sample A Q3:</strong> \(x\equiv891\pmod{2652}\). <strong>Sample B Q2:</strong> \(x\equiv79\pmod{630}\). <strong>Sample C Q3:</strong> \(x\equiv745\pmod{1386}\). <strong>Sample D Q1:</strong> \(x\equiv251\pmod{1155}\).",
    r"Always finish with a check: substitute \(x\) in each of the original congruences."],
   [r"نظام مبرهنة الباقي الصينية يظهر في النماذج الأربعة كلها:",
    r"<strong>النموذج أ Q3:</strong> \(x\equiv891\pmod{2652}\). <strong>النموذج ب Q2:</strong> \(x\equiv79\pmod{630}\). <strong>النموذج ج Q3:</strong> \(x\equiv745\pmod{1386}\). <strong>النموذج د Q1:</strong> \(x\equiv251\pmod{1155}\).",
    r"اختم دائماً بالتحقق: عوّض \(x\) في كل تطابق من التطابقات الأصلية."]),
 ],
 'c03': [
  ([r"A Wilson question is in every sample exam:",
    r"<strong>Sample A Q2:</strong> \(97!\bmod101=17\). <strong>Sample B Q5:</strong> \(\left[\left(\frac{p-1}2\right)!\right]^2\equiv-1\) when \(p\equiv1\pmod4\), then \(x^2\equiv-1\pmod{29}\) with \(x=14!\equiv12\). <strong>Sample C Q4:</strong> \(6(p-4)!\equiv1\), then \(25!\bmod29=5\). <strong>Sample D Q5:</strong> \((p-1)!\equiv p-1\pmod{\tfrac{p(p-1)}2}\).",
    r"<strong>Practice Exam 5 Q2:</strong> \(63!\) and \(61!\) modulo 71 (both are \(\equiv70\)). The trick is always \(p-k\equiv-k\)."],
   [r"سؤال عن مبرهنة ويلسون موجود في كل نموذج:",
    r"<strong>النموذج أ Q2:</strong> \(97!\bmod101=17\). <strong>النموذج ب Q5:</strong> \(\left[\left(\frac{p-1}2\right)!\right]^2\equiv-1\) عندما \(p\equiv1\pmod4\)، ثم \(x^2\equiv-1\pmod{29}\) مع \(x=14!\equiv12\). <strong>النموذج ج Q4:</strong> \(6(p-4)!\equiv1\)، ثم \(25!\bmod29=5\). <strong>النموذج د Q5:</strong> \((p-1)!\equiv p-1\pmod{\tfrac{p(p-1)}2}\).",
    r"<strong>الاختبار التجريبي 5 Q2:</strong> \(63!\) و \(61!\) بالمقياس 71 (كلاهما \(\equiv70\)). والحيلة دائماً \(p-k\equiv-k\)."]),
  ([r"<strong>Sample B Q7:</strong> all \(n\) with \(d(n)=12\): \(12=12=6\times2=4\times3=3\times2\times2\), so \(n=p^{11},\ p^5q,\ p^3q^2,\ p^2qr\); the smallest is 60.",
    r"<strong>Sample D Q8:</strong> all \(n<500\) with \(d(n)=9\): \(36,100,196,225,256,441,484\).",
    r"<strong>Practice Exam 4 Q4:</strong> \(\sigma(120)=360\). <strong>Practice Exam 8 Q1:</strong> the product of the divisors of \(n\) is \(n^{d(n)/2}\)."],
   [r"<strong>النموذج ب Q7:</strong> كل \(n\) مع \(d(n)=12\): \(12=12=6\times2=4\times3=3\times2\times2\)، إذن \(n=p^{11},\ p^5q,\ p^3q^2,\ p^2qr\)؛ وأصغرها 60.",
    r"<strong>النموذج د Q8:</strong> كل \(n<500\) مع \(d(n)=9\): \(36,100,196,225,256,441,484\).",
    r"<strong>الاختبار التجريبي 4 Q4:</strong> \(\sigma(120)=360\). <strong>الاختبار التجريبي 8 Q1:</strong> حاصل ضرب قواسم \(n\) هو \(n^{d(n)/2}\)."]),
 ],
 'c04': [
  ([r"<strong>Sample D Q2:</strong> \(n\) is perfect exactly when \(\sum_{d\mid n}\frac1d=2\); then \(56896=7\times8128\) is not perfect (\(\sigma(56896)=130048\)).",
    r"<strong>Practice Exam 3 Q2:</strong> even perfect numbers are triangular. <strong>Practice Exam 7 Q2:</strong> \(\sigma(2016)=6552\), so 2016 is not perfect."],
   [r"<strong>النموذج د Q2:</strong> يكون \(n\) تاماً إذا وفقط إذا \(\sum_{d\mid n}\frac1d=2\)؛ ومنه \(56896=7\times8128\) ليس تاماً (\(\sigma(56896)=130048\)).",
    r"<strong>الاختبار التجريبي 3 Q2:</strong> الأعداد التامة الزوجية مثلثية. <strong>الاختبار التجريبي 7 Q2:</strong> \(\sigma(2016)=6552\)، إذن 2016 ليس تاماً."]),
  ([r"<strong>Sample B Q1:</strong> Euclid's theorem, then: \(2^{17}-1=131071\) is prime, so \(2^{16}\cdot131071\) is perfect. The steps of the proof: \(\sigma(2^{k-1})=2^k-1\) (geometric sum); \(\sigma(q)=q+1=2^k\) (\(q\) prime); \(\gcd(2^{k-1},q)=1\); multiply.",
    r"<strong>Sample C Q5:</strong> if \(2^k-1\) is prime then \(k\) is prime; and \(2^{22}(2^{23}-1)\) is not perfect, because \(2^{23}-1=47\times178481\).",
    r"<strong>Sample A Q5:</strong> every even perfect number \(n>6\) is \(\equiv4\pmod6\)."],
   [r"<strong>النموذج ب Q1:</strong> مبرهنة إقليدس، ثم: \(2^{17}-1=131071\) أولي، إذن \(2^{16}\cdot131071\) تام. خطوات البرهان: \(\sigma(2^{k-1})=2^k-1\) (متتالية هندسية)؛ \(\sigma(q)=q+1=2^k\) (\(q\) أولي)؛ \(\gcd(2^{k-1},q)=1\)؛ ثم الضرب.",
    r"<strong>النموذج ج Q5:</strong> إذا كان \(2^k-1\) أولياً فإن \(k\) أولي؛ و \(2^{22}(2^{23}-1)\) ليس تاماً لأن \(2^{23}-1=47\times178481\).",
    r"<strong>النموذج أ Q5:</strong> كل عدد تام زوجي \(n>6\) يحقق \(n\equiv4\pmod6\)."]),
  ([r"<strong>Sample A Q4:</strong> the definition of \(\phi\), then \(\phi(70560)\): \(70560=2^5\cdot3^2\cdot5\cdot7^2\), so \(\phi=16\cdot6\cdot4\cdot42=16128\).",
    r"<strong>Sample C Q1:</strong> \(\phi(n)=12\) exactly for \(n=13,21,26,28,36,42\). <strong>Practice Exam 2 Q1:</strong> \(\phi(75600)=17280\).",
    r"Write the factorization step by step, then apply the formula to each prime power."],
   [r"<strong>النموذج أ Q4:</strong> تعريف \(\phi\)، ثم \(\phi(70560)\): \(70560=2^5\cdot3^2\cdot5\cdot7^2\)، إذن \(\phi=16\cdot6\cdot4\cdot42=16128\).",
    r"<strong>النموذج ج Q1:</strong> \(\phi(n)=12\) بالضبط عندما \(n=13,21,26,28,36,42\). <strong>الاختبار التجريبي 2 Q1:</strong> \(\phi(75600)=17280\).",
    r"اكتب التحليل خطوة بخطوة، ثم طبّق الصيغة على كل قوة لعدد أولي."]),
  ([r"<strong>Sample B Q6:</strong> \(\phi(5n)=4\phi(n)\) if \(5\nmid n\), and \(5\phi(n)\) if \(5\mid n\) (write \(n=5^km\)). <strong>Sample D Q6:</strong> \(m\mid n\Rightarrow\phi(m)\mid\phi(n)\).",
    r"<strong>Practice Exam 1 Q4:</strong> \(\phi(n^2)=n\phi(n)\). <strong>Practice Exam 7 Q1:</strong> the numbers coprime to \(n\) in \(1,\dots,n\) add up to \(\frac{n\phi(n)}2\)."],
   [r"<strong>النموذج ب Q6:</strong> \(\phi(5n)=4\phi(n)\) إذا كان \(5\nmid n\)، و \(5\phi(n)\) إذا كان \(5\mid n\) (نكتب \(n=5^km\)). <strong>النموذج د Q6:</strong> \(m\mid n\Rightarrow\phi(m)\mid\phi(n)\).",
    r"<strong>الاختبار التجريبي 1 Q4:</strong> \(\phi(n^2)=n\phi(n)\). <strong>الاختبار التجريبي 7 Q1:</strong> مجموع الأعداد الأولية مع \(n\) من \(1,\dots,n\) يساوي \(\frac{n\phi(n)}2\)."]),
  ([r"<strong>Sample A Q7:</strong> \(7^{9^{11}}\bmod100\). \(\phi(100)=40\); \(9^2=81\equiv1\pmod{40}\), so \(9^{11}\equiv9\); and \(7^4=2401\equiv1\pmod{100}\), so \(7^9\equiv7\): the last two digits are 07.",
    r"<strong>Sample C Q7:</strong> \(2^{3^{2027}}\bmod25=3\). <strong>Sample D Q7:</strong> \(13^{17^{19}}\bmod100=53\). <strong>Practice Exams 2 Q6 and 6 Q4:</strong> the same method modulo 1000 (answers 809 and 607)."],
   [r"<strong>النموذج أ Q7:</strong> \(7^{9^{11}}\bmod100\). \(\phi(100)=40\)؛ \(9^2=81\equiv1\pmod{40}\)، إذن \(9^{11}\equiv9\)؛ و \(7^4=2401\equiv1\pmod{100}\)، إذن \(7^9\equiv7\): آخر رقمين 07.",
    r"<strong>النموذج ج Q7:</strong> \(2^{3^{2027}}\bmod25=3\). <strong>النموذج د Q7:</strong> \(13^{17^{19}}\bmod100=53\). <strong>الاختباران التجريبيان 2 Q6 و 6 Q4:</strong> الطريقة نفسها بالمقياس 1000 (الجوابان 809 و 607)."]),
 ],
 'c05': [
  ([r"<strong>Sample A Q6:</strong> 20 has no primitive root: every unit satisfies \(a^4\equiv1\pmod{20}\), and \(4<\phi(20)=8\). <strong>Practice Exam 2 Q3:</strong> the same for 35 (\(a^{12}\equiv1\), \(12<24\)). <strong>Practice Exam 5 Q1:</strong> \(2^k\) with \(k\ge3\).",
    r"<strong>Sample B Q3(b):</strong> from the primitive root 2 modulo 29, the others are \(2^k\) with \(\gcd(k,28)=1\): \(2,3,8,10,11,14,15,18,19,21,26,27\)."],
   [r"<strong>النموذج أ Q6:</strong> العدد 20 ليس له جذر أولي: كل وحدة تحقق \(a^4\equiv1\pmod{20}\)، و \(4<\phi(20)=8\). <strong>الاختبار التجريبي 2 Q3:</strong> الأمر نفسه مع 35 (\(a^{12}\equiv1\)، \(12<24\)). <strong>الاختبار التجريبي 5 Q1:</strong> \(2^k\) مع \(k\ge3\).",
    r"<strong>النموذج ب Q3(b):</strong> من الجذر الأولي 2 بالمقياس 29 تكون البقية \(2^k\) مع \(\gcd(k,28)=1\): \(2,3,8,10,11,14,15,18,19,21,26,27\)."]),
  ([r"<strong>Sample D Q4:</strong> prove the primitive-root test, then show that 3 is a primitive root modulo 50: \(\phi(50)=20=2^2\cdot5\), so check \(3^{10}\) and \(3^4\) only.",
    r"<strong>Sample C Q6:</strong> 3 modulo 31 (\(\phi=30\): check \(3^{15},3^{10},3^6\)). <strong>Practice Exams:</strong> 2 mod 37, 5 mod 47, 3 mod 43, 7 mod 22, 3 mod 34, 5 mod 18."],
   [r"<strong>النموذج د Q4:</strong> برهان اختبار الجذر الأولي، ثم إثبات أن 3 جذر أولي بالمقياس 50: \(\phi(50)=20=2^2\cdot5\)، إذن نفحص \(3^{10}\) و \(3^4\) فقط.",
    r"<strong>النموذج ج Q6:</strong> 3 بالمقياس 31 (\(\phi=30\): نفحص \(3^{15},3^{10},3^6\)). <strong>الاختبارات التجريبية:</strong> 2 بالمقياس 37، و 5 بالمقياس 47، و 3 بالمقياس 43، و 7 بالمقياس 22، و 3 بالمقياس 34، و 5 بالمقياس 18."]),
  ([r"A Legendre question is in every sample exam: <strong>A Q1</strong> \((330|1409)=-1\), no solution; <strong>B Q4</strong> \((455|1153)=1\), a solution exists; <strong>C Q2</strong> \((910|1597)=-1\); <strong>D Q3</strong> \((286|1879)=1\).",
    r"Part (c) asks only whether \(x^2\equiv a\pmod p\) is solvable: the value of the symbol answers it, and you are not asked to find \(x\)."],
   [r"سؤال رمز ليجندر موجود في كل نموذج: <strong>أ Q1</strong> \((330|1409)=-1\)، لا حل؛ <strong>ب Q4</strong> \((455|1153)=1\)، يوجد حل؛ <strong>ج Q2</strong> \((910|1597)=-1\)؛ <strong>د Q3</strong> \((286|1879)=1\).",
    r"الجزء (c) يسأل فقط هل للتطابق \(x^2\equiv a\pmod p\) حل: قيمة الرمز تجيب عن ذلك، ولا يُطلب منك إيجاد \(x\)."]),
 ],
}


def main():
    n = 0
    for c, boxes in BOXES.items():
        for lang, k in (('en', 0), ('ar', 1)):
            path = f'{ROOT}/src/{lang}/{c}.html'
            s = open(path, encoding='utf-8').read()
            found = list(re.finditer(r'<section class="box exam">(.*?)</section>', s, re.S))
            assert len(found) == len(boxes), (c, lang, len(found), len(boxes))
            out, last = [], 0
            for mm, b in zip(found, boxes):
                lab = re.match(r'<div class="lab">.*?</div>', mm.group(1)).group(0)
                items = ''.join(f'<li>{mt(x)}</li>\n' for x in b[k])
                out.append(s[last:mm.start()] + f'<section class="box exam">{lab}<div class="in"><ul>\n{items}</ul>\n</div></section>')
                last = mm.end(); n += 1
            out.append(s[last:])
            open(path, 'w', encoding='utf-8').write(''.join(out))
    print('rewrote', n, 'boxes')


if __name__ == '__main__':
    main()
