"""A pin tumbler lock, its key, a front door and a wooden ancestor. 1 unit = 6.35 mm, plug radius = 1.
Lock axis = Y (front face at y 0, the key enters towards +Y), pins stand along Z. Cut models are sawn at x = 0."""
import math
import numpy as np
import bpy
from mathutils import Vector
import ns3d as n

Y = [.85+.72*i for i in range(5)]            # pin positions behind the front face
ROOT = [.34, -.02, .26, -.12, .20]           # height of each valley floor of the right key
REST, TOPZ, LEN, DRV = -.28, 2.9, 4.6, .86   # pin rest height, spring cap, lock length, top pin length
PR = .225                                    # pin radius
SHEAR = 1.


# ------------------------------------------------------------------ solids and cuts
def solid(name, poly, a, b, mat, parent=None, axis='Y'):
    """Extrude a closed 2D outline. axis Y: outline is (x, z); axis X: outline is (y, z)."""
    N = len(poly); P = (lambda p, t: (p[0], t, p[1])) if axis == 'Y' else (lambda p, t: (t, p[0], p[1]))
    v = [P(p, a) for p in poly]+[P(p, b) for p in poly]
    f = [tuple(range(N)), tuple(range(2*N-1, N-1, -1))]+[(i, i+N, (i+1) % N+N, (i+1) % N) for i in range(N)]
    o = n.mesh(name, v, f, mat, parent, smooth=0)
    return outward(o)


def outward(o):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def disc(r, k=72, c=(0, 0)): return [(c[0]+r*math.cos(2*math.pi*i/k), c[1]+r*math.sin(2*math.pi*i/k)) for i in range(k)]


def carve(o, tools, bevel=.014, smooth=32):
    """Exact boolean cuts. Each new face takes the material of the tool that made it."""
    for t in tools:
        m = o.modifiers.new('cut', 'BOOLEAN'); m.object = t; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(smooth))
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40); b.harden_normals = True
        b.use_clamp_overlap = True
    return o


def faced(o, mat):
    """Give the flat ends of a turned part a plain machined finish instead of drawn streaks."""
    o.data.materials.append(mat); k = len(o.data.materials)-1
    for p in o.data.polygons:
        if p.material_index == 0 and abs(p.normal.y) > .95: p.material_index = k
    return o


def drop(ts):
    for t in ts: bpy.data.objects.remove(t, do_unlink=True)


def lathe(name, prof, mat, parent=None, k=120):
    """Closed turned part about Y with flat ends: safe to cut."""
    v = [(r*math.cos(2*math.pi*i/k), y, r*math.sin(2*math.pi*i/k)) for r, y in prof for i in range(k)]; P = len(prof)
    f = [tuple(range(k)), tuple(range(P*k-1, (P-1)*k-1, -1))]+[(j*k+i, (j+1)*k+i, (j+1)*k+(i+1) % k, j*k+(i+1) % k) for j in range(P-1) for i in range(k)]
    return outward(n.mesh(name, v, f, mat, parent, smooth=0))


def box(x0, x1, y0, y1, z0, z1, mat): return solid('tool', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, mat)
def post(y, r, z0, z1, mat):
    c = [(r*math.cos(2*math.pi*i/40), y+r*math.sin(2*math.pi*i/40)) for i in range(40)]; v = [(a, b, z) for z in (z0, z1) for a, b in c]
    return n.mesh('tool', v, [tuple(range(39, -1, -1)), tuple(range(40, 80))]+[(i, (i+1) % 40, (i+1) % 40+40, i+40) for i in range(40)], mat, smooth=0)


# ------------------------------------------------------------------ the key
def teeth(y, roots=ROOT):
    """Top edge of the blade at distance y behind the shoulder."""
    h = .5
    for yi, r in zip(Y, roots): h = min(h, r+max(0, abs(y-yi)-.1)*1.05)
    if y > 4.0: h = min(h, .5-(y-4.0)*1.9)
    return h if y < 4.42 else -9


def ride(y, s, roots=ROOT):
    """Height of a pin tip at y when the key shoulder stands at s (0 = fully in)."""
    z = REST
    for d in np.linspace(-PR, PR, 23): z = max(z, teeth(y-s+d, roots)-max(0, abs(d)-.05)*.9)
    return z


