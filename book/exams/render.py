"""Write src/{en,ar}/c10.html (sample finals) and c11.html (practice exams) from content.py,
and exams/answers.json (every final answer plus the list of SymPy checks that passed)."""
import json, os, re
import engine
from content import exams

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR_LETTER = {'A': 'أ', 'B': 'ب', 'C': 'ج', 'D': 'د'}
TYPES = [  # tag, English, Arabic
    ('crt', 'System of congruences with coefficients (CRT)', 'نظام تطابقات بمعاملات (مبرهنة الباقي الصينية)'),
    ('leg', 'Primality of a large prime + Legendre symbol + solvability', 'إثبات أن عدداً كبيراً أولي + رمز ليجندر + وجود الحل'),
    ('perf', 'Perfect numbers and σ', 'الأعداد التامة و σ'),
    ('root', 'Primitive roots (test, list, or non-existence)', 'الجذور الأولية (الاختبار، القائمة، أو عدم الوجود)'),
    ('wil', "Wilson's theorem (a factorial modulo p, or a proof)", 'مبرهنة ويلسون (مضروب بمقياس p، أو برهان)'),
    ('phi', r'The function \(\phi\) (value, equation, or proof)', r'الدالة \(\phi\) (قيمة، معادلة، أو برهان)'),
    ('nest', 'Nested exponents (Euler)', 'الأسس المتداخلة (أويلر)'),
    ('dn', r'Divisor counting \(d(n)\)', r'عدد القواسم \(d(n)\)'),
    ('unit1', 'A short proof from Unit 1 or 2', 'برهان قصير من الوحدة 1 أو 2'),
]
L = {
    'en': dict(dir='ltr', lab_q='Exercises', lab_idea='The idea', lab_warn='Common mistakes', lab_tab='Table',
               lab_steps='Step by step', q='Q', marks='marks', mark='mark', bonus='Bonus', minutes='minutes'),
    'ar': dict(dir='rtl', lab_q='أسئلة تدريب', lab_idea='الفكرة ببساطة', lab_warn='أخطاء شائعة', lab_tab='جدول',
               lab_steps='خطوات الفهم', q='Q', marks='درجة', mark='درجة', bonus='Bonus', minutes='دقيقة'),
}


def mt(s):
    return re.sub(r'\\\((.*?)\\\)', lambda x: engine.m(x.group(1)), s)


def exam_name(e, lang):
    if e['kind'] == 'sample':
        return f"Sample Final Exam {e['id']}" if lang == 'en' else f"نموذج الاختبار النهائي {AR_LETTER[e['id']]}"
    return f"Practice Exam {e['id']}" if lang == 'en' else f"الاختبار التجريبي {e['id']}"


def qlabel(e, i):
    return 'Bonus' if e['bonus'] == i else f'Q{i + 1 - (1 if e["bonus"] is not None and i > e["bonus"] else 0)}'


def totals(e):
    main = sum(sum(q['marks']) for i, q in enumerate(e['qs']) if i != e['bonus'])
    bonus = sum(e['qs'][e['bonus']]['marks']) if e['bonus'] is not None else 0
    return main, bonus


def marks_txt(mk):
    tot = sum(mk)
    s = '+'.join(map(str, mk)) if len(mk) > 1 else str(tot)
    return f'({s} {"mark" if tot == 1 and len(mk) == 1 else "marks"})'


