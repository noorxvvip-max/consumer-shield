"""Drawing helpers for the visual guide: an SVG builder with HTML node cards (foreignObject),
arrows with labels, a two-sided mind map, and the landscape page template."""
import html as H
import math

UNIT = {1: ('#0f766e', '#e6f4f1'), 2: ('#1d4ed8', '#e9efff'), 3: ('#b45309', '#fdf1e1'),
        4: ('#6d28d9', '#f0eafd'), 5: ('#be123c', '#fde8ec'), 0: ('#334155', '#eef1f5'), 9: ('#0f5f7a', '#e5f2f6')}

XHTML = 'http://www.w3.org/1999/xhtml'


class Svg:
    """coordinates are given in reading order (x grows from the start edge); in Arabic the drawing is
    mirrored when mirror=True, so that a diagram that flows forward flows right-to-left"""

    def __init__(self, w, h, lang, mirror=True):
        self.w, self.h, self.lang = w, h, lang
        self.mirror = mirror and lang == 'ar'
        self.parts, self.nodes, self.colors = [], {}, set()

    def mx(self, x):
        return self.w - x if self.mirror else x

    def add(self, s):
        self.parts.append(s)

    # ---------------------------------------------------------------- nodes
    def node(self, key, x, y, w, h, body, kind='thm', color='#334155', tag=None):
        X = self.mx(x)
        self.nodes[key] = (X, y, w, h)
        t = f'<span class="tg">{tag}</span>' if tag else ''
        self.add(f'<foreignObject x="{X - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}">'
                 f'<div xmlns="{XHTML}" class="nd {kind}" style="--c:{color}">{t}<div class="nb">{body}</div></div></foreignObject>')

    def label(self, x, y, w, h, body, cls='lb', mirror=True):
        X = self.mx(x) if mirror else x
        self.add(f'<foreignObject x="{X - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}">'
                 f'<div xmlns="{XHTML}" class="{cls}"><div>{body}</div></div></foreignObject>')

    # ---------------------------------------------------------------- edges
    @staticmethod
    def _clip(n, dx, dy, pad=3):
        x, y, w, h = n
        if dx == 0 and dy == 0:
            return x, y
        t = min((w / 2 + pad) / abs(dx) if dx else 1e9, (h / 2 + pad) / abs(dy) if dy else 1e9)
        return x + dx * t, y + dy * t

    def edge(self, a, b, color='#64748b', label=None, dash=False, bend=0.0, lw=2.2, lbw=150, lbh=42, both=False):
        A, B = self.nodes[a], self.nodes[b]
        dx, dy = B[0] - A[0], B[1] - A[1]
        # control point for a gentle curve
        mxp, myp = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
        L = math.hypot(dx, dy) or 1
        cx, cy = mxp - dy / L * bend * L, myp + dx / L * bend * L
        x1, y1 = self._clip(A, cx - A[0], cy - A[1])
        x2, y2 = self._clip(B, cx - B[0], cy - B[1], pad=6)
        self.colors.add(color)
        mid = self._mk(color)
        st = f' marker-start="url(#{mid}s)"' if both else ''
        da = ' stroke-dasharray="7 5"' if dash else ''
        self.add(f'<path d="M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{color}" '
                 f'stroke-width="{lw}"{da} marker-end="url(#{mid})"{st}/>')
        if label:
            lx, ly = 0.25 * x1 + 0.5 * cx + 0.25 * x2, 0.25 * y1 + 0.5 * cy + 0.25 * y2
            self.label(lx, ly, max(lbw, 260), lbh, f'<span style="--c:{color}">{label}</span>', 'el', mirror=False)

    def arrow(self, x1, y1, x2, y2, color='#64748b', lw=2, dash=False, mirror=True):
        if mirror:
            x1, x2 = self.mx(x1), self.mx(x2)
        self.colors.add(color)
        da = ' stroke-dasharray="6 5"' if dash else ''
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{lw}"{da} '
                 f'marker-end="url(#{self._mk(color)})"/>')

    @staticmethod
    def _mk(color):
        return 'ah' + color.strip('#')

    # ---------------------------------------------------------------- plain svg
    def text(self, x, y, s, size=14, anchor='middle', weight=400, fill='#1b1f24', mirror=False, extra=''):
        X = self.mx(x) if mirror else x
        if mirror and self.mirror and anchor != 'middle':
            anchor = 'end' if anchor == 'start' else 'start'
        self.add(f'<text x="{X:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
                 f'fill="{fill}" dominant-baseline="central" direction="ltr" style="direction:ltr;unicode-bidi:embed"{extra}>{s}</text>')

    def rect(self, x, y, w, h, fill='none', stroke='none', sw=1, rx=0, mirror=False, extra=''):
        X = self.mx(x + w) if (mirror and self.mirror) else x
        self.add(f'<rect x="{X:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}" rx="{rx}"{extra}/>')

    def circle(self, x, y, r, fill='none', stroke='none', sw=1, extra=''):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')

    def line(self, x1, y1, x2, y2, stroke='#94a3b8', sw=1, extra=''):
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')

    def path(self, d, stroke='#94a3b8', sw=1, fill='none', extra=''):
        self.add(f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="{fill}"{extra}/>')

    def render(self):
        defs = ''.join(
            f'<marker id="{self._mk(c)}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            f'<marker id="{self._mk(c)}s" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c in sorted(self.colors))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" preserveAspectRatio="xMidYMid meet">'
                f'<defs>{defs}</defs>{"".join(self.parts)}</svg>')