def mats():
    return dict(facebrass=n.material('facebrass', (.80, .50, .17), .36, 1., noise=60, bump=(90, .03)), facenickel=n.material('facenickel', (.52, .55, .58), .38, 1., noise=60, bump=(90, .03)), nickel=n.brushed('nickel', (.50, .53, .56), .34, (1, 30, 1)), brass=n.brushed('brass', (.80, .49, .15), .28, (1, 26, 1)),
                bore=n.material('bore', (.30, .31, .32), .4, 1., noise=5), brassin=n.material('brassin', (.50, .29, .08), .42, 1., noise=5),
                cut=n.material('cutface', (1, .34, .03), .5, noise=7, bump=(34, .12), stretch=(1, 1, 6), emit=.10, vary=.12), brasscut=n.material('brasscut', (.95, .62, .20), .5, .55, noise=9, emit=.05),
                chrome=n.polished((.78, .8, .83)), key=n.brushed('keymetal', (.80, .82, .84), .22, (1, 1, 22)),
                head=n.material('head', (1, .42, .02), .38, noise=3, bump=(60, .05), coat=.25),
                low=n.material('low', (.0, .46, .42), .22, .75, coat=.5, noise=4), top=n.material('top', (.9, .07, .025), .24, .6, coat=.5, noise=4),
                spring=n.polished((.8, .82, .85)), dark=n.plastic('dark', (.02, .025, .03), .35), keycut=n.material('keycut', (.86, .88, .9), .45, .4))


class Key:
    def __init__(w, M, roots=ROOT, parent=None, section=None, mark=None):
        w.g = n.empty('key', parent)
        ys = np.linspace(-1.5, 4.42, 420)
        top = [(y, teeth(y, roots) if y > 0 else .5) for y in ys if teeth(y, roots) > -5]
        poly = top+[(4.42, -.36), (4.2, -.66), (3.95, -.86), (-1.5, -.86)]
        b = solid('blade', poly, -.15, .15, M['key'], w.g, 'X')
        g1 = box(.075, .4, -.35, 9, -.52, -.30, M['key']); g2 = box(-.4, -.085, -.35, 9, -.12, .04, M['key'])   # milled grooves
        ts = [g1, g2]
        if section is not None: ts.append(box(-5, 5, -30, section, -5, 5, M['keycut']))
        carve(b, ts, .012, 25); drop(ts); w.blade = b
        if section is not None: return
        w.collar = n.rbox('collar', (.46, .5, 1.62), (0, -.42, -.18), M['key'], .07, w.g)
        # rounded head with a moulded cover
        R = 1.9; c = (-2.75, -.18)
        pts = []
        for i in range(96):
            a = 2*math.pi*i/96; q = (abs(math.cos(a))**3.2+abs(math.sin(a))**3.2)**(-1/3.2); pts.append((c[0]+1.72*q*math.cos(a), c[1]+R*q*math.sin(a)))
        h = solid('head', pts, -.3, .3, M['head'], w.g, 'X')
        hole = solid('tool', disc(.48, 48, (c[0]-.85, c[1])), -1, 1, M['key'], axis='X')
        carve(h, [hole], .1, 35); drop([hole]); h.modifiers['bevel'].segments = 4
        ring = [(0+.02*math.sin(3*a), c[0]-1.5+.95*math.cos(a), c[1]-.3+.95*math.sin(a)) for a in np.linspace(0, 2*math.pi, 60)]
        n.tube('ring', ring, .075, M['chrome'], w.g, 12, True)
        if mark is not None:                                 # the one wrong valley
            y0, z0 = Y[mark], roots[mark]
            q = np.linspace(y0-.36, y0+.36, 40); up = [(y, teeth(y, roots)+.008) for y in q]
            solid('mark', up+[(y, z-.10) for y, z in up[::-1]], -.158, .158, n.glow('mark', (1, .05, .0), 1.3), w.g, 'X')


