"""2.5D noir layer engine: supersampled polygon canvases, parallax camera, post FX."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SS = 1920, 1080, 24, 2
LW, LH = 2208, 1242
C0 = (LW / 2, LH / 2)

INK = (8, 8, 11, 255)
CRIMSON, CRIMSON_HI, CRIMSON_DK = (172, 22, 38), (214, 38, 54), (100, 12, 24)
SKIN, SKIN_SH = (166, 152, 138), (84, 72, 70)
SUIT, SUIT_HI, PANTS = (40, 43, 52), (58, 62, 74), (30, 31, 37)
UNIFORM, UNIFORM_HI = (62, 70, 80), (82, 90, 100)
SHIRT, TIE = (196, 196, 190), (18, 18, 22)
PALE = (214, 208, 196)

_FONTS = {
    'mono': '/usr/share/texmf/fonts/opentype/public/lm/lmmono10-regular.otf',
    'monob': '/usr/share/texmf/fonts/opentype/public/lm/lmmonolt10-bold.otf',
    'serif': '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
    'serifc': '/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf',
    'sans': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    'cjk': '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',
}
_fc = {}
def font(key, size):
    k = (key, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(_FONTS[key], int(size))
    return _fc[k]

def rgba(c, a=255):
    return tuple(c[:3]) + (a,)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def ramp(t, t0, t1): return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)
def keys(t, ks):
    """piecewise eased keyframes [(t,v),...]"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b: return lerp(va, vb, ramp(t, a, b))
    return ks[-1][1]

