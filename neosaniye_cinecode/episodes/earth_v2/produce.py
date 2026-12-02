#!/usr/bin/env python3
"""Render a complete native CineCode episode; never publish or mark a held cut final."""
import argparse, json, math, os, runpy, shutil, subprocess, sys
from pathlib import Path
from review import init, setup_visual, run
from sound_assets import prepare_effects

# world, seconds, voice, on-screen copy, subject action, camera
SHOTS=[
 (1,4,"Earth spins at astonishing speed.","EARTH IN MOTION","The textured Earth and equatorial markers rotate.","orbit"),
 (4,7,"At the equator, roughly sixteen hundred seventy kilometers hourly.","1,670 KM/H AT THE EQUATOR","A turntable brakes and a loose ball travels onward.","orbit"),
 (2,10,"Imagine the ground suddenly stopping. Loose objects keep moving.","THE GROUND STOPS","Cars and lightweight debris continue across the stationary street.","dolly in"),
 (5,6,"Air keeps its momentum, producing extraordinarily powerful winds.","AIR KEEPS MOVING","Clouds and air tracers sweep across stationary hills.","dolly in"),
 (3,9,"Ocean water would continue moving, threatening coastal communities.","OCEANS KEEP MOVING","An illustrative wave front advances toward the coast.","orbit"),
 (6,9,"Momentum remains. This is a thought experiment.","MOMENTUM REMAINS","Momentum arrows circulate around a fixed Earth.","orbit"),
]
FLAGS=["--flags","--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader"]
FPS=24

def measure(path):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],text=True).strip())

def stamp(t):
    ms=round(t*1000);return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

def script(size):
    w,h=size
    start=0; shots=[]
    for i,(world,d,vo,title,action,move) in enumerate(SHOTS):
        shots.append(dict(id=f"S{i+1:02}",start=start,end=start+d*FPS,location=f"World {world}",description=action,action=action,reads=[dict(t=[0,d],read=title)],camera=dict(size=["WS","CU","MS","WS","EWS","WS"][i],angle=["oblique","high","eye","high","high","oblique"][i],lens_mm=[35,50,28,35,28,50][i],move=dict(type=move,line=f"{move}, {d} s, slow ease-in-out, toward subject",moving_at_start=True)),action_from_frame_1=True,vo=[ " ".join(vo.split()[:8]), " ".join(vo.split()[8:]) ] if len(vo.split())>8 else vo,text_on_screen=[dict(text=title,t=[0,d])],sound="Neural narration and timed CC0 accents",transition="cut",status="planned"))
        start+=d*FPS
    Path("shots.json").write_text(json.dumps(dict(title="When Earth Stops Spinning",fps=FPS,width=w,height=h,duration_frames=start,seed=7,look="cinematic-realistic",shots=shots),indent=2))
    Path("SCRIPT.md").write_text("# Narration\n\n"+"\n\n".join(s[2] for s in SHOTS)+"\n")
    Path("STATE.md").write_text(f"# State: When Earth Stops Spinning\n- **Phase:** full draft, review pending\n- **Format:** 45 s, 9:16, {w}x{h}, 24 fps\n- **Purpose:** cinematic science explanation\n- **Medium:** stylized 3D documentary, not a physical simulation\n- **Look:** native cinematic-realistic\n- **Voice:** Kokoro am_michael, clean/dry native treatment; selected by production default\n- **Music:** none\n- **Approved gates:** none; final review pending\n")
    Path("ROADMAP.md").write_text("# Production roadmap\nSix separate scene sets, 45 seconds. Full-resolution draft, no automatic release.\n")
    Path("INTERVIEW.md").write_text("# Brief\nVertical English science film, no paid API; distinct environments and neural narration.\n")
    Path("research/facts.md").write_text("# Scientific framing\nEquatorial surface speed approximately 1670 km/h (NASA Earth Fact Sheet, https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html). Inertia: atmosphere, ocean and unsecured objects initially retain their motion if the solid Earth instantaneously stops. This is an impossible idealized thought experiment, not a simulation or prediction of local wave heights or winds.\n")
    run(sys.executable,"tools/validate_shots.py","shots.json")
    qc=runpy.run_path(str(Path("tools/make.py").resolve()))
    bounds=[0]
    for _,d,*_ in SHOTS: bounds.append(bounds[-1]+d)
    if bounds[-1]!=45:raise RuntimeError("Timeline must be 45 seconds")
    issue=qc["rhythm_line"](bounds,Path("STATE.md").read_text())
    if issue:raise RuntimeError(f"Timeline preflight: {issue}")
    print("Native rhythm preflight: PASS",flush=True)

