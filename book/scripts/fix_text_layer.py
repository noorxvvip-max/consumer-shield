"""Repair the Arabic text layer of a Chromium PDF so that copy/paste and pdftotext give correct words.

Chromium writes Arabic text in visual order inside a /ReversedChars marked-content section, and gives each
glyph an /ActualText. For a ligature glyph (lam-alef, beh-reh, lam-alef-maqsura ...) the ActualText holds
two letters in logical order. Readers that honour /ReversedChars (poppler/pdftotext, MuPDF) reverse the
whole run character by character, so those two letters come out swapped: "المبرهنة" became "المربهنة"
and "الأولى" became "األوىل". We store the letters of every multi-letter Arabic ActualText in visual
order, so that the reversal gives them back in the right order.

The /ToUnicode maps point Arabic glyphs at presentation forms (U+FB50-U+FEFF). Readers that ignore
ActualText (pdfminer ...) use them: we map them to the ordinary letters (NFKC), in the same visual order.
Nothing visible changes: only the text layer.
"""
import re, sys, unicodedata
import pikepdf

AT = re.compile(rb'(?i)/ActualText\s*<feff((?:[0-9a-f]{4}){2,})>')


def _arabic(cs):
    return all(0x0600 <= int(c, 16) <= 0x06FF or 0xFB50 <= int(c, 16) <= 0xFEFF for c in cs)


def _rev_actualtext(m):
    h = m.group(1).decode()
    cs = [h[i:i + 4] for i in range(0, len(h), 4)]
    if _arabic(cs):
        cs = cs[::-1]
    return b'/ActualText <FEFF' + ''.join(cs).upper().encode() + b'>'


def _fix_cmap(cm):
    def rep(m):
        try:
            s = bytes.fromhex(m.group(2)).decode('utf-16-be')
        except UnicodeDecodeError:
            return m.group(0)
        n = ''.join(unicodedata.normalize('NFKC', c) if ('ﭐ' <= c <= '﷿' or 'ﹰ' <= c <= '﻿') else c for c in s)
        if len(n) > 1 and all('؀' <= c <= 'ۿ' for c in n):
            n = n[::-1]
        return f'<{m.group(1)}> <{n.encode("utf-16-be").hex().upper()}>'
    return re.sub(r'<([0-9A-Fa-f]{2,8})>\s*<([0-9A-Fa-f]+)>', rep, cm)


def fix_text_layer(src, dst):
    pdf = pikepdf.open(src)
    done = set()
    def fix_stream(st):
        if st.objgen in done: return
        done.add(st.objgen)
        d = st.read_bytes()
        d2 = AT.sub(_rev_actualtext, d)
        if d2 != d: st.write(d2)
    for pg in pdf.pages:
        c = pg.obj.get('/Contents')
        for st in (c if isinstance(c, pikepdf.Array) else [c] if c is not None else []):
            fix_stream(st)
        xo = pg.obj.get('/Resources', {}).get('/XObject', {})
        for _, x in xo.items():
            if x.get('/Subtype') == '/Form': fix_stream(x)
    for obj in pdf.objects:
        if isinstance(obj, pikepdf.Dictionary) and obj.get('/Type') == '/Font' and '/ToUnicode' in obj:
            tu = obj.ToUnicode
            if tu.objgen in done or tu.get('/NTFixed'): continue  # a map repaired in an earlier pass (the visual guide's plates)
            done.add(tu.objgen)
            cm = tu.read_bytes().decode('latin1')
            cm2 = _fix_cmap(cm)
            if cm2 != cm: tu.write(cm2.encode('latin1'))
            tu['/NTFixed'] = True
    pdf.save(dst, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)


if __name__ == '__main__':
    fix_text_layer(sys.argv[1], sys.argv[2])
