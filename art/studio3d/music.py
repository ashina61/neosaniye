"""Original background score, synthesized note by note. Composed for NeoSaniye: no samples,
no third-party melody or recording, so there is no licence to clear and nothing for Content ID to match.

score(total, sections, bpm) -> stereo array. sections = [(start_second, mood)], mood one of
'curious', 'tense', 'hope', 'calm'. It is a bed: it must never compete with the voice."""
import numpy as np
from foley import R, hp, lp
MOODS = dict(                                     # chords as MIDI notes, low to high, one per bar
    curious=dict(ch=[(50, 57, 60, 65, 69), (46, 53, 57, 62, 65), (53, 57, 60, 64, 67), (48, 55, 59, 62, 67)], pluck=.8, pad=.8, bass=.6, tick=.5),
    tense=dict(ch=[(50, 57, 62, 65, 69), (43, 50, 58, 62, 67), (46, 53, 58, 62, 65), (45, 52, 57, 61, 64)], pluck=.9, pad=.9, bass=1., tick=.9),
    hope=dict(ch=[(46, 53, 58, 62, 69), (48, 55, 60, 64, 67), (50, 57, 60, 65, 69), (48, 52, 60, 64, 67)], pluck=1., pad=1., bass=.9, tick=.8),
    calm=dict(ch=[(41, 53, 57, 60, 67), (48, 55, 60, 64, 67), (46, 53, 58, 62, 65), (41, 53, 57, 60, 65)], pluck=.9, pad=1., bass=.8, tick=.25))
hz = lambda m: 440*2**((m-69)/12)


def _pluck(f, n, v):                              # felt-muted mallet: few partials, fast decay
    t = np.arange(n)/R; x = sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*(3.2+2.6*k)) for k, a in ((1, 1), (2, .32), (4, .2)))
    return x*np.minimum(1, t/.004)*v


def _pad(f, n, det):                              # two soft detuned voices with slow swell
    t = np.arange(n)/R; x = sum(np.sin(2*np.pi*f*k*(1+det*s)*t+s*k)/k**1.7 for k in (1, 2, 3, 4) for s in (-1, 1))
    return x*np.minimum(1, t/.7)*np.minimum(1, (n/R-t)/.9).clip(0)


def score(total, sections, bpm=86, seed=5):
    g = np.random.default_rng(seed); N = int(total*R); out = np.zeros((N+4*R, 2)); bar = 240/bpm; st = bar/8
    def add(x, at, v, pan):
        i = int(at*R); j = min(len(out), i+len(x)); out[i:j, 0] += x[:j-i]*v*np.sqrt(1-pan); out[i:j, 1] += x[:j-i]*v*np.sqrt(pan)
    pat = [(0, 2), (1, 3), (2, 4), (3, 3), (4, 2), (5, 4), (6, 3), (7, 4)]; nb = int(np.ceil(total/bar)); cnt = {}
    for b in range(nb):
        t0 = b*bar; mood = [m for s, m in sections if s <= t0+bar*.35][-1]; M = MOODS[mood]; k = cnt.get(mood, 0); cnt[mood] = k+1
        last = t0+bar >= total-.05; ch = M['ch'][-1] if last else M['ch'][k % 4]
        for i, m in enumerate(ch[1:]):
            n = int(bar*1.28*R); add(_pad(hz(m), n, .0016), t0, .050*M['pad'], .3); add(_pad(hz(m), n, .0023), t0, .050*M['pad'], .7)
        n = int(bar*R); t = np.arange(n)/R; f = hz(ch[0] if ch[0] >= 43 else ch[0]+12)
        add((np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*np.minimum(1, t/.02)*np.exp(-t/1.3), t0, .17*M['bass'], .5)
        for s, i in pat:
            if (s and g.random() < .22) or (last and s > 2): continue
            v = (1 if s % 4 == 0 else .62)*g.uniform(.8, 1.05)*M['pluck']
            add(_pluck(hz(ch[i]+12), int(1.3*R), v), t0+s*st+g.uniform(-.006, .006), .15, .35+.3*(s % 2))
        for s in range(16):
            if last or g.random() < .25: continue
            n = int(.05*R); add(hp(g.normal(size=n), 6000)*np.exp(-np.arange(n)/R/.012), t0+s*st/2, .016*M['tick']*(1.5 if s % 4 == 2 else .7), .5+.18*(-1)**s)
    n = int(1.9*R); t = np.arange(n)/R                                     # a small warm room
    for c in range(2):
        ir = lp(g.normal(size=n)*np.exp(-t/.42), 3800); ir /= np.sqrt((ir**2).sum()); L = len(out)+n
        wet = np.fft.irfft(np.fft.rfft(out[:, c], L)*np.fft.rfft(ir, L), L)[:len(out)]; out[:, c] = lp(hp(out[:, c]*.8+wet*.34, 55), 9000)
    out = out[:N]; t = np.arange(N)/R; out *= (np.minimum(1, t/.25)*np.clip((total-t)/.7, 0, 1))[:, None]
    return out/np.sqrt((out**2).mean())          # unit loudness; master() sets the level
