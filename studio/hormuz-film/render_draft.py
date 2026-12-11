"""V8 draft: native CineCode Film-mode picture, existing provisional English voice and original score."""
from pathlib import Path
import json, shutil, subprocess, sys, time
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[2]
P=ROOT/"productions/hormuz-v8"
Q=ROOT/"productions/hormuz"
SRC=ROOT/"studio/hormuz-film"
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
    src=src[:start]+(SRC/"draft_world.mjs").read_text()+"\n"+src[end:]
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
            items.append(dict(t=[t0,t1],text=label,y=.18,size=.041 if len(label)>23 else .057,color="#fff1d5"))
        overlays.append(items)
        shots.append(dict(id=f"S{i+1:02}",start=a,end=b,location=locations[i],description=actions[i],action=actions[i],reads=[dict(t=[0,d],read=actions[i])],camera=dict(size=["MS","WS","MS","CU","WS","MS","WS","CU"][i],lens_mm=35,move=dict(type="orbit",line=f"orbit, {d:.3f} s, slow inertia, toward subject",moving_at_start=True)),action_from_frame_1=True,text_on_screen=items))
    (P/"shots.json").write_text(json.dumps(dict(title="Hormuz V8",fps=24,width=1080,height=1920,duration_frames=1440,look="cinematic-realistic",shots=shots),indent=2))
    state=(SRC/"STATE.md").read_text()
    (P/"STATE.md").write_text("# State: Hormuz V8 (Film mode)\n\n**Purpose:** cinematic\n**Format:** 60 s, 9:16, 1080x1920, 24 fps\n**Music:** code (user)\n**Sound identity:** synthetic by choice, provisional original score and measured narration from V7.\n**Phase:** draft, not final\n\n"+state)
    # Existing code score contains diagram effects, reused provisionally. Not a newly audited final mix.
    shutil.copyfile(Q/"review/sound-audit.md",P/"review/sound-audit.md")
    run(sys.executable,"tools/validate_shots.py","shots.json")
    (P/"review/stills").mkdir(exist_ok=True)
    (P/"renders/shots").mkdir(exist_ok=True)
    params=[]
    for i,s in enumerate(shots):
        n=s["end"]-s["start"]
        param=urlencode(dict(look="cinematic-realistic",w=540,h=960,shot=i+1,duration=n/24,overlay=json.dumps(overlays[i],separators=(",",":"))))
        params.append(param)
        frame=n//2
        out=P/"review"/f"proof-{s['id']}"
        capture("--url","engine/scene.html","--out",out,"--start",frame,"--end",frame,"--workers",1,"--params",param)
        png=list(out.glob("*.png"));assert len(png)==1,png
        shutil.copyfile(png[0],P/"review/stills"/f"{s['id']}.png")
    # Native animatic and native audio mixer.
    plan=json.loads((P/"audio/mix.json").read_text())
    dialogue=dict(plan,out="audio/temp_vo.wav",layers=[x for x in plan["layers"] if x.get("bus")=="dialogue"])
    (P/"audio/temp_vo.json").write_text(json.dumps(dialogue))
    run(sys.executable,"tools/mix.py","audio/temp_vo.json")
    run(sys.executable,"tools/animatic.py","shots.json","--out","renders/animatic-v1.mp4","--stills","review/stills","--vo","audio/temp_vo.wav")
    run(sys.executable,"tools/mix.py","audio/mix.json")
    for s,param in zip(shots,params):
        n=s["end"]-s["start"]
        capture("--url","engine/scene.html","--video",f"renders/shots/{s['id']}.mp4","--start",0,"--end",n-1,"--workers",2,"--crf",20,"--params",param)
    concat=P/"renders/shots/concat.txt"
    concat.write_text("".join(f"file '{s['id']}.mp4'\n" for s in shots))
    run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",concat,"-c","copy","renders/picture-v8.mp4")
    run(sys.executable,"tools/master_audio.py","audio/mix.wav","renders/Hormuz-V8-draft.mp4","--video","renders/picture-v8.mp4")
    video=P/"renders/Hormuz-V8-draft.mp4"
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)],text=True))
    v=next(s for s in probe["streams"] if s["codec_type"]=="video")
    assert (v["width"],v["height"])==(540,960)
    assert any(s["codec_type"]=="audio" for s in probe["streams"])
    assert abs(float(probe["format"]["duration"])-60)<.5
    (P/"review/ffprobe.json").write_text(json.dumps(probe,indent=2))
    # A QC failure is a real failure. Artifact upload still preserves the unapproved preview for diagnosis.
    run(sys.executable,"tools/make.py","check","renders/Hormuz-V8-draft.mp4","--film","engine/scene.html")
if __name__=="__main__":main()
