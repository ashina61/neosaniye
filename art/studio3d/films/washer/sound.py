"""Cue sheet: what each shot sounds like. S[shot] = (start, end) in seconds."""
import numpy as np
from foley import Track, clank, hp, lp, thump, tick, whoosh


def mood(S):
    """How the music follows the story."""
    return [(0, 'curious'), (S['bunch'][0], 'tense'), (S['spring'][0], 'hope'), (S['even'][0], 'calm')]


def cues(S, total):
    k_ = Track(total); t, fx, noise, put, gate, motor = k_.t, k_.fx, k_.noise, k_.put, k_.gate, k_.motor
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
    a, b = S['even']; fx += motor(a, b, 74, 190, .022, 1.8); put(clank((880, 1320, 1760), .3, .9), a+1.0, .05)
    a, b = S['calm']; fx += (motor(a, b+1, 190, 205, .014, 1)+hp(noise, 250)*gate(a, b+1)*.006)*np.clip((b-t)/.5, 0, 1)
    put(clank((2650, 3900, 5200), .16, .7), b-1.05, .030)
    return fx