def exam_html(e, n, lang):
    T = L[lang]
    main, bonus = totals(e)
    if lang == 'en':
        info = f"The questions ({e['time']} minutes, {main} marks" + (f" + {bonus} bonus" if bonus else '') + ')'
        summ = (f"Detailed solution of Sample Exam {e['id']}" if e['kind'] == 'sample' else f"Model answers: Practice Exam {e['id']}")
    else:
        info = f"الأسئلة ({e['time']} دقيقة، {main} درجة" + (f" + {bonus} Bonus" if bonus else '') + ')'
        summ = (f"الحل المفصّل لاختبار النموذج {AR_LETTER[e['id']]}" if e['kind'] == 'sample' else f"نموذج الإجابة — الاختبار التجريبي {e['id']}")
    out = [f'<h2 id="i{n}"><span class="n">{n}</span>{exam_name(e, lang)}</h2>\n',
           f'<section class="box q"><div class="lab">{T["lab_q"]} <b>{info}</b></div><div class="in"><div class="en" dir="ltr">']
    order = [i for i in range(len(e['qs'])) if i != e['bonus']] + ([e['bonus']] if e['bonus'] is not None else [])
    for i in order:
        q = e['qs'][i]
        out.append(f'<p><strong>{qlabel(e, i)} {marks_txt(q["marks"])}</strong> {q["q"]}</p>\n')
    out.append('</div></div></section>')
    out.append(f'<details class="box sol"><summary>{summ}</summary><div class="in">')
    for i in order:
        q = e['qs'][i]
        lines = q['S'].en if lang == 'en' else q['S'].ar
        out.append(f'<p><span class="st ml" dir="ltr"><strong>{qlabel(e, i)}:</strong></span>' + ''.join(lines) + '</p>\n')
    out.append('</div></details>')
    return ''.join(out)


def box(cls, lab, title, inner):
    return f'<section class="box {cls}"><div class="lab">{lab} <b>{title}</b></div><div class="in">{inner}</div></section>'


