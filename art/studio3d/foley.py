"""Synthesized foley and mastering. No samples, no music, nothing to license."""
import json, os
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


class Track:
    """An effects bed. put() drops a one-shot, motor() adds a hum whose pitch follows speed."""
    def __init__(s, total):
        s.N = int(total*R); s.t = np.arange(s.N)/R; s.fx = np.zeros(s.N)
        s.noise = lp(rng.normal(size=s.N), 420); s.noise /= s.noise.std()

    def put(s, x, at, g):
        i = int(at*R); j = min(s.N, i+len(x))
        if 0 <= i < s.N: s.fx[i:j] += x[:j-i]*g

    def gate(s, a, b, fi=.05, fo=.08): return np.clip((s.t-a)/fi, 0, 1)*np.clip((b-s.t)/fo, 0, 1)

    def motor(s, a, b, r0, r1, g, ramp=1.):
        k = np.clip((s.t-a)/max(.01, ramp), 0, 1); ph = 2*np.pi*np.cumsum(r0+(r1-r0)*k*k*(3-2*k))/R
        return (np.sin(ph)+.5*np.sin(2*ph+.4)+.22*np.sin(5*ph)+.12*np.sin(11*ph))*s.gate(a, b)*g


def for_phone(fx):
    """Phone speakers drop everything under 200 Hz. Saturation adds the overtones that let a thump or hum be heard there."""
    knock = lp(hp(np.tanh(fx*26), 230), 2400)
    return fx*.62+knock*.17


def master(voice, fx, out, lufs=-14.2, music=None, music_db=-27.):
    """Speech on top: effects and music duck under it, then two-pass loudness. music = stereo bed from music.py."""
    fx = for_phone(fx)
    N = len(fx); raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', voice, '-f', 'f32le', '-ac', '1', '-ar', str(R), '-'])
    v = np.frombuffer(raw, 'f4').astype('f8'); v = np.pad(v, (0, max(0, N-len(v))))[:N]
    duck = 1-.42*np.clip(lp(np.abs(v), 6)/.06, 0, 1)
    v = hp(v, 75); v = np.tanh(v*1.9/np.abs(v).max())*.8
    p = out+'.pre.wav'; w = wave.open(p, 'wb'); w.setparams((2, 2, R, 0, 'NONE', 'NONE'))
    m = np.repeat((v+fx*duck*.95)[:, None], 2, 1)
    if music is not None:
        talk = np.clip(lp(np.abs(v), 2.2)/.06, 0, 1)                      # slower than the effects duck, so it never pumps
        m += music[:N]*10**(music_db/20)*(1-.34*talk)[:, None]
    w.writeframes((np.clip(m, -1, 1)*32767).astype('<i2').tobytes()); w.close()
    L = f'loudnorm=I={lufs}:TP=-1.3:LRA=7'
    j = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', L+':print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    d = json.loads(j[j.rindex('{'):])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', f"{L}:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true", '-ar', '48000', '-ac', '2', out], check=True); os.unlink(p)
