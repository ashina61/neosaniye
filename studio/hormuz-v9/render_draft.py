"""V8 draft: native CineCode Film-mode picture, existing provisional English voice and original score."""
from pathlib import Path
import json, shutil, subprocess, sys, time, math, random, wave, array
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[2]
P=ROOT/"productions/hormuz-v9"
Q=ROOT/"productions/hormuz"
SRC=ROOT/"studio/hormuz-v9"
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
        [(0.08,"wake","bow wake begins"),(.50,"wake","wake streams aft")],
        [(.08,"tick","first route vessel"),(.30,"tick","route marker passes"),(.55,"tick","next route vessel"),(.80,"tick","vessels continue")],
        [(.15,"barrel","first group of oil units lands"),(.24,"barrel","second group lands"),(.36,"barrel","last group lands"),(.53,"grid","trade mosaic starts"),(.65,"grid","trade rows appear"),(.77,"grid","highlighted share wave"),(.89,"grid","second share wave")],
        [(.10,"wake","LNG carrier advances"),(.58,"wake","water trails behind carrier")],
        [(.12,"record","record cards shift"),(.48,"record","record emphasis"),(.80,"tick","record detail")],
        [(.10,"motor","crane trolley starts"),(.48,"motor","cargo lowers"),(.80,"cargo","cargo reaches terminal position")],
        [(.08,"flow","pipeline beads enter"),(.30,"flow","flow crosses bend"),(.53,"flow","second pulse enters"),(.76,"tick","valve turns")],
        [(.10,"flow","network arcs rotate"),(.42,"flow","network links sweep"),(.76,"resolve","closing globe resolves")]
    ]
    folder=P/"audio/sfx/v8";folder.mkdir(parents=True,exist_ok=True)
    rows=["# V8 picture event audit","Original synthesized editorial cues; no claim of recorded maritime or industrial audio.","","| Time (s) | Picture event | Sound |","|---:|---|---|"]
    layers=[]
    for shot,cues in zip(shots,cue_sets):
        start=shot["start"]/24; end=shot["end"]/24
        for frac,kind,event in cues:
            idx=len(layers)+1
            rel=f"audio/sfx/v8/{idx:02}_{kind}.wav"
            length=event_stem(P/rel,kind,idx)
            at=round(min(end-length-.02,start+(end-start)*frac),3)
            gain=-16 if kind in ("wake","motor") else -12 if kind in ("cargo","barrel","resolve") else -15
            layers.append(dict(file=rel,at=at,bus="sfx",gain_db=gain,pan=round((idx%3-1)*.18,2)))
            rows.append(f"| {at:.3f} | {event} | {rel} |")
    assert len(layers)>=15 and all((P/l["file"]).stat().st_size>1000 for l in layers)
    plan["layers"]=[l for l in plan["layers"] if not l.get("file","").startswith("audio/sfx/v8/")]+layers
    rows+=["",f"events {len(layers)} · sounded {len(layers)} · silent by choice 0"]
    (P/"review/sound-audit.md").write_text("\n".join(rows)+"\n",encoding="utf-8")
    print(f"V8: {len(layers)} distinct event stems added to native mix",flush=True)
    return plan

def main():
    # Reuse V7's measured narration and approved code music, not V7's picture.
    run(sys.executable,ROOT/"studio/prepare_hormuz.py",cwd=ROOT)
    capture("--url","film.html","--audio","audio/film.wav","--params","w=540&h=960",cwd=Q)
    shutil.copytree(Q/"audio",P/"audio",dirs_exist_ok=True)
    for name in ("English.srt","SOURCES.md","LICENSES.csv"):
        shutil.copyfile(Q/name,P/name)
    timing=json.loads((P/"audio/narration-timing.json").read_text())
    bounds=[round(t*24) for t in timing["bounds"]]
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
    labels=[["STRAIT OF HORMUZ"],["IRAN / OMAN","SCHEMATIC MAP"],["15 MILLION BARRELS PER DAY","34% OF GLOBAL CRUDE TRADE"],["QATAR / LNG"],["8 DECEMBER 2026","REPORTED SHIPPING DISRUPTION"],["DELAYS AND TRANSPORT COSTS"],["LIMITED PIPELINE CAPACITY"],["GLOBAL ENERGY MARKETS"]]
    actions=["Tanker advances through moving water","Vessels travel through the schematic passage","Oil units appear, then trade share mosaic rises","LNG carrier advances","Dated records shift into view","Crane transfers cargo","Flow marker traverses pipeline","Globe and connections rotate"]
    locations=["Strait surface","Schematic atlas","Oil volume exhibit","LNG sea lane","Editorial record","Container terminal","Pipeline schematic","Global network"]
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
    (P/"shots.json").write_text(json.dumps(dict(title="Hormuz V9",fps=24,width=720,height=1280,duration_frames=1440,look="cinematic-realistic",shots=shots),indent=2))
    state=(ROOT/"studio/hormuz-film/STATE.md").read_text()
    (P/"STATE.md").write_text("# State: Hormuz V9 (Film mode)\n\n**Purpose:** cinematic\n**Format:** 60 s, 9:16, 720x1280, 24 fps\n**Music:** code (user)\n**Sound identity:** synthetic by choice: original editorial event cues, original score and measured narration from V7.\n**Phase:** draft, not final\n\n"+state)
    # Reuse the working V8 event timing with the revised V9 art direction.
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
    run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",concat,"-c","copy","renders/picture-v9.mp4")
    run(sys.executable,"tools/master_audio.py","audio/mix.wav","renders/Hormuz-V9-draft.mp4","--video","renders/picture-v9.mp4")
    video=P/"renders/Hormuz-V9-draft.mp4"
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)],text=True))
    v=next(s for s in probe["streams"] if s["codec_type"]=="video")
    assert (v["width"],v["height"])==(720,1280)
    assert any(s["codec_type"]=="audio" for s in probe["streams"])
    assert abs(float(probe["format"]["duration"])-60)<.5
    (P/"review/ffprobe.json").write_text(json.dumps(probe,indent=2))
    # A QC failure is a real failure. Artifact upload still preserves the unapproved preview for diagnosis.
    run(sys.executable,"tools/make.py","check","renders/Hormuz-V9-draft.mp4","--film","engine/scene.html")
if __name__=="__main__":main()
