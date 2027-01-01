"""Moments in the long key slide when a tooth passes under a pin, for the ticks."""
import numpy as np
Y = [.85+.72*i for i in range(5)]


def slide(t, sec): return 4.3*(1-min(1, max(0, (t-.15)/(sec-.15)))**.9)+.72


def passes(sec):
    """Times at which the key has moved one more pitch."""
    T = np.linspace(0, sec, 600); s = np.array([slide(t, sec) for t in T]); m = np.arange(4.9, .8, -.36)
    return [float(T[np.argmax(s <= k)]) for k in m if (s <= k).any()]
