"""On-screen words. One card per beat: tag, title, explanation, part label."""
import overlay as o, scene as sc
S = {n: (a/24, (a+k)/24) for n, a, k in sc.SHOTS}; TOTAL = sc.F0[-1]/24


def card(shot, tag, a, b, color, label=None, anchor=None, t0=None, t1=None, **k):
    return dict(t0=S[shot][0] if t0 is None else S[shot][0]+t0, t1=S[shot][1] if t1 is None else S[shot][0]+t1, tag=tag, a=a, b=b, color=color, label=label, anchor=anchor, **k)


CARDS = [
    card('hook', 'FRONT DOOR', 'Your door', 'measures your key.', o.GOLD, 'Your key', 'key', small=72),
    card('open', 'INSIDE', 'How does it', 'know the right key?', o.GOLD, None, small=70),
    card('plug', 'INSIDE', 'Brass plug', 'It wants to turn.', o.GOLD, 'Plug', 'plug', t1=2.35),
    card('plug', 'INSIDE', 'Five pairs of pins', 'They hold the plug still.', o.CORAL, 'Pins', 'pins', t0=2.35),
    card('springs', 'LOCKED', 'Springs', 'They push the top pins down.', o.CORAL, 'Spring', 'spring', t1=2.25),
    card('springs', 'LOCKED', 'Springs', 'They push the top pins down.', o.CORAL, 'Edge of the plug', 'edge', t0=2.25, still=True),
    card('jam', 'LOCKED', 'Jammed', 'The top pin is in the way.', o.CORAL, 'Top pin', 'top'),
    card('slide', 'THE KEY', 'In goes the key', 'The pins ride on its teeth.', o.GOLD, 'Pins', 'pins'),
    card('valley', 'THE KEY', 'Every valley', 'sets one height.', o.GOLD, 'Valley', 'valley'),
    card('line', 'THE RIGHT KEY', 'One line', 'All five splits match.', o.TEAL, 'Split line', 'split'),
    card('turn', 'UNLOCKED', 'The plug turns', 'Nothing is in the way.', o.TEAL, 'Plug', 'plug'),
    card('bolt', 'UNLOCKED', 'The cam', 'pulls the bolt back.', o.TEAL, 'Cam', 'cam', t1=1.45),
    card('bolt', 'UNLOCKED', 'The cam', 'pulls the bolt back.', o.TEAL, 'Bolt', 'bolt', t0=1.45, still=True),
    card('wrong', 'THE WRONG KEY', 'One wrong valley', 'One pin blocks it all.', o.CORAL, 'Too high', 'bad'),
    card('wood', 'LONG AGO', 'Carved from wood', 'Same idea, thousands of years old.', o.GOLD, 'Wooden pins', 'peg', t1=2.3),
    card('wood', 'LONG AGO', 'Carved from wood', 'Same idea, thousands of years old.', o.GOLD, 'Wooden key', 'wkey', t0=2.3, still=True),
    card('home', 'YOUR KEY', 'A row of heights', 'Five checks at once.', o.TEAL, 'Your key', 'key', t1=2.0),
    card('home', 'YOUR KEY', 'A row of heights', 'Five checks at once.', o.TEAL, 'Open', None, t0=2.0, still=True),
]
