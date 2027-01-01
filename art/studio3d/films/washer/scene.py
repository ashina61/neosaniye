"""How Does a Washing Machine Stay Balanced? thirteen shots on the ns3d kit.

  python scene.py plan                      shot table (start, length)
  python scene.py anchors OUT.json          label anchor pixels for every frame
  python scene.py render OUT A B [scale samples step]   global frames A..B
"""
import json, math, os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
FPS = 24
T = json.load(open(HERE/'timing.json'))
TAIL = .75
L = [x['t0'] for x in T]; END = T[-1]['t1']+TAIL
split = json.load(open(HERE/'splits.json'))        # cuts inside long lines (seconds)
CUTS = [('walk', 0), ('open', L[1]-.05), ('bunch', L[3]-.05), ('pull', L[4]-.05), ('faster', L[5]-.05),
        ('spring', L[6]-.05), ('damper', split['damper']), ('block', split['block']), ('rear', L[7]-.05),
        ('panel', L[8]-.05), ('tumble', L[9]-.05), ('even', L[10]-.05), ('calm', L[11]-.05)]
F0 = [round(t*FPS) for _, t in CUTS]+[round(END*FPS)]
SHOTS = [(CUTS[i][0], F0[i], F0[i+1]-F0[i]) for i in range(len(CUTS))]


