"""V8 draft: native CineCode Film-mode picture, existing provisional English voice and original score."""
from pathlib import Path
import json, shutil, subprocess, sys, time, math, random, wave, array
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[2]
P=ROOT/"productions/waterloo"
Q=ROOT/"productions/hormuz"
SRC=ROOT/"studio/waterloo"
FLAGS="--use-angle=swiftshader --enable-unsafe-swiftshader"
def run(*args,cwd=P):
    subprocess.run([str(a) for a in args],cwd=cwd,check=True)
def capture(*args,cwd=P):
    for attempt in range(3):
        try:
            run("node","tools/capture.mjs",*args,"--flags",FLAGS,cwd=cwd)
            return
        except subprocess.CalledProcessError:
            if attempt==2: raise
            time.sleep(5*(attempt+1))

# Original, deterministic editorial sound design. Separate stems on the native mix's sfx bus.
def event_stem(path,kind,variant):
    rate=48000
    durations={"wake":.65,"tick":.17,"barrel":.28,"grid":.23,"record":.32,"motor":.7,"cargo":.42,"flow":.32,"resolve":.65}
    dur=durations[kind]
    rng=random.Random(8461+variant)
    base={"wake":145,"tick":640,"barrel":180,"grid":410,"record":290,"motor":110,"cargo":95,"flow":370,"resolve":240}[kind]
    freq=base*(1+(.04*(variant%5-2)))
    data=array.array("h")
    low=0.0
    for n in range(round(rate*dur)):
        t=n/rate
        attack=min(1,t/.006)
        tail=min(1,max(0,(dur-t)/.035))
        noise=rng.uniform(-1,1)
        low=.89*low+.11*noise
        phase=2*math.pi*freq*(t+(.18 if kind in ("flow","grid") else -.20)*t*t/dur)
        tone=math.sin(phase)+.22*math.sin(phase*2.01)
        decay=math.exp(-t/(dur*.27))
        if kind in ("wake","record"):
            y=(.65*low+.14*noise+.12*tone)*math.exp(-t/(dur*.54))
        elif kind=="motor":
            y=(.33*tone+.32*low)*math.exp(-t/(dur*.65))
        elif kind in ("cargo","barrel"):
            y=(.48*tone+.38*low+.1*noise)*decay
        elif kind=="resolve":
            y=(.40*tone+.18*math.sin(phase*1.5))*math.exp(-t/(dur*.45))
        else:
            y=(.48*tone+.08*noise)*decay
        data.append(round(32767*max(-.9,min(.9,y*attack*tail))))
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(data.tobytes())
    return dur

def add_event_audio(plan,shots):
    # Fractions are relative to the actual measured shot lengths, not fixed 60s guesses.
    # S03 entry waves and S07 moving beads use the same normalized timing as draft_world.mjs.
    cue_sets=[
        [(.1,"cargo","miniature columns advance"),(.55,"flow","standards wave")],
        [(.10,"tick","departure marker"),(.43,"flow","route progresses"),(.76,"tick","return marker")],
        [(.10,"record","France card enters"),(.44,"record","coalition card enters"),(.78,"tick","Prussian card enters")],
        [(.10,"cargo","formations move"),(.45,"barrel","front rank advances"),(.77,"tick","standard shifts")],
        [(.10,"wake","defensive line moves"),(.47,"cargo","formations settle"),(.8,"flow","standard moves")],
        [(.10,"cargo","Prussian formations arrive"),(.45,"flow","coalition converges"),(.80,"tick","line closes")],
        [(.12,"record","abdication card shifts"),(.48,"barrel","crown tilts"),(.80,"resolve","crown settles")],
        [(.10,"flow","globe rotates"),(.45,"flow","connections turn"),(.76,"resolve","closing image resolves")]
    ]
    folder=P/"audio/sfx/waterloo";folder.mkdir(parents=True,exist_ok=True)
    rows=["# Waterloo picture event audit","Original synthesized editorial cues, not historical recordings.","","| Time (s) | Picture event | Sound |","|---:|---|---|"]
    layers=[]
    for shot,cues in zip(shots,cue_sets):
        start=shot["start"]/24; end=shot["end"]/24
        for frac,kind,event in cues:
            idx=len(layers)+1
            rel=f"audio/sfx/waterloo/{idx:02}_{kind}.wav"
            length=event_stem(P/rel,kind,idx)
            at=round(min(end-length-.02,start+(end-start)*frac),3)
            gain=-16 if kind in ("wake","motor") else -12 if kind in ("cargo","barrel","resolve") else -15
            layers.append(dict(file=rel,at=at,bus="sfx",gain_db=gain,pan=round((idx%3-1)*.18,2)))
            rows.append(f"| {at:.3f} | {event} | {rel} |")
    assert len(layers)>=15 and all((P/l["file"]).stat().st_size>1000 for l in layers)
    plan["layers"]=[l for l in plan["layers"] if not l.get("file","").startswith("audio/sfx/waterloo/")]+layers
    rows+=["",f"events {len(layers)} · sounded {len(layers)} · silent by choice 0"]
    (P/"review/sound-audit.md").write_text("\n".join(rows)+"\n",encoding="utf-8")
    print(f"Waterloo: {len(layers)} distinct event stems added to native mix",flush=True)
    return plan


