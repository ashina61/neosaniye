"""NeoSaniye 3D drawing kit for Blender Cycles (bpy). Units: 1 = 10 cm, Z up, camera looks +Y.

Every working-principle film shares this file: materials, lights, part builders,
camera moves and label anchors. A film's scene.py only adds its own machine.
"""
import math, json
import numpy as np
import bpy
from mathutils import Vector

PAL = dict(navy=(.006,.016,.03), teal=(.02,.55,.5), gold=(1,.53,.08), coral=(1,.16,.06),
           cream=(.93,.9,.8), steel=(.62,.66,.7))


# ------------------------------------------------------------------ scene
def reset(w=1080, h=1920, fps=24, samples=32, scale=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3
    c.transmission_bounces = 5; c.transparent_max_bounces = 12
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4; c.sample_clamp_direct = 12
    r = s.render
    r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = int(100*scale)
    r.fps = fps; r.use_persistent_data = True
    r.use_motion_blur = True; r.motion_blur_shutter = .45
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Punchy'
    s.view_settings.exposure = .3
    w_ = bpy.data.worlds.new('w'); s.world = w_; w_.use_nodes = True
    bg = w_.node_tree.nodes['Background']
    bg.inputs[0].default_value = (.03, .07, .11, 1); bg.inputs[1].default_value = .4
    return s


def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.parent = parent
    return o


def area(name, loc, target, size, watts, color=(1, 1, 1), size_y=None, parent=None):
    """A soft box. Big and close = soft. Every shot wants key, rim and a low fill."""
    l = bpy.data.lights.new(name, 'AREA'); l.energy = watts; l.color = color; l.size = size
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.parent = parent; o.visible_camera = False
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def window_light(hit=(1.5, 4.6, 8), d=(1, .6, -.5), x=-14., pane=(1.7, 2.2), cols=2, rows=3, gap=.35, power=16., color=(1, .66, .34)):
    """Warm window panes thrown on the set: a sun behind a big card with holes, off camera left."""
    d = Vector(d).normalized(); t = (hit[0]-x)/d.x; cy, cz = hit[1]-d.y*t, hit[2]-d.z*t
    W, H = cols*pane[0]+(cols-1)*gap, rows*pane[1]+(rows-1)*gap
    ys = [-60]+[c for i in range(cols) for c in (cy-W/2+i*(pane[0]+gap), cy-W/2+i*(pane[0]+gap)+pane[0])]+[60]
    zs = [-5]+[c for j in range(rows) for c in (cz-H/2+j*(pane[1]+gap), cz-H/2+j*(pane[1]+gap)+pane[1])]+[90]
    v = [(x, y, z) for z in zs for y in ys]; n = len(ys)
    f = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(len(zs)-1) for i in range(n-1) if not (i % 2 and j % 2)]
    o = mesh('gobo', v, f, None, smooth=0); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = color; l.angle = .02
    s = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(s); s.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return s


# ------------------------------------------------------------------ materials
def _img(name, rgb, nonc=True):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(name, w, h, float_buffer=nonc)
    im.colorspace_settings.name = 'Non-Color' if nonc else 'sRGB'
    a = np.ones((h, w, 4), 'f4'); a[..., :3] = rgb if rgb.ndim == 3 else rgb[..., None]
    im.pixels.foreach_set(a.ravel()); im.pack(); return im


