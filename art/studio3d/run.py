"""Drive a film. Every film folder has scene.py with SHOTS, F0, FPS and build().

  python run.py FILM plan                              shot table
  python run.py FILM anchors                           writes films/FILM/anchors.json (label positions)
  python run.py FILM render OUT A B [scale samples step phase]   global frames A..B, skips finished ones
  python run.py FILM stills OUT.png [scale]            start, middle and end of every shot, lettered
"""
import importlib, json, pathlib, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent


def load(film):
    d = HERE/'films'/film; assert d.is_dir(), d
    sys.path[:0] = [str(d), str(HERE)]; return d, importlib.import_module('scene')


def render(sc, out, a, b, scale=1., samples=24, step=1, phase=0):
    import bpy
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    for name, a0, k in sc.SHOTS:
        fr = [f for f in range(a0, a0+k) if a <= f <= b and f % step == phase and not (out/f'{f:05d}.png').exists()]
        if not fr: continue
        s, at, _ = sc.build(name, k, samples, scale); im = s.render.image_settings
        im.file_format = 'PNG'; im.color_mode = 'RGB'; im.compression = 30
        for f in fr:
            t = time.time(); at(f-a0+1); s.render.filepath = str(out/f'{f:05d}.png')
            bpy.ops.render.render(write_still=True); print('FRAME', f, name, round(time.time()-t, 1), flush=True)


def main():
    film, cmd, *a = sys.argv[1:]; d, sc = load(film)
    if cmd == 'plan':
        for n, s, k in sc.SHOTS: print(f'{n:10s} frame {s:5d}  len {k:4d}  {s/sc.FPS:6.2f}s  {k/sc.FPS:5.2f}s')
        print('total', sc.F0[-1], 'frames', round(sc.F0[-1]/sc.FPS, 3), 's')
    elif cmd == 'anchors':
        out = {}
        for n, s, k in sc.SHOTS:
            _, at, an = sc.build(n, k)
            for f in range(1, k+1): at(f); out[s+f-1] = an()
        json.dump(out, open(d/'anchors.json', 'w'))
    elif cmd == 'render':
        render(sc, a[0], int(a[1]), int(a[2]), *(c(v) for c, v in zip((float, int, int, int), a[3:])))
    elif cmd == 'stills':
        import numpy as np; from PIL import Image
        import overlay; edit = importlib.import_module('edit'); A = json.load(open(d/'anchors.json'))
        fr = [s+int(k*q) for n, s, k in sc.SHOTS for q in (.15, .5, .9)]; tmp = pathlib.Path(tempfile.mkdtemp())
        for f in fr: render(sc, tmp, f, f, float(a[1]) if len(a) > 1 else .3, 10)
        W, H, C = 270, 480, 9; im = Image.new('RGB', (W*C, H*-(-len(fr)//C)))
        for i, f in enumerate(fr):
            p = np.asarray(Image.open(tmp/f'{f:05d}.png').convert('RGB').resize((1080, 1920)))
            im.paste(Image.fromarray(overlay.frame(p, f/sc.FPS, sc.F0[-1]/sc.FPS, edit.CARDS, A[str(f)])).resize((W, H)), (i % C*W, i//C*H))
        im.save(a[0]); print('wrote', a[0])


if __name__ == '__main__': main()
