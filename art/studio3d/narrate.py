"""Voice a film with the channel's narrator. usage: PYTHONPATH=REPO KOKORO_DIR=... python narrate.py FILM
Reads films/FILM/lines.txt (one sentence group per line), writes narration.wav and timing.json."""
import json, pathlib, sys, wave
import numpy as np
from daily.lib.kokoro_tts import _engine
d = pathlib.Path(__file__).resolve().parent/'films'/sys.argv[1]; GAP = .1; out, meta, pos = [], [], 0
for line in (d/'lines.txt').read_text().splitlines():
    a, r = _engine().create(line.strip(), voice='am_michael', speed=1.06, lang='en-us')
    meta.append(dict(t0=round(pos/r, 3), t1=round((pos+len(a))/r, 3), text=line.strip()))
    out += [a, np.zeros(int(GAP*r), 'f4')]; pos += len(a)+int(GAP*r)
w = wave.open(str(d/'narration.wav'), 'wb'); w.setparams((1, 2, r, 0, 'NONE', 'NONE'))
w.writeframes((np.clip(np.concatenate(out), -1, 1)*32767).astype('<i2').tobytes()); w.close()
json.dump(meta, open(d/'timing.json', 'w'), indent=1); print('length', meta[-1]['t1'], 's; keep it under 44.2')
