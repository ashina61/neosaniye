"""How Does a Key Open a Lock? Thirteen shots on the ns3d kit. Each shot is one sentence of the narration."""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
FPS = 24
T = json.load(open(HERE/'timing.json')); L = [x['t0'] for x in T]; END = T[-1]['t1']+.85
NAMES = ['hook', 'open', 'plug', 'springs', 'jam', 'slide', 'valley', 'line', 'turn', 'bolt', 'wrong', 'wood', 'home']
F0 = [0]+[round((t-.05)*FPS) for t in L[1:]]+[round(END*FPS)]
SHOTS = [(NAMES[i], F0[i], F0[i+1]-F0[i]) for i in range(len(NAMES))]
WRONG = 1                                          # the valley cut too shallow in the wrong key


def build(name, N, samples=24, scale=1., res=None):
    import bpy
    from mathutils import Vector
    import ns3d as n, model as m, model_times
    s = n.reset(samples=samples, scale=scale); s.frame_start, s.frame_end = 1, N
    sec = N/FPS; A = {}; sin, cos, pi, ease = math.sin, math.cos, math.pi, n.ease
    warm, cool = (1, .84, .66), (.35, .8, 1); M = m.mats(); Y = m.Y
    at3 = lambda o, p: o.matrix_world @ Vector(p)

    def side(k=1100, r=600, f=260, c=(0, 2.3, .8), y=-3):
        """Light for the sawn side: soft key from the upper left, cool edge behind, low fill."""
        n.area('key', (9, c[1]+y*1.6, 9), c, 4, k, warm); n.area('rim', (-5, c[1]+6, 7), c, 3, r, cool)
        n.area('fill', (9, c[1]+6, 1), c, 6, f, (.55, .78, 1)); n.area('pool', (-3, c[1], 9), (-8, c[1], 3), 3, 420, (.25, .62, .8))
        m.sweep()
    def front(k=900, r=500, f=200):
        """Light for views along the lock axis."""
        n.area('key', (-7, -8, 8), (0, 2, .8), 4, k, warm); n.area('rim', (7, 3, 7), (0, 2, .8), 3, r, cool); n.area('fill', (7, -9, 0), (0, 2, .8), 6, f, (.55, .78, 1))
        n.mesh('back', [(-40, 14, -20), (40, 14, -20), (40, 14, 30), (-40, 14, 30)], [(0, 1, 2, 3)], n.material('backm', (.02, .055, .075), .6, noise=.4, vary=.3), smooth=0)
        n.area('pool', (0, 9, 6), (0, 14, 1), 4, 300, (.25, .62, .8))
    def laser(w, f, a, b, x=.262, k=1.):
        """A thin lit line along the edge of the plug, from y=a to y=b."""
        o = getattr(w, 'laser', None)
        if not o: o = w.laser = n.rbox('laser', (.018, 1, .03), (x, 0, m.SHEAR+.003), n.glow('laser', (.25, 1, .9), 5), 0)
        o.location.y = (a+b)/2; o.scale = (1, max(1e-3, b-a), k); n.key(o, f, 'location', 'scale')

    if name in ('hook', 'home'):
        home = name == 'home'; d = m.Door(M); key = m.Key(M, parent=d.lock.plug); key.g.location = (0, 0, 0)
        n.area('key', (-13, -16, 12), (-1, 0, -2), 6, 2300, warm); n.area('fill', (10, -20, -4), (0, 0, -3), 8, 500, (.5, .75, 1)); n.area('top', (4, -6, 16), (0, 0, 0), 3, 620, cool)
        n.window_light((-2, .3, 4), (1, .9, -.55), -22, (4.5, 5.5), 2, 3, .9, 9.)
        hall = n.area('hall', (14, 30, 16), (11, 12, -4), 9, 0, (1, .62, .28)); wash = n.area('wash', (12, 30, 20), (17, 46, 0), 8, 26000 if home else 900, (1, .66, .34))
        for f in range(1, N+1):
            t = f/FPS
            if not home:
                q = ease((t-.25)/2.0); q = .25*q+.75*q*q if False else q
                key.g.location = (.02*sin(t*3)*(1-q), -5.6*(1-q), .03*sin(t*2.3)*(1-q)); n.key(key.g, f, 'location')
            else:
                tw = ease((t-.55)/.7); d.lock.plug.rotation_euler = (0, pi/2*tw, 0); n.key(d.lock.plug, f, 'rotation_euler')
                d.bolt.location.x = d.EDGE-.9-2.1*tw; n.key(d.bolt, f, 'location')
                sw = ease((t-1.65)/2.2); d.swing(f, .19*sw); hall.data.energy = 16000*sw; hall.data.keyframe_insert('energy', frame=f)
        c = n.Cam(.5)
        if not home:
            c.path([(0, (-11.5, -19.5, 2.6), (1.2, -3.2, -1.9), 38), (sec, (-7.6, -15.6, 1.7), (.3, -2.0, -1.5), 42)], 1, N, focus=(0, -2.2, -.2), handheld=.02)
        else:
            c.path([(0, (-5.0, -14.5, 1.2), (.2, -1.2, -1.2), 43), (1.5, (-5.4, -16.5, 1.4), (.6, -1, -2.0), 42), (sec, (-4.6, -22.5, 2.0), (2.3, 0, -2.6), 41)], 1, N, focus=(0, -1, -.5), handheld=.012)
        A['key'] = lambda: at3(key.g, (.3, -3.2, -1.4)); A['lock'] = lambda: at3(d.g, (1.9, -.2, -.6)); A['gap'] = lambda: (8.6, 3, -3)

    elif name == 'open':
        side(1200, 700, 300); n.area('face', (-3.5, -9, 5), (0, 0, 0), 2.5, 420, (1, .9, .78)); w = m.Lock(M, 'side'); lid = m.Lock(M, 'lid', False)
        for f in range(1, N+1):
            t = f/FPS; w.pose(f); k = ease((t-.5)/1.5)
            lid.root.location = (7.5*k*k, 1.2*k, -.5*k*k+1.1*sin(pi*k)); lid.root.rotation_euler = (0, .75*k, .5*k); n.key(lid.root, f, 'location', 'rotation_euler')
        c = n.Cam(.55); c.path([(0, (10, -13.5, 4.6), (0, 2.0, 1.15), 60), (sec, (15.5, -4.5, 3.2), (0, 2.2, 1.15), 62)], 1, N, focus=(0, 1.6, 1))
        A['plug'] = lambda: (.5, -.1, -.6)

    elif name == 'plug':
        side(1200, 700, 300); n.area('face', (-3.5, -9, 5), (0, 0, 0), 2.5, 420, (1, .9, .78)); w = m.Lock(M, 'side'); red = n.glow('force', (1, .05, 0), 1.2); cu = m.curl(red, 1.62, 205, 120, .06); cu.location = (0, -.45, 0)
        for f in range(1, N+1):
            t = f/FPS; on = ease((t-.35)/.35)*(1-ease((t-2.35)/.1)); j = .035*abs(sin(t*7))*on
            w.pose(f, twist=j); cu.scale = (max(.001, on),)*3; cu.rotation_euler = (0, .25*sin(t*7)*on, 0); n.key(cu, f, 'scale', 'rotation_euler')
        c = n.Cam(.5); c.path([(0, (5.2, -12.6, 2.9), (-.1, .4, 1.0), 58), (1.9, (6.6, -11.6, 2.9), (-.1, .5, 1.0), 60), (2.9, (13.6, -4.5, 2.9), (0, 1.9, 1.2), 62), (sec, (15, -1.2, 2.6), (0, 2.28, 1.25), 64)], 1, N, focus=(0, 1.8, 1))
        A['plug'] = lambda: (-.5, -.25, -.45); A['pins'] = lambda: (.22, Y[2], 1.25)

    elif name == 'springs':
        side(1100, 700, 320); w = m.Lock(M, 'side')
        for f in range(1, N+1):
            t = f/FPS; lift = []
            for i in range(5):                              # each pair is let go in turn and its spring snaps it down
                u = t-.35-.34*i; x = 0 if u < 0 else min(1, (u/.11)**2); b = 0 if u < .11 else .09*math.exp(-9*(u-.11))*abs(sin(26*(u-.11)))
                lift.append(m.ROOT[i]+.18+(m.REST-m.ROOT[i]-.18)*x+b)
            w.pose(f, lift=lift)
        c = n.Cam(.32); c.path([(0, (9.6, -3.0, 3.5), (0, 1.75, 1.82), 64), (sec, (10.2, 3.9, 2.7), (0, 2.45, 1.8), 64)], 1, N, focus=(.2, 2.0, 1.4))
        A['spring'] = lambda: (.17, Y[1], 2.25); A['edge'] = lambda: (.03, (Y[2]+Y[3])/2, .985)

    elif name in ('jam', 'turn'):
        front(950, 560, 220); turn = name == 'turn'; w = m.Lock(M, 'front'); yc = Y[2]
        if turn: k = m.Key(M, parent=w.plug, section=yc)
        red = n.glow('force', (1, .05, 0), 1.2); tl = n.glow('go', (.05, .9, .75), 1.3); cu = m.curl(tl if turn else red, 1.78, 222, 140, .075); cu.location = (0, yc-.25, 0)
        for f in range(1, N+1):
            t = f/FPS
            if turn:
                q = ease((t-.95)/1.15); w.pose(f, 0, twist=q*pi/2*1.02); on = ease((t-.55)/.3)*(1-ease((t-2.2)/.1)); cu.rotation_euler = (0, .5*q, 0)
            else:
                on = ease((t-.1)/.25); j = max(0, sin(t*9.5))**.5*on; w.pose(f, twist=.055*j); cu.rotation_euler = (0, .2*j, 0)
                o = w.top[2]; o.rotation_euler = (pi/2, .0, 0); o.location.x = .012*j; n.key(o, f, 'location')
            cu.scale = (max(.001, on),)*3; n.key(cu, f, 'scale', 'rotation_euler')
        c = n.Cam(.5)
        if turn: c.path([(0, (-1.8, -12, 2.0), (0, yc, 1.05), 60), (sec, (1.4, -12.5, 1.6), (0, yc, 1.05), 61)], 1, N, focus=(0, yc, .6))
        else: c.path([(0, (2.4, -12.2, 1.4), (0, yc, 1.05), 59), (sec, (1.6, -11.4, 1.6), (0, yc, 1.08), 60)], 1, N, focus=(0, yc, .8))
        A['top'] = lambda: (.12, yc-.2, .98); A['plug'] = lambda: (-.62, yc-.05, .35)

    elif name in ('slide', 'valley', 'line', 'wrong'):
        wrong = name == 'wrong'; roots = list(m.ROOT)
        if wrong: roots[WRONG] = .31
        side(1150, 680, 320); w = m.Lock(M, 'side', roots=roots); key = m.Key(M, roots, parent=w.plug, mark=WRONG if wrong else None)
        if wrong: w.top[WRONG].data = w.top[WRONG].data.copy(); w.low[WRONG].data = w.low[WRONG].data.copy()
        for f in range(1, N+1):
            t = f/FPS; tw = 0
            if name == 'slide': S = model_times.slide(t, sec)
            elif name == 'valley': S = .72*(1-ease((t-.1)/1.35))
            elif name == 'line':
                S = 0; laser(w, f, -.25, -.25+5.1*ease((t-.35)/1.5), k=1+.8*sin(pi*min(1, max(0, (t-1.9)/.5))))
            else:
                S = 0; q = ease((t-1.55)/.3); tw = .032*max(0, sin(t*9.5))**.5*q; laser(w, f, -.25, -.25+5.1*ease((t-.3)/.7))
            key.g.location = (0, -S, 0); n.key(key.g, f, 'location'); w.pose(f, S, twist=tw)
        if name == 'slide':
            c = n.Cam(.5); c.path([(0, (15.5, -3.0, 2.9), (0, 1.3, 1.1), 55), (sec, (14.8, .6, 2.5), (0, 2.15, 1.15), 58)], 1, N, focus=(.1, 1.6, .6))
        elif name == 'valley':
            c = n.Cam(.28); c.path([(0, (7.6, -2.3, 1.55), (0, 1.75, .62), 80), (sec, (8.0, .4, 1.25), (0, 1.95, .62), 82)], 1, N, focus=(.15, 1.9, .5))
        elif name == 'line':
            c = n.Cam(.5); c.path([(0, (12.4, 5.6, 2.3), (0, 2.25, 1.25), 62), (sec, (12.6, 2.4, 1.9), (0, 2.28, 1.25), 64)], 1, N, focus=(.2, 2.2, 1))
        else:
            c = n.Cam(.36); c.path([(0, (10.6, -6.6, 3.6), (0, 1.85, 1.3), 57), (1.3, (9.8, -3.9, 2.7), (0, 1.75, 1.5), 61), (sec, (9.3, -3.0, 2.3), (0, 1.72, 1.52), 61)], 1, N, focus=(.2, Y[WRONG], .9))
        A['key'] = lambda: at3(key.g, (.15, 2.2, -.45)); A['pins'] = lambda: (.2, Y[1], w.low[1].matrix_world.translation.z+.3)
        A['valley'] = lambda: at3(key.g, (.15, Y[1], m.ROOT[1]-.12)); A['split'] = lambda: (.26, (Y[3]+Y[4])/2, 1.0)
        A['bad'] = lambda: at3(w.plug, (.2, Y[WRONG], 1.14))

    elif name == 'bolt':
        w = m.Lock(M, None, False); k = m.Key(M, parent=w.plug); b = m.Bolt(M)
        n.area('key', (-7, 15, 10), (2, 5, 1), 4, 1900, warm); n.area('rim', (11, 10, 9), (2, 5, 1), 3, 900, cool); n.area('fill', (9, 18, 0), (2, 5, 1), 6, 600, (.55, .78, 1))
        n.mesh('back', [(-40, -12, -25), (40, -12, -25), (40, -12, 30), (-40, -12, 30)], [(0, 1, 2, 3)], n.material('backm', (.02, .055, .075), .6, noise=.4, vary=.3), smooth=0)
        for f in range(1, N+1):
            t = f/FPS; q = ease((t-.55)/1.35); b.pose(f, q); w.pose(f, 0, twist=-math.radians(110)*q)
        c = n.Cam(.5); c.path([(0, (-5.0, 20.5, 6.0), (1.55, 5.0, 1.1), 45), (sec, (-1.5, 21.5, 4.6), (1.2, 5.0, 1.15), 44)], 1, N, focus=(3, 6, 1.5))
        A['cam'] = lambda: at3(b.crank, (0, 6.3, 1.95)); A['bolt'] = lambda: at3(b.g, (4.4, 6.1, 1.65))

    elif name == 'wood':
        w = m.Wooden(); n.area('key', (-9, -12, 11), (0, 0, .5), 4, 1700, (1, .74, .46)); n.area('rim', (10, -3, 8), (0, 0, .5), 3, 700, (1, .6, .3)); n.area('fill', (6, -16, 0), (0, 0, 0), 7, 360, (.6, .75, 1))
        for f in range(1, N+1):
            t = f/FPS; w.pose(f, 6.5*(1-ease((t-.1)/1.35)), ease((t-1.6)/.6), 3.4*ease((t-2.45)/1.1))
        c = n.Cam(.6); c.path([(0, (-7.5, -18.5, 4.2), (-.9, .4, .5), 46), (sec, (4.2, -18.5, 3.4), (.2, .4, .5), 46)], 1, N, focus=(0, .4, .5))
        A['peg'] = lambda: at3(w.pegs[1], (0, -.3, 1.3)); A['wkey'] = lambda: at3(w.key, (-4.6, .1, -.1))

    n.linear_keys()
    def at(f): s.frame_set(f); bpy.context.view_layer.update()
    return s, at, (lambda: n.project({k: v() for k, v in A.items()}))