# ---------------------------------------------------------------- mind map (two columns around a centre)
def mind_map(lang, center, items, color, W=1120, H=560, cw=360, ch=72):
    """items: list of (title_html, key_html). The first half goes down the start side, the rest down the other side."""
    s = Svg(W, H, lang)
    n = len(items)
    k = math.ceil(n / 2)
    cols = [items[:k], items[k:]]
    s.node('c', W / 2, H / 2, 230, 120, center, 'ctr', color)
    xs = [cw / 2 + 6, W - cw / 2 - 6]
    num = 0
    for side, col in enumerate(cols):
        gap = (H - 20) / max(len(col), 1)
        for i, (t, key) in enumerate(col):
            num += 1
            y = 10 + gap * (i + 0.5)
            s.node(f'l{num}', xs[side], y, cw, ch,
                   f'<div class="mt"><span class="num">{num}</span><span>{t}</span></div><div class="mk">{key}</div>', 'card', color)
            # branch: from the centre box side to the card's inner edge
            cx, cy, cw2, ch2 = s.nodes['c']
            X, Y, w, h = s.nodes[f'l{num}']
            sx = cx + (cw2 / 2 if X > cx else -cw2 / 2)
            ex = X - w / 2 if X > cx else X + w / 2
            mx = (sx + ex) / 2
            s.path(f'M{sx:.1f},{cy:.1f} C{mx:.1f},{cy:.1f} {mx:.1f},{Y:.1f} {ex:.1f},{Y:.1f}', stroke=color, sw=2.4,
                   extra=' stroke-linecap="round" opacity=".85"')
    # draw the cards above the branches
    s.parts.sort(key=lambda p: 0 if p.startswith('<path') else 1)
    return s.render()


