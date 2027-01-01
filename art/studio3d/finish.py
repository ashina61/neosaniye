"""Lettering + sound + final file.
usage: finish.py FILM PLATES OUT.mp4 NARRATION.wav [step]    PLATES = folder of PNG frames or plates.mp4"""
import importlib, json, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from itertools import islice
import numpy as np
from PIL import Image
import foley, music, overlay, run

W, H = 1080, 1920
d, sc = run.load(sys.argv[1]); edit = importlib.import_module('edit'); sound = importlib.import_module('sound')
TOTAL = sc.F0[-1]/sc.FPS; S = {n: (a/sc.FPS, (a+k)/sc.FPS) for n, a, k in sc.SHOTS}
A = json.load(open(d/'anchors.json'))


def one(job):
    f, raw = job
    return overlay.frame(np.frombuffer(raw, 'u1').reshape(H, W, 3), f/sc.FPS, TOTAL, edit.CARDS, A[str(f)]).tobytes()


def plates(src, step):
    src = pathlib.Path(src)
    if src.is_dir():
        for f in range(0, sc.F0[-1], step): yield f, np.asarray(Image.open(src/f'{f:05d}.png').convert('RGB').resize((W, H), Image.LANCZOS)).tobytes()
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for f in range(0, sc.F0[-1], step):
        b = p.stdout.read(W*H*3); assert len(b) == W*H*3, f'plates end early at frame {f}'; yield f, b
    assert not p.stdout.read(1), 'more plates than the plan has frames'


if __name__ == '__main__':
    out, voice = sys.argv[3], sys.argv[4]; step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    foley.master(voice, sound.cues(S, TOTAL), out+'.wav', music=music.score(TOTAL, sound.mood(S)))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(sc.FPS/step), '-i', '-', '-i', out+'.wav',
                          '-vf', 'scale=out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16' if step == 1 else '21', '-r', str(sc.FPS),
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '224k', '-t', f'{TOTAL:.4f}', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    it = plates(sys.argv[2], step)
    with ProcessPoolExecutor(4) as ex:
        while chunk := list(islice(it, 24)):
            for b in ex.map(one, chunk): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; pathlib.Path(out+'.wav').unlink(); print('wrote', out)