def material(name, color, rough=.5, metal=0., coat=0., noise=None, bump=None, spec=.5,
             sheen=0., stretch=(1, 1, 1), emit=0., vary=0.):
    """Principled material with the two things flat drawings lack: uneven
    roughness/colour (noise=scale, vary=amount) and a fine surface (bump=(scale,depth))."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, L = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*color, 1); I['Roughness'].default_value = rough
    I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat
    I['Coat Roughness'].default_value = .08; I['Specular IOR Level'].default_value = spec
    if sheen:
        I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .45
    if emit:
        I['Emission Color'].default_value = (*color, 1); I['Emission Strength'].default_value = emit
    if noise or bump:
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = stretch; L.new(tc.outputs['Object'], mp.inputs[0])
    if noise:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = noise
        t.inputs['Detail'].default_value = 5; L.new(mp.outputs[0], t.inputs['Vector'])
        r = n.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7
        r.inputs['To Min'].default_value = max(.03, rough*.7); r.inputs['To Max'].default_value = min(1, rough*1.35)
        L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], I['Roughness'])
        if vary:
            mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            mx.inputs[6].default_value = (*[c*(1-vary) for c in color], 1)
            mx.inputs[7].default_value = (*[min(1, c*(1+vary)) for c in color], 1)
            r2 = n.new('ShaderNodeMapRange'); r2.inputs['From Min'].default_value = .35; r2.inputs['From Max'].default_value = .65
            L.new(t.outputs[0], r2.inputs[0]); L.new(r2.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], I['Base Color'])
    if bump:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump[0]; t.inputs['Detail'].default_value = 3
        L.new(mp.outputs[0], t.inputs['Vector'])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump[1]; bp.inputs['Distance'].default_value = .02
        L.new(t.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], I['Normal'])
    return m


def enamel(c=(.70, .73, .745)): return material('enamel', c, .28, coat=.5, noise=1.2, bump=(28, .025))
def plastic(name, c, rough=.42): return material(name, c, rough, noise=2, bump=(45, .06))
def rubber(c=(.035, .038, .042)): return material('rubber', c, .6, noise=5, bump=(30, .12), spec=.35)
def brushed(name='brushed', c=(.63, .66, .69), rough=.3, stretch=(1, 40, 1)):
    return material(name, c, rough, 1., noise=3, bump=(9, .09), stretch=stretch, vary=.08)
def polished(c=(.8, .82, .84)): return material('polished', c, .1, 1., noise=2)
def cast(c=(.34, .36, .38)): return material('cast', c, .5, 1., noise=6, bump=(16, .12), vary=.2)
def copper(): return material('copper', (.85, .33, .13), .28, 1., noise=8, vary=.25)
def concrete(): return material('concrete', (.43, .42, .39), .9, noise=3.2, bump=(11, 1.), vary=.35, spec=.2)
def cutface(c=(1, .42, .05)):
    """Section colour. One colour for every sawn edge tells the eye 'this was cut open'."""
    return material('cutface', c, .55, emit=.22)
def glow(name, c, strength=3): return material(name, c, .4, emit=strength)


def thin_glass(tint=(.9, .97, 1), reflect=1.45, haze=0.):
    """Window glass without refraction noise: fresnel reflection over transparency."""
    m = bpy.data.materials.new('glass'); m.use_nodes = True
    n, L = m.node_tree.nodes, m.node_tree.links; n.clear()
    o = n.new('ShaderNodeOutputMaterial'); mix = n.new('ShaderNodeMixShader')
    f = n.new('ShaderNodeFresnel'); f.inputs[0].default_value = reflect
    t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tint, 1)
    g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03+haze
    L.new(f.outputs[0], mix.inputs[0]); L.new(t.outputs[0], mix.inputs[1]); L.new(g.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], o.inputs[0]); return m


def _tiled(name, tile, size, color, rough, metal, normal=.6, hole=(.004, .005, .006), noise_rough=True, sheen=0, obj=False, dist=.03):
    """UV-space repeating surface. tile: HxWx3 = (height, mask, free)."""
    m = material(name, color, rough, metal, sheen=sheen)
    n, L = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    uv = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1/size[0], 1/size[1], 1)
    L.new(uv.outputs['UV'], mp.inputs[0])
    im = n.new('ShaderNodeTexImage'); im.image = _img(name, tile); L.new(mp.outputs[0], im.inputs[0])
    sp = n.new('ShaderNodeSeparateColor'); L.new(im.outputs[0], sp.inputs[0])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = normal; bp.inputs['Distance'].default_value = dist
    L.new(sp.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = .9; t.inputs['Detail'].default_value = 6
    L.new(uv.outputs['UV'], t.inputs['Vector'])
    v = n.new('ShaderNodeMix'); v.data_type = 'RGBA'
    v.inputs[6].default_value = (*[c*.82 for c in color], 1); v.inputs[7].default_value = (*[min(1, c*1.12) for c in color], 1)
    L.new(t.outputs[0], v.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*hole, 1)
    L.new(sp.outputs[1], mx.inputs[0]); L.new(v.outputs[2], mx.inputs[6]); L.new(mx.outputs[2], b.inputs['Base Color'])
    if metal:
        k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = -metal; k.inputs[2].default_value = metal
        L.new(sp.outputs[1], k.inputs[0]); L.new(k.outputs[0], b.inputs['Metallic'])
    return m


def perforated(pitch=.26, hole=.075, color=(.66, .69, .72), rough=.24):
    """Stamped stainless drum: holes on a hex grid, each with a pressed rim."""
    N = 160; w, h = 1., math.sqrt(3)
    y, x = np.mgrid[0:int(N*h), 0:N]/N
    d = np.full(x.shape, 9.)
    for cx, cy in [(0, 0), (1, 0), (0, h), (1, h), (.5, h/2)]:
        d = np.minimum(d, np.hypot(x-cx, y-cy))
    r = hole/pitch
    mask = np.clip((r-d)*N*.5+.5, 0, 1)
    rim = np.exp(-((d-r*1.15)/(r*.45))**2)
    height = .5+.35*rim-.5*mask
    return _tiled('perforated', np.dstack([height, mask, d*0]), (pitch, pitch*h), color, rough, 1., normal=.5)


def towel(name, color, pitch=.085):
    """Wet terry cloth: loop bumps, soft sheen, darker valleys."""
    N = 128; rs = np.random.RandomState(3)
    k = 8; y, x = np.mgrid[0:N, 0:N]/N*k
    h = np.zeros((N, N)); j = rs.rand(k, k, 3)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            ix = (x.astype(int)+dx) % k; iy = (y.astype(int)+dy) % k
            cx = x.astype(int)+dx+.5+(j[iy, ix, 0]-.5)*.6; cy = y.astype(int)+dy+.5+(j[iy, ix, 1]-.5)*.6
            h = np.maximum(h, (.6+.4*j[iy, ix, 2])*np.clip(1-((x-cx)**2+(y-cy)**2)*2.2, 0, 1))
    return _tiled(name, np.dstack([h, (1-h)*.55, h*0]), (pitch*k, pitch*k), color, .8, 0., normal=.8,
                  hole=tuple(c*.3 for c in color), sheen=.35, dist=.035)


def floor_tiles(size=3., color=(.045, .085, .11), grout=(.012, .016, .02)):
    N = 512; y, x = np.mgrid[0:N, 0:N]/N
    e = np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y))
    g = np.clip((.012-e)/.004+.5, 0, 1); h = np.clip(e/.02, 0, 1)
    return _tiled('tiles', np.dstack([h, g, h*0]), (size, size), color, .22, 0., normal=.7, hole=grout)


def boards(size=1.2, color=(.018, .05, .07)):
    N = 256; y, x = np.mgrid[0:N, 0:N]/N
    e = np.minimum(x, 1-x); h = np.clip(e/.05, 0, 1)**.5
    return _tiled('boards', np.dstack([h, np.clip((.012-e)/.008, 0, 1), h*0]), (size, size), color, .5, 0., normal=.6, hole=(.004, .008, .012))


# ------------------------------------------------------------------ part builders
def mesh(name, v, f, mat=None, parent=None, smooth=35, uv=None, loc=None):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(map(float, p)) for p in v], [], f); m.update()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    if loc: o.location = loc
    for k in (mat if isinstance(mat, (list, tuple)) else [mat]):
        if k: m.materials.append(k)
    if uv is not None:
        l = m.uv_layers.new(name='uv'); li = np.empty(len(m.loops), 'i4'); m.loops.foreach_get('vertex_index', li)
        l.data.foreach_set('uv', np.asarray(uv, 'f4')[li].ravel())
    if smooth:
        m.polygons.foreach_set('use_smooth', [True]*len(m.polygons)); m.set_sharp_from_angle(angle=math.radians(smooth))
    return o


def rbox(name, size, loc, mat, bevel=.06, parent=None, seg=3, rot=None):
    """A box is never a box: every real edge is rounded and catches a highlight."""
    x, y, z = [k/2 for k in size]
    v = [(a*x, b*y, c*z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(name, v, f, mat, parent, smooth=0, loc=loc)
    if rot: o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL'); b.width = min(bevel, min(size)*.49); b.segments = seg; b.harden_normals = True
        o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons))
    return o


def panel_with_hole(name, w, h, d, loc, r, cz, mat, parent=None, lip=.07, N=128):
    """Sheet-metal front (XZ plane) with a pressed round opening. cz = hole centre from panel centre."""
    A = sorted(set([2*math.pi*i/N for i in range(N)]+[math.atan2(z*h/2-cz, x*w/2) % (2*math.pi) for x in (-1, 1) for z in (-1, 1)]))
    def rect(a, s=0):
        c, q = math.cos(a), math.sin(a); k = 1e9
        if abs(c) > 1e-9: k = min(k, ((w/2-s)*(1 if c > 0 else -1))/c)
        if abs(q) > 1e-9: k = min(k, (((h/2-s) if q > 0 else -(h/2-s))-cz)/q)
        return k*c, cz+k*q
    rings = []
    for a in A:
        c, q = math.cos(a), math.sin(a); R = []
        R.append((r*c, d, cz+r*q)); R.append((r*c, lip*.3, cz+r*q)); R.append(((r+lip)*c, 0, cz+(r+lip)*q))
        x, z = rect(a, .05); R.append((x, 0, z)); x, z = rect(a, .015); R.append((x, .015, z)); x, z = rect(a); R.append((x, .05, z)); R.append((x, d, z))
        rings.append(R)
    P = 7; v = [p for R in rings for p in R]; n_ = len(rings)
    f = [(i*P+j, i*P+j+1, ((i+1) % n_)*P+j+1, ((i+1) % n_)*P+j) for i in range(n_) for j in range(P-1)]
    return mesh(name, v, f, mat, parent, 50, loc=(loc[0], loc[1]-d/2, loc[2]))


def revolve(name, profile, mat, parent=None, a0=0., a1=360., seg=128, closed=False, cap=None, smooth=35, loc=None, uvr=None):
    """Spin a (radius, y) profile about Y. closed=True joins the profile into a solid
    wall; with a1-a0 < 360 the sawn ends get the `cap` material: an instant cutaway."""
    full = abs(a1-a0-360) < 1e-6
    n = seg if full else seg+1; P = len(profile)
    A = [math.radians(a0+(a1-a0)*i/seg) for i in range(n+(1 if full else 0))]
    S = [0.]
    for i in range(1, P): S.append(S[-1]+math.hypot(profile[i][0]-profile[i-1][0], profile[i][1]-profile[i-1][1]))
    R = uvr or max(p[0] for p in profile)
    v, uv, f, mi = [], [], [], []
    for a in A:                                  # seam ring duplicated so UVs do not wrap
        for (r, y), sl in zip(profile, S):
            v.append((r*math.cos(a), y, r*math.sin(a))); uv.append((a*R, sl))
    for i in range(len(A)-1):
        for j in range(P if closed else P-1):
            k = (j+1) % P; f.append((i*P+j, (i+1)*P+j, (i+1)*P+k, i*P+k)); mi.append(0)
    mats = [mat]
    if cap and not full:
        mats.append(cap)
        f.append(tuple(range(P))); f.append(tuple((len(A)-1)*P+j for j in range(P))[::-1]); mi += [1, 1]
    o = mesh(name, v, f, mats, parent, smooth, uv, loc)
    o.data.polygons.foreach_set('material_index', mi)
    if full:
        import bmesh
        # weld only positions, keep uv per loop
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
        if smooth: o.data.set_sharp_from_angle(angle=math.radians(smooth))
    return o


def cyl(name, r, y0, y1, mat, parent=None, loc=None, bevel=.03, seg=48, axis='Y'):
    b = min(bevel, r*.45, abs(y1-y0)*.45)
    o = revolve(name, [(1e-4, y0), (r-b, y0), (r-b*.3, y0+b*.3), (r, y0+b), (r, y1-b), (r-b*.3, y1-b*.3), (r-b, y1), (1e-4, y1)], mat, parent, seg=seg, loc=loc)
    if axis == 'Z': o.rotation_euler = (math.pi/2, 0, 0)
    if axis == 'X': o.rotation_euler = (0, 0, -math.pi/2)
    return o


def tube(name, pts, r, mat, parent=None, seg=12, cyclic=False):
    """Round bar along a path: hoses, belts, handles, wire."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = max(1, seg//4)
    sp = c.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u = cyclic; sp.use_smooth = True
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    c.use_fill_caps = True
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); o.parent = parent
    c.materials.append(mat); return o


