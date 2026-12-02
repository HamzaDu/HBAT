"""Section 2 'route' animation: files snap into records, stations light up, lines become
foreign keys, then a cell is traced back to its powder.  Output: route.mp4 (loops)."""
import sys
import numpy as np
from PIL import Image
from anim import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'route.mp4'
PREVIEW = sys.argv[2:] if len(sys.argv) > 2 else []

X0in, Y0in, X1in = 11.38, 8.05, 32.55
W = 1920
PPI = W / (X1in - X0in)
H = 686
Y1in = Y0in + H / PPI

src = Image.open('route_base_1920.png')
base = np.array(src.convert('RGB'))
assert base.shape[1] == W and base.shape[0] == H, base.shape


def X(x): return (x - X0in) * PPI
def Y(y): return (y - Y0in) * PPI
def P(x, y): return (X(x), Y(y))
def S(inch): return inch * PPI


NAVY, RED, CATH, ANODE, TEAL = '2B3980', 'E9121B', '135F81', 'F5A623', '0F8A7E'
cxs = [12.755 + i * 2.78 for i in range(6)]
CL, AL, BT, BH, BW = 9.4, 14.6, 9.95, 4.0, 2.55
BEND = 27.505
CELLX, CELLY = 30.18, 12.0
TX = 31.63
LW = 7 / 72 * PPI          # poster line weight
GAP = 0.35                 # stop short of station circles

files = [('CoA_batch_scan.pdf', 'E5E7EB', 'tbl_materials', P(cxs[0], BT + 0.9)),
         ('mixer_log_1Hz.csv', 'F8E5B5', 'tbl_mixing_run', P(cxs[1], BT + 0.9)),
         ('GSM_sheet_roll_07.xlsx', 'F8E5B5', 'tbl_coating', P(cxs[2], BT + 0.9)),
         ('AMBIC_trend_export.xlsx', 'E5E7EB', 'tbl_drying', P(cxs[3], BT + 0.9)),
         ('coating_notes_v3_FINAL.xlsx', 'F8E5B5', 'tbl_calendering', P(cxs[4], BT + 0.9)),
         ('cycling_cell_0412.csv', 'E5E7EB', 'cycling_data', P(TX, CELLY))]
chip_pos = [P(c, BT + 0.33) for c in cxs[:5]] + [P(30.9, 13.95)]
starts = [(-260, 120), (-330, 300), (-220, 470), (-380, 590), (-280, 40), (-420, 380)]
rots = [-0.05, 0.04, 0.02, -0.03, 0.05, -0.02]
fk = ['material_id', 'mixing_id', 'coating_id', 'coating_id', 'coating_id']

T_ST = [3.2 + 0.7 * i for i in range(6)]   # station reveal starts
T_DIAG, T_CELL = 7.0, 7.5
T_TRACE0, T_TRACE1 = 8.9, 11.6
T_FADE0, T_FADE1, T_END = 13.8, 14.7, 15.0

import math
badges = {2: 'CAT-NMC-002-C0644', 1: 'mixing run', 0: 'NMC powder'}


def draw_seg(ctx, a, b, color, p, alpha):
    if p <= 0 or alpha <= 0:
        return
    ctx.set_source_rgba(*hexc(color, alpha))
    ctx.set_line_width(LW)
    ctx.move_to(*a)
    ctx.line_to(a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p)
    ctx.stroke()


def draw_path(ctx, pts, color, p, alpha):
    if p <= 0 or alpha <= 0:
        return
    end = polyline_point(pts, p)
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    L = sum(math.dist(a, b) for a, b in segs)
    d = p * L
    ctx.set_source_rgba(*hexc(color, alpha))
    ctx.set_line_width(LW)
    ctx.move_to(*pts[0])
    for a, b in segs:
        l = math.dist(a, b)
        if d <= l:
            ctx.line_to(*end)
            break
        ctx.line_to(*b)
        d -= l
    ctx.stroke()


