"""NeoSaniye Shorts lettering over rendered frames: logo, tag, two-line title,
leader line + part label, progress bar. Same layout as the piston Short."""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = pathlib.Path(__file__).resolve().parents[1]
B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CREAM, GOLD, TEAL, CORAL = (240, 236, 218), (255, 196, 76), (79, 236, 220), (255, 122, 84)
W, H, CX = 1080, 1920, 508            # CX sits left of centre: the app's buttons cover the right edge
ease = lambda x: (lambda k: k*k*(3-2*k))(min(1, max(0, x)))


def font(s): return ImageFont.truetype(B, int(s))
def fit(t, size, width):
    while font(size).getlength(t) > width: size -= 2
    return font(size)


def _ramp():
    y = np.arange(H, dtype='f4'); s = lambda a, b: (lambda k: k*k*(3-2*k))(np.clip((y-a)/(b-a), 0, 1))
    top = .84*(1-s(230, 520)); bot = .74*s(1330, 1600)
    x = (np.arange(W, dtype='f4')/W-.5)*2; yy = (y/H-.5)*2
    vig = np.clip((x[None]**2*.55+yy[:, None]**2*.35)-.25, 0, 1)*.55
    return 1-(1-np.maximum(top, bot)[:, None])*(1-vig)


RAMP = _ramp()[..., None]; NAVY = np.array([2, 13, 23], 'f4')
MARK = Image.open(ROOT/'studio3d'/'brand'/'logo-mark.png').convert('RGBA'); MARK = MARK.crop(MARK.getbbox()).resize((128, 98), Image.LANCZOS)      # the channel's own logo: white to cyan (0, 245, 255)
_g = Image.new('RGBA', (184, 156), (0, 245, 255, 0)); _a = Image.new('L', _g.size, 0)
_c = np.asarray(MARK, 'f4'); _a.paste(Image.fromarray(((_c[..., 3]/255)*np.clip(_c[..., 2]-_c[..., 0], 0, 255)*.55).astype('u1')), (30, 30))
_g.putalpha(_a.filter(ImageFilter.GaussianBlur(9)))


def tint(im, c, a):
    o = Image.new('RGBA', im.size, (*c, 0)); o.putalpha(im.getchannel('A').point(lambda v: int(v*a))); return o


def grade(a):
    """Gentle S curve, cool shadows, warm highlights, small bloom."""
    im = Image.fromarray(a); b = np.asarray(im.resize((270, 480), Image.BILINEAR).point(lambda v: max(0, v-175)*3).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR), 'f4')
    x = a.astype('f4')/255; x = x+(x*x*(3-2*x)-x)*.55
    l = x.mean(2, keepdims=True); x = l+(x-l)*1.18
    x = x*(1+(l-.35)*np.array([.10, .02, -.10], 'f4'))+(1-l)**4*np.array([0, .008, .018], 'f4')
    return np.clip(x*255+b*.10, 0, 255)


def text(d, xy, t, f, fill, a=1., anchor='mm'):
    x, y = xy
    d.text((x, y+3), t, font=f, fill=(0, 8, 14, int(190*a)), anchor=anchor, stroke_width=3, stroke_fill=(0, 8, 14, int(120*a)))
    d.text((x, y), t, font=f, fill=(*fill, int(255*a)), anchor=anchor)


def frame(rgb, t, total, cards, anchors):
    """cards: list of dict(t0,t1,tag,a,b,color,label,anchor,big) ; anchors: {name:[x,y]}"""
    x = grade(rgb); x = x*(1-RAMP)+NAVY*RAMP
    im = Image.fromarray(x.astype('u1')).convert('RGBA'); o = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    o.alpha_composite(_g, (53, 74)); o.alpha_composite(MARK, (83, 104))
    brand = ease((t-.4)/.4)*(1-ease((t-2.4)/.5))+ease((t-(total-3.2))/.5)
    if brand > 0: text(d, (231, 152), 'NeoSaniye', font(49), CREAM, min(1, brand), 'lm')
    c = [k for k in cards if k['t0'] <= t < k['t1']]; c = c[0] if c else None
    if c:
        k = 1. if c['t0'] == 0 or c.get('still') else ease((t-c['t0'])/.22); up = 16*(1-k); col = c['color']
        if c.get('tag'): text(d, (964, 152), c['tag'], font(34), col, k, 'rm')
        text(d, (540, 300+up), c['a'], fit(c['a'], c.get('big', 92), 950), CREAM, k)
        text(d, (540, 396+up), c['b'], fit(c['b'], c.get('small', 58), 950), col, k)
        if c.get('label'):
            p = ease((t-c['t0']-.12)/.35) if c['t0'] else ease(t/.3)
            an = anchors.get(c.get('anchor') or '')
            if an and p > 0:
                ax, ay = min(1040, max(40, an[0])), min(1390, max(470, an[1])); side = c.get('side') or (100 if ax < 560 else 984)
                pts = [(ax, ay), (side, ay), (side, 1404), (CX, 1404), (CX, 1440)]
                if ay > 1290: pts = [(ax, ay), (ax, ay), (ax, 1404), (CX, 1404), (CX, 1440)]     # low part: go straight down
                seg = [math.dist(pts[i], pts[i+1]) for i in range(4)]; left = sum(seg)*p
                for i, s in enumerate(seg):
                    if left <= 0: break
                    q = min(1, left/s) if s else 1; e = (pts[i][0]+(pts[i+1][0]-pts[i][0])*q, pts[i][1]+(pts[i+1][1]-pts[i][1])*q)
                    d.line([pts[i], e], fill=(0, 10, 18, 150), width=9); left -= s
                left = sum(seg)*p
                for i, s in enumerate(seg):
                    if left <= 0: break
                    q = min(1, left/s) if s else 1; e = (pts[i][0]+(pts[i+1][0]-pts[i][0])*q, pts[i][1]+(pts[i+1][1]-pts[i][1])*q)
                    d.line([pts[i], e], fill=(*col, 255), width=4); left -= s
                d.ellipse([ax-15, ay-15, ax+15, ay+15], fill=(0, 10, 18, 170)); d.ellipse([ax-10, ay-10, ax+10, ay+10], fill=(*col, 255))
                if p > .97: d.ellipse([CX-9, 1431, CX+9, 1449], fill=(*col, 255))
            lab = c['label'](t) if callable(c['label']) else c['label']
            text(d, (CX, 1508), lab, fit(lab, 62, 840), col, k)
    d.rounded_rectangle([94, 1642, 946, 1649], 3, fill=(92, 116, 130, 170)); d.rounded_rectangle([94, 1642, 94+852*min(1, t/total), 1649], 3, fill=(*GOLD, 255))
    im.alpha_composite(o); return np.asarray(im.convert('RGB'))