# ------------------------------------------------------------------ the lock
class Lock:
    """cut: None, 'side' (x>0 removed), 'lid' (only the x>0 half) or 'front' (y < the third pin removed)."""
    def __init__(w, M=None, cut='side', pins=True, roots=ROOT, parent=None):
        M = w.M = M or mats(); w.cut, w.roots = cut, roots
        w.root = n.empty('lock', parent); w.plug = n.empty('plug', w.root); yc = Y[2]
        # housing: a round barrel with a tower for springs and pins
        a0 = math.asin(.64/1.42); arc = [(1.42*math.sin(t), 1.42*math.cos(t)) for t in np.linspace(a0, 2*math.pi-a0, 90)]
        poly = arc+[(-.64, 2.96), (-.58, 3.09), (-.46, 3.15), (.46, 3.15), (.58, 3.09), (.64, 2.96)]
        h = solid('housing', poly, 0, LEN, M['nickel'], w.root)
        ts = [solid('tool', disc(1.022), -1, 9, M['bore'])]+[post(y, .255, .6, TOPZ, M['bore']) for y in Y]
        saw = {'side': lambda m: box(.004, 9, -9, 19, -9, 9, m), 'lid': lambda m: box(-9, .004, -9, 19, -9, 9, m), 'front': lambda m: box(-9, 9, -9, yc, -9, 9, m)}.get(cut)
        if saw: ts.append(saw(M['cut']))
        w.housing = faced(carve(h, ts), M['facenickel']); drop(ts)
        # plug
        p = lathe('plugbody', [(1.13, -.24), (1.2, -.17), (1.2, -.03), (1., -.02), (1., LEN+.02)], M['brass'], w.plug)
        ts = [box(-.18, .18, -1, 4.45, -.9, .56, M['brassin'])]+[post(y, .245, REST-.02, 1.4, M['brassin']) for y in Y]
        if saw: ts.append(saw(M['brasscut']))
        w.plugbody = faced(carve(p, ts), M['facebrass']); drop(ts)
        for x, z in ((.15, -.41), (-.155, -.04)):            # ridges of the keyway
            if cut == 'side' and x > 0: continue
            if cut == 'lid' and x < 0: continue
            y0 = yc if cut == 'front' else -.2; n.rbox('ward', (.09, 4.4-y0, .12), (x*1.05, (4.4+y0)/2, z), M['brass'], .01, w.plug)
        w.low, w.top, w.spr = [], [], []
        if not pins: return
        for i, y in enumerate(Y):
            if cut == 'front' and i < 2: w.low.append(None); w.top.append(None); w.spr.append(None); continue
            L = SHEAR-roots_right(i); r = PR
            o = n.revolve('lowpin', [(1e-4, 0), (.05, 0), (r-.03, (r-.08)*.9), (r, (r-.05)*.9+.03), (r, L-.03), (r-.03, L), (1e-4, L)], M['low'], w.plug, seg=40); o.rotation_euler = (math.pi/2, 0, 0); w.low.append(o)
            o = n.revolve('toppin', [(1e-4, 0), (r-.03, 0), (r, .03), (r, DRV-.1), (r-.07, DRV), (1e-4, DRV)], M['top'], w.root, seg=40); o.rotation_euler = (math.pi/2, 0, 0); w.top.append(o)
            w.spr.append(coil('spring', .17, .036, 8, M['spring'], w.root))

    def pose(w, f, s=None, twist=0., roots=None, lift=None):
        """s: key shoulder distance from home (None = no key). twist: plug angle in radians. lift: per-pin extra height."""
        w.plug.rotation_euler = (0, twist, 0); n.key(w.plug, f, 'rotation_euler'); w.z = []
        for i, y in enumerate(Y):
            if w.low and w.low[i] is None: w.z.append(0); continue
            z = REST if s is None else ride(y, s, roots or w.roots)
            if lift: z = max(z, lift[i])
            if not w.low: continue
            zt = z+SHEAR-roots_right(i); w.z.append(zt)
            w.low[i].location = (0, y, z); w.top[i].location = (0, y, zt+.004)
            n.key(w.low[i], f, 'location'); n.key(w.top[i], f, 'location'); n.aim(w.spr[i], (0, y, zt+DRV-.02), (0, y, TOPZ), f, True)


def roots_right(i): return ROOT[i]


def coil(name, r, wire, turns, mat, parent=None):
    """Unit-length compression spring with closed, flat ends. Stretch it with ns3d.aim()."""
    p = []; N = turns*22
    for i in range(N+1):
        k = i/N; z = np.interp(k*turns, [0, 1, turns-1, turns], [.02, .05, .95, .98]); a = 2*math.pi*turns*k; p.append((r*math.cos(a), r*math.sin(a), z))
    return n.tube(name, p, wire, mat, parent, 12)


