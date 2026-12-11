"""Full print cover (back + spine + front) for each language, sized by the KDP formula from the final page count
of the print edition.

    width  = bleed + trim width + spine + trim width + bleed      height = bleed + trim height + bleed
    spine  = pages x paper thickness   (KDP: white 0.002252 in/page, cream 0.0025 in/page, colour 0.002347 in/page)

The artwork is vector (no raster images), so the PDF has no resolution limit; a 300 ppi PNG is written alongside
for checking. Usage: make_cover.py [white|cream|color]   (default: white, see TODO_AUTHOR.md)
"""
import json, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import os

sys.path.insert(0, str(Path(__file__).parent))
import book_meta as META
from cover_art import spiral_svg

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT.parent / 'dist'
CHROME = os.environ.get('CHROMIUM') or '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'
PAPER = {'white': 0.002252, 'cream': 0.0025, 'color': 0.002347}
TRIM_W, TRIM_H, BLEED = 8.27, 11.69, 0.125  # A4 in inches
IN = 25.4

BACK = {
    'en': ('A complete first course in elementary number theory, written for students and for self-learners.',
           ['Five units, 45 lessons: divisibility and primes, congruences and the Chinese Remainder Theorem, Fermat and Wilson, perfect numbers and Euler’s function, primitive roots and quadratic reciprocity.',
            'Every idea in plain words first, then the formal statement and a complete proof.',
            'Hundreds of worked examples, with every step on its own line.',
            'A review part: summary, key proofs, answer templates and a formula sheet.',
            'Four solved sample finals and eight practice exams; every numerical answer checked by computer.']),
    'ar': ('مقرر أول كامل في نظرية الأعداد الأولية، كُتب للطالب الجامعي وللدارس الذاتي.',
           ['خمس وحدات في 45 درساً: القسمة والأعداد الأولية، والتطابق ومبرهنة الباقي الصينية، وفيرما وويلسون، والأعداد التامة ودالة أويلر، والجذور الأولية وقانون التبادل التربيعي.',
            'كل فكرة تُشرح أولاً بلغة بسيطة، ثم الصيغة الرسمية والبرهان الكامل.',
            'مئات الأمثلة المحلولة، كل خطوة في سطر مستقل.',
            'جزء للمراجعة: ملخص، وأهم الإثباتات، وقوالب الإجابة، وورقة القوانين.',
            'أربعة نماذج اختبارات نهائية محلولة وثمانية اختبارات تجريبية؛ وكل جواب عددي تم التحقق منه حاسوبياً.']),
}


