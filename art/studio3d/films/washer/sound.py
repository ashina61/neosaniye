"""All effects are synthesized here: no samples, no music, nothing to license."""
import subprocess, wave
import numpy as np
R = 48000; rng = np.random.default_rng(7)


def lp(x, fc):                                   # 2-pole-ish FFT filter
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/R); return np.fft.irfft(X/(1+(f/fc)**4)**.5, len(x))
def hp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/R); return np.fft.irfft(X*((f/fc)**2/(1+(f/fc)**4)**.5), len(x))
def env(n, a, d): t = np.arange(n)/R; return np.minimum(1, t/a)*np.exp(-t/d)
def thump(f=62, d=.11, n=.35):
    k = int(n*R); t = np.arange(k)/R; return np.sin(2*np.pi*(f*t+14*np.exp(-t/.02)*.02*f/10))*env(k, .002, d)+.25*lp(rng.normal(size=k), 500)*env(k, .001, .03)
def clank(fs=(820, 1370, 2210), d=.07, n=.4):
    k = int(n*R); t = np.arange(k)/R; return sum(np.sin(2*np.pi*f*t+i)*np.exp(-t/(d/(1+i*.6))) for i, f in enumerate(fs))/len(fs)*np.minimum(1, t/.001)
def whoosh(n=.7, lo=300, hi=2600):
    k = int(n*R); x = rng.normal(size=k); e = np.sin(np.pi*np.linspace(0, 1, k))**2; return (lp(x, hi)-lp(x, lo))*e
def tick(f=1900): return clank((f, f*2.4), .012, .08)


def mix(voice, out, S, total):
    N = int(total*R); fx = np.zeros(N); t = np.arange(N)/R
    def put(x, at, g):
        i = int(at*R); j = min(N, i+len(x))
        if 0 <= i < N: fx[i:j] += x[:j-i]*g
    def gate(a, b, fi=.05, fo=.08): return np.clip((t-a)/fi, 0, 1)*np.clip((b-t)/fo, 0, 1)
    def motor(a, b, r0, r1, g, ramp=1.):             # hum whose pitch follows drum speed
        k = np.clip((t-a)/max(.01, ramp), 0, 1); f = r0+(r1-r0)*k*k*(3-2*k); ph = 2*np.pi*np.cumsum(f)/R
        x = np.sin(ph)+.5*np.sin(2*ph+.4)+.22*np.sin(5*ph)+.12*np.sin(11*ph)
        return x*gate(a, b)*g
    noise = lp(rng.normal(size=N), 420); noise /= noise.std()
    a, b = S['walk']
    fx += motor(a, b, 88, 96, .05)+noise*gate(a, b)*.03*(1+.7*np.sin(2*np.pi*5.3*t))
    for i, u in enumerate(np.arange(a+.05, b-.1, 1/5.3)):
        put(thump(58 if i % 2 else 66), u, .34*min(1, .5+u/1.5)); put(clank((610, 990, 1730), .03), u+.02, .035)
        if i % 3 == 0: put(clank((2650, 3900, 5200), .09), u+.05, .030)      # the glass rattles
    a, b = S['open']
    put(clank((420, 730, 1180), .05), a+.42, .14); put(whoosh(1.1), a+.45, .17); put(thump(80, .06), a+1.75, .18)
    fx += motor(a+1.2, b, 60, 62, .022)
    a, b = S['bunch']
    for u in (.35, .95, 1.6, 2.3, 2.75): put(lp(thump(95, .09), 260), a+u, .42)
    fx += motor(a, b, 58, 74, .024, 3)
    a, b = S['pull']; fx += motor(a, b, 74, 74, .032)
    for u in np.arange(a+.1, b, 1/1.05): put(thump(64), u, .24)
    a, b = S['faster']; fx += motor(a, b, 74, 148, .05, 1.55); u = a+.1
    while u < b:
        k = np.clip((u-a-.45)/1.1, 0, 1); put(thump(58), u, .2+.26*k); u += 1/(1.05*(1+k))
    a, b = S['spring']
    for u in np.arange(a+.1, b-.1, 1/2.3): put(clank((231, 352, 517), .16, .5), u, .05); put(thump(70), u, .14)
    a, b = S['damper']
    for i, u in enumerate(np.arange(a+.05, b-.1, 1/2.3)): put(thump(70), u, .26*.55**i); put(whoosh(.28, 500, 1800), u+.03, .07*.7**i)
    a, b = S['block']; put(thump(44, .2, .7), a+.05, .5); fx += motor(a, b, 74, 74, .026)
    a, b = S['rear']; fx += motor(a, b, 62, 62, .040)+hp(noise, 180)*gate(a, b)*.006
    a, b = S['panel']; fx += motor(a, b, 96, 50, .035, 2.2)
    for u in (.05, .22): put(tick(1650), a+u, .10)
    for u in np.arange(a+.2, a+1.5, 1/3.1): put(thump(66), u, .16)
    put(tick(1250), a+2.2, .10)
    a, b = S['tumble']; fx += motor(a, b, 50, 52, .022)
    for u in (.3, .85, 1.45, 2.05, 2.6): put(lp(thump(88, .1), 240), a+u, .5); put(whoosh(.25, 300, 1400), a+u-.12, .05)
    a, b = S['even']; fx += motor(a, b, 74, 190, .035, 1.8); put(clank((880, 1320, 1760), .3, .9), a+1.0, .05)
    a, b = S['calm']; fx += (motor(a, b+1, 190, 205, .032, 1)+hp(noise, 250)*gate(a, b+1)*.010)*np.clip((b-t)/.5, 0, 1)
    put(clank((2650, 3900, 5200), .16, .7), b-1.05, .030)
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', voice, '-f', 'f32le', '-ac', '1', '-ar', str(R), '-'])
    v = np.frombuffer(raw, 'f4').astype('f8'); v = np.pad(v, (0, max(0, N-len(v))))[:N]
    e = lp(np.abs(v), 6); duck = 1-.42*np.clip(e/.06, 0, 1)     # speech always wins
    v = hp(v, 75); v = np.tanh(v*1.9/np.abs(v).max())*.8
    m = v+fx*duck*.95
    p = pathlib_tmp = out+'.pre.wav'; write(p, m)
    import json, re, os
    j = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'loudnorm=I=-14.2:TP=-1.3:LRA=7:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    d = json.loads(j[j.rindex('{'):])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f"loudnorm=I=-14.2:TP=-1.3:LRA=7:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true", '-ar', '48000', '-ac', '2', out], check=True); os.unlink(p)


def write(p, x):
    w = wave.open(p, 'wb'); w.setparams((1, 2, R, 0, 'NONE', 'NONE')); w.writeframes((np.clip(x, -1, 1)*32767).astype('<i2').tobytes()); w.close()
