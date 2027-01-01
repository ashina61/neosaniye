"""Lettering, sound and final file. usage: edit.py FRAMES_DIR OUT.mp4 ANCHORS.json NARRATION.wav [step]"""
import json, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import numpy as np
from PIL import Image
import overlay as o, scene as sc, sound
S = {n: (a/24, (a+k)/24) for n, a, k in sc.SHOTS}; TOTAL = sc.F0[-1]/24


def card(shot, tag, a, b, color, label=None, anchor=None, t0=None, t1=None, **k):
    return dict(t0=S[shot][0] if t0 is None else t0, t1=S[shot][1] if t1 is None else t1, tag=tag, a=a, b=b, color=color, label=label, anchor=anchor, **k)


f0 = S['faster'][0]
def speed(t):
    k = o.ease((t-f0-.45)/1.1); return f'Speed {1+k:.1f}×   Pull {(1+k)**2:.1f}×'


CARDS = [
    card('walk', 'SPIN CYCLE', 'One wet towel', 'can move the whole machine.', o.GOLD, 'Uneven load', 'door'),
    card('open', 'INSIDE', 'How does it', 'stay balanced?', o.GOLD, t1=6.05, small=76),
    card('open', 'INSIDE', 'Steel drum', 'It spins inside the tub.', o.TEAL, 'Drum', 'drum', t0=6.05, t1=7.9),
    card('open', 'INSIDE', 'Tub', 'It hangs on springs.', o.TEAL, 'Tub', 'tub', t0=7.9, t1=9.05),
    card('open', 'INSIDE', 'Tub', 'It hangs on springs.', o.TEAL, 'Spring', 'spring', t0=9.05, still=True),
    card('bunch', 'THE PROBLEM', 'Uneven load', 'One side gets heavier.', o.GOLD, 'Heavy side', 'heavy', side=100),
    card('pull', 'THE PROBLEM', 'Outward pull', 'It drags the whole tub.', o.CORAL, 'Tub', 'tub'),
    card('faster', 'THE PROBLEM', 'Twice the speed', 'Four times the pull', o.CORAL, speed),
    card('spring', '01 / 03', 'Springs', 'They let the tub move.', o.TEAL, 'Spring', 'spring'),
    card('damper', '02 / 03', 'Dampers', 'They soak up the shaking.', o.TEAL, 'Damper', 'damper'),
    card('block', '03 / 03', 'Concrete', 'It makes the tub harder to shake.', o.TEAL, 'Concrete block', 'block'),
    card('rear', 'THE TRICK', 'The real trick', 'comes before the fast spin.', o.GOLD, 'Motor', 'motor'),
    card('panel', 'THE TRICK', 'Sense the wobble', 'Then slow down.', o.GOLD, 'Load check', 'screen'),
    card('tumble', 'THE TRICK', 'Slow tumble', 'The clothes fall and spread.', o.GOLD, 'Wet clothes', None),
    card('even', 'BALANCED', 'Even load', 'The pulls cancel out.', o.TEAL, 'Spread around the drum', None),
    card('calm', 'BALANCED', 'Over 1,000 turns', 'a minute, and hardly a shake.', o.TEAL, None, t1=S['calm'][0]+3.4),
    card('calm', 'BALANCED', 'Over 1,000 turns', 'a minute, and hardly a shake.', o.TEAL, 'Barely moves', 'glass', t0=S['calm'][0]+3.4, still=True),
]


def one(a):
    f, src, scale, anch = a
    im = Image.open(src).convert('RGB')
    if im.size != (1080, 1920): im = im.resize((1080, 1920), Image.LANCZOS)
    out = o.frame(np.asarray(im), f/24, TOTAL, CARDS, anch); return out.tobytes()


def main():
    frames, out, anchors, voice = pathlib.Path(sys.argv[1]), sys.argv[2], json.load(open(sys.argv[3])), sys.argv[4]
    step = int(sys.argv[5]) if len(sys.argv) > 5 else 1; n = sc.F0[-1]
    sound.mix(voice, out+'.wav', S, TOTAL)
    todo = [(f, frames/f'{f:05d}.png', 1, anchors[str(f)]) for f in range(0, n, step)]
    miss = [f for f, p, *_ in todo if not p.exists()]; assert not miss, f'missing frames {miss[:10]} ({len(miss)})'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(24/step), '-i', '-', '-i', out+'.wav',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '16' if step == 1 else '21', '-pix_fmt', 'yuv420p', '-r', '24', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                          '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '224k', '-t', f'{TOTAL:.4f}', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for b in ex.map(one, todo, chunksize=4): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; pathlib.Path(out+'.wav').unlink(); print('wrote', out)


if __name__ == '__main__': main()