# Original English narration, measured with the same free local Kokoro voice as the previous series.
import numpy as np
import soundfile as sf
from kokoro import KPipeline
BEATS=[
 ["Napoleon returned to power, only to lose everything at Waterloo."],
 ["In eighteen fifteen, he escaped exile on Elba.", "He returned to France and reclaimed the throne."],
 ["Europe's allies refused to accept his return.", "Wellington led a multinational army, while Blücher commanded the Prussians."],
 ["On June eighteenth, the armies met near Waterloo, in present day Belgium."],
 ["Wellington's forces held their ground.", "Napoleon could not break the allied defense."],
 ["Then Prussian reinforcements arrived.", "Together, the allied armies defeated the French, ending Napoleon's final campaign."],
 ["Four days later, Napoleon abdicated.", "He was eventually sent into exile on Saint Helena."],
 ["Waterloo ended the Napoleonic Wars.", "Europe entered a new political era, and one emperor's extraordinary return was over."]
]
def duration(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(p)],text=True))
def stamp(t):
    ms=round(t*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); sec,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"
def make_score():
    # Original historical underscore: minor triads, low pulse, slow evolving strings.
    sr=24000; t=np.arange(sr*60,dtype=np.float64)/sr
    audio=np.zeros(len(t))
    for n,chord in enumerate([(110,130.81,164.81),(87.31,110,130.81),(98,123.47,146.83),(110,130.81,164.81)]*3):
        start=n*5; ix=(t>=start)&(t<start+5); x=t[ix]-start
        env=np.minimum(1,x/.65)*np.minimum(1,(5-x)/.8)
        for hz in chord:
            audio[ix]+=.025*env*(np.sin(2*np.pi*hz*x)+.2*np.sin(2*np.pi*(hz*2+.4)*x))
    for at in np.arange(0,58,.83):
        ix=(t>=at)&(t<at+.4);x=t[ix]-at
        audio[ix]+=.026*np.minimum(1,x/.012)*np.exp(-x*13)*np.sin(2*np.pi*(62*x-22*x*x))
    audio*=np.minimum(1,(60-t)/2)
    sf.write(P/"audio/score.wav",audio,sr,subtype="PCM_16")
