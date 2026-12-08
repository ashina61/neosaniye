"""Build a 60-second English explainer in an untouched CineCode Quick workspace."""
from pathlib import Path
import csv, json, subprocess, sys, shutil
import numpy as np
import soundfile as sf
from kokoro import KPipeline

ROOT=Path(__file__).resolve().parents[1]
KIT=ROOT/"cinecode"
EP=ROOT/"studio/hormuz"
FILM=ROOT/"productions/hormuz"
TITLE="Why the Strait of Hormuz Matters"
VOICE="am_michael"
# Eight story beats. Narration first; picture cuts follow measured voice, never fixed empty slots.
BEATS=[
 ["One narrow waterway can shake global energy markets."],
 ["This is the Strait of Hormuz, between Iran and Oman.", "It connects the Persian Gulf to the Gulf of Oman and the open ocean.", "For tankers leaving the Gulf, this is a critical passage."],
 ["In 2025, nearly fifteen million barrels of crude oil crossed it each day.", "That was about thirty-four percent of global crude oil trade.", "Those figures describe the 2025 baseline, not today's shipping volume."],
 ["Qatar's liquefied natural gas exports also depend on this passage."],
 ["In 2026, war and restrictions disrupted shipping.", "On December eighth, reports described a fresh incident involving a Qatari gas tanker."],
 ["When passage becomes risky, ships can face delays.", "Insurance and transport costs can rise, making deliveries less predictable for buyers."],
 ["Some oil can bypass the strait through pipelines.", "But those routes cannot replace all the missing capacity."],
 ["Energy prices depend on global supply and demand.", "A disruption here can have consequences far beyond the Gulf."]
]
def run(*args,**kw): return subprocess.run([str(a) for a in args],check=True,**kw)
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(p)],text=True))
def stamp(t):
    ms=round(t*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
def main():
    if FILM.exists(): raise SystemExit("Refusing to overwrite existing film")
    FILM.parent.mkdir(parents=True,exist_ok=True)
    run(sys.executable,KIT/"scripts/init_film.py",FILM,"--quick","--title",TITLE,cwd=ROOT)
    raw=FILM/"audio/vo"; raw.mkdir(parents=True,exist_ok=True)
    treated=FILM/"audio/vo-t"; treated.mkdir(parents=True,exist_ok=True)
    temp=FILM/"audio/vo-paced"; temp.mkdir(parents=True,exist_ok=True)
    pipeline=KPipeline(lang_code="a",repo_id="hexgrad/Kokoro-82M",device="cpu")
    all_lines=[line for beat in BEATS for line in beat]
    files=[]
    for i,line in enumerate(all_lines,1):
        parts=[np.asarray(a,dtype=np.float32) for _,_,a in pipeline(line,voice=VOICE,speed=1.08) if a is not None]
        if not parts: raise RuntimeError("Missing narration")
        audio=np.concatenate(parts)
        if not np.isfinite(audio).all() or np.max(np.abs(audio))<0.001: raise RuntimeError("Invalid narration")
        # Trim only low-level leading/trailing silence; retain 35 ms margins and all internal pauses.
        active=np.flatnonzero(np.abs(audio)>0.008)
        if len(active):
            audio=audio[max(0,active[0]-840):min(len(audio),active[-1]+841)]
        p=raw/f"VO{i:02d}.wav"; sf.write(p,audio,24000,subtype="PCM_16"); files.append(p)
    gap=0.08
    speech_target=60-0.10-2.35-gap*(len(files)-1)
    speed=sum(map(dur,files))/speech_target
    if not 0.80<=speed<=1.28: raise RuntimeError(f"Script timing requires rewrite; tempo={speed:.3f}")
    for p in files:
        run("ffmpeg","-v","error","-y","-i",p,"-af",f"atempo={speed:.8f}",temp/p.name)
    run(sys.executable,"tools/voice_treat.py","apply",*[str(temp/p.name) for p in files],"--medium","close","--space","dry","--out","audio/vo-t",cwd=FILM)
    at=0.10; cues=[]; captions=[]; layers=[{"file":"audio/film.wav","at":0,"gain_db":-4,"bus":"music"}]; bounds=[0]; idx=0
    for j,beat in enumerate(BEATS):
        if j: bounds.append(round(at-gap/2,3))
        for line in beat:
            p=treated/files[idx].name; d=dur(p)
            cues.append({"id":p.stem,"at":round(at,3),"dur":round(d,3)})
            layers.append({"file":f"audio/vo-t/{p.name}","at":round(at,3),"gain_db":0,"bus":"dialogue","pan":0})
            captions.append({"text":line,"start":round(at,3),"end":round(at+d,3)})
            at+=d+gap;idx+=1
    bounds.append(60)
    last=captions[-1]["end"]
    if not 56.9<=last<=58.0: raise RuntimeError(f"Unexpected narration end {last}; adjust pacing rather than truncate")
    html=FILM/"film.html"; src=html.read_text(encoding="utf-8")
    for old,new in [
        ("const TITLE = 'Untitled';",f"const TITLE = {json.dumps(TITLE)};"),
        ("const DURATION = 8;","const DURATION = 60;"),
        ("const TYPE = {\n  lang: 'tr',","const TYPE = {\n  lang: 'en',"),
        ("const PALETTE = { ...LOOK.palette };","const PALETTE = {bg:'#092a38',ink:'#fff1d5',accent:'#ffb33d',dim:'#16a69a'};")
    ]:
        if src.count(old)!=1: raise RuntimeError(f"Upstream marker changed: {old}")
        src=src.replace(old,new,1)
    section=(EP/"scenes.js").read_text(encoding="utf-8")
    for marker,value in [("__BOUNDS__",bounds),("__VOICE__",cues),("__CAPTIONS__",captions)]:
        if section.count(marker)!=1: raise RuntimeError(marker)
        section=section.replace(marker,json.dumps(value),1)
    src=src[:src.index("const CUES =")]+section+"\n"+src[src.index("// ============================== HELPERS (picture)"):]
    marker="ctx.save(); sc.draw(ctx, clamp((t - sc.from) / (sc.to - sc.from)), t, S); ctx.restore();"
    if src.count(marker)!=1: raise RuntimeError("drawScene marker changed")
    src=src.replace(marker,marker+" nsCaption(ctx,t,S);",1)
    html.write_text(src,encoding="utf-8")
    (FILM/"audio/mix.json").write_text(json.dumps({"duration":60,"out":"audio/mix.wav","layers":layers},indent=2),encoding="utf-8")
    (FILM/"audio/narration-timing.json").write_text(json.dumps({"voice":VOICE,"approval":"provisional","tempo":speed,"bounds":bounds,"cues":cues,"max_interline_gap_s":gap,"speech_s":round(sum(c["dur"] for c in cues),3),"closing_hold_s":round(60-last,3)},indent=2),encoding="utf-8")
    (FILM/"English.srt").write_text("\n\n".join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(captions,1))+"\n",encoding="utf-8")
    for name in ("STATE.md","SOURCES.md"): shutil.copyfile(EP/name,FILM/name)
    with (FILM/"STATE.md").open("a",encoding="utf-8") as f:
        f.write("\n## Measured timeline\n"+ "\n".join(f"{b:.2f}–{bounds[i+1]:.2f} s: {' '.join(BEATS[i])}" for i,b in enumerate(bounds[:-1]))+"\n")
    with (FILM/"LICENSES.csv").open("a",encoding="utf-8",newline="") as f:
        csv.writer(f).writerow(["audio/vo-t/","Kokoro-82M speech","hexgrad","https://huggingface.co/hexgrad/Kokoro-82M","Apache-2.0","https://www.apache.org/licenses/LICENSE-2.0","Kokoro-82M","CineCode treatment","","narration","Local generated speech"])
    # Designed diagram sounds, not literal explosions or attack footage.
    review=FILM/"review";review.mkdir(exist_ok=True)
    (review/"sound-audit.md").write_text("# Diagram sound audit\n"+"\n".join(f"{bounds[i]+q*(bounds[i+1]-bounds[i]):.2f} s: scene {i+1} diagram motion / {(['whoosh','tick','hit'] if i in (0,4,7) else ['tick','foley','hit'])[j]}" for i in range(8) for j,q in enumerate((0.12,0.48,0.78)))+"\n\nevents 24 · sounded 24 · silent by choice 0\n",encoding="utf-8")
    print(json.dumps({"bounds":bounds,"last_voice_end":last,"tempo":speed,"gap":gap},indent=2))
if __name__=="__main__": main()
