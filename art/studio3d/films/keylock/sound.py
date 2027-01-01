"""Cue sheet: what each shot sounds like. S[shot] = (start, end) in seconds."""
import numpy as np
from foley import Track, clank, hp, lp, thump, tick, whoosh
import model_times as mt


def cues(S, total):
    k_ = Track(total); t, put, gate, noise = k_.t, k_.put, k_.gate, k_.noise
    small = lambda f=3100: clank((f, f*1.52, f*2.31), .018, .12)           # a pin landing
    body = lambda: clank((690, 1240, 2050), .05, .3)
    scrape = lambda n=.5: hp(whoosh(n, 1500, 5200), 1300)
    a, b = S['hook']; put(scrape(1.5), a+.8, .119)
    for i, u in enumerate((1.25, 1.45, 1.63, 1.8, 1.98)): put(small(2500+170*i), a+u, .20)
    put(body(), a+2.28, .22); put(thump(95, .05), a+2.28, .25)
    a, b = S['open']; put(body(), a+.5, .16); put(whoosh(1.2), a+.6, .061)
    a, b = S['plug']
    for u in np.arange(.55, 2.4, .449): put(body(), a+u, .12); put(thump(120, .04), a+u, .16)
    a, b = S['springs']
    for i in range(5): put(small(2300+220*i), a+.46+.34*i, .34); put(thump(150, .03), a+.46+.34*i, .16)
    a, b = S['jam']
    for u in np.arange(.2, b-a-.1, np.pi*2/9.5): put(body(), a+u, .24); put(thump(84, .06), a+u, .34)
    a, b = S['slide']; put(scrape(b-a), a+.1, .102)
    for u in mt.passes(b-a): put(small(2500+(u*700) % 900), a+u, .17)
    a, b = S['valley']; put(scrape(1.2), a+.1, .075)
    for i, u in enumerate((1.02, 1.1, 1.18, 1.25, 1.32)): put(small(2400+240*i), a+u, .26)
    a, b = S['line']
    for i, u in enumerate((.72, .93, 1.1, 1.27, 1.48)): put(clank((880*(1+i*.125), 1760*(1+i*.125)), .22, .6), a+u, .07)
    a, b = S['turn']; put(tick(1500), a+.98, .3); put(scrape(1.1), a+1.0, .068); put(body(), a+2.05, .26)
    a, b = S['bolt']; put(scrape(1.25), a+.6, .095); put(body(), a+.62, .16); put(thump(66, .12), a+1.82, .42); put(clank((420, 760, 1310), .09), a+1.82, .30)
    a, b = S['wrong']
    for u in np.arange(1.75, b-a-.1, np.pi*2/9.5): put(body(), a+u, .22); put(thump(84, .06), a+u, .32)
    a, b = S['wood']; put(lp(scrape(1.2), 1400), a+.15, .170)
    for u in (1.45, 2.1, 3.5): put(lp(thump(150, .05), 900), a+u, .6); put(lp(clank((310, 540, 830), .03), 1400), a+u, .35)
    put(lp(scrape(1.0), 1100), a+2.5, .204)
    a, b = S['home']; put(tick(1500), a+.6, .3); put(body(), a+.95, .22); put(thump(66, .12), a+1.2, .4); put(clank((420, 760, 1310), .09), a+1.2, .26)
    put(whoosh(2.1, 200, 1300), a+1.7, .054)
    return k_.fx


def mood(S):
    """How the music follows the story."""
    return [(0, 'curious'), (S['springs'][0], 'tense'), (S['slide'][0], 'curious'), (S['line'][0], 'hope'), (S['wrong'][0], 'tense'), (S['wood'][0], 'calm')]


import music                                                     # its own track: another tempo (17 whole bars) and another melody
music.score.__defaults__ = (240*17/44.625, 11)
