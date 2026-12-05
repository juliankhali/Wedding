# Draws original gold line-art rose corners (SVG) for the lace & pearls invitation pages.
# Usage: python3 lineart.py <out dir>
import math, random, sys, os
OUT = sys.argv[1]
INK = 'url(#g)'
def P(x, y): return f'{x:.1f} {y:.1f}'

def rose(cx, cy, r, rot, rnd):
    s = [f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r*.98:.1f}" ry="{r*.86:.1f}" fill="#f7f5ea" fill-opacity=".75" stroke="none"/>']
    # spiral heart
    pts = []
    for i in range(60):
        t = i / 59 * 2.6 * math.pi
        rr = r * .06 + r * .3 * (i / 59) ** .8
        pts.append((cx + math.cos(t + rot) * rr, cy + math.sin(t + rot) * rr * .82))
    s.append('<path d="M' + ' L'.join(P(*p) for p in pts) + '" stroke-width="1.5"/>')
    # rings of petals
    for k, (rk, n, sw) in enumerate([(.42, 4, 1.4), (.62, 5, 1.6), (.82, 6, 1.7), (1.0, 7, 1.9)]):
        off = rnd.uniform(0, 6.28)
        for j in range(n):
            a0 = off + j * 2 * math.pi / n + rnd.uniform(-.15, .15)
            span = 2 * math.pi / n * rnd.uniform(.95, 1.25)
            a1 = a0 + span
            R = r * rk * rnd.uniform(.92, 1.06)
            x0, y0 = cx + math.cos(a0) * R * .78, cy + math.sin(a0) * R * .7
            x1, y1 = cx + math.cos(a1) * R * .78, cy + math.sin(a1) * R * .7
            am = (a0 + a1) / 2
            bx, by = cx + math.cos(am) * R * 1.18, cy + math.sin(am) * R * 1.02
            # petal outline with a curled (rolled-back) tip
            s.append(f'<path d="M{P(x0,y0)} Q{P(bx,by)} {P(x1,y1)}" stroke-width="{sw}"/>')
            cxr, cyr = cx + math.cos(am) * R * 1.0, cy + math.sin(am) * R * .88
            s.append(f'<path d="M{P((x0+bx)/2,(y0+by)/2)} q{P((cxr-x0)*.12,(cyr-y0)*.12)} {P((cxr-(x0+bx)/2)*.5,(cyr-(y0+by)/2)*.5)}" stroke-width="{sw*.7}"/>')
            # shading hatch lines near the base of outer petals
            if k >= 2:
                for h in range(3):
                    t = .25 + h * .18
                    ax, ay = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                    s.append(f'<path d="M{P(ax,ay)} L{P(ax+(bx-ax)*.22,ay+(by-ay)*.22)}" stroke-width=".7" opacity=".7"/>')
    return s

def leaf(x, y, l, ang, w=.34):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    s = [f'<path d="M{P(*T(0,0))} C{P(*T(l*.3,-l*w))} {P(*T(l*.75,-l*w*.9))} {P(*T(l,0))} C{P(*T(l*.72,l*w*.8))} {P(*T(l*.3,l*w*.9))} {P(*T(0,0))}Z" fill="#fbfaf3" stroke-width="1.3"/>',
         f'<path d="M{P(*T(l*.04,0))} Q{P(*T(l*.5,-l*.03))} {P(*T(l*.93,0))}" stroke-width=".9"/>']
    for i in range(1, 5):
        u = l * i / 5.5
        s.append(f'<path d="M{P(*T(u,0))} L{P(*T(u+l*.12,-l*w*.55))} M{P(*T(u,0))} L{P(*T(u+l*.12,l*w*.5))}" stroke-width=".6" opacity=".8"/>')
    return s

def stem(pts, sw=1.3):
    d = f'M{P(*pts[0])} ' + ' '.join(f'Q{P(*pts[i])} {P(*pts[i+1])}' for i in range(1, len(pts) - 1, 2))
    return [f'<path d="{d}" stroke-width="{sw}"/>']