# ---------------------------------------------------------------- canvas
class Cv:
    def __init__(s, w, h, bg=(0, 0, 0, 0)):
        s.w, s.h = w, h
        s.im = Image.new('RGBA', (int(w * SS), int(h * SS)), bg)
        s.d = ImageDraw.Draw(s.im)

    def P(s, pts): return [(x * SS, y * SS) for x, y in pts]

    def poly(s, pts, fill, ink=INK, lw=2.5):
        q = s.P(pts)
        if fill is not None:
            if len(fill) == 4 and fill[3] < 255: s.poly_a(pts, fill)
            else: s.d.polygon(q, fill=rgba(fill))
        if ink is not None and lw > 0:
            s.d.line(q + [q[0]], fill=rgba(ink), width=max(1, int(lw * SS)), joint='curve')

    def poly_a(s, pts, col, blur=0):
        q = s.P(pts); pad = int(blur * SS * 3) + 2
        xs = [p[0] for p in q]; ys = [p[1] for p in q]
        x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
        x1, y1 = int(max(xs)) + pad, int(max(ys)) + pad
        m = Image.new('L', (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in q], fill=255)
        if blur: m = m.filter(ImageFilter.GaussianBlur(blur * SS))
        s._comp(m, col, x0, y0)

    def _comp(s, mask, col, x0, y0, amul=None):
        a = np.asarray(mask, np.float32) * (col[3] / 255.0)
        if amul is not None: a *= amul
        ov = np.zeros(a.shape + (4,), np.uint8)
        ov[..., 0], ov[..., 1], ov[..., 2] = col[0], col[1], col[2]
        ov[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
        sx0, sy0 = max(0, -x0), max(0, -y0)
        sx1, sy1 = min(ov.shape[1], s.im.size[0] - x0), min(ov.shape[0], s.im.size[1] - y0)
        if sx1 <= sx0 or sy1 <= sy0: return
        s.im.alpha_composite(Image.fromarray(ov[sy0:sy1, sx0:sx1], 'RGBA'), (max(0, x0), max(0, y0)))

    def rect(s, x0, y0, x1, y1, fill, ink=INK, lw=2.5):
        s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, ink, lw)

    def ell(s, cx, cy, rx, ry, fill, ink=INK, lw=2.5):
        b = [(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS]
        s.d.ellipse(b, fill=rgba(fill) if fill else None,
                    outline=rgba(ink) if ink else None, width=max(1, int(lw * SS)) if ink else 0)

    def line(s, pts, col, w=2.0):
        s.d.line(s.P(pts), fill=rgba(col), width=max(1, int(w * SS)), joint='curve')

    def text(s, x, y, txt, key, size, fill, anchor='la', track=0.0):
        f = font(key, size * SS)
        if not track:
            s.d.text((x * SS, y * SS), txt, font=f, fill=rgba(fill), anchor=anchor); return
        widths = [f.getlength(c) + track * size * SS for c in txt]
        tot = sum(widths) - track * size * SS
        cx = x * SS - (tot / 2 if anchor[0] == 'm' else tot if anchor[0] == 'r' else 0)
        for c, wd in zip(txt, widths):
            s.d.text((cx, y * SS), c, font=f, fill=rgba(fill), anchor='l' + anchor[1]); cx += wd

    def grad(s, x0, y0, x1, y1, c0, c1, vertical=True):
        X0, Y0, X1, Y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
        n = (Y1 - Y0) if vertical else (X1 - X0)
        g = np.linspace(0, 1, max(n, 1), dtype=np.float32)[:, None]
        cols = (np.array(c0[:3], np.float32) * (1 - g) + np.array(c1[:3], np.float32) * g)
        if vertical: arr = np.repeat(cols[:, None, :], X1 - X0, 1)
        else: arr = np.repeat(cols[None, :, :], Y1 - Y0, 0)
        a = np.full(arr.shape[:2] + (1,), 255, np.float32)
        s.im.paste(Image.fromarray(np.concatenate([arr, a], 2).astype(np.uint8), 'RGBA'), (X0, Y0))

    def glow(s, cx, cy, r, col, a=0.5, power=2.0, sy=1.0):
        R = int(r * SS); Ry = max(2, int(r * SS * sy))
        yy, xx = np.mgrid[-Ry:Ry, -R:R].astype(np.float32)
        d = np.sqrt((xx / R) ** 2 + (yy / Ry) ** 2)
        m = np.clip(1 - d, 0, 1) ** power * 255
        s._comp(Image.fromarray(m.astype(np.uint8), 'L'), rgba(col, int(a * 255)),
                int(cx * SS) - R, int(cy * SS) - Ry)

    def light(s, pts, col, a=0.3, blur=12, ytop=None, ybot=None, fall=0.15):
        """soft light shape with vertical falloff"""
        q = s.P(pts); pad = int(blur * SS * 3) + 2
        xs = [p[0] for p in q]; ys = [p[1] for p in q]
        x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
        x1, y1 = int(max(xs)) + pad, int(max(ys)) + pad
        m = Image.new('L', (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in q], fill=255)
        if blur: m = m.filter(ImageFilter.GaussianBlur(blur * SS))
        yt = (ytop if ytop is not None else min(ys) / SS) * SS
        yb = (ybot if ybot is not None else max(ys) / SS) * SS
        yy = (np.arange(y0, y1, dtype=np.float32) - yt) / max(1, yb - yt)
        g = (1 - np.clip(yy, 0, 1) * (1 - fall))[:, None]
        s._comp(m, rgba(col, int(a * 255)), x0, y0, g)

    def tex(s, amount=0.08, seed=1, scale=1):
        rng = np.random.default_rng(seed)
        a = np.asarray(s.im).astype(np.float32)
        hh, ww = a.shape[:2]
        n = rng.normal(0, 1, (hh // scale + 1, ww // scale + 1)).astype(np.float32)
        if scale > 1: n = np.kron(n, np.ones((scale, scale), np.float32))
        n = n[:hh, :ww]
        a[..., :3] *= (1 + n * amount)[..., None]
        s.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
        s.d = ImageDraw.Draw(s.im)

    def blur(s, r):
        s.im = s.im.filter(ImageFilter.GaussianBlur(r * SS)); s.d = ImageDraw.Draw(s.im)

    def out(s): return s.im.reduce(SS)

# ---------------------------------------------------------------- compositing
def place(out, img, x, y, p, cam, cam0=C0, alpha=1.0, sc=1.0, sx=1.0):
    cx, cy, z = cam
    zp = 1 + (z - 1) * p
    cpx = cam0[0] + (cx - cam0[0]) * p
    cpy = cam0[1] + (cy - cam0[1]) * p
    iw, ih = img.size
    ew, eh = iw * sc * sx, ih * sc
    x0, y0 = x + (iw - ew) / 2, y + (ih - eh) / 2
    ox0, oy0 = (x0 - cpx) * zp + W / 2, (y0 - cpy) * zp + H / 2
    ow, oh = ew * zp, eh * zp
    dx0, dy0 = max(0, math.floor(ox0)), max(0, math.floor(oy0))
    dx1, dy1 = min(W, math.ceil(ox0 + ow)), min(H, math.ceil(oy0 + oh))
    if dx1 <= dx0 or dy1 <= dy0 or alpha <= 0.003: return
    kx, ky = iw / ow, ih / oh
    box = (clamp((dx0 - ox0) * kx, 0, iw), clamp((dy0 - oy0) * ky, 0, ih),
           clamp((dx1 - ox0) * kx, 0, iw), clamp((dy1 - oy0) * ky, 0, ih))
    if box[2] - box[0] < 0.01 or box[3] - box[1] < 0.01: return
    r = img.resize((dx1 - dx0, dy1 - dy0), Image.BILINEAR, box=box)
    if alpha < 0.997:
        r.putalpha(r.getchannel('A').point(lambda v: int(v * alpha)))
    out.alpha_composite(r, (dx0, dy0))

def w2s(x, y, p, cam, cam0=C0):
    cx, cy, z = cam
    zp = 1 + (z - 1) * p
    cpx = cam0[0] + (cx - cam0[0]) * p
    cpy = cam0[1] + (cy - cam0[1]) * p
    return (x - cpx) * zp + W / 2, (y - cpy) * zp + H / 2, zp

# ---------------------------------------------------------------- post
class Post:
    def __init__(s):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.68)) ** 2)
        s.vig = np.clip(1.08 - d ** 2.2 * 0.85, 0.12, 1.0).astype(np.float32)
        rng = np.random.default_rng(7)
        s.grain = [rng.normal(0, 6.5, (H, W)).astype(np.float32) for _ in range(6)]
        s.tint = np.array([0.96, 0.99, 1.04], np.float32)
        rng2 = np.random.default_rng(3)
        s.drops = dict(x=rng2.uniform(0, W + 400, 460), y=rng2.uniform(0, H + 80, 460),
                       v=rng2.uniform(1300, 2200, 460), l=rng2.uniform(16, 48, 460),
                       a=rng2.uniform(35, 105, 460))

    def rain(s, out, t, level):
        if not level: return
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        D = s.drops; n = 460 if level == 1 else 220
        k = 1.0 if level == 1 else 1.8
        for i in range(n):
            v = D['v'][i]; L = D['l'][i] * k
            y = (D['y'][i] + v * t) % (H + 80) - 40
            x = (D['x'][i] - 0.16 * v * t) % (W + 400) - 200
            d.line([(x, y), (x - 0.16 * L, y + L)], fill=(188, 196, 210, int(D['a'][i])),
                   width=1 if level == 1 else 2)
        out.alpha_composite(ov)

    def finish(s, out, fi, gain=1.0):
        a = np.asarray(out.convert('RGB'), np.float32)
        a *= (s.vig * gain)[..., None] * s.tint
        a += s.grain[fi % 6][..., None]
        return np.clip(a, 0, 255).astype(np.uint8)

_fog = {}
def fog_tex(seed=5):
    if seed not in _fog:
        rng = np.random.default_rng(seed)
        n = rng.random((18, 32)).astype(np.float32)
        im = Image.fromarray((n * 255).astype(np.uint8), 'L').resize((2800, 1500), Image.BICUBIC)
        im = im.filter(ImageFilter.GaussianBlur(60))
        a = np.asarray(im, np.float32) / 255
        a = np.clip((a - 0.35) * 1.6, 0, 1) * 70
        arr = np.zeros((1500, 2800, 4), np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = 128, 136, 148
        arr[..., 3] = a.astype(np.uint8)
        _fog[seed] = Image.fromarray(arr, 'RGBA')
    return _fog[seed]