def pop(t, t0, d=0.35):
    """overshoot scale for chips popping in"""
    u = (t - t0) / d
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return ease(u) * (1 + 0.25 * math.sin(math.pi * u))


def render_frame(R, t):
    G = 1 - ramp(t, T_FADE0, T_FADE1)
    reveals = []
    for i, c in enumerate(cxs):
        p = ramp(t, T_ST[i], T_ST[i] + 0.4) * G
        reveals.append(((X(c - BW / 2 - 0.12), Y(CL - 0.45), X(c + BW / 2 + 0.12), Y(AL + 0.45)), p))
    pl = ramp(t, T_ST[0], T_ST[0] + 0.4) * G
    reveals += [((0, 0, X(15.2), Y(8.95)), pl), ((0, Y(14.95), X(15.2), H), pl)]
    reveals.append(((X(28.95), Y(10.3), W, Y(13.75)), ramp(t, T_CELL, T_CELL + 0.4) * G))

    def draw(ctx):
        # --- lines becoming foreign keys
        for i in range(1, 6):
            a0, a1 = T_ST[i] - 0.45, T_ST[i]
            p = ramp(t, a0, a1)
            for y, col in ((CL, CATH), (AL, ANODE)):
                draw_seg(ctx, P(cxs[i - 1] + GAP, y), P(cxs[i] - GAP, y), col, p, G)
            s = pop(t, a1 - 0.1)
            chip(ctx, fk[i - 1], X((cxs[i - 1] + cxs[i]) / 2), Y(CL - 0.42), 15, fg=NAVY, bg='FFFFFF',
                 border=NAVY, alpha=G, scale=s, mono=True)
        pd = ramp(t, T_DIAG, T_DIAG + 0.6)
        draw_path(ctx, [P(cxs[5] + GAP, CL), P(BEND, CL), P(CELLX - 0.36, CELLY - 0.36)], CATH, pd, G)
        draw_path(ctx, [P(cxs[5] + GAP, AL), P(BEND, AL), P(CELLX - 0.36, CELLY + 0.36)], ANODE, pd, G)
        chip(ctx, 'coating_id', X(28.55), Y(11.3), 15, fg=NAVY, bg='FFFFFF', border=NAVY, alpha=G,
             scale=pop(t, T_DIAG + 0.4), mono=True)
        chip(ctx, 'record id', X(30.97), Y(11.5), 14, fg='3F3F46', bg='FFFFFF', border='3F3F46', alpha=G,
             scale=pop(t, T_CELL + 0.5), mono=True)

        # --- station pulses
        for i, c in enumerate(cxs):
            u = ramp(t, T_ST[i], T_ST[i] + 0.8)
            if 0 < u < 1:
                for y, col in ((CL, CATH), (AL, ANODE)):
                    ring(ctx, X(c), Y(y), S(0.3 + 0.55 * u), col, (1 - u) * 0.7, 5)
                ctx.set_source_rgba(*hexc(NAVY, 0.9 * (1 - u)))
                ctx.set_line_width(4)
                rrect(ctx, X(c - BW / 2), Y(BT), S(BW), S(BH), S(0.13))
                ctx.stroke()
        u = ramp(t, T_CELL, T_CELL + 0.9)
        if 0 < u < 1:
            ring(ctx, X(CELLX), Y(CELLY), S(0.53 + 0.8 * u), '3F3F46', (1 - u) * 0.7, 6)
        chip(ctx, 'computed', X(cxs[5]), Y(BT + 0.33), 15, fg='FFFFFF', bg=TEAL, alpha=G,
             scale=pop(t, T_ST[5] + 0.2), mono=True)

        # --- files snap into records
        for k, (name, col, tbl, tgt) in enumerate(files):
            t0 = 0.3 + 0.28 * k
            t1 = t0 + 1.3
            f = ramp(t, t0, t1)
            if 0 < f and t < t1 + 0.3:
                sx, sy = starts[k]
                x = sx + (tgt[0] - sx) * f
                y = sy + (tgt[1] - sy) * f - math.sin(math.pi * f) * 60
                fade = 1 - ramp(t, t1, t1 + 0.25)
                sc = (1.0 - 0.45 * f) * (1 - 0.5 * ramp(t, t1, t1 + 0.25))
                chip(ctx, name, x, y, 30, fg='1F2937', bg=col, border='D1D5DB', alpha=fade, scale=sc,
                     bold=False, pad=0.9, rot=rots[k] * (1 - f))
            cx_, cy_ = chip_pos[k]
            chip(ctx, tbl, cx_, cy_, 15, fg='FFFFFF', bg=NAVY, alpha=G, scale=pop(t, t1 + 0.05), mono=True)

        # --- trace a cell back to its powder
        ca = ramp(t, T_TRACE0 - 0.4, T_TRACE0) * G
        if ca > 0:
            ctx.set_source_rgba(*hexc(RED, ca))
            ctx.arc(X(16.45), Y(8.55), S(0.11), 0, 2 * math.pi)
            ctx.fill()
            text(ctx, 'Trace any cell back to its powder', X(16.7), Y(8.68), 30, NAVY, ca)
            text(ctx, '4 tables  ·  3 joins  ·  1 query', X(24.6), Y(8.68), 26, RED,
                 ramp(t, T_TRACE1 + 0.1, T_TRACE1 + 0.5) * G)
        chip(ctx, 'MLP-4432', X(CELLX), Y(10.28), 16, bg=RED, alpha=G, scale=pop(t, T_TRACE0), mono=True)
        f = ramp(t, T_TRACE0, T_TRACE1) if t < T_TRACE1 + 0.01 else 1.0
        tr = [P(CELLX - 0.36, CELLY - 0.36), P(BEND, CL)] + [P(c, CL) for c in reversed(cxs)]
        trl = [math.dist(tr[i], tr[i + 1]) for i in range(len(tr) - 1)]
        tcum = np.cumsum([0] + trl) / sum(trl)
        if T_TRACE0 <= t <= T_TRACE1 + 0.4:
            # bright trail
            draw_path(ctx, tr, RED, f, 0.55 * (1 - ramp(t, T_TRACE1, T_TRACE1 + 0.4)))
            px, py = polyline_point(tr, f)
            glow_dot(ctx, px, py, S(0.12), RED, 1 - ramp(t, T_TRACE1 + 0.1, T_TRACE1 + 0.4))
        for i, c in enumerate(cxs):
            fi = tcum[2 + (5 - i)]
            ti = T_TRACE0 + fi * (T_TRACE1 - T_TRACE0)
            u = ramp(t, ti, ti + 0.6)
            if 0 < u < 1:
                ring(ctx, X(c), Y(CL), S(0.32 + 0.45 * u), RED, (1 - u) * 0.9, 5)
            if t >= ti:
                hl = G * (1 - 0.6 * ramp(t, ti + 0.6, ti + 1.6))
                ctx.set_source_rgba(*hexc(RED, hl))
                ctx.set_line_width(4)
                rrect(ctx, X(c - BW / 2), Y(BT), S(BW), S(BH), S(0.13))
                ctx.stroke()
            if i in badges:
                chip(ctx, badges[i], X(c), Y(BT + BH - 0.45), 15, bg=RED, alpha=G, scale=pop(t, ti), mono=True)

    return R.frame(reveals, draw)


if __name__ == '__main__':
    R = Renderer(base, OUT)
    n = int(T_END * FPS)
    keep = {int(float(p) * FPS) for p in PREVIEW}
    for fi in range(n):
        out = render_frame(R, fi / FPS)
        if fi in keep:
            Image.fromarray(out).save(f'prev_route_{fi / FPS:.1f}.jpg', quality=85)
    R.close()
    print('wrote', OUT, n, 'frames')