def spring(name, r, wire, turns, mat, parent=None):
    """Unit-length coil on +Z with straight hooks. stretch() it between two points."""
    p = [(0, 0, 0), (0, 0, .05)]
    N = turns*20
    for i in range(N+1):
        k = i/N; e = min(1, k*12, (1-k)*12); a = 2*math.pi*turns*k
        p.append((r*e*math.cos(a), r*e*math.sin(a), .08+.84*k))
    return tube(name, p+[(0, 0, .95), (0, 0, 1)], wire, mat, parent, 12)


def aim(o, a, b, frame=None, stretch=False):
    """Place o at a, its +Z pointing to b; stretch=True scales Z to reach b."""
    a, b = Vector(a), Vector(b); d = b-a
    o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    if stretch: o.scale = (1, 1, d.length)
    if frame is not None: key(o, frame, 'location', 'rotation_quaternion', *(['scale'] if stretch else []))


def bolt(loc, mat, parent=None, r=.1, axis='Y', s=1):
    o = cyl('bolt', r, 0, -.09*s, mat, parent, loc=loc, bevel=.02, seg=6)
    cyl('washer', r*1.6, .01*s, -.025*s, mat, parent, loc=loc, bevel=.01, seg=24)
    return o


# ------------------------------------------------------------------ animation
def key(o, frame, *paths):
    for p in paths: o.keyframe_insert(p, frame=frame)