def prepare_voice():
    raw=P/"audio/vo";raw.mkdir(parents=True,exist_ok=True)
    paced=P/"audio/vo-paced";paced.mkdir(parents=True,exist_ok=True)
    treated=P/"audio/vo-t";treated.mkdir(parents=True,exist_ok=True)
    pipe=KPipeline(lang_code="a",repo_id="hexgrad/Kokoro-82M",device="cpu")
    lines=[x for beat in BEATS for x in beat];files=[]
    for i,line in enumerate(lines,1):
        parts=[np.asarray(a,dtype=np.float32) for _,_,a in pipe(line,voice="am_michael",speed=1.0) if a is not None]
        if not parts:raise RuntimeError("Missing narration")
        a=np.concatenate(parts);active=np.flatnonzero(np.abs(a)>.008)
        if len(active):a=a[max(0,active[0]-840):min(len(a),active[-1]+841)]
        p=raw/f"VO{i:02d}.wav";sf.write(p,a,24000,subtype="PCM_16");files.append(p)
    gap=.09;tempo=sum(map(duration,files))/(60-.1-2.4-gap*(len(files)-1))
    if not .60<=tempo<=1.45:raise RuntimeError(f"Unexpected narration tempo {tempo}")
    for f in files:run("ffmpeg","-v","error","-y","-i",f,"-af",f"atempo={tempo:.8f}",paced/f.name)
    run(sys.executable,"tools/voice_treat.py","apply",*[str(paced/f.name) for f in files],"--medium","close","--space","dry","--out","audio/vo-t")
    make_score()
    at=.1;idx=0;bounds=[0];subs=[];layers=[dict(file="audio/score.wav",at=0,gain_db=-10,bus="music")]
    for j,beat in enumerate(BEATS):
        if j:bounds.append(round(at-gap/2,3))
        for line in beat:
            p=treated/files[idx].name;end=at+duration(p)
            layers.append(dict(file=f"audio/vo-t/{p.name}",at=round(at,3),gain_db=0,bus="dialogue",pan=0))
            subs.append(f"{idx+1}\n{stamp(at)} --> {stamp(end)}\n{line}");at=end+gap;idx+=1
    assert 56.8<=at-gap<=58.5,at
    bounds.append(60)
    (P/"English.srt").write_text("\n\n".join(subs)+"\n")
    (P/"SCRIPT.md").write_text("# Waterloo 1815\n\n"+"\n\n".join(" ".join(b) for b in BEATS))
    (P/"audio/mix.json").write_text(json.dumps(dict(duration=60,out="audio/mix.wav",layers=layers),indent=2))
    (P/"audio/narration-timing.json").write_text(json.dumps(dict(bounds=bounds,tempo=tempo,voice="am_michael"),indent=2))
    (P/"SOURCES.md").write_text("# Historical sources\n\n- https://www.nam.ac.uk/explore/battle-waterloo\n- https://royalarmouries.org/objects-and-stories/stories/waterloo-1815\n- https://www.napoleon.org/en/history-of-the-two-empires/timelines/blucher-and-the-prussians-at-waterloo/\n\nAll visuals are original schematic historical reconstructions, not archive footage or precise troop maps.\n")
    return bounds