def spike(x, y, l, ang, rnd):  # lavender / filler spike
    a = math.radians(ang); s = [f'<path d="M{P(x,y)} L{P(x+math.cos(a)*l,y+math.sin(a)*l)}" stroke-width=".9"/>']
    for i in range(3, 14):
        t = i / 14; px, py = x + math.cos(a) * l * t, y + math.sin(a) * l * t; sz = 10 * (1 - t * .45)
        for side in (-1, 1):
            b = a + side * .55
            s.append(f'<ellipse cx="{px+math.cos(b)*sz*.7:.1f}" cy="{py+math.sin(b)*sz*.7:.1f}" rx="{sz*.55:.1f}" ry="{sz*.3:.1f}" transform="rotate({math.degrees(b):.0f} {px+math.cos(b)*sz*.7:.1f} {py+math.sin(b)*sz*.7:.1f})" stroke-width=".7"/>')
    return s

def bud(x, y, r, ang):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    return [f'<path d="M{P(*T(0,0))} C{P(*T(-r,-r*.4))} {P(*T(-r*.6,-r*1.5))} {P(*T(0,-r*1.8))} C{P(*T(r*.6,-r*1.5))} {P(*T(r,-r*.4))} {P(*T(0,0))}Z" stroke-width="1.2"/>',
            f'<path d="M{P(*T(0,-r*.1))} C{P(*T(-r*.3,-r*.8))} {P(*T(-r*.1,-r*1.3))} {P(*T(r*.2,-r*1.6))}" stroke-width=".8"/>',
            f'<path d="M{P(*T(0,0))} C{P(*T(-r*.9,-r*.1))} {P(*T(-r*1.1,-r*.7))} {P(*T(-r*.7,-r*.9))} M{P(*T(0,0))} C{P(*T(r*.9,-r*.1))} {P(*T(r*1.1,-r*.7))} {P(*T(r*.7,-r*.9))}" stroke-width=".9"/>']

def corner(seed):
    rnd = random.Random(seed); s = []
    s += stem([(20, 40), (200, 20), (420, 30)], 1.2) + stem([(40, 30), (30, 250), (40, 470)], 1.2)
    for x, y, l, a in [(250, 26, 70, -20), (300, 30, 62, 20), (370, 28, 52, -15), (420, 30, 40, 10), (200, 24, 60, 25)]:
        s += leaf(x, y, l, a)
    for x, y, l, a in [(34, 280, 66, 110), (36, 340, 58, 70), (38, 400, 48, 100), (30, 220, 60, 75)]:
        s += leaf(x, y, l, a)
    s += spike(60, 120, 170, 100, rnd) + spike(150, 70, 140, 20, rnd) + spike(40, 200, 150, 95, rnd)
    s += bud(400, 40, 16, 60) + bud(44, 440, 15, 160)
    s += leaf(210, 150, 80, 40) + leaf(150, 200, 76, 70)
    s += rose(115, 105, 92, .4, rnd) + rose(268, 82, 58, 1.7, rnd) + rose(70, 240, 48, 2.6, rnd)
    for _ in range(18):  # scattered tiny dots
        x, y = rnd.uniform(160, 380), rnd.uniform(120, 260)
        if x + y < 420: s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(.8,1.8):.1f}" fill="{INK}" stroke="none" opacity=".6"/>')
    return s

head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 480" width="480" height="480">'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8a6326"/>'
        '<stop offset=".35" stop-color="#b78b45"/><stop offset=".55" stop-color="#d6ae66"/><stop offset=".8" stop-color="#a87b36"/>'
        '<stop offset="1" stop-color="#8a6326"/></linearGradient></defs>'
        f'<g fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">')
open(os.path.join(OUT, 'lineart-tl.svg'), 'w').write(head + ''.join(corner(4)) + '</g></svg>')
open(os.path.join(OUT, 'lineart-br.svg'), 'w').write(head + '<g transform="rotate(180 240 240)">' + ''.join(corner(9)) + '</g></g></svg>')
print('ok')