# ---------------------------------------------------------------- page template
CSS = r"""
@page{size:297mm 210mm;margin:0}
html,body{margin:0;padding:0;background:#fff}
body{font-family:'IBM Plex Sans Arabic',sans-serif;color:#1b1f24;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:297mm;height:210mm;box-sizing:border-box;padding:9mm 12mm 7mm;display:flex;flex-direction:column;break-after:page;overflow:hidden;position:relative}
.pg:last-child{break-after:auto}
.ph{display:flex;align-items:flex-end;gap:5mm;border-bottom:3px solid var(--u);padding-bottom:2.5mm;margin-bottom:4mm}
.ph .tx{flex:1}
.kick{font-size:11pt;font-weight:600;color:var(--u);line-height:1.3}
.ph h2{margin:0;font-size:19pt;line-height:1.3;font-weight:700}
.ph .no{background:var(--u);color:#fff;font-weight:700;border-radius:3mm;padding:1.2mm 3.5mm;font-size:10.5pt;white-space:nowrap}
.body{flex:1;min-height:0;display:flex;gap:7mm}
.body.full{flex-direction:column;gap:3mm}
.fig{margin:0;flex:1;min-height:0;min-width:0;display:flex;align-items:center;justify-content:center}
.fig svg{width:100%;height:100%;display:block;overflow:visible}
.notes{width:74mm;flex:none;font-size:10.6pt;line-height:1.65;background:var(--ub);border-radius:4mm;padding:4mm 5mm;box-sizing:border-box;overflow:hidden}
.body.full .notes{width:auto;columns:3;column-gap:7mm;padding:3mm 5mm;flex:none}
.notes h3{font-size:11.5pt;margin:0 0 1.5mm;color:var(--u);break-after:avoid}
.notes ul{margin:0 0 3mm;padding-inline-start:4.5mm}
.notes li{margin:0 0 1.4mm;break-inside:avoid}
.notes .refs{list-style:none;padding:0}
.notes .refs li{display:flex;gap:2mm;justify-content:space-between;border-bottom:1px dotted #b8c0ca}
.notes .refs b{color:var(--u);white-space:nowrap}
.pf{display:flex;justify-content:space-between;font-size:9pt;color:#6b7280;border-top:1px solid #e3e6ea;padding-top:1.5mm;margin-top:3mm}
.katex{font-size:1.05em}
/* node cards inside the svg */
.nd{width:100%;height:100%;box-sizing:border-box;border:2px solid var(--c);border-radius:9px;background:#fff;
    display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;
    font-size:15px;line-height:1.35;padding:3px 8px;position:relative;font-family:'IBM Plex Sans Arabic',sans-serif;color:#1b1f24}
.nd .nb{width:100%}
.nd .tg{position:absolute;top:-9px;inset-inline-start:8px;background:var(--c);color:#fff;font-size:10.5px;font-weight:700;
        line-height:1;padding:3px 6px;border-radius:5px}
.nd.def{background:color-mix(in srgb,var(--c) 11%,#fff);border-width:1.6px}
.nd.thm{border-width:3px}
.nd.thm b,.nd.thm strong{color:var(--c)}
.nd.met{border-radius:22px;border-style:solid;background:#fffaf0;border-color:var(--c)}
.nd.app{border-style:dashed;border-width:2px;background:#fff}
.nd.nop{border-style:dashed;border-width:3px;background:#fbfbfb}
.nd.ctr{background:var(--c);color:#fff;font-weight:700;font-size:21px;border-radius:60px;line-height:1.35}
.nd.ctr .katex{color:#fff}
.nd.card{align-items:stretch;text-align:start;padding:4px 10px;border-width:2px;border-radius:11px}
.nd .mt{font-size:14px;font-weight:700;line-height:1.3;display:flex;gap:6px;align-items:center}
.nd .mk{font-size:14px;line-height:1.35;color:#334155;margin-top:2px}
.nd .num{flex:none;width:21px;height:21px;border-radius:50%;background:var(--c);color:#fff;font-size:12px;
         display:inline-flex;align-items:center;justify-content:center}
.nd small{display:block;font-size:12.5px;color:#475569;font-weight:400;line-height:1.3}
.el{display:flex;justify-content:center;align-items:center;width:100%;height:100%}
.el>div>span{background:#fff;border:1px solid var(--c);color:var(--c);border-radius:8px;font-size:12.5px;font-weight:600;
         line-height:1.25;padding:2px 6px;text-align:center;font-family:'IBM Plex Sans Arabic',sans-serif}
.lb{width:100%;height:100%;display:flex;align-items:center;justify-content:center;text-align:center;font-size:14px;line-height:1.35;
    font-family:'IBM Plex Sans Arabic',sans-serif;color:#1b1f24}
.lb.s{font-size:12.5px;color:#475569}
.lb.b{font-weight:700}
svg text{font-family:'IBM Plex Sans Arabic',sans-serif;direction:ltr;unicode-bidi:embed}
/* cover and contents */
.cov{padding:0;background:#0f2a35;color:#fff}
.cov .art{position:absolute;inset:0}
.cov .art svg{width:100%;height:100%}
.cov .ct{position:absolute;top:30mm;inset-inline-start:22mm;width:150mm}
.cov h1{font-size:44pt;margin:0;line-height:1.2;color:#f3d48a}
.cov .k1{font-size:20pt;font-weight:600;margin-top:4mm}
.cov .k2{font-size:13pt;color:#cfe0e6;margin-top:6mm;line-height:1.8}
.cov .au{position:absolute;bottom:20mm;inset-inline-start:22mm;font-size:16pt;font-weight:600;color:#f3d48a}
.toc2{columns:2;column-gap:10mm;font-size:9.6pt;line-height:1.42}
.toc2 .g{break-inside:avoid;margin:0 0 2.2mm}
.toc2 .g h4{margin:0 0 .6mm;font-size:10.2pt;color:var(--gc)}
.toc2 .r{display:flex;gap:2mm}
.toc2 .r .t{flex:1;border-bottom:1px dotted #c3cad3}
.toc2 .r .p{font-weight:700;color:#334155}
.leg{display:grid;grid-template-columns:1fr;gap:2.2mm}
.leg .it{display:flex;gap:3mm;align-items:center;font-size:9.8pt;line-height:1.35}
.leg .sw{flex:none;width:26mm;height:10mm}
.leg .sw .nd{font-size:11px}
"""


def page(lang, color, kicker, title, no, fig, notes_html, refs, layout='side', foot='', footno=None):
    u, ub = color
    refs_html = ''
    if refs:
        h = 'في الكتاب' if lang == 'ar' else 'In the book'
        refs_html = f'<h3>{h}</h3><ul class="refs">' + ''.join(f'<li><span>{a}</span><b>{b}</b></li>' for a, b in refs) + '</ul>'
    return (f'<section class="pg" style="--u:{u};--ub:{ub}"><header class="ph"><div class="tx"><div class="kick">{kicker}</div>'
            f'<h2>{title}</h2></div><div class="no">{no}</div></header>'
            f'<div class="body {layout}"><figure class="fig">{fig}</figure><aside class="notes">{notes_html}{refs_html}</aside></div>'
            f'<footer class="pf"><span>{foot}</span><span>{no.split()[-1] if footno is None else footno}</span></footer></section>')


def esc(s):
    return H.escape(s, quote=False)
