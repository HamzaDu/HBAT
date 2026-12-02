"""Section 4 schema animation on the existing schema image: groups light up along the chain,
foreign keys travel between them, governance strip fills, then a cell is traced back."""
import sys, math
import numpy as np
from PIL import Image
from anim import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'schema.mp4'
PREVIEW = sys.argv[2:]

src = Image.open('../assets/schema.png').convert('RGB')
SW, SHh = src.size
W, H = 1920, 822
K = W / SW
base = np.array(src.resize((W, H), Image.LANCZOS))

NAVY, RED = '2B3980', 'E9121B'
GROUPS = {   # name: (start time, pill rect, other rects, colour)
    'materials': (1.0, (60, 350, 410, 470), [(210, 140, 690, 360), (66, 476, 414, 780)], '1D4ED8'),
    'mixing_run': (2.6, (594, 350, 954, 470), [(746, 470, 1134, 786), (686, 6, 974, 354)], '3B7EA1'),
    'coating': (4.2, (1096, 334, 1526, 482), [(1280, 210, 1590, 690), (1340, 0, 1585, 340)], 'B45309'),
    'cells': (5.8, (1674, 350, 2026, 470), [(1810, 215, 2045, 600)], '3F3F46'),
    'cycling_data': (7.2, (2146, 354, 2450, 466), [(1670, 466, 2446, 880)], '6B7280'),
}
ARROWS = [  # rect, label rect, start time, x0, x1
    ((406, 350, 600, 426), 2.2, 410, 590),
    ((946, 350, 1102, 426), 3.8, 955, 1092),
    ((1520, 350, 1680, 426), 5.4, 1528, 1668),
    ((2020, 350, 2154, 426), 6.9, 2028, 2140),
]
LINE_Y = 410
GOV_TOP = (42, 860, 2454, 965)
GOV_BOT = (42, 965, 2454, 1074)
GOV_PILLS = [(s0 * 2 - 10, 970, s1 * 2 - 10, 1040) for s0, s1 in
             [(45, 125), (130, 230), (238, 360), (372, 468), (475, 572), (580, 758), (765, 930)]]
T_GOV = 8.6
T_TR0, T_TR1 = 10.4, 12.6
T_FADE0, T_FADE1, T_END = 13.8, 14.7, 15.0
TRACE = [('cells', 'MLP-4432'), ('coating', 'CAT-NMC-002-C0644'), ('mixing_run', 'mixing run'),
         ('materials', 'NMC powder')]


def sc(r):
    return tuple(v * K for v in r)


def center(r):
    return ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)


def pop(t, t0, d=0.35):
    u = (t - t0) / d
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return ease(u) * (1 + 0.25 * math.sin(math.pi * u))


def pill_outline(ctx, r, color, alpha, grow=0.0, width=6):
    if alpha <= 0.001:
        return
    x0, y0, x1, y1 = r
    g = grow
    ctx.set_source_rgba(*hexc(color, alpha))
    ctx.set_line_width(width)
    rrect(ctx, x0 - g, y0 - g, x1 - x0 + 2 * g, y1 - y0 + 2 * g, (y1 - y0) / 2 + g)
    ctx.stroke()