def c10_intro(E, lang):
    T = L[lang]
    S = [e for e in E if e['kind'] == 'sample']
    where = {}
    for e in S:
        for i, q in enumerate(e['qs']):
            where.setdefault(q['tag'], {})[e['id']] = qlabel(e, i)
    in_all = [t for t, *_ in TYPES if len(where.get(t, {})) == len(S)]
    head = ''.join(f'<th>{"Sample " + e["id"] if lang == "en" else "النموذج " + AR_LETTER[e["id"]]}</th>' for e in S)
    rows = ''
    for t, en, ar in TYPES:
        cells = ''
        for e in S:
            v = where.get(t, {}).get(e['id'], '—')
            cells += f'<td><bdi dir="ltr">{v}</bdi></td>' if lang == 'ar' and v != '—' else f'<td>{v}</td>'
        rows += f'<tr><td>{mt(en if lang == "en" else ar)}</td>{cells}</tr>\n'
    table = f'<div class="tw"><table><thead><tr><th>{"Type" if lang == "en" else "النوع"}</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
    k = len(in_all)
    if lang == 'en':
        idea = ('<ul><li>Four <strong>sample final exams</strong> (A, B, C and D), each followed by a complete step-by-step solution.</li>'
                '<li>The exams differ in length, time and marks. Set a timer, write your answers in full, and only then open the solution.</li>'
                '<li>Every numerical answer in this part was checked by computer algebra (SymPy).</li></ul>')
        warn = ('<ul><li>Every question needs written working: a bare final number is not an answer.</li>'
                '<li>Before using a theorem, check its conditions (a prime modulus, coprime moduli, <span class="m" dir="ltr">\\(\\gcd(a,m)=1\\)</span>) and say that you checked them.</li></ul>')
        tab_title = 'Where each type of question appears in Samples A–D'
        note = f'<p><strong>{k} question types appear in all four sample exams</strong>; the others appear in two or three of them.</p>'
        steps = ('<ol><li><strong>CRT:</strong> turn each congruence into <span class="m" dir="ltr">\\(x\\equiv r_i\\)</span>, check the moduli are pairwise coprime, then <span class="m" dir="ltr">\\(M_i\\)</span>, the inverses <span class="m" dir="ltr">\\(b_i\\)</span>, the sum, and a check.</li>'
                 '<li><strong>Legendre:</strong> prove primality by trial division up to <span class="m" dir="ltr">\\(\\sqrt p\\)</span>, factor the top, and use reciprocity and the rules for <span class="m" dir="ltr">\\((-1|p)\\)</span> and <span class="m" dir="ltr">\\((2|p)\\)</span>.</li>'
                 '<li><strong>Primitive roots:</strong> the primitive-root test needs only <span class="m" dir="ltr">\\(g^{\\phi(m)/q}\\)</span> for the primes <span class="m" dir="ltr">\\(q\\mid\\phi(m)\\)</span>; the other roots are <span class="m" dir="ltr">\\(g^k\\)</span> with <span class="m" dir="ltr">\\(\\gcd(k,\\phi(m))=1\\)</span>.</li>'
                 '<li><strong>Wilson:</strong> write the missing factors as <span class="m" dir="ltr">\\(p-k\\equiv-k\\)</span>.</li>'
                 '<li><strong>Nested exponents:</strong> reduce the exponent modulo <span class="m" dir="ltr">\\(\\phi(N)\\)</span> (or modulo the order), then compute.</li></ol>')
    else:
        idea = ('<ul><li>أربعة <strong>نماذج اختبارات نهائية</strong> (أ، ب، ج، د)، يتبع كلاً منها حل كامل خطوة بخطوة.</li>'
                '<li>تختلف النماذج في الطول والزمن والدرجات. اضبط المؤقّت، واكتب إجابتك كاملة، ثم افتح الحل.</li>'
                '<li>كل جواب عددي في هذا الجزء تم التحقق منه حاسوبياً (SymPy).</li></ul>')
        warn = ('<ul><li>كل سؤال يحتاج خطوات مكتوبة: الرقم النهائي وحده ليس إجابة.</li>'
                '<li>قبل استخدام أي مبرهنة تحقّق من شروطها (مقياس أولي، مقاييس أولية فيما بينها، <span class="m" dir="ltr">\\(\\gcd(a,m)=1\\)</span>) واذكر أنك تحققت منها.</li></ul>')
        tab_title = 'أين يظهر كل نوع من الأسئلة في النماذج أ–د'
        note = f'<p><strong>{k} أنواع من الأسئلة تظهر في النماذج الأربعة كلها</strong>، والبقية في نموذجين أو ثلاثة.</p>'
        steps = ('<ol><li><strong>مبرهنة الباقي الصينية:</strong> حوّل كل تطابق إلى <span class="m" dir="ltr">\\(x\\equiv r_i\\)</span>، وتحقق أن المقاييس أولية فيما بينها، ثم <span class="m" dir="ltr">\\(M_i\\)</span> والمعكوسات <span class="m" dir="ltr">\\(b_i\\)</span> والمجموع والتحقق.</li>'
                 '<li><strong>ليجندر:</strong> أثبت أن العدد أولي بالقسمة على الأعداد الأولية حتى <span class="m" dir="ltr">\\(\\sqrt p\\)</span>، وحلّل البسط، واستخدم قانون التعاكس وقاعدتي <span class="m" dir="ltr">\\((-1|p)\\)</span> و <span class="m" dir="ltr">\\((2|p)\\)</span>.</li>'
                 '<li><strong>الجذور الأولية:</strong> اختبار الجذر الأولي يحتاج فقط <span class="m" dir="ltr">\\(g^{\\phi(m)/q}\\)</span> للأعداد الأولية <span class="m" dir="ltr">\\(q\\mid\\phi(m)\\)</span>؛ وبقية الجذور هي <span class="m" dir="ltr">\\(g^k\\)</span> مع <span class="m" dir="ltr">\\(\\gcd(k,\\phi(m))=1\\)</span>.</li>'
                 '<li><strong>ويلسون:</strong> اكتب العوامل الناقصة على الصورة <span class="m" dir="ltr">\\(p-k\\equiv-k\\)</span>.</li>'
                 '<li><strong>الأسس المتداخلة:</strong> اختزل الأس بالمقياس <span class="m" dir="ltr">\\(\\phi(N)\\)</span> (أو بالرتبة)، ثم احسب.</li></ol>')
    return (box('idea', T['lab_idea'], 'What is in this chapter?' if lang == 'en' else 'ماذا في هذا الفصل؟', idea)
            + box('warn', T['lab_warn'], 'Before you start' if lang == 'en' else 'قبل أن تبدأ', warn)
            + box('map', T['lab_tab'], tab_title, note + table)
            + box('steps', T['lab_steps'], 'What to focus on' if lang == 'en' else 'على ماذا تركّز', steps)), where, in_all


