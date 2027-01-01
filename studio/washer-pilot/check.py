"""Read-only QC on the actual Quick cut and its matched local source take."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from prepare import DURATION, FPS, OUT, TOTAL, stamp

RATE = 24000


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def decode(path):
    data = subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',path,
                                    '-ar',str(RATE),'-ac','1','-f','f32le','-'])
    samples = np.frombuffer(data,dtype='<f4').astype(float)
    require(np.isfinite(samples).all() and np.max(np.abs(samples)) > .005, 'Bad audio')
    return samples


def verify_streams(streams):
    v, = (s for s in streams if s['codec_type']=='video')
    a, = (s for s in streams if s['codec_type']=='audio')
    require((v['width'],v['height'],v['codec_name'],v['avg_frame_rate'],a['codec_name'])
            == (540,960,'h264','24/1','aac'), 'Unexpected review format')
    require(int(v['nb_frames'])==TOTAL, 'Truncated video')
    require(abs(float(v['start_time'])-float(a['start_time'])) < 1/FPS, 'Stream start offset')
    require(all(abs(float(s['duration'])-DURATION)<1/FPS for s in (v,a)), 'Wrong duration')
    return v,a


def check_cue(voice, mix, start, end):
    # Match the treated voice in the AAC decode. Search +/- 150 ms.
    lo = int(max(start+.05,.16)*RATE)
    hi = int(min(end-.05,len(voice)/RATE-.16)*RATE)
    radius = int(.15*RATE)
    ref = voice[lo:hi]
    region = mix[lo-radius:hi+radius]
    require(len(ref)>RATE//3 and len(region)==len(ref)+2*radius, 'Short cue')
    n = 1 << (len(region)+len(ref)-1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(region,n)*np.fft.rfft(ref[::-1],n),n)
    valid = corr[len(ref)-1:len(region)]
    idx = int(np.argmax(valid))
    match = region[idx:idx+len(ref)]
    score = float(np.corrcoef(ref,match)[0,1])
    delay = (idx-radius)/RATE
    require(abs(delay)<1/FPS and score>.65,'Missing or shifted dialogue')
    return dict(offset_ms=round(delay*1000,2),correlation=round(score,3))


def inspect(path):
    probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    v,a = verify_streams(probe['streams'])
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',path,'-map','0:v','-f','null','-'],check=True)
    mix = decode(path)
    voice = decode(OUT/'audio/voice.wav')
    timings = json.loads((OUT/'assets/studio3d/films/washer/timing.json').read_text())
    captions = (OUT/'English.srt').read_text().strip().split('\n\n')
    require(len(captions)==len(timings)==12, 'Missing captions')
    cues=[]
    previous=0
    for i,(item,sub) in enumerate(zip(timings,captions),1):
        start,end = item['t0'],item['t1']
        require(previous<=start<end<=DURATION, 'Invalid caption time')
        require(sub.splitlines()==[str(i),stamp(start)+' --> '+stamp(end),item['text']], 'Wrong caption')
        cues.append(dict(**item,**check_cue(voice,mix,start,end)))
        previous=end
    analysis = subprocess.run(['ffmpeg','-hide_banner','-i',path,'-vn','-af',
        'loudnorm=I=-14:TP=-1:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
    stats, _ = json.JSONDecoder().raw_decode(analysis.stderr[analysis.stderr.rindex('{'):])
    require(abs(float(stats['input_i'])+14)<1 and float(stats['input_tp'])< -1,'Master outside bounds')
    return dict(status='HOLD',publish=False,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                duration=float(v['duration']),frames=TOTAL,fps=FPS,dimensions=[v['width'],v['height']],
                audio=a['codec_name'],LUFS=stats['input_i'],true_peak=stats['input_tp'],cues=cues)


if __name__=='__main__':
    result=inspect(Path(sys.argv[1]))
    (OUT/'review/decoded.json').write_text(json.dumps(result,indent=2))
    print({key:value for key,value in result.items() if key!='cues'})
    print('Speech correlations:',[c['correlation'] for c in result['cues']])
