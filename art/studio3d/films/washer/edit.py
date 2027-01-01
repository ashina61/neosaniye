"""On-screen words. One card per beat: tag, title, explanation, part label."""
import overlay as o, scene as sc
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