def c11_intro(E, lang):
    P = [e for e in E if e['kind'] == 'practice']
    times = sorted({e['time'] for e in P})
    if lang == 'en':
        inner = (f'<ul><li><strong>{len(P)} practice exams</strong> of different lengths ({times[0]}–{times[-1]} minutes). Each mixes questions from all five units.</li>'
                 '<li>Each exam is followed by model answers. Write your own solution first, in full, then compare it line by line.</li>'
                 '<li>Every numerical answer was checked by computer algebra (SymPy).</li></ul>')
        return box('idea', L[lang]['lab_idea'], 'About these practice exams', inner)
    inner = (f'<ul><li><strong>{len(P)} اختبارات تجريبية</strong> بأطوال مختلفة ({times[0]}–{times[-1]} دقيقة)، وكل اختبار يمزج أسئلة من الوحدات الخمس.</li>'
             '<li>بعد كل اختبار نموذج إجابة. اكتب حلك كاملاً أولاً، ثم قارنه سطراً بسطر.</li>'
             '<li>كل جواب عددي تم التحقق منه حاسوبياً (SymPy).</li></ul>')
    return box('idea', L[lang]['lab_idea'], 'عن هذه الاختبارات التجريبية', inner)


def page(path, lang, h1, sub, intro, body, navs):
    old = open(path, encoding='utf-8').read()
    head = old[:old.index('<body>') + len('<body>')]
    head = re.sub(r'<title>.*?</title>', f'<title>{h1}</title>', head)
    tail = old[old.index('</main>'):]
    btn = re.search(r'<button[^>]*class="theme"[^>]*></button>', old).group(0)
    nav = ''.join(f'<a href="#i{i + 1}">{t}</a>' for i, t in enumerate(navs))
    html = (head + f'\n<header class="top"><div class="wrap"><h1>{h1}</h1><p class="sub">{sub}</p></div></header>\n'
            f'<nav class="toc"><div class="wrap tbar"><div class="scroll">{nav}</div>{btn}</div></nav>\n'
            f'<main class="wrap">{intro}{body}' + tail)
    open(path, 'w', encoding='utf-8').write(html)


def main():
    E = exams()
    S = [e for e in E if e['kind'] == 'sample']
    P = [e for e in E if e['kind'] == 'practice']
    info = {}
    for lang in ('en', 'ar'):
        intro, where, in_all = c10_intro(E, lang)
        info = {'where': where, 'in_all': in_all}
        body = ''.join(exam_html(e, i + 1, lang) for i, e in enumerate(S))
        page(f'{ROOT}/src/{lang}/c10.html', lang,
             'Solved Sample Final Exams' if lang == 'en' else 'نماذج اختبارات نهائية محلولة',
             'Four sample exams with detailed step-by-step solutions' if lang == 'en' else 'أربعة نماذج بحلول مفصّلة خطوة بخطوة',
             intro, body, [exam_name(e, lang) for e in S])
        body = ''.join(exam_html(e, i + 1, lang) for i, e in enumerate(P))
        page(f'{ROOT}/src/{lang}/c11.html', lang,
             'Practice Exams' if lang == 'en' else 'اختبارات تجريبية',
             'Eight exams with model answers' if lang == 'en' else 'ثمانية اختبارات مع نموذج الإجابة',
             c11_intro(E, lang), body, [exam_name(e, lang) for e in P])
    man = {'exams': [{'exam': exam_name(e, 'en'), 'time_min': e['time'], 'marks': totals(e),
                      'questions': [{'label': qlabel(e, i), 'type': q['tag'], 'marks': q['marks'], 'answer': q['answer']}
                                    for i, q in enumerate(e['qs'])]} for e in E],
           'recurring_types_in_all_samples': info['in_all'],
           'sympy_checks_passed': len(engine.CHECKS), 'checks': engine.CHECKS}
    json.dump(man, open(f'{ROOT}/exams/answers.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('exams written;', len(engine.CHECKS), 'SymPy checks passed; types in all samples:', info['in_all'])


if __name__ == '__main__':
    main()