def render_frame(R, t):
    G = 1 - ramp(t, T_FADE0, T_FADE1)
    rv = [((sc((1700, 70, 2370, 114))), ramp(t, 0.4, 0.9) * G)]
    for name, (t0, pill, others, col) in GROUPS.items():
        rv.append((sc(pill), ramp(t, t0, t0 + 0.35) * G))
        for j, r in enumerate(others):
            rv.append((sc(r), ramp(t, t0 + 0.3 + 0.25 * j, t0 + 0.7 + 0.25 * j) * G))
    for rect, ta, _, _ in ARROWS:
        rv.append((sc(rect), ramp(t, ta + 0.3, ta + 0.55) * G))
    rv.append((sc(GOV_TOP), ramp(t, T_GOV, T_GOV + 0.4) * G))
    for i, r in enumerate(GOV_PILLS):
        rv.append((sc(r), ramp(t, T_GOV + 0.35 + 0.13 * i, T_GOV + 0.55 + 0.13 * i) * G))
    rv.append((sc(GOV_BOT), ramp(t, T_GOV + 1.4, T_GOV + 1.8) * G))

    def draw(ctx):
        ctx.scale(K, K)
        # group arrival pulses
        for name, (t0, pill, others, col) in GROUPS.items():
            u = ramp(t, t0, t0 + 0.9)
            if 0 < u < 1:
                pill_outline(ctx, pill, col, (1 - u) * 0.8, grow=6 + 40 * u, width=8)
        # foreign keys travel along arrows
        for rect, ta, x0, x1 in ARROWS:
            f = ramp(t, ta, ta + 0.55)
            if 0 < f < 1:
                glow_dot(ctx, x0 + (x1 - x0) * f, LINE_Y, 9, NAVY, 1.0)
        # governance caption pulse around the strip
        u = ramp(t, T_GOV, T_GOV + 1.0)
        if 0 < u < 1:
            ctx.set_source_rgba(*hexc(NAVY, (1 - u) * 0.7))
            ctx.set_line_width(6)
            x0, y0, x1, y1 = 42, 860, 2454, 1074
            rrect(ctx, x0 - 10 * u, y0 - 10 * u, x1 - x0 + 20 * u, y1 - y0 + 20 * u, 22)
            ctx.stroke()
        # trace a cell back to its powder
        ca = ramp(t, T_TR0 - 0.4, T_TR0) * G
        if ca > 0:
            ctx.set_source_rgba(1, 1, 1, 0.92 * ca)
            rrect(ctx, 14, 14, 660, 118, 16)
            ctx.fill()
            ctx.set_source_rgba(*hexc(RED, ca))
            ctx.arc(44, 56, 12, 0, 2 * math.pi)
            ctx.fill()
            text(ctx, 'Trace a cell back to its powder', 68, 70, 38, NAVY, ca)
            text(ctx, '4 tables  ·  3 joins  ·  1 query', 68, 118, 34, RED,
                 ramp(t, T_TR1 + 0.1, T_TR1 + 0.5) * G)
        xs = [center(GROUPS[n][1])[0] for n, _ in TRACE]
        f = ramp(t, T_TR0, T_TR1)
        if T_TR0 <= t <= T_TR1 + 0.4:
            fade = 1 - ramp(t, T_TR1, T_TR1 + 0.4)
            px = xs[0] + (xs[-1] - xs[0]) * f
            ctx.set_source_rgba(*hexc(RED, 0.5 * fade))
            ctx.set_line_width(12)
            ctx.move_to(xs[0], LINE_Y)
            ctx.line_to(px, LINE_Y)
            ctx.stroke()
            glow_dot(ctx, px, LINE_Y, 13, RED, fade)
        for (name, badge), x in zip(TRACE, xs):
            fi = (xs[0] - x) / (xs[0] - xs[-1])
            ti = T_TR0 + fi * (T_TR1 - T_TR0)
            pill = GROUPS[name][1]
            u = ramp(t, ti, ti + 0.7)
            if 0 < u < 1:
                pill_outline(ctx, pill, RED, (1 - u) * 0.9, grow=6 + 34 * u, width=8)
            if t >= ti:
                pill_outline(ctx, pill, RED, G * (1 - 0.5 * ramp(t, ti + 0.7, ti + 1.6)), grow=7, width=7)
            chip(ctx, badge, x, pill[3] + 42, 24, bg=RED, alpha=G, scale=pop(t, ti), mono=True)

    return R.frame(rv, draw)


if __name__ == '__main__':
    R = Renderer(base, OUT)
    n = int(T_END * FPS)
    keep = {int(float(p) * FPS) for p in PREVIEW}
    for fi in range(n):
        out = render_frame(R, fi / FPS)
        if fi in keep:
            Image.fromarray(out).save(f'prev_schema_{fi / FPS:.1f}.jpg', quality=85)
    R.close()
    print('wrote', OUT, n, 'frames')
