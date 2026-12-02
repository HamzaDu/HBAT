"""Shared helpers for the poster AR animations (cairo overlay on a veiled base image, piped to ffmpeg)."""
import math, subprocess
import numpy as np
import cairo

FPS = 30


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ramp(t, a, b):
    """0 before a, 1 after b, smooth between."""
    if b <= a:
        return 1.0 if t >= a else 0.0
    return ease((t - a) / (b - a))


def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def chip(ctx, text, cx, cy, size, fg='FFFFFF', bg='2B3980', border=None, alpha=1.0, scale=1.0,
         mono=False, bold=True, pad=0.55, rot=0.0):
    """Rounded label centred on (cx, cy)."""
    if alpha <= 0.001 or scale <= 0.001:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(scale, scale)
    ctx.select_font_face('Liberation Mono' if mono else 'Liberation Sans', cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    w = ext.x_advance + size * pad * 2
    h = size * 1.7
    rrect(ctx, -w / 2, -h / 2, w, h, h * 0.28)
    ctx.set_source_rgba(*hexc(bg, alpha))
    ctx.fill_preserve()
    if border:
        ctx.set_source_rgba(*hexc(border, alpha))
        ctx.set_line_width(max(1.5, size * 0.09))
        ctx.stroke()
    else:
        ctx.new_path()
    ctx.set_source_rgba(*hexc(fg, alpha))
    ctx.move_to(-ext.x_advance / 2, size * 0.36)
    ctx.show_text(text)
    ctx.restore()


def text(ctx, s, x, y, size, color='1F2937', alpha=1.0, bold=True, align='left'):
    if alpha <= 0.001:
        return
    ctx.select_font_face('Liberation Sans', cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(s)
    if align == 'center':
        x -= ext.x_advance / 2
    elif align == 'right':
        x -= ext.x_advance
    ctx.set_source_rgba(*hexc(color, alpha))
    ctx.move_to(x, y)
    ctx.show_text(s)
    return ext.x_advance


def ring(ctx, cx, cy, r, color, alpha, width):
    if alpha <= 0.001:
        return
    ctx.set_source_rgba(*hexc(color, alpha))
    ctx.set_line_width(width)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.stroke()


def glow_dot(ctx, cx, cy, r, color, alpha=1.0):
    for k, a in ((3.2, 0.12), (2.2, 0.22), (1.5, 0.4)):
        ctx.set_source_rgba(*hexc(color, a * alpha))
        ctx.arc(cx, cy, r * k, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(*hexc(color, alpha))
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.85 * alpha)
    ctx.arc(cx, cy, r * 0.45, 0, 2 * math.pi)
    ctx.fill()


def polyline_point(pts, f):
    """Point at fraction f (0..1) of total length along polyline pts."""
    segs = [(pts[i], pts[i + 1], math.dist(pts[i], pts[i + 1])) for i in range(len(pts) - 1)]
    L = sum(s[2] for s in segs)
    d = f * L
    for a, b, l in segs:
        if d <= l or (a, b, l) == segs[-1]:
            u = 0 if l == 0 else min(d / l, 1)
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        d -= l


class Renderer:
    def __init__(self, base_rgb, out_path, veil=0.8, crf=20):
        self.base = base_rgb.astype(np.float32) / 255.0
        self.H, self.W = base_rgb.shape[:2]
        self.veil = veil
        self.proc = subprocess.Popen(
            ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
             '-s', f'{self.W}x{self.H}', '-r', str(FPS), '-i', '-',
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p',
             '-movflags', '+faststart', out_path], stdin=subprocess.PIPE)

    def frame(self, reveals, draw, global_veil=1.0):
        """reveals: list of ((x0,y0,x1,y1), p) -- p=1 fully revealed.  draw(ctx) paints overlays."""
        m = np.full((self.H, self.W), self.veil * global_veil, np.float32)
        for (x0, y0, x1, y1), p in reveals:
            if p <= 0:
                continue
            x0, y0 = max(int(x0), 0), max(int(y0), 0)
            x1, y1 = min(int(x1), self.W), min(int(y1), self.H)
            m[y0:y1, x0:x1] *= (1 - p)
        img = self.base * (1 - m[..., None]) + m[..., None]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W, self.H)
        ctx = cairo.Context(surf)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        draw(ctx)
        surf.flush()
        buf = np.ndarray((self.H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :self.W]
        a = buf[..., 3:4].astype(np.float32) / 255.0
        rgb = buf[..., [2, 1, 0]].astype(np.float32) / 255.0  # premultiplied
        img = img * (1 - a) + rgb
        out = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
        self.proc.stdin.write(out.tobytes())
        return out

    def close(self):
        self.proc.stdin.close()
        self.proc.wait()
