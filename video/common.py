import cairo, math, subprocess, os, numpy as np
from i18n import tr, EN

VERT = os.environ.get('ORIENT') == 'v'
W, H, FPS = (1080, 1920, 30) if VERT else (1920, 1080, 30)

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

BG1 = hexc('#0B1714'); BG2 = hexc('#12251F')
FOREST = hexc('#3E8E5E'); LEAF = hexc('#8CCB7E'); DEEP = hexc('#1D3B2E')
CREAM = hexc('#F2E9C0'); RED = hexc('#E5383B'); ORANGE = hexc('#F4A259')
WHITE = hexc('#F4F1E8'); MUTED = hexc('#9DB3A8'); GRID = hexc('#2A4238')
BLUE = hexc('#5FA8D3'); GREY = hexc('#6B7A74')

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def prog(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)

def ease(x):  # easeInOutCubic
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2

def eout(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def lerp(a, b, x):
    return a + (b - a) * x

def env(t, a, b, dur, fade=0.45):
    """visibility: fades in at a, out at b (b=None: stays until scene end -fade)"""
    v = eout(prog(t, a, a + fade))
    if b is not None:
        v *= 1 - ease(prog(t, b, b + fade))
    if dur is not None:
        v *= 1 - ease(prog(t, dur - 0.5, dur))
    return v

def bg(c):
    g = cairo.RadialGradient(W * 0.5, H * 0.45, 100, W * 0.5, H * 0.5, W * 0.75)
    g.add_color_stop_rgba(0, *BG2); g.add_color_stop_rgba(1, *BG1)
    c.set_source(g); c.paint()

def setc(c, col, a=1.0):
    c.set_source_rgba(col[0], col[1], col[2], col[3] * a)

def font(c, size, weight='regular'):
    fam = {'regular': ('Inter', 0), 'bold': ('Inter', 1), 'semi': ('Inter SemiBold', 0),
           'light': ('Inter Light', 0), 'black': ('Inter Display Black', 0),
           'display': ('Inter Display', 1)}[weight]
    c.select_font_face(fam[0], cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if fam[1] else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

_WARNED = set()
def text(c, s, x, y, size, col=WHITE, a=1.0, weight='regular', align='left', dy=0.0, track=0):
    if a <= 0.001: return 0
    s = tr(s)
    font(c, size, weight)
    ext = c.text_extents(s)
    wdt = ext.x_advance
    if align == 'center': x -= wdt / 2
    elif align == 'right': x -= wdt
    if (x < 30 or x + wdt > W - 30) and s not in _WARNED:
        _WARNED.add(s); print('OVERFLOW:', repr(s), int(x), int(x + wdt))
    setc(c, col, a)
    c.move_to(x, y + dy)
    c.show_text(s)
    return wdt

def text_in(c, s, x, y, size, t, t0, col=WHITE, weight='regular', align='left', dur=None, t1=None, rise=18):
    """text that fades & rises in at t0"""
    a = env(t, t0, t1, dur)
    p = eout(prog(t, t0, t0 + 0.6))
    return text(c, s, x, y, size, col, a, weight, align, dy=(1 - p) * rise)

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def fmt_br(v, dec=2):
    s = f"{v:,.{dec}f}"
    if EN: return s
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')

_KEEP = []
def surface_from_rgb(arr):
    """numpy HxWx3 uint8 -> cairo ImageSurface"""
    h, w = arr.shape[:2]
    a = np.zeros((h, w, 4), np.uint8)
    a[..., 0] = arr[..., 2]; a[..., 1] = arr[..., 1]; a[..., 2] = arr[..., 0]; a[..., 3] = 255
    if arr.shape[2] == 4:
        al = arr[..., 3].astype(np.uint16)
        for i in range(3): a[..., i] = (a[..., i].astype(np.uint16) * al // 255).astype(np.uint8)
        a[..., 3] = arr[..., 3]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride // 4, 4), np.uint8); buf[:, :w] = a
    s = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, stride)
    _KEEP.append(buf)
    return s

def ffmpeg_writer(path):
    return subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                             '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                             '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), path], stdin=subprocess.PIPE)

def render(name, dur, draw_base, draw_text, outdir=os.environ.get('OUTDIR', 'scenes'), only=None):
    """draw_base(c,t); draw_text(c,t) -> writes scenes/<name>_txt.mp4 and _notxt.mp4"""
    os.makedirs(outdir, exist_ok=True)
    K = float(os.environ.get('SLOW', '1'))
    n = int(round(dur * K * FPS))
    tmp_t = f'{outdir}/{name}_txt.tmp.mp4'; tmp_n = f'{outdir}/{name}_notxt.tmp.mp4'
    pt, pn = ffmpeg_writer(tmp_t), ffmpeg_writer(tmp_n)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    surf2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for i in range(n):
        t = i / FPS / K
        c = cairo.Context(surf); draw_base(c, t)
        surf.flush(); pn.stdin.write(bytes(surf.get_data()))
        c2 = cairo.Context(surf2); c2.set_source_surface(surf); c2.paint(); draw_text(c2, t)
        surf2.flush(); pt.stdin.write(bytes(surf2.get_data()))
    for p in (pt, pn):
        p.stdin.close(); p.wait(); assert p.returncode == 0
    os.replace(tmp_t, f'{outdir}/{name}_txt.mp4'); os.replace(tmp_n, f'{outdir}/{name}_notxt.mp4')

def still(name, t, draw_base, draw_text, with_text=True):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); draw_base(c, t)
    if with_text: draw_text(c, t)
    os.makedirs('stills', exist_ok=True)
    surf.write_to_png(f'stills/{name}_{t:.1f}{"_en" if EN else ""}{"_v" if VERT else ""}.png')

_LOGOS = None
def logos():
    global _LOGOS
    if _LOGOS is None:
        from PIL import Image
        fs = ['../dados/logo_inpe.png', '../dados/logo_biomasbr.png',
              '../dados/logo_prodes.png']  # INPE, BiomasBR, Prodes
        _LOGOS = []
        for f in fs:
            im = Image.open(f).convert('RGBA')
            bb = im.getbbox(); im = im.crop(bb)
            _LOGOS.append((surface_from_rgb(np.array(im)), im.size))
    return _LOGOS

def logo_card(c, x, y, h, a, rise=0.0):
    """white rounded card with INPE, BiomasBR, Prodes logos; returns width"""
    if a <= 0.001: return 0
    L = logos()
    lh = [h * 0.72, h * 0.62, h * 0.70]
    pad, gap = h * 0.32, h * 0.38
    ws = [lh[i] * L[i][1][0] / L[i][1][1] for i in range(3)]
    W_ = pad * 2 + sum(ws) + gap * 2
    y += rise
    c.save()
    rrect(c, x, y, W_, h, h * 0.18); c.set_source_rgba(0.97, 0.97, 0.95, 0.96 * a); c.fill()
    cx = x + pad
    for i in range(3):
        s = lh[i] / L[i][1][1]
        c.save(); c.translate(cx, y + (h - lh[i]) / 2); c.scale(s, s)
        c.set_source_surface(L[i][0], 0, 0); c.get_source().set_filter(cairo.FILTER_BEST)
        c.paint_with_alpha(a); c.restore()
        cx += ws[i] + gap
    c.restore()
    return W_