def sweep(y=4.9, z=-1.95, c=(.018, .05, .068), back=9, wide=40):
    """Studio sweep: a dark glossy bench that curves up into the wall. Runs along Y for side views (wall at x=-back)."""
    R = 5; prof = [(30, 0), (-back+R, 0)]+[(-back+R-R*math.sin(a), R-R*math.cos(a)) for a in np.linspace(0, math.pi/2, 14)]+[(-back, 40)]
    v = [(x, yy, z+h) for yy in (-wide, wide) for x, h in prof]; N = len(prof)
    m = n.material('bench', c, .34, noise=1.1, bump=(7, .05), coat=.2, vary=.25)
    return n.mesh('sweep', v, [(i, i+1, i+1+N, i+N) for i in range(N-1)], m, smooth=60)


def curl(mat, r=1.75, a0=150, a1=35, w=.07, parent=None):
    """Curved turning arrow in the XZ plane, drawn clockwise."""
    g = n.empty('curl', parent); A = np.radians(np.linspace(a0, a1, 40))
    n.tube('arc', [(r*math.cos(a), 0, r*math.sin(a)) for a in A], w, mat, g)
    a = A[-1]; c = n.revolve('tip', [(1e-4, .5), (.2, 0), (1e-4, 0)], mat, g, seg=32); d = (math.sin(a), 0, -math.cos(a))
    c.location = (r*math.cos(a), 0, r*math.sin(a)); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector(d).to_track_quat('Y', 'Z')
    return g


# ------------------------------------------------------------------ bolt, crank and frame (seen from behind)
class Bolt:
    ARM = 1.95
    def __init__(w, M):
        w.g = n.empty('bolt'); w.crank = n.empty('crank'); y = LEN+.55
        n.rbox('tail', (.24, 2.2, .9), (0, LEN+.9, 0), M['chrome'], .05, w.crank); n.cyl('hub', .66, LEN+.1, y+.9, M['facenickel'], w.crank, bevel=.05)
        arm = solid('arm', hull([((0, 0), .78), ((0, w.ARM), .46)]), y+.62, y+.95, M['key'], w.crank); carve(arm, [], .05)
        n.cyl('peg', .2, y-.05, y+1.12, M['top'], w.crank, (0, 0, w.ARM), bevel=.05)
        bar = solid('bar', [(-.95, .74), (5, .74), (5, 2.56), (-.95, 2.56)], y, y+.45, M['facebrass'], w.g)   # the peg works in this slot
        sl = solid('tool', [(-.235, .88), (.235, .88), (.235, 2.24), (-.235, 2.24)], y-2, y+3, M['brassin']); carve(bar, [sl], .05); drop([sl])
        n.rbox('head', (3.3, 1.5, 2.0), (4.65, y+.2, 1.65), M['facebrass'], .1, w.g, 4)
        wood = woodm('jamb', (.30, .15, .06), (1, 1, .12)); x0 = 5.15; paint = n.material('paint', (.016, .105, .125), .4, coat=.3, noise=1.6, bump=(5, .05), vary=.12)
        for z0, z1 in ((-16, .55), (2.75, 20)):
            n.rbox('jamb', (5, 6.5, z1-z0), (x0+2.5, 2.9, (z0+z1)/2), wood, .07)
            n.rbox('stile', (1.7, 5.4, z1-z0), (x0-1.05, 3.2, (z0+z1)/2), paint, .07)
            n.rbox('sawn', (1.7, .06, z1-z0-.1), (x0-1.05, 5.92, (z0+z1)/2), M['cut'], .02)
        n.rbox('pocket', (1.4, 6, 2.2), (x0+4.3, 2.9, 1.65), M['dark'], .02); n.rbox('pocketb', (5, 1, 2.2), (x0+2.5, 2.2, 1.65), M['dark'], .02)
        for z in (-.25, 3.55): n.rbox('strike', (.1, 2.6, 1.55), (x0-.04, 4.6, z), M['chrome'], .03)
        n.rbox('skin', (22, .6, 40), (x0-11.2, .4, 1), paint, .05)

    def pose(w, f, k):
        """k 0..1: the crank swings 110 degrees and its peg drags the bolt back."""
        a = math.radians(-55+110*k); a = -a; w.crank.rotation_euler = (0, a, 0); n.key(w.crank, f, 'rotation_euler')
        x = w.ARM*math.sin(a); w.g.location = (x, 0, 0); n.key(w.g, f, 'location'); return x


def woodm(name, c, stretch=(.12, 1, 1), scale=5., rough=.6):
    """Wood: long stretched grain in colour, roughness and relief."""
    m = n.material(name, c, rough, noise=scale, bump=(scale*2.2, .35), vary=.55, stretch=stretch, spec=.3); return m