def build(name, N, samples=24, scale=1., res=None):
    import bpy, numpy as np
    from mathutils import Vector
    import ns3d as n, model
    s = n.reset(samples=samples, scale=scale); s.frame_start, s.frame_end = 1, N
    sec = N/FPS; A = {}; hook = None; cloth_at = None
    warm, cool = (1, .88, .74), (.35, .85, 1)
    def studio(k=1900, r=800, f=450, kx=-5):
        n.area('key', (kx, -11, 12), (0, 0, 4.5), 5, k, warm); n.area('rim', (-kx*1.4, -1, 11), (0, 0, 5), 3, r, cool)
        n.area('fill', (-kx*.6, -13, 3), (0, 0, 4), 6, f, (.6, .8, 1))
    def drumlight(y=-2.9, p=26, parent=None):
        n.area('drumlight', (0, y, 5.5), (0, .6, 3.2), 1.1, p, (1, .95, .88), parent=parent)
    def blursteps(k=4):
        for o in bpy.data.objects:
            if o.type in ('MESH', 'CURVE'): o.cycles.motion_steps = k
    sin, pi = math.sin, math.pi
    simz = lambda nm: np.load(HERE/'sim'/f'{nm}.npz')
    def heavy():
        z = simz('lump'); c = z['c0'][-1].astype('f4'); return math.atan2(c[:, 2].mean(), c[:, 0].mean())

    if name == 'walk':
        w = model.Washer(cloth=('lump', 149, True)); studio(2100, 1100, 160); drumlight(-2.1, 130, w.root); n.window_light((.4, 4.6, 13.2))
        n.area('glasscard', (-10, -3, 11), (-1.5, -1.6, 9.6), 5, 140, (.75, .9, 1))   # gives the tumbler a bright edge
        for o, _, _ in w.cloths[1:]: o.hide_render = True        # the line says ONE towel
        x = 0
        for f in range(1, N+1):
            t = f/FPS; k = .45+.55*min(1, t/1.2); ph = 2*pi*5.3*t
            x = -.35+1.15*(t/sec)+.07*sin(ph*.5)*k
            hop = abs(sin(ph*.5))*.085*k
            w.pose(f, drum=t*2*pi*2.3, dx=.24*sin(ph)*k, dz=.16*math.cos(ph)*k, root=(x, .05*sin(ph*.7), hop), yaw=.022*sin(ph*.5+1)*k-.05*(t/sec), tilt=.016*sin(ph)*k)
            g = w.glass; g.location = (-1.5-.95*(t/sec)**1.4+.03*sin(ph*1.3), -1.6+.03*sin(ph), model.TOP+.29+.05*k*abs(sin(ph*.5+.6)))
            g.rotation_euler = (.03*sin(ph*1.1)*k, .05*sin(ph*.9)*k, t*.8); n.key(g, f, 'location', 'rotation_euler')
            w.water.rotation_euler = (pi/2+.16*sin(ph*.6), .15*sin(ph*.8)*k, 0); n.key(w.water, f, 'rotation_euler')
        for i, sx in enumerate((-2.9, 2.5)):              # tape marks where the feet started
            n.rbox('tape', (.16, 1.2, .012), (sx-.35, -3.1, .008), n.glow('tape', (1, .5, .07), .6), 0)
        c = n.Cam(5); c.path([(0, (-4.6, -21.5, 3.6), (.1, 0, 6.15), 40), (sec, (-3.6, -19.8, 4.3), (.45, 0, 6.1), 40)], 1, N, handheld=.03)
        A['door'] = lambda: w.root.matrix_world @ Vector((1.5, -3.4, 3.2))

    elif name == 'open':
        w = model.Washer(tub_arc=(212, 492), cloth=('tumble', 24, False), glass=False); studio(2200, 900, 480); drumlight(-2.6, 40); n.window_light((.4, 4.6, 13.2))
        for f in range(1, N+1):
            t = f/FPS; k = n.ease((t-.55)/1.25); th = w.simth[min(len(w.simth)-1, 24+f)]
            w.pose(f, drum=float(th), dx=.05*sin(2*pi*1.3*t), dz=.03*sin(2*pi*1.7*t))
            w.frontg.location = (1.5*k*k, -9*k, 1.0*k); w.frontg.rotation_euler = (-.5*k, .15*k, -.6*k)
            n.key(w.frontg, f, 'location', 'rotation_euler')
            k2 = n.ease((t-.8)/1.2); w.sides[-1].location = (-11*k2, -2*k2, 0); n.key(w.sides[-1], f, 'location')
        c = n.Cam(); c.path([(0, (-4.5, -23, 5.4), (0, 0, 4.9), 50), (2.0, (-10.5, -18.5, 7.2), (-.1, 0, 4.9), 50), (sec, (-11.6, -14.6, 7.6), (-.1, 0, 4.8), 50)], 1, N)
        cloth_at = lambda f: f
        A['drum'] = lambda: (-2.05, -.7, 4.6); A['tub'] = lambda: (.9, -2.35, 6.45); A['spring'] = lambda: (-2.8, -.1, 7.1)

    elif name in ('bunch', 'pull', 'faster', 'even'):
        ring = name == 'even'
        w = model.Washer(cut=True, front=False, glass=False, cloth=('ring', 0, True) if ring else ('lump', 46 if name == 'bunch' else 149, name != 'bunch'))
        studio(2000, 800, 600); h = heavy(); th = 0.
        red = n.glow('force', (1, .05, .0), .9)
        if name == 'bunch':
            s0 = len(w.sim)-1-46; rate = min(1.25, s0/N)
            cloth_at = lambda f: int(round(f*rate))
            for f in range(1, N+1): w.pose(f, drum=float(w.simth[min(len(w.simth)-1, 46+cloth_at(f))]))
            cm = lambda: w.sim[min(len(w.sim)-1, 46+cloth_at(s.frame_current))].mean(0)
            c = n.Cam(); c.path([(0, (1.8, -16.5, 5.2), (.1, 0, 5.0), 54), (sec, (.6, -14.6, 4.8), (0, 0, 4.95), 54)], 1, N)
            A['heavy'] = lambda: w.drum.matrix_world @ Vector((cm()[0], -1.6, cm()[2]))
        elif name == 'pull':
            ar = model.arrow('f', red, w.drum); ar[0].location = (0, -2.15, 0); ar[0].rotation_euler = (0, -h, 0)
            th = float(w.simth[-1])
            for f in range(1, N+1):
                t = f/FPS; rps = 1.05; th += 2*pi*rps/FPS; on = n.ease((t-.5)/.5)
                a = h-th; w.pose(f, drum=th, dx=.2*math.cos(a), dz=.2*sin(a), roll=.012*sin(th)); model.set_arrow(ar, f, 1.35*on)
            c = n.Cam(); c.path([(0, (-3.4, -16.5, 5.2), (0, 0, 4.75), 54), (sec, (-1.2, -17.0, 4.9), (0, 0, 4.75), 54)], 1, N)
            A['tub'] = lambda: w.tub.matrix_world @ Vector((2.69*math.cos(-.2), -1.77, 2.69*sin(-.2)))
        elif name == 'faster':
            ar = model.arrow('f', red, w.drum, .15); ar[0].location = (0, -2.15, 0); ar[0].rotation_euler = (0, -h, 0)
            for f in range(1, N+1):
                t = f/FPS; k = n.ease((t-.45)/1.1); rps = 1.05*(1+k); th += 2*pi*rps/FPS
                a = h-th; d = .09+.27*k; w.pose(f, drum=th, dx=d*math.cos(a), dz=d*sin(a), roll=.03*k*sin(th)); model.set_arrow(ar, f, .62*(1+k)**2)
            s.render.motion_blur_shutter = .25
            c = n.Cam(); c.path([(0, (4.6, -17.5, 2.6), (0, 0, 4.75), 52), (sec, (3.6, -19.2, 2.2), (0, 0, 4.75), 52)], 1, N, handheld=.03)
            A['heavy'] = lambda: w.drum.matrix_world @ Vector((1.5*math.cos(h), -1.9, 1.5*sin(h)))
        else:
            ars = []
            for i in range(6):
                r = model.arrow(f'f{i}', red, w.drum, .11); r[0].location = (0, -2.15, 0); r[0].rotation_euler = (0, -(pi/3*i+.52), 0); ars.append(r)
            for f in range(1, N+1):                      # six equal pulls appear, then cancel
                t = f/FPS; rps = .55+2.2*n.ease((t-1.2)/.6); th += 2*pi*rps/FPS; w.pose(f, drum=th, dx=.012*sin(th), dz=.012*math.cos(th))
                for r in ars: model.set_arrow(r, f, 1.35*n.ease((t-.05)/.3)*(1-n.ease((t-.85)/.4)))
            s.render.motion_blur_shutter = .35
            c = n.Cam(); c.path([(0, (-1.2, -17.0, 4.9), (0, 0, 4.75), 54), (sec, (-.4, -15.6, 4.8), (0, 0, 4.75), 54)], 1, N)
            A['ring'] = lambda: (0, -2, model.CZ-1.9)

    elif name in ('spring', 'damper', 'block'):
        w = model.Washer(front=False, side=(True, False) if name != 'block' else (False, True), glass=False, basket=name == 'block', cloth=('lump', 149, True)); th = 0
        for f in range(1, N+1):
            th += 2*pi*2.3/FPS; amp = dict(spring=.3, damper=.34, block=.14)[name]
            if name == 'damper': amp *= math.exp(-1.35*max(0, f/FPS-.25))*1.0+.0
            w.pose(f, drum=th, dx=amp*math.cos(-th), dz=amp*1.15*sin(-th), roll=.02*sin(th))
        if name == 'spring':
            n.area('key', (9, -9, 11), (2.8, 0, 7), 3, 1000, warm); n.area('rim', (6, 5, 9), (2.8, 0, 7), 2, 500, cool); n.area('fill', (4, -12, 5), (2, 0, 6), 5, 350, (.6, .8, 1))
            c = n.Cam(1.6); c.path([(0, (8.6, -7.6, 8.1), (2.35, -.1, 7.1), 74), (sec, (8.0, -6.2, 7.5), (2.45, -.1, 7.1), 74)], 1, N, focus=(2.8, -.1, 7.1))
            A['spring'] = lambda: (2.75, -.1, 6.9)
        elif name == 'damper':
            n.area('key', (9, -8, 6), (2, -1, 1.5), 3, 900, warm); n.area('rim', (7, 5, 3), (2, 0, 1.5), 2, 420, cool); n.area('fill', (3, -11, 2), (2, 0, 1.5), 4, 260, (.6, .8, 1))
            c = n.Cam(1.8); c.path([(0, (7.4, -8.6, 2.3), (1.85, -1, 1.75), 72), (sec, (5.6, -9.4, 2.7), (1.85, -1, 1.75), 72)], 1, N, focus=(2.1, -1.1, 1.3))
            A['damper'] = lambda: (2.2, -1.2, 1.25)
        else:
            studio(2100, 900, 450); drumlight(-3.4, 14)
            c = n.Cam(); c.path([(0, (-7.5, -12.5, 9.6), (0, -.5, 5.0), 48), (sec, (-5.2, -14.0, 9.0), (0, -.5, 4.9), 48)], 1, N)
            A['block'] = lambda: w.tub.matrix_world @ Vector((-.6, -1.35, 3.2)); A['block2'] = lambda: w.tub.matrix_world @ Vector((-1.5, -2.8, -1.7))

    elif name == 'rear':
        w = model.Washer(back=False, side=(True, False), glass=False, room='rear', cloth=('lump', 149, True)); th = 0
        n.area('key', (7, 12, 11), (0, 0, 5), 5, 2000, warm); n.area('rim', (-7, 4, 11), (0, 0, 5), 3, 1000, cool); n.area('fill', (12, 8, 3), (0, 0, 4), 6, 500, (.6, .8, 1))
        for f in range(1, N+1):
            th += 2*pi*.75/FPS; w.pose(f, drum=th, dx=.07*math.cos(-th), dz=.07*sin(-th))
        c = n.Cam(); c.path([(0, (10.5, 13.5, 4.0), (.1, 1.2, 4.05), 48), (sec, (6.8, 15.6, 5.2), (.2, 1.2, 4.0), 48)], 1, N)
        A['motor'] = lambda: (.95, 2.3, 1.25); A['belt'] = lambda: (1.35, 2.5, 3.0)

    elif name == 'panel':
        w = model.Washer(room=True, cloth=('lump', 149, True)); th = 0
        n.area('key', (-4, -9, 12), (1, -3, 8), 3, 1100, warm); n.area('rim', (7, -4, 10), (1, -3, 8), 2, 380, cool); n.area('fill', (3, -12, 6), (1, -3, 8), 5, 220, (.6, .8, 1))
        base = [b.scale[2] for b in w.bars]
        for f in range(1, N+1):
            t = f/FPS; k = 1-n.ease((t-1.35)/.9); ph = 2*pi*3.1*t
            w.pose(f, drum=t*14*(.3+.7*k), root=(.035*k*sin(ph), 0, .03*k*abs(sin(ph*.5))), tilt=.006*k*sin(ph+1))
            for i, b in enumerate(w.bars):
                b.scale = (1, 1, .25+k*(.35+1.5*abs(sin(ph*.8+i*1.3)))); n.key(b, f, 'scale')
            w.water.rotation_euler = (pi/2+.12*k*sin(ph), .1*k*sin(ph*.9), 0); n.key(w.water, f, 'rotation_euler')
        c = n.Cam(2.2); c.path([(0, (5.6, -11.5, 9.4), (.8, -3, 7.75), 62), (sec, (4.6, -9.6, 9.1), (1.15, -3, 7.8), 62)], 1, N, focus=(1.9, -3.2, 7.95))
        A['screen'] = lambda: (1.7, -3.3, 7.7)

    elif name == 'tumble':
        w = model.Washer(cut=True, front=False, glass=False, cloth=('tumble', 44, False)); studio(1700, 700, 500); drumlight(-4.5, 60)
        for f in range(1, N+1): w.pose(f, drum=float(w.simth[min(len(w.simth)-1, 44+f)]), dx=.02*sin(f*.3), dz=.02*sin(f*.37))
        cloth_at = lambda f: f
        c = n.Cam(3.2); c.path([(0, (-2.2, -11.6, 3.4), (-.1, 0, 4.9), 44), (sec, (1.5, -10.8, 3.8), (-.1, 0, 4.9), 44)], 1, N, focus=(0, -.6, 4.3))
        A['drum'] = lambda: (0, -1.8, 2.2)

    elif name == 'calm':
        w = model.Washer(cloth=('ring', 0, True)); th = 0; studio(2100, 1100, 160); drumlight(-2.1, 130, w.root); n.window_light((.4, 4.6, 13.2))
        n.area('glasscard', (-10, -3, 11), (-1.5, -1.6, 9.6), 5, 140, (.75, .9, 1))   # gives the tumbler a bright edge
        for f in range(1, N+1):
            t = f/FPS; th += math.radians(97); w.pose(f, drum=th, dx=.006*sin(f*2.1), dz=.006*sin(f*1.7))
            w.water.rotation_euler = (pi/2+.006*sin(f*1.9), .006*sin(f*1.3), 0); n.key(w.water, f, 'rotation_euler')
        s.render.motion_blur_shutter = .8; blursteps(5)
        c = n.Cam(4); c.path([(0, (-.8, -13.5, 3.7), (.1, -3, 5.2), 46), (1.9, (-2.2, -15, 5.4), (0, -2, 6.2), 46), (sec-.9, (-5.2, -12.8, 10.2), (-.9, -1.6, 8.4), 46), (sec, (-5.3, -12.5, 10.25), (-.95, -1.6, 8.45), 46)], 1, N, handheld=.008)
        A['glass'] = lambda: (-1.5, -1.6, model.TOP+1.3); A['door'] = lambda: (1.4, -3.3, 3.0)

    n.linear_keys()
    def at(f):
        s.frame_set(f)
        if cloth_at: w.set_cloth(cloth_at(f))
        bpy.context.view_layer.update()
    return s, at, (lambda: n.project({k: v() for k, v in A.items()}))


