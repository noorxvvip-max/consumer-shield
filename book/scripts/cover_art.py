"""Original vector cover art: a Sacks spiral of the primes (every n sits at radius sqrt(n), angle 2*pi*sqrt(n);
the primes are drawn as gold dots). Generated here, so it has no third-party source and scales to any size."""
import math
from sympy import isprime


def spiral_svg(width_mm, height_mm, cx_mm, cy_mm, radius_mm, n_max=1600, dark='#0e2233', gold='#e2b85c'):
    """SVG <g> content (units: mm) with the spiral centred at (cx, cy)."""
    k = radius_mm / math.sqrt(n_max)
    out = []
    # faint guide circles at the perfect squares 100, 400, 900 ... (sqrt(n) is a whole number there)
    for s in range(10, int(math.sqrt(n_max)) + 1, 10):
        out.append(f'<circle cx="{cx_mm:.2f}" cy="{cy_mm:.2f}" r="{s * k:.2f}" fill="none" stroke="{gold}" stroke-opacity=".16" stroke-width=".25"/>')
    for n in range(2, n_max + 1):
        r = math.sqrt(n) * k
        a = 2 * math.pi * math.sqrt(n)
        x, y = cx_mm + r * math.cos(a), cy_mm - r * math.sin(a)
        if isprime(n):
            size = 0.55 + 0.35 * (1 - n / n_max)
            out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{size:.2f}" fill="{gold}"/>')
        else:
            out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r=".22" fill="#9fb7c4" fill-opacity=".35"/>')
    return '\n'.join(out)


def front_svg(w=210, h=297):
    """full front cover artwork, A4 portrait, in mm"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm" preserveAspectRatio="xMidYMid slice">'
            f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1a2a"/><stop offset="1" stop-color="#123a44"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#bg)"/>'
            + spiral_svg(w, h, w / 2, h * 0.68, 92) + '</svg>')