def narration():
    import numpy as np
    import soundfile as sf
    import torch
    from kokoro import KPipeline
    torch.set_num_threads(2)
    pipeline=KPipeline(lang_code="a")
    raw=Path("audio/vo-raw");raw.mkdir(exist_ok=True)
    treated=Path("audio/vo-treated");treated.mkdir(exist_ok=True)
    layers=[];caps=[];offset=0.
    for i,(_,d,words,_,_,_) in enumerate(SHOTS):
        f=raw/f"VO{i+1}.wav"
        for speed in (.98,1.05,1.12):
            parts=[a.detach().cpu().numpy() if hasattr(a,"detach") else np.asarray(a) for _,_,a in pipeline(words,voice="am_michael",speed=speed)]
            if not parts:raise RuntimeError("Empty neural voice")
            sf.write(f,np.concatenate(parts),24000)
            if measure(f)<d-.6:break
        run(sys.executable,"tools/voice_treat.py","apply",f,"--medium","clean","--space","dry","--out",treated)
        f=treated/f.name;dur=measure(f)
        if dur>d-.4:raise RuntimeError(f"Narration exceeds shot {i+1}: {dur}")
        layers.append(dict(file=str(f),at=offset+.2,bus="dialogue",gain_db=0))
        caps.append((offset+.2,offset+.2+dur,words))
        offset+=d
    qc=runpy.run_path(str(Path("tools/make.py").resolve()))
    issue=qc["ending_line"]([(a,b) for a,b,_ in caps],45)
    if issue:raise RuntimeError(f"Ending preflight: {issue}")
    if 45-caps[-1][1]<2.3:raise RuntimeError("Reserve at least 2.3 seconds after final narration")
    print(f"Native ending preflight: PASS ({45-caps[-1][1]:.2f}s hold)",flush=True)
    Path("captions.srt").write_text("\n\n".join(f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{c}" for i,(a,b,c) in enumerate(caps))+"\n")
    return layers

def sound(layers):
    selected=prepare_effects()
    qc=runpy.run_path(str(Path("tools/make.py").resolve()))
    audit=[];at=0
    for i,(_,d,_,_,action,_) in enumerate(SHOTS):
        for j,(rel,event) in enumerate([(0,action),(d*.4,"Mid-shot action accent")]):
            sid,name=selected[i*2+j]
            lead=qc["lead_silence"](Path(name))
            end=min(measure(name),lead+1.5,d-rel+lead)
            if end<=lead:raise RuntimeError(f"Silent effect: {name}")
            layers.append(dict(file=name,at=at+rel,bus="sfx",gain_db=-15 if j else -12,trim=[lead,end],fade_out=min(.12,(end-lead)/4)))
            audit.append(f"{at+rel:.2f}s | {event} | {sid}, CC0; onset trim {lead:.3f}s")
        at+=d
    Path("review/sound-audit.md").write_text("\n".join(audit)+"\nevents 12 · sounded 12 · silent by choice 0\n")
    plan=dict(duration=45,out="audio/mix-v1.wav",shots="shots.json",layers=layers)
    Path("audio/mix.json").write_text(json.dumps(plan,indent=2))
    issue=qc["sound_sync_line"](plan)
    if issue:raise RuntimeError(issue)
    run(sys.executable,"tools/mix.py","audio/mix.json")

def picture(w,h):
    from urllib.parse import urlencode
    p=Path("engine/scene.html");s=p.read_text()
    marker="const OVERLAY = ["
    start=s.index(marker);end=s.index("];",start)+2
    s=s[:start]+"""const OVERLAY = [{t:[0.15,DURATION],text:q.get('title')||'',y:0.72,size:0.045}];"""+s[end:]
    p.write_text(s)
    Path("review/stills").mkdir(exist_ok=True)
    for i,(world,d,_,title,_,_) in enumerate(SHOTS,1):
        params=urlencode(dict(look="cinematic-realistic",w=w,h=h,shot=world,duration=d,samples=1,title=title))
        sid=f"S{i:02}"
        run("node","tools/capture.mjs","--url","engine/scene.html","--out",f"review/{sid}","--frames",str(d*12),"--params",params,*FLAGS)
        shutil.copy2(next(Path(f"review/{sid}").glob("*.png")),f"review/stills/{sid}.png")
    run(sys.executable,"tools/animatic.py","shots.json","--out","renders/animatic-v2.mp4","--stills","review/stills","--vo","audio/mix-v1.wav")
    for i,(world,d,_,title,_,_) in enumerate(SHOTS,1):
        params=urlencode(dict(look="cinematic-realistic",w=w,h=h,shot=world,duration=d,samples=1,title=title))
        sid=f"S{i:02}"
        run("node","tools/capture.mjs","--url","engine/scene.html","--video",f"renders/{sid}.mp4","--params",params,"--workers","2","--format","jpeg","--quality","0.94",*FLAGS)
        if abs(measure(f"renders/{sid}.mp4")-d)>.05:raise RuntimeError(f"Wrong shot duration {sid}")
    Path("renders/concat.txt").write_text("".join(f"file 'S{i:02}.mp4'\n" for i in range(1,7)))
    run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","renders/concat.txt","-c","copy","renders/picture.mp4")

def main():
    ap=argparse.ArgumentParser();ap.add_argument("directory",type=Path);ap.add_argument("--size",choices=["1080x1920","540x960"],default="1080x1920")
    a=ap.parse_args();dest=a.directory.resolve();w,h=map(int,a.size.split("x"))
    if dest.exists():raise SystemExit("Use a new directory")
    init(dest);setup_visual(dest);os.chdir(dest)
    script((w,h));sound(narration());picture(w,h)
    run(sys.executable,"tools/master_audio.py","audio/mix-v1.wav","renders/draft-v2.mp4","--video","renders/picture.mp4","--limit")
    if abs(measure("renders/draft-v2.mp4")-45)>.1:raise RuntimeError("Wrong final duration")
    run(sys.executable,"tools/make.py","check","renders/draft-v2.mp4")
    print("Complete native full draft passed automatic checks; human review pending.")
if __name__=="__main__":main()
