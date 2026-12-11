"""Convert the small TeX fragments used in headings to plain Unicode (for PDF bookmarks)."""
import re

SUP = dict(zip('0123456789+-−=()nkmaipxyt', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿᵏᵐᵃⁱᵖˣʸᵗ'))
SUB = dict(zip('0123456789+-=()aeoxhklmnpstij', '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼ'))
CMD = {
    r'\phi': 'φ', r'\varphi': 'φ', r'\sigma': 'σ', r'\tau': 'τ', r'\equiv': '≡', r'\not\equiv': '≢',
    r'\mid': '|', r'\nmid': '∤', r'\le': '≤', r'\leq': '≤', r'\ge': '≥', r'\geq': '≥', r'\ne': '≠',
    r'\neq': '≠', r'\times': '×', r'\cdot': '·', r'\cdots': '⋯', r'\dots': '…', r'\ldots': '…',
    r'\sum': 'Σ', r'\prod': 'Π', r'\mu': 'μ', r'\alpha': 'α', r'\beta': 'β', r'\lambda': 'λ',
    r'\infty': '∞', r'\to': '→', r'\Rightarrow': '⇒', r'\iff': '⇔', r'\in': '∈', r'\pm': '±',
    r'\mathbb{Z}': 'ℤ', r'\mathbb{N}': 'ℕ', r'\,': ' ', r'\;': ' ', r'\!': '', r'\quad': ' ', r'\left': '',
    r'\right': '', r'\big': '', r'\Big': '', r'\{': '{', r'\}': '}', r'\%': '%',
}


def _script(s, table):
    out = ''.join(table.get(c, '') for c in s)
    return out if len(out) == len(s) else None


def tex_to_unicode(t):
    t = re.sub(r'\\pmod\{([^{}]*)\}', r' (mod \1)', t)
    t = re.sub(r'\\pmod\s*(\w)', r' (mod \1)', t)
    t = re.sub(r'\\(?:mathrm|text|operatorname|mathit|mathbf|textbf)\{([^{}]*)\}', r'\1', t)
    t = re.sub(r'\\(?:d?frac)\{([^{}]*)\}\{([^{}]*)\}', r'(\1)/(\2)', t)
    t = re.sub(r'\\(?:d?frac)(\w)(\w)', r'\1/\2', t)
    t = re.sub(r'\\sqrt\{([^{}]*)\}', r'√(\1)', t)
    for k in sorted(CMD, key=len, reverse=True):
        t = re.sub(re.escape(k) + r'(?![A-Za-z])', lambda m, v=CMD[k]: v, t)

    def sup(m):
        body = m.group(1) or m.group(2)
        r = _script(body, SUP)
        return r if r is not None else '^(' + body + ')' if len(body) > 1 else '^' + body
    def sub(m):
        body = m.group(1) or m.group(2)
        r = _script(body, SUB)
        return r if r is not None else '_' + body
    t = re.sub(r'\^\{([^{}]*)\}|\^(\w)', sup, t)
    t = re.sub(r'_\{([^{}]*)\}|_(\w)', sub, t)
    t = t.replace('{', '').replace('}', '')
    t = t.replace('-', '−')
    t = re.sub(r'(?<=[\w)ᵏⁿ²³⁰¹⁴⁵⁶⁷⁸⁹₀-₉ₘₙₚ])\s*([=≡≢+−≤≥≠])\s*', r' \1 ', t)
    return re.sub(r'\s+', ' ', t).strip()


def text_with_math_to_unicode(s):
    """'Lesson 1: The Order \\(\\mathrm{ord}_m(a)\\)' -> 'Lesson 1: The Order ordₘ(a)'"""
    return re.sub(r'\\\((.*?)\\\)', lambda m: tex_to_unicode(m.group(1)), s, flags=re.S)


if __name__ == '__main__':
    for x in [r'\mathrm{ord}_m(a)', r'2^k-1', r'\phi(p^n)', r'ax\equiv b\pmod m', r'\sum\phi(d)=n', r'(2|p)', r'\sigma(n)', r'Ax^2+Bx+C\equiv0\pmod p']:
        print(x, '->', tex_to_unicode(x))