def main():
    cmd = sys.argv[1]
    if cmd == 'plan':
        for nme, a, k in SHOTS: print(f'{nme:8s} {a:5d} {k:4d} {a/FPS:6.2f}s {k/FPS:5.2f}s')
        print('total', F0[-1], F0[-1]/FPS); return
    if cmd == 'anchors':
        out = {}
        for nme, a, k in SHOTS:
            s, at, an = build(nme, k)
            for f in range(1, k+1): at(f); out[a+f-1] = an()
        json.dump(out, open(sys.argv[2], 'w')); return
    out, a, b = pathlib.Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    scale = float(sys.argv[5]) if len(sys.argv) > 5 else 1; smp = int(sys.argv[6]) if len(sys.argv) > 6 else 24
    step = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    import bpy, time; out.mkdir(parents=True, exist_ok=True)
    for nme, a0, k in SHOTS:
        fr = [f for f in range(a0, a0+k) if a <= f <= b and f % step == 0 and not (out/f'{f:05d}.png').exists()]
        if not fr: continue
        s, at, _ = build(nme, k, smp, scale)
        s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.compression = 30
        for f in fr:
            t = time.time(); at(f-a0+1); s.render.filepath = str(out/f'{f:05d}.png')
            bpy.ops.render.render(write_still=True); print('FRAME', f, nme, round(time.time()-t, 1), flush=True)


if __name__ == '__main__': main()