# ------------------------------------------------------------------ the front door
class Door:
    """Everything on the leaf hangs from `leaf`, which swings on a hinge far to the left."""
    HX, EDGE = -46., 8.2
    def __init__(w, M, open_gap=True):
        w.M = M; w.leaf = n.empty('leaf', None, (w.HX, 0, 0)); g = n.empty('leafg', w.leaf, (-w.HX, 0, 0)); w.g = g
        paint = n.material('paint', (.016, .105, .125), .33, coat=.45, noise=1.6, bump=(5, .05), vary=.12)
        W = w.EDGE+18; face = .32
        slab = solid('slab', [(w.EDGE-W, -40), (w.EDGE, -40), (w.EDGE, 30), (w.EDGE-W, 30)], face, 7.2, paint, g)
        hole = solid('tool', disc(1.44), -5, 20, M['dark']); edge = box(w.EDGE-1, w.EDGE+1, 2.6, 5.0, .55, 2.75, M['dark']); carve(slab, [hole, edge], .06); drop([hole, edge])
        for z0, z1 in ((4.9, 29), (-39, -15.5)):             # raised panels with a moulding
            x0, x1 = w.EDGE-W+3, w.EDGE-4.4; cx, cz = (x0+x1)/2, (z0+z1)/2
            for s, t, y in ((0, .9, .0), (.55, .5, .12)):
                for a in (-1, 1):
                    n.rbox('mould', (x1-x0-2*s, .7, t), (cx, face+y, cz+a*((z1-z0)/2-s)), paint, .22, g, 4); n.rbox('mould', (t, .7, z1-z0-2*s), (cx+a*((x1-x0)/2-s), face+y, cz), paint, .22, g, 4)
            n.rbox('field', (x1-x0-4.2, .6, z1-z0-4.2), (cx, face+.05, cz), paint, .25, g, 4)
        # escutcheon, plug face, lever
        n.revolve('rose', [(1.22, .1), (1.22, -.16), (1.3, -.22), (1.55, -.24), (2.5, -.02), (2.62, .1), (2.64, .34)], M['brass'], g, smooth=50, seg=128)
        w.lock = Lock(M, None, False, parent=g); w.lock.housing.hide_render = True
        zl = -9.2; n.revolve('rose2', [(.01, -.5), (1.7, -.5), (1.95, -.36), (2.0, .34)], M['brass'], g, smooth=50, loc=(0, 0, zl)); n.cyl('neck', .72, -2.1, -.4, M['brass'], g, (0, 0, zl), bevel=.05)
        pts = [(0, -2.15, zl), (-1.2, -2.3, zl+.03), (-3.4, -2.35, zl+.06), (-5.6, -2.3, zl-.02), (-7.0, -2.15, zl-.16)]
        n.tube('lever', catmull(pts), .52, M['brass'], g, 24); n.cyl('leverend', .74, -2.72, -1.7, M['brass'], g, (0, 0, zl), bevel=.12)
        # frame, wall and the lit hallway behind
        trim = n.material('trim', (.43, .41, .36), .5, noise=2, vary=.1, bump=(6, .06)); x = w.EDGE+.22
        n.rbox('stop', (1.3, 7, 90), (x+.65, 4.4, 0), trim, .12); n.rbox('case', (5.2, 1.5, 90), (x+2.9, .1, 0), trim, .3, seg=5); n.rbox('bead', (.9, 1.0, 90), (x+4.9, -.7, 0), trim, .35, seg=5)
        wall = n.material('wall', (.05, .075, .085), .85, noise=2.5, vary=.35, bump=(4, .6)); n.rbox('wallr', (40, 2, 90), (x+25, .8, 0), wall, .05)
        n.rbox('hallback', (90, 1, 90), (20, 46, 0), n.material('hallp', (1, .50, .20), .8, emit=.55), .05); n.rbox('rail', (90, 1, 1.4), (20, 45, -14), trim, .2)
        g2 = n.empty('pic', None, (17.5, 45, 3)); n.rbox('pf', (8, .8, 11), (0, 0, 0), M['dark'], .2, g2); n.rbox('pp', (6, .3, 9), (0, -.5, 0), n.material('pp', (.7, .5, .25), .7), .1, g2)
        w.strike = n.rbox('strike', (.08, 2.6, 4.4), (x+.0, 4.1, 1.65), M['chrome'], .03)
        w.bolt = n.rbox('deadbolt', (4, 1.5, 1.7), (w.EDGE-.9, 3.8, 1.65), M['brass'], .09, g)

    def swing(w, f, a):
        w.leaf.rotation_euler = (0, 0, a); n.key(w.leaf, f, 'rotation_euler')


