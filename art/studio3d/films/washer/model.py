"""The washer, built from ns3d parts. Groups: cab (shell), front (door panel), tub, drum, rear drive."""
import math, pathlib, random
import numpy as np
import bpy
from mathutils import Vector
import ns3d as n

HERE = pathlib.Path(__file__).parent
CZ = 4.3                      # height of the drum axis
HW, D0, D1, TOP = 3.35, -3.1, 3.1, 8.6
TOWELS = [(1, .42, .04), (.80, .83, .82), (.03, .42, .42), (.85, .12, .06), (.10, .2, .42), (.9, .62, .25)]


class Washer:
    def __init__(w, cut=False, shell=True, front=True, back=True, side=(True, True), cloth=None, room=True, basket=True,
                 tub=True, top=True, tub_arc=(0, 360), glass=True):
        M = w.M = dict(enamel=n.enamel(), dark=n.plastic('dark', (.02, .025, .03), .3), grey=n.plastic('grey', (.3, .33, .36)),
                       tub=n.plastic('tub', (.50, .56, .60), .5), rubber=n.rubber(), steel=n.brushed(), perf=n.perforated(),
                       chrome=n.polished(), cast=n.cast(), copper=n.copper(), conc=n.concrete(), cut=n.cutface(),
                       spring=n.polished((.75, .77, .8)), teal=n.plastic('teal', (.02, .36, .36), .35), blue=n.plastic('blue', (.03, .2, .3), .35),
                       inner=n.material('inner', (.22, .25, .27), .6, .6, noise=3))
        w.root = n.empty('machine'); w.cab = n.empty('cab', w.root); w.frontg = n.empty('front', w.root)
        w.tub = n.empty('tub', w.root, (0, 0, CZ)); w.drum = n.empty('drum', w.tub)
        if shell: w._shell(back, side, top)
        if front: w._front()
        w._tub(cut, tub_arc) if tub else None
        w._drum(cut); w._drive(); w._suspension()
        if cloth: w._cloth(cloth)
        if room: w._room(room == 'rear', basket)
        if glass: w._glass()

    # ---------------------------------------------------------- cabinet
    def _shell(w, back, side, top):
        M, c = w.M, w.cab; H = TOP-.45; w.sides = {}
        for s, on in zip((-1, 1), side):
            if not on: continue
            g = w.sides[s] = n.empty('sideg', c)
            n.rbox('side', (.09, D1-D0-.1, H), (s*HW, 0, .45+H/2), M['enamel'], .03, g)
            for z in (2.2, 4.4, 6.6):                       # pressed stiffening swages
                n.rbox('swage', (.05, 4.4, .5), (s*(HW+.03), .1, z), M['enamel'], .024, g)
        if back: n.rbox('back', (2*HW, .08, H), (0, D1-.05, .45+H/2), M['enamel'], .02, c)
        n.rbox('base', (2*HW, D1-D0-.1, .22), (0, 0, .5), M['inner'], .05, c)
        for x in (-1, 1):
            n.rbox('rail', (.3, D1-D0-.3, .3), (x*(HW-.22), 0, TOP-.25), M['inner'], .04, c)
            for y in (-1, 1):
                n.cyl('foot', .28, 0, .18, M['rubber'], c, (x*2.8, y*2.6, 0), axis='Z')
                n.cyl('stem', .1, .15, .45, M['chrome'], c, (x*2.8, y*2.6, 0), axis='Z')
        if top:
            n.rbox('top', (2*HW+.12, D1-D0+.12, .3), (0, 0, TOP+.13), M['enamel'], .1, c, 5)
            n.rbox('topseam', (2*HW-.05, D1-D0-.05, .06), (0, 0, TOP-.04), M['dark'], .01, c)

    def _front(w):
        M, g = w.M, w.frontg; y = D0
        n.panel_with_hole('frontpanel', 2*HW, 6.55, .12, (0, y, .75+6.55/2), 1.98, CZ-(.75+6.55/2), M['enamel'], g)
        n.rbox('kick', (2*HW-.02, .1, .55), (0, y+.05, .45), M['enamel'], .04, g)
        n.rbox('filter', (.95, .06, .42), (2.35, y-.02, 1.1), M['enamel'], .03, g)
        # control band
        n.rbox('band', (2*HW, .2, 1.22), (0, y-.02, 7.93), M['enamel'], .07, g)
        n.rbox('drawer', (2.0, .14, .92), (-2.15, y-.11, 7.93), M['enamel'], .06, g)
        n.rbox('grip', (1.2, .08, .18), (-2.15, y-.17, 7.62), M['dark'], .035, g)
        n.rbox('screen', (2.05, .05, .74), (2.0, y-.125, 7.95), M['dark'], .03, g)
        w.led = n.glow('led', (.1, .9, .8), 2.5)
        w.bars = []
        for i, hgt in enumerate((.12, .2, .3, .2, .34, .22, .12)):
            w.bars.append(n.rbox('bar', (.07, .02, hgt), (1.35+i*.13, y-.155, 7.95), w.led, .008, g))
        for i in range(3): n.cyl('btn', .09, 0, -.05, M['grey'], g, (2.45+i*.24, y-.14, 7.95))
        n.cyl('dialring', .5, 0, -.1, M['chrome'], g, (.1, y-.1, 7.93), bevel=.03, seg=64)
        w.dial = n.cyl('dial', .42, 0, -.34, M['enamel'], g, (.1, y-.14, 7.93), bevel=.07, seg=64)
        n.rbox('mark', (.05, .03, .2), (.1, y-.49, 8.15), n.glow('mark', (1, .45, .05), 2), .01, g)
        # door: chrome ring, dark inner ring, glass bowl, handle, hinge
        n.revolve('doorring', [(1.62, .05), (1.62, -.16), (1.70, -.27), (1.86, -.33), (2.04, -.28), (2.13, -.14), (2.14, .05)], M['chrome'], g, loc=(0, y-.05, CZ), smooth=60)
        n.revolve('doorinner', [(1.36, .3), (1.40, -.1), (1.50, -.17), (1.64, -.17)], M['dark'], g, loc=(0, y-.05, CZ), smooth=60)
        bowl = [(1.40*math.cos(a), .1+1.0*math.sin(a)) for a in np.linspace(0, math.pi/2-.02, 16)]
        n.revolve('bowl', bowl, n.thin_glass((.82, .93, .96)), g, loc=(0, y-.05, CZ), smooth=80)
        n.rbox('handle', (.24, .26, 1.15), (1.88, y-.45, CZ), M['dark'], .09, g, 4)
        for z in (-.45, .45): n.rbox('hinge', (.34, .2, .3), (-2.15, y-.13, CZ+z), M['chrome'], .05, g)

    # ---------------------------------------------------------- tub + drum
    def _tub(w, cut, arc):
        M, t = w.M, w.tub; ri, ro, yb = 2.62, 2.76, 1.95
        if cut:            # front wall sawn off: see straight in, orange ring = the saw line
            wall = [(ri, -1.72), (ro, -1.72), (ro, yb), (.45, yb+.12), (.45, yb), (ri, yb-.14)]
            n.revolve('tubwall', wall, M['tub'], t, closed=True, smooth=40)
            n.revolve('sawn', [(ri-.005, -1.72), (ri, -1.765), (ro, -1.765), (ro+.005, -1.72)], M['cut'], t)
        else:
            wall = [(1.72, -2.35), (ro-.25, -2.35), (ro, -2.1), (ro, yb), (.45, yb+.12), (.45, yb), (ri, yb-.14), (ri, -2.02), (ri-.2, -2.22), (1.72, -2.22)]
            n.revolve('tubwall', wall, M['tub'], t, arc[0], arc[1], closed=True, cap=M['cut'], smooth=40)
            n.revolve('gasket', [(1.74, -2.2), (1.78, -2.45), (1.62, -2.55), (1.72, -2.7), (1.58, -2.8), (1.66, -2.92), (1.52, -2.98), (1.5, -2.75), (1.56, -2.3)], M['rubber'], t, arc[0], arc[1], smooth=70)
        for y in (-1.45, -.5, .45, 1.4):
            n.revolve('rib', [(ro-.02, y-.05), (ro+.11, y-.045), (ro+.11, y+.045), (ro-.02, y+.05)], M['tub'], t, arc[0], arc[1], closed=True, cap=M['cut'])
        for i in range(24):
            a = 2*math.pi*(i+.5)/24
            if arc[1]-arc[0] < 360 and not arc[0]+2 < math.degrees(a) % 360 < arc[1]-2 and not arc[0]+2 < math.degrees(a)+360 < arc[1]-2: continue
            n.rbox('lrib', (.13, 3.1, .07), ((ro+.04)*math.cos(a), .05, (ro+.04)*math.sin(a)), M['tub'], .015, t, 2, rot=(0, -a, 0))
        # concrete: one block on top, crescents on the front face
        w.blocks = []
        b = n.revolve('block_top', [(2.92, -1.3), (3.0, -1.38), (3.5, -1.38), (3.58, -1.3), (3.58, .9), (3.5, .98), (3.0, .98), (2.92, .9)], M['conc'], t, 58, 122, 40, closed=True, cap=M['conc'], smooth=30)
        w.blocks.append(b)
        for a in (68, 112):
            a = math.radians(a); o = n.cyl('blockbolt', .13, 0, .1, M['chrome'], t, (3.56*math.cos(a), -.2, 3.56*math.sin(a)), axis='Z', seg=6)
        if not cut:
            for a0, a1 in ((200, 340), (25, 75), (105, 155)):
                if arc[1]-arc[0] < 360 and not (arc[0] <= a0 and a1 <= arc[1]): continue
                w.blocks.append(n.revolve('block_front', [(1.98, -2.42), (2.05, -2.37), (2.6, -2.37), (2.68, -2.45), (2.68, -2.74), (2.6, -2.82), (2.05, -2.82), (1.98, -2.74)], M['conc'], t, a0, a1, 48, closed=True, cap=M['conc'], smooth=30))
                for a in (a0+12, a1-12):
                    a = math.radians(a); n.bolt((2.33*math.cos(a), -2.82, 2.33*math.sin(a)), M['chrome'], t, .1)
        for s in (-1, 1):                                  # spring ears and damper feet
            n.rbox('ear', (.5, .3, .28), (s*2.42, -.1, 1.72), M['tub'], .05, t, rot=(0, s*.6, 0))
            for y in (-1., 1.): n.rbox('lug', (.32, .3, .5), (s*1.5, y, -2.5), M['tub'], .06, t, rot=(0, s*.5, 0))

    def _drum(w, cut):
        M, d = w.M, w.drum; R, y0, y1 = 2.35, -1.8, 1.4
        n.revolve('wall', [(R, y0), (R, -1.1), (R-.05, -1.04), (R-.05, -.96), (R, -.9), (R, .5), (R-.05, .56), (R-.05, .64), (R, .7), (R, y1)], M['perf'], d, smooth=50, seg=180)
        back = [(R, y1), (R-.12, y1+.1), (1.9, y1+.1), (1.75, y1-.02), (1.0, y1-.02), (.85, y1+.08), (.02, y1+.08)]
        n.revolve('backplate', back, M['steel'], d, smooth=50, seg=128)
        for i in range(12):                                # embossed star: makes rotation readable
            a = 2*math.pi*i/12
            n.rbox('emboss', (.62, .06, .16), (1.37*math.cos(a), y1-.03, 1.37*math.sin(a)), M['chrome'], .028, d, 2, rot=(0, -a, 0))
        n.cyl('hub', .42, y1+.1, y1-.1, M['chrome'], d, bevel=.06)
        lip = [(R, y0), (R+.02, y0-.1), (R-.06, y0-.18), (R-.16, y0-.16), (R-.2, y0-.1)] if cut else \
              [(R, y0), (R, y0-.12), (R-.1, y0-.22), (1.85, y0-.26), (1.74, y0-.3), (1.66, y0-.24), (1.68, y0-.16)]
        n.revolve('lip', lip, M['chrome'], d, smooth=70)
        for k in range(3):                                 # lifters carry the laundry up
            a = 2*math.pi*k/3
            o = n.rbox('lifter', (.52, 2.7, .40), ((R-.2)*math.cos(a), -.2, (R-.2)*math.sin(a)), M['blue'], .17, d, 5, rot=(0, -a, 0))
            for y in (-1.1, -.5, .1, .7):
                n.cyl('lh', .05, 0, .02, M['dark'], d, ((R-.47)*math.cos(a), y, (R-.47)*math.sin(a)), axis='Z').rotation_euler = (0, -a-math.pi/2, 0)
        for k in range(3):                                 # cast spider behind the drum
            a = 2*math.pi*k/3+.5
            n.rbox('arm', (2.1, .24, .42), (1.15*math.cos(a), y1+.26, 1.15*math.sin(a)), M['cast'], .1, d, rot=(0, -a, 0))

    def _drive(w):
        M, d, t = w.M, w.drum, w.tub
        n.cyl('shaft', .24, 1.5, 2.75, M['chrome'], d)
        n.cyl('bearing', .62, 1.9, 2.25, M['cast'], t, bevel=.06)
        for i in range(6):                                 # webbed tub back, seen from behind
            a = math.pi*i/3+.3
            n.rbox('web', (1.9, .12, .09), (1.6*math.cos(a), 2.05, 1.6*math.sin(a)), M['tub'], .02, t, 2, rot=(0, -a, 0))
        py = 2.5; w.pulley = d
        n.revolve('pulley', [(1.5, py-.13), (1.62, py-.15), (1.62, py-.09), (1.58, py-.07), (1.58, py+.07), (1.62, py+.09), (1.62, py+.15), (1.5, py+.13), (1.42, py+.05), (1.42, py-.05)], M['cast'], d, closed=True)
        for i in range(5):
            a = 2*math.pi*i/5; n.rbox('spoke', (1.3, .12, .26), (.85*math.cos(a), py, .85*math.sin(a)), M['cast'], .05, d, rot=(0, -a, 0))
        n.cyl('phub', .36, py-.12, py+.14, M['cast'], d); n.cyl('pnut', .17, py+.12, py+.3, M['chrome'], d, seg=6)
        mx, mz, r0, r1 = .95, -3.05, 1.6, .24              # belt: open tangent loop around both pulleys
        w.motor = n.empty('motor', t, (mx, 0, mz)); w.rotor = n.empty('rotor', w.motor)
        L = math.hypot(mx, mz); ba = math.atan2(mz, mx); off = math.acos((r0-r1)/L)
        pts = [(r0*math.cos(a), py, r0*math.sin(a)) for a in np.linspace(ba+off, ba+2*math.pi-off, 72)]
        pts += [(mx+r1*math.cos(a), py, mz+r1*math.sin(a)) for a in np.linspace(ba-off, ba+off, 14)]
        v = []; q = []
        for i, p in enumerate(pts):
            c = Vector((0, 0, 0)) if i < 72 else Vector((mx, 0, mz))
            rad = (Vector(p)-c-Vector((0, py, 0))).normalized()
            for dy, dr in ((-.07, 0), (.07, 0), (.07, .05), (-.07, .05)): v.append(Vector(p)+rad*dr+Vector((0, dy, 0)))
        for i in range(len(pts)):
            j = (i+1) % len(pts)
            for k in range(4): q.append((i*4+k, i*4+(k+1) % 4, j*4+(k+1) % 4, j*4+k))
        n.mesh('belt', v, q, M['rubber'], t)
        n.cyl('mpulley', r1, py-.14, py+.14, M['chrome'], w.rotor); n.cyl('mshaft', .09, 1.9, py+.25, M['chrome'], w.rotor)
        for a in (0, math.pi/2): n.rbox('mk', (.36, .02, .07), (0, py+.15, 0), M['dark'], .008, w.rotor, 2, rot=(0, a, 0))
        m = w.motor
        n.cyl('mcapA', .62, 1.75, 1.95, M['cast'], m, bevel=.08); n.cyl('mcapB', .62, .1, .3, M['cast'], m, bevel=.08)
        n.cyl('stator', .68, .55, 1.5, M['steel'], m, bevel=.03)
        for yy in (.4, 1.62): n.revolve('coil', [(.42, yy-.12), (.58, yy-.1), (.63, yy), (.58, yy+.1), (.42, yy+.12)], M['copper'], m, smooth=70)
        for i in range(18):
            a = 2*math.pi*i/18; n.rbox('fin', (.08, .9, .025), (.7*math.cos(a), 1.02, .7*math.sin(a)), M['steel'], .008, m, 1, rot=(0, -a, 0))
        for s in (-1, 1): n.rbox('mount', (.22, .5, .6), (s*.55, 1., .5), M['cast'], .05, m, rot=(0, -s*.35, 0))

    # ---------------------------------------------------------- suspension
    def _suspension(w):
        M = w.M; w.springs, w.dampers = [], []
        for s in (-1, 1):
            w.springs.append((n.spring('spring', .24, .055, 13, M['spring'], w.root), Vector((s*2.62, -.1, 1.88)), Vector((s*2.9, -.1, TOP-.42))))
            n.rbox('hook', (.5, .34, .1), (s*2.95, -.1, TOP-.42), M['cast'], .03, w.cab)
            for y in (-1., 1.):
                body = n.empty('dbody', w.root); rod = n.empty('drod', w.root)
                n.cyl('case', .24, .12, 1.15, M['teal'], body, bevel=.04, axis='Z')
                n.cyl('collar', .27, 1.0, 1.2, M['grey'], body, bevel=.04, axis='Z')
                n.cyl('rod', .12, .1, 1.5, M['chrome'], rod, axis='Z'); n.cyl('eye', .2, -.12, .16, M['rubber'], rod, axis='Z')
                n.cyl('pin', .2, -.14, .14, M['rubber'], body, axis='Y')
                w.dampers.append((body, rod, Vector((s*1.68, y, -2.72)), Vector((s*2.45, y, .78))))

    def pose(w, f, drum=0., dx=0., dz=0., roll=0., root=(0, 0, 0), yaw=0., tilt=0., rotor=None):
        """Key the whole machine for one frame. Springs and dampers follow the tub."""
        w.drum.rotation_euler = (0, drum, 0); n.key(w.drum, f, 'rotation_euler')
        w.tub.location = (dx, 0, CZ+dz); w.tub.rotation_euler = (0, roll, 0); n.key(w.tub, f, 'location', 'rotation_euler')
        w.rotor.rotation_euler = (0, drum*6.5 if rotor is None else rotor, 0); n.key(w.rotor, f, 'rotation_euler')
        w.root.location = root; w.root.rotation_euler = (0, tilt, yaw); n.key(w.root, f, 'location', 'rotation_euler')
        c, s = math.cos(roll), math.sin(roll)
        tr = lambda p: Vector((p.x*c+p.z*s+dx, p.y, -p.x*s+p.z*c+CZ+dz))
        for o, a, b in w.springs: n.aim(o, tr(a), b, f, True)
        for body, rod, a, b in w.dampers: n.aim(body, b, tr(a), f); n.aim(rod, tr(a), b, f)

    # ---------------------------------------------------------- laundry
    def _cloth(w, c):
        """c = (sim name, first sim frame, still?)  meshes live in the drum frame."""
        name, start, still = c
        z = np.load(HERE/'sim'/f'{name}.npz'); w.sim = z['c0'].astype('f4'); w.simth = z['th']; off = z['off']; grids = z['grids']
        w.cstart, w.still = start, still; w.cloths = []
        for i, (nx, ny) in enumerate(grids):
            idx = np.arange(nx*ny).reshape(ny, nx)
            f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
            uv = np.stack(np.meshgrid(np.arange(nx)/11, np.arange(ny)/11), -1).reshape(-1, 2)
            o = n.mesh(f'towel{i}', w.sim[start][off[i]:off[i+1]], [tuple(map(int, q)) for q in f], n.towel(f'towel{i}', TOWELS[i % 6]), w.drum, smooth=180, uv=uv)
            m = o.modifiers.new('thick', 'SOLIDIFY'); m.thickness = .05; m.offset = 0
            m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = 2
            w.cloths.append((o, off[i], off[i+1]))

    def set_cloth(w, frame_index):
        if not getattr(w, 'cloths', None) or w.still: return
        k = min(len(w.sim)-1, w.cstart+frame_index)
        for o, a, b in w.cloths:
            o.data.vertices.foreach_set('co', w.sim[k][a:b].ravel()); o.data.update()

    # ---------------------------------------------------------- set dressing
    def _room(w, rear, basket):
        """rear=True turns the room round: the wall stands on the door side."""
        M = w.M; fy, wy = (22, -6) if rear else (4.6, 4.6)
        n.mesh('floor', [(-14, -14, 0), (14, -14, 0), (14, fy, 0), (-14, fy, 0)], [(0, 1, 2, 3)], n.floor_tiles(2.6), uv=[(-14, -14), (14, -14), (14, fy), (-14, fy)], smooth=0)
        n.mesh('roomwall', [(-14, wy, 0), (14, wy, 0), (14, wy, 22), (-14, wy, 22)], [(0, 1, 2, 3)], n.boards(1.5), uv=[(0, 0), (28, 0), (28, 22), (0, 22)], smooth=0)
        n.rbox('skirting', (28, .16, .9), (0, wy-.1*(1 if wy > 0 else -1), .45), n.material('skirt', (.03, .07, .09), .4), .05)
        if rear or not basket: return
        wicker = n.material('wicker', (.42, .2, .07), .7, noise=6, vary=.3, bump=(20, .6))
        g = n.empty('basket', None, (5.5, -1.2, 0)); w.basket = g
        for k in range(9):
            r = 1.35+.04*k
            n.tube('weave', [((r+.05*math.sin(a*14+k*math.pi))*math.cos(a), (r+.05*math.sin(a*14+k*math.pi))*math.sin(a), .14+k*.27) for a in np.linspace(0, 2*math.pi, 120)], .14, wicker, g, 8, True)
        for k, c in enumerate([(.8, .83, .82), (1, .42, .04), (.03, .42, .42)]):
            n.rbox('fold', (1.9, 1.5, .42), (0, 0, 2.35+k*.4), n.towel(f'fold{k}', c), .2, g, 5, rot=(0, .03*k, .15*k-.1))

    def _glass(w):
        g = w.glass = n.empty('glass', w.root, (-1.5, -1.6, TOP+.29))
        gl = n.thin_glass((.95, .99, 1), 1.28); wt = n.thin_glass((.62, .9, .95), 1.15)
        pr = [(.01, .02), (.5, .02), (.56, .08), (.64, 1.9), (.60, 1.93), (.57, 1.88), (.5, .2), (.01, .17)]
        o = n.revolve('tumbler', pr, gl, g, seg=64, smooth=50); o.rotation_euler = (math.pi/2, 0, 0)
        w.water = n.revolve('water', [(.005, .19), (.49, .22), (.545, 1.25), (.005, 1.25)], wt, g, seg=64, smooth=30); w.water.rotation_euler = (math.pi/2, 0, 0)
        rind = n.material('rind', (1, .55, .02), .4); flesh = n.material('flesh', (1, .78, .18), .35, emit=.15)   # lemon slice: the eye follows colour
        n.cyl('rind', .40, 1.1, 1.24, rind, w.water, (.05, 0, .06), bevel=.02); n.cyl('flesh', .35, 1.09, 1.25, flesh, w.water, (.05, 0, .06), bevel=.01)
        for i in range(4): n.rbox('seg', (.68, .01, .025), (.05, 1.255, .06), rind, 0, w.water, rot=(0, math.pi/4*i, 0))


def arrow(name, mat, parent, width=.17):
    """Force arrow along local +X from the axis outward; scale.x = length."""
    g = n.empty(name, parent)
    sh = n.cyl('shaft', width, 0, 1, mat, g, bevel=.01, axis='X')
    hd = n.revolve('head', [(.001, 0), (width*2.4, 0), (.001, width*4.6)], mat, g, seg=40); hd.rotation_euler = (0, 0, -math.pi/2)
    return g, sh, hd


def set_arrow(ar, f, length):
    g, sh, hd = ar; L = max(.001, length)
    k = min(1, L*3); sh.scale = (k, L, k); hd.location = (L, 0, 0); hd.scale = [min(1, L*1.5)]*3
    n.key(sh, f, 'scale'); n.key(hd, f, 'location', 'scale')
