"""Assemble authorized studio assets in a pinned upstream Quick project."""
from pathlib import Path
import json
import subprocess
import sys
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'productions/washer'
KIT = ROOT / 'cinecode'
ART = 'ae43294c97daed30000493f5adeef2717fc0d0d7'
CAMERA = '111e7a1ccfc1a7c32fe32e0b2c681ab408c6e329'
PLATES = '18c3ad3c67863598b5c135219b2b5ecf036c7737'
FPS = 24
SOURCE_FRAMES = 1072
TOTAL = SOURCE_FRAMES + 34  # two seconds for the glass after the last word
DURATION = TOTAL / FPS


def asset(ref, path, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    data = subprocess.check_output(['git', 'show', f'{ref}:{path}'], cwd=ROOT)
    target.write_bytes(data)


def stamp(t):
    seconds, millis = divmod(round(t * 1000), 1000)
    return f'00:{seconds//60:02}:{seconds%60:02},{millis:03}'


def prepare():
    OUT.parent.mkdir(exist_ok=True)
    if not OUT.exists():
        subprocess.run([sys.executable, KIT/'scripts/init_film.py','washer','--quick'],
                       cwd=OUT.parent,check=True)
    if (OUT/'renders/draft-v1.mp4').exists():
        raise RuntimeError('Keep the reviewed project. Prepare a fresh worktree for revisions.')
    cache = OUT/'assets/studio3d'
    src = cache/'films/washer'
    for name in ['edit.py','scene.py','timing.json','splits.json','sound.py','narration.wav','lines.txt']:
        asset(ART,'art/studio3d/films/washer/'+name,src/name)
    for name in ['foley.py','overlay.py']:
        asset(ART,'art/studio3d/'+name,cache/name)
    for name in ['logo-ink.png','logo-accent.png']:
        asset(ART,'art/example/'+name,cache.parent/'example'/name)
    asset(CAMERA,'art/studio3d/films/washer/anchors.json',src/'anchors.json')
    asset(PLATES,'plates.mp4',cache/'plates.mp4')
    asset(PLATES,'request.json',cache/'request.json')
    request = json.loads((cache/'request.json').read_text())
    if (request['source'],request['total'],request['step']) != (CAMERA,SOURCE_FRAMES,2):
        raise ValueError('Camera and render do not match')
    sys.path[:0] = [str(src),str(cache)]
    import edit, scene, sound, foley
    if scene.F0[-1]!=SOURCE_FRAMES:
        raise ValueError('Unexpected shot sequence')
    frames=OUT/'assets/frames'
    frames.mkdir(exist_ok=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',cache/'plates.mp4',
                    '-q:v','2','-start_number','0',frames/'%04d.jpg'],check=True)
    if len(list(frames.glob('*.jpg')))!=SOURCE_FRAMES//2:
        raise ValueError('Incomplete plate sequence')
    cards=[]
    for c in edit.CARDS:
        card=dict(c)
        if callable(c['label']):
            card['label']='speed'
        if c['a']=='Even load':
            card.update(b='The pulls largely cancel.',tag='IDEALIZED VIEW')
        if c['a']=='Twice the speed':
            card.update(tag='SAME OFFSET')
        if c['a']=='Sense the wobble':
            card.update(tag='MANY MODELS')
        if c['t1'] == edit.TOTAL:
            card['t1'] = DURATION
        cards.append(card)
    data=dict(cards=cards,anchors=json.loads((src/'anchors.json').read_text()),shots=[*scene.SHOTS[:-1],('calm',scene.F0[-2],TOTAL-scene.F0[-2])])
    template=(KIT/'templates/quick/film.html').read_text()
    start=template.index('const SCENES = [')
    end=template.index('// ============================== HELPERS (picture)')
    page=template[:start]+'const studio = '+json.dumps(data)+';\n'+(HERE/'washer.js').read_text()+'\n'+template[end:]
    page=page.replace('Untitled','How a Washer Stays Balanced').replace('DURATION = 8',f'DURATION = {TOTAL}/24')
    page=page.replace("lang: 'tr'","lang: 'en'").replace("|| 'cinematic-realistic'","|| 'glossy-commercial'")
    page=page.replace('window.READY = loadType(TYPE)','window.READY = loaded.then(()=>loadType(TYPE))')
    (OUT/'film.html').write_text(page)
    timing=scene.T
    lines=(src/'lines.txt').read_text().splitlines()
    if [x['text'] for x in timing]!=lines:
        raise ValueError('Narration transcript mismatch')
    (OUT/'English.srt').write_text('\n\n'.join(
        f"{n}\n{stamp(c['t0'])} --> {stamp(c['t1'])}\n{c['text']}" for n,c in enumerate(timing,1))+'\n')
    # Original studio treatment and speed. CineCode handles the mix and master.
    rate=foley.R
    voice=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',src/'narration.wav',
        '-ar',str(rate),'-ac','1','-f','f32le','-']),dtype='<f4').astype(float)
    if abs(len(voice)/rate-timing[-1]['t1']-.1)>.005:
        raise ValueError('Timing does not match the recorded take')
    cuts = dict(edit.S)
    cuts['calm'] = (cuts['calm'][0],DURATION)
    fx=foley.for_phone(sound.cues(cuts,DURATION))
    duck=1-.42*np.clip(foley.lp(abs(np.pad(voice,(0,len(fx)-len(voice)))),6)/.06,0,1)
    v=foley.hp(voice,75)
    def write(file,x):
        with wave.open(str(OUT/f'audio/{file}.wav'),'wb') as w:
            w.setparams((1,2,rate,0,'NONE',''))
            w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
    # Smooth a small level jump at the damper close-up, without retiming speech.
    start, end = cuts['damper']
    gain = np.interp(np.arange(len(v))/rate,[start-.05,start,end,end+.05],[1,.88,.88,1])
    write('voice', gain*.8*np.tanh(v*1.9/abs(v).max()))
    layers=[dict(file='audio/film.wav',bus='music',at=0,gain_db=0),
            dict(file='audio/voice.wav',bus='dialogue',at=0,gain_db=0)]
    # Preserve sample alignment and the motor envelopes, expose each shot to the mixer.
    bed = fx*duck*.95
    for name,(start,end) in cuts.items():
        samples=bed[round(start*rate):round(end*rate)]
        if name=='damper':
            # The source impact has a 50 ms lead-in. Align it with the cut.
            lead=round(.05*rate)
            samples=np.pad(samples[lead:],(0,lead))
        write(name,samples)
        layers.append(dict(file=f'audio/{name}.wav',at=start,bus='sfx',
                           gain_db=-2 if name=='damper' else 2))
    (OUT/'audio/mix.json').write_text(json.dumps(dict(duration=DURATION,out='audio/mix.wav',layers=layers),indent=2))
    (OUT/'review/sound-audit.md').write_text('\n'.join(f'{f/FPS:.3f}s {name} / audio/{name}.wav' for name,f,n in scene.SHOTS))
    (OUT/'STATE.md').write_text((HERE/'STATE.md').read_text())


if __name__=='__main__':
    prepare()