def catmull(P, k=10):
    P = [np.array(p, 'f8') for p in P]; P = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o = []
    for i in range(1, len(P)-2):
        a, b, c, d = P[i-1:i+3]
        for t in np.linspace(0, 1, k, endpoint=i == len(P)-3): o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o


# ------------------------------------------------------------------ the wooden ancestor
class Wooden:
    """Sliding bolt with three loose pegs. The key's own pegs push them up, then it drags the bolt."""
    PX = [-1.5, 0., 1.5]
    def __init__(w):
        oak = woodm('oak', (.34, .17, .06), (.1, 1, 1)); pale = woodm('pale', (.62, .40, .17), (.1, 1, 1)); dark = woodm('darkoak', (.12, .055, .022), (1, 1, .1), 4)
        cut = woodm('sawn', (.95, .42, .07), (.1, 1, 1)); cut.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .35, .03, 1); cut.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .12
        for i in range(9): n.rbox('plank', (3.6, 1, 44), (-15.2+i*3.8, 4.2, 0), dark, .16)
        h = solid('case', [(-3.2, -2.6), (3.2, -2.6), (3.2, 4.4), (-3.2, 4.4)], -1.5, 3.5, oak)
        ts = [box(-9, 9, -.95, 2.2, -1.54, .59, dark)]+[post_at(x, .5, .36, .3, 3.7, dark) for x in w.PX]+[box(-9, 9, -9, .5, -9, 9, cut)]
        carve(h, ts, .05); drop(ts)
        w.beam = n.empty('beam'); b = solid('beam', [(-7.6, -1.5), (9.5, -1.5), (9.5, .55), (-7.6, .55)], -.9, 2.15, pale, w.beam)
        ts = [box(-9, 2.35, -.4, 1.5, -1.15, -.05, dark)]+[post_at(x, .5, .34, -.5, 2, dark) for x in w.PX]+[box(-9, 11, -9, .5, -9, 9, cut)]; carve(b, ts, .04); drop(ts)
        w.pegs = []
        teal = n.material('peg', (.02, .40, .37), .5, noise=6, vary=.2, bump=(18, .2))
        for x in w.PX:
            g = n.empty('peg', None, (x, .5, 0)); o = n.cyl('peg', .29, -.02, 1.9, teal, g, axis='Z', bevel=.05); o = n.cyl('cap', .34, 1.9, 2.2, teal, g, axis='Z', bevel=.07); w.pegs.append(g)
        w.key = n.empty('wkey'); n.rbox('kbar', (9.4, .8, .3), (-2.9, .5, -.15), n.material('kw', (.90, .86, .74), .5, noise=5, vary=.12, bump=(12, .3), stretch=(.1, 1, 1)), .1, w.key)
        for x in w.PX: n.cyl('kpeg', .24, -.05, .62, n.material('kp', (.95, .90, .78), .5), w.key, (x, .5, 0), axis='Z', bevel=.05)

    def pose(w, f, kx, kz, slide):
        """kx: key distance still to go, kz: lift 0..1, slide: bolt travel"""
        z = -.85+.8*kz; w.key.location = (slide-kx, 0, z); w.beam.location = (slide, 0, 0); n.key(w.key, f, 'location'); n.key(w.beam, f, 'location')
        for i, g in enumerate(w.pegs):
            g.location.z = max(-.03, z+.62) if kx < .02 else -.03; n.key(g, f, 'location')


def hull(cs, k=24):
    """Outline round two circles stacked along z."""
    (c0, r0), (c1, r1) = cs; a = math.asin((r0-r1)/(c1[1]-c0[1]))
    return [(c1[0]+r1*math.cos(t), c1[1]+r1*math.sin(t)) for t in np.linspace(a, math.pi-a, k)]+[(c0[0]+r0*math.cos(t), c0[1]+r0*math.sin(t)) for t in np.linspace(math.pi-a, 2*math.pi+a, k)]


def post_at(x, y, r, z0, z1, mat):
    o = post(y, r, z0, z1, mat); [setattr(v.co, 'x', v.co.x+x) for v in o.data.vertices]; return o