def ease(x):
    x = min(1, max(0, x)); return x*x*(3-2*x)


def lerp(a, b, k): return a+(b-a)*k


def linear_keys():
    for act in bpy.data.actions:
        for layer in getattr(act, 'layers', []):
            for st in layer.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        n = len(fc.keyframe_points); fc.keyframe_points.foreach_set('interpolation', [1]*n)


class Cam:
    """Keyed camera: list of (time, eye, target, lens) with eased travel between."""
    def __init__(self, fstop=None):
        d = bpy.data.cameras.new('cam'); self.o = bpy.data.objects.new('cam', d)
        bpy.context.scene.collection.objects.link(self.o); bpy.context.scene.camera = self.o
        d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.clip_start = .05
        if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop
        self.o.rotation_mode = 'QUATERNION'

    def path(self, keys, f0, f1, fps=24, focus=None, handheld=.012):
        for f in range(f0, f1+1):
            t = (f-f0)/fps
            i = max(0, max([j for j, k in enumerate(keys) if k[0] <= t] or [0])); i = min(i, len(keys)-2)
            a, b = keys[i], keys[i+1]; k = ease((t-a[0])/(b[0]-a[0]))
            e = Vector(a[1]).lerp(Vector(b[1]), k); g = Vector(a[2]).lerp(Vector(b[2]), k)
            e += Vector((math.sin(t*1.3)+.5*math.sin(t*2.9), 0, math.sin(t*1.7+1)))*handheld
            self.o.location = e; self.o.rotation_quaternion = (g-e).to_track_quat('-Z', 'Y')
            self.o.data.lens = lerp(a[3], b[3], k)
            key(self.o, f, 'location', 'rotation_quaternion'); self.o.data.keyframe_insert('lens', frame=f)
            if self.o.data.dof.use_dof:
                self.o.data.dof.focus_distance = ((Vector(focus) if focus else g)-e).length
                self.o.data.dof.keyframe_insert('focus_distance', frame=f)


def project(points):
    """World points → 1080x1920 pixels at the current frame, for 2D leader lines."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene; out = {}
    for k, p in points.items():
        q = world_to_camera_view(s, s.camera, Vector(p)); out[k] = [round(q.x*1080, 1), round((1-q.y)*1920, 1)]
    return out