def cover_html(lang, pages, paper):
    L = META.LANG[lang]
    spine = pages * PAPER[paper]
    W = 2 * BLEED + 2 * TRIM_W + spine
    H = 2 * BLEED + TRIM_H
    wmm, hmm, smm, bmm, tw = W * IN, H * IN, spine * IN, BLEED * IN, TRIM_W * IN
    # panel x positions (mm). Left-to-right books: back | spine | front. Right-to-left (Arabic): front | spine | back.
    left = (bmm, bmm + tw)
    sp = (bmm + tw, bmm + tw + smm)
    right = (bmm + tw + smm, bmm + 2 * tw + smm)
    front, back = (right, left) if lang == 'en' else (left, right)
    d = 'rtl' if lang == 'ar' else 'ltr'
    art = spiral_svg(wmm, hmm, (front[0] + front[1]) / 2, bmm + TRIM_H * IN * 0.68, 92)
    art_back = spiral_svg(wmm, hmm, (back[0] + back[1]) / 2, bmm + TRIM_H * IN * 0.80, 60, n_max=700)
    blurb, bullets = BACK[lang]
    second = 'NUMBER THEORY' if lang == 'ar' else 'A COMPLETE STUDY GUIDE'
    spine_text = f'{L["title"]} &nbsp;·&nbsp; {L["author"]}'
    show_spine_text = pages >= 100 and smm >= 9  # KDP allows spine text from 100 pages on; leave room at the edges
    rot = 'rotate(90deg)' if lang == 'en' else 'rotate(-90deg)'
    return f'''<!DOCTYPE html><html lang="{lang}" dir="{d}"><head><meta charset="utf-8">
<link rel="stylesheet" href="../fonts/fonts.css">
<style>
@page {{ size: {wmm:.3f}mm {hmm:.3f}mm; margin: 0 }}
html, body {{ margin: 0; padding: 0 }}
body {{ width: {wmm:.3f}mm; height: {hmm:.3f}mm; position: relative; overflow: hidden; font-family: 'IBM Plex Sans Arabic', sans-serif; color: #fff }}
svg.bg {{ position: absolute; inset: 0 }}
.panel {{ position: absolute; top: {bmm:.3f}mm; height: {TRIM_H * IN:.3f}mm; box-sizing: border-box; padding: 0 16mm }}
.front {{ left: {front[0]:.3f}mm; width: {tw:.3f}mm; text-align: center }}
.back {{ left: {back[0]:.3f}mm; width: {tw:.3f}mm }}
.t1 {{ font-size: 50pt; font-weight: 700; color: #f2c66d; margin-top: 30mm; line-height: 1.15 }}
.sec {{ font-weight: 600; letter-spacing: .4em; font-size: 13pt; color: #d9e6ea; margin-top: 4mm }}
.bar {{ width: 40mm; height: 1mm; background: #e2b85c; margin: 8mm auto }}
.t2 {{ font-size: 13pt; color: #e8f0f3; line-height: 1.8 }}
.sub {{ font-size: 12pt; color: #cfe0e6; margin-top: 5mm }}
.au {{ position: absolute; left: 0; right: 0; bottom: 34mm; font-size: 18pt; font-weight: 700; color: #f2c66d }}
.foot {{ position: absolute; left: 16mm; right: 16mm; bottom: 16mm; font-size: 10.5pt; color: #cfe0e6 }}
.back .h {{ margin-top: 30mm; font-size: 16pt; font-weight: 700; color: #f2c66d; line-height: 1.6 }}
.back ul {{ font-size: 11.5pt; line-height: 1.9; color: #e8f0f3; padding-inline-start: 6mm; margin-top: 8mm }}
.back li {{ margin-bottom: 2.5mm }}
.back .pub {{ position: absolute; bottom: 18mm; font-size: 11pt; color: #cfe0e6; {'left' if lang == 'en' else 'right'}: 16mm }}
.barcode {{ position: absolute; bottom: 12.7mm; {'right' if lang == 'en' else 'left'}: 12.7mm; width: 50.8mm; height: 30.5mm; background: #fff;
  color: #555; font-size: 8pt; display: flex; align-items: center; justify-content: center; text-align: center }}
.spine {{ position: absolute; top: {bmm:.3f}mm; left: {sp[0]:.3f}mm; width: {smm:.3f}mm; height: {TRIM_H * IN:.3f}mm; background: #0b1a2a;
  display: flex; align-items: center; justify-content: center }}
.spine div {{ transform: {rot}; white-space: nowrap; font-size: {min(13, smm * 0.55 * 2.835):.1f}pt; font-weight: 700; color: #f2c66d }}
</style></head><body>
<svg class="bg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wmm:.3f} {hmm:.3f}" width="{wmm:.3f}mm" height="{hmm:.3f}mm">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1a2a"/><stop offset="1" stop-color="#123a44"/></linearGradient></defs>
<rect width="{wmm:.3f}" height="{hmm:.3f}" fill="url(#bg)"/>
<g opacity=".45">{art_back}</g>
{art}
</svg>
<div class="panel back"><div class="h">{blurb}</div><ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul>
<div class="pub">{L.get('publisher', '[Publisher]')}</div><div class="barcode" dir="ltr">[ISBN barcode area<br>2 × 1.2 in]</div></div>
<div class="spine">{f'<div>{spine_text}</div>' if show_spine_text else ''}</div>
<div class="panel front"><div class="t1">{L["title"]}</div><div class="sec">{second}</div><div class="bar"></div>
<div class="t2">{L["cover_tag"]}</div><div class="sub">{L["subtitle"]}</div><div class="au">{L["author"]}</div>
<div class="foot">{L["cover_foot"]}</div></div>
</body></html>''', dict(pages=pages, paper=paper, spine_in=round(spine, 4), width_in=round(W, 4), height_in=round(H, 4),
                       spine_text=show_spine_text)


def main():
    paper = sys.argv[1] if len(sys.argv) > 1 else 'white'
    out = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME)
        pg = br.new_page()
        for lang in ('ar', 'en'):
            pages = json.loads((ROOT / 'build' / f'{lang}_print_map.json').read_text())['total']
            html, info = cover_html(lang, pages, paper)
            f = ROOT / 'build' / f'cover_{lang}.html'
            f.write_text(html, encoding='utf8')
            pg.goto(f.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(500)
            name = f'NumberTheory_{lang.upper()}_cover_print'
            pdf = DIST / f'{name}.pdf'
            pg.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True)
            subprocess.run(['pdftoppm', '-r', '300', '-png', '-singlefile', str(pdf), str(DIST / name)], check=True)
            out[lang] = info
            print(lang, info)
        br.close()
    (ROOT / 'build' / 'cover_specs.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