def main():
    bounds=[round(t*24) for t in prepare_voice()]
    assert bounds[0]==0 and bounds[-1]==1440 and len(bounds)==9
    # Build the actual Film mode scene, leaving CineCode's engine contract intact.
    page=P/"engine/scene.html"
    src=(ROOT/"cinecode/starter/scene.html").read_text()
    src=src.replace("https://cdn.jsdelivr.net/npm/three@0.186.1/", "./vendor/three/").replace("https://cdn.jsdelivr.net/npm/postprocessing@6.39.5/", "./vendor/postprocessing/")
    start=src.index("// ---------------------------------------------------------------- world")
    end=src.index("// The film's type by role",start)
    src=src[:start]+(SRC/"world.mjs").read_text()+"\n"+src[end:]
    src=src.replace("DURATION = 4", "DURATION = Number(q.get('duration') || 4)")
    src=src.replace("lang: 'tr', roles:", "lang: 'en', roles:",1)
    a=src.index("const OVERLAY = ["); b=src.index("];",a)+2
    src=src[:a]+"""const OVERLAY=JSON.parse(q.get('overlay')||'[]');"""+src[b:]
    page.write_text(src)
    # Label content is historical / schematic, not live footage.
    labels=[["WATERLOO 1815"],["RETURN FROM ELBA","SCHEMATIC MAP"],["THE SEVENTH COALITION"],["18 JUNE 1815"],["WELLINGTON HOLDS"],["PRUSSIAN REINFORCEMENTS"],["NAPOLEON ABDICATES"],["THE END OF AN ERA"]]
    actions=["Miniature columns and flags move","Return marker travels across schematic map","Coalition cards shift into view","Miniature formations advance","Defensive formation and flag move","Reinforcement miniatures approach","Abdication card and crown shift","Globe and rings rotate"]
    locations=["Opening field","Schematic Elba map","Coalition cards","Waterloo field","Defensive field","Reinforcement field","Abdication exhibit","European legacy"]
    shots=[]; overlays=[]
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        d=(b-a)/24;items=[]
        for j,label in enumerate(labels[i]):
            t0=0 if len(labels[i])==1 else j*d/2
            t1=d if len(labels[i])==1 else (j+1)*d/2
            if t1-t0 < .6+.25*len(label.split()):continue
            # Native CineCode overlay: clear headline hierarchy and prominent statistics.
            stats={"15 MILLION BARRELS PER DAY":("15 MILLION","BARRELS PER DAY"),
                   "34% OF GLOBAL CRUDE TRADE":("34%","OF GLOBAL CRUDE TRADE")}
            if label in stats:
                number,unit=stats[label]
                items.append(dict(t=[t0,t1],text=number,y=.125,size=.116,color="#ffce81",weight="800"))
                items.append(dict(t=[t0,t1],text=unit,y=.186,size=.049,color="#fff1d5"))
            else:
                items.append(dict(t=[t0,t1],text=label,y=.14,size=min(.071,1.36/max(1,len(label))),color="#fff1d5",weight="700"))
        overlays.append(items)
        shots.append(dict(id=f"S{i+1:02}",start=a,end=b,location=locations[i],description=actions[i],action=actions[i],reads=[dict(t=[0,d],read=actions[i])],camera=dict(size=["MS","WS","MS","CU","WS","MS","WS","CU"][i],lens_mm=35,move=dict(type="orbit",line=f"orbit, {d:.3f} s, slow inertia, toward subject",moving_at_start=True)),action_from_frame_1=True,text_on_screen=items))
    (P/"shots.json").write_text(json.dumps(dict(title="Waterloo 1815",fps=24,width=720,height=1280,duration_frames=1440,look="cinematic-realistic",shots=shots),indent=2))
    state="**Director card:** historical miniature documentary; stylized scenes, no archival footage, original code score, no publication approval."
    (P/"STATE.md").write_text("# State: Waterloo 1815 (Film mode)\n\n**Purpose:** cinematic\n**Format:** 60 s, 9:16, 720x1280, 24 fps\n**Music:** code (user)\n**Sound identity:** synthetic by choice: original editorial event cues, original historical score and newly measured English narration.\n**Phase:** draft, not final\n\n"+state)
    # Build new event timing from the historical scenes.
    run(sys.executable,"tools/validate_shots.py","shots.json")
    (P/"review/stills").mkdir(exist_ok=True)
    (P/"renders/shots").mkdir(exist_ok=True)
    params=[]
    for i,s in enumerate(shots):
        n=s["end"]-s["start"]
        param=urlencode(dict(look="cinematic-realistic",w=720,h=1280,shot=i+1,duration=n/24,overlay=json.dumps(overlays[i],separators=(",",":"))))
        params.append(param)
        frame=n//2
        out=P/"review"/f"proof-{s['id']}"
        capture("--url","engine/scene.html","--out",out,"--start",frame,"--end",frame,"--workers",1,"--params",param)
        png=list(out.glob("*.png"));assert len(png)==1,png
        shutil.copyfile(png[0],P/"review/stills"/f"{s['id']}.png")
    # Native animatic and native audio mixer.
    plan=add_event_audio(json.loads((P/"audio/mix.json").read_text()),shots)
    (P/"audio/mix.json").write_text(json.dumps(plan,indent=2))
    dialogue=dict(plan,out="audio/temp_vo.wav",layers=[x for x in plan["layers"] if x.get("bus")=="dialogue"])
    (P/"audio/temp_vo.json").write_text(json.dumps(dialogue))
    run(sys.executable,"tools/mix.py","audio/temp_vo.json")
    run(sys.executable,"tools/animatic.py","shots.json","--out","renders/animatic-v1.mp4","--stills","review/stills","--vo","audio/temp_vo.wav")
    run(sys.executable,"tools/mix.py","audio/mix.json")
    for s,param in zip(shots,params):
        n=s["end"]-s["start"]
        capture("--url","engine/scene.html","--video",f"renders/shots/{s['id']}.mp4","--start",0,"--end",n-1,"--workers",2,"--crf",18,"--params",param)
    concat=P/"renders/shots/concat.txt"
    concat.write_text("".join(f"file '{s['id']}.mp4'\n" for s in shots))
    run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",concat,"-c","copy","renders/picture-waterloo.mp4")
    run(sys.executable,"tools/master_audio.py","audio/mix.wav","renders/Waterloo-draft.mp4","--video","renders/picture-waterloo.mp4")
    video=P/"renders/Waterloo-draft.mp4"
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)],text=True))
    v=next(s for s in probe["streams"] if s["codec_type"]=="video")
    assert (v["width"],v["height"])==(720,1280)
    assert any(s["codec_type"]=="audio" for s in probe["streams"])
    assert abs(float(probe["format"]["duration"])-60)<.5
    (P/"review/ffprobe.json").write_text(json.dumps(probe,indent=2))
    # A QC failure is a real failure. Artifact upload still preserves the unapproved preview for diagnosis.
    run(sys.executable,"tools/make.py","check","renders/Waterloo-draft.mp4","--film","engine/scene.html")
if __name__=="__main__":main()
