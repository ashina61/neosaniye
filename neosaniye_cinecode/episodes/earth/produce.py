#!/usr/bin/env python3
"""Build a native Film Mode draft using the original CineCode tools."""
import json, math, random, shutil, subprocess, sys, wave, struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
NATIVE = HERE.parents[1] / "native.py"
DURATIONS = [5,8,6,9,7,10]
WORDS = [
"What if Earth suddenly stopped spinning?",
"At the equator, Earth travels at 1,670 kilometers hourly.",
"Imagine the solid ground stopping in an instant.",
"The atmosphere would keep moving, driven by its inertia.",
"Ocean water would also surge across the surface.",
"Stopping the ground cannot erase momentum. This is hypothetical."
]
TITLES = ["WHAT IF EARTH STOPPED?", "1,670 KM/H", "THE GROUND STOPS", "AIR KEEPS MOVING", "OCEANS KEEP MOVING", "INERTIA DOES NOT STOP"]
ACTIONS = ["Globe rotates toward a flash", "Equator lights up while globe turns", "Ground rotation halts and air streams continue", "Atmospheric streams sweep the surface", "Ocean wave bands surge across water", "Globe recedes into darkness"]
SIZES = ["WS","MS","CU","ECU","CU","EWS"]
LENSES = [35,50,55,70,65,24]

def run(*a, **kw):
    subprocess.run([str(x) for x in a], check=True, **kw)

def wav(path, duration, kind):
    rng = random.Random(8)
    rate = 24000
    with wave.open(str(path), "wb") as f:
        f.setparams((1,2,rate,0,"NONE","not compressed"))
        buf = bytearray()
        smooth = 0.
        for i in range(round(duration*rate)):
            t = i/rate
            smooth = .94*smooth + .06*rng.uniform(-1,1)
            if kind == "bed":
                amp = (.55+.45*math.sin(t*.13))*min(1,t/.6,(duration-t)/.6)
                v = amp*(.12*math.sin(2*math.pi*55*t)+.055*math.sin(2*math.pi*82.4*t)+.2*smooth)
            else:
                env = min(1,t/.06)*math.exp(-3*t)
                v = env*(.35*smooth+.2*math.sin(2*math.pi*(90*t-14*t*t)))
            buf.extend(struct.pack("<h",int(max(-1,min(1,v))*32767)))
        f.writeframes(buf)

def prepare_effects():
    """Preflight actual CC0 media before any full-frame render."""
    import os, tempfile, zipfile, io, urllib.request, importlib.util
    from argparse import Namespace
    mirror = "https://github.com/Mcamento8/open-game-sfx-index.git"
    revision = "34bbe8b525b5ceff3804915ea745532af11f6055"
    packs = {
        "scifi": ("sci-fi-sounds", "6b296f9ecf-1677589334"),
        "interface": ("interface-sounds", "fa43c1dd4d-1677589452"),
        "impact": ("impact-sounds", "87b4ddecda-1677589768"),
        "digital": ("digital-audio", "216eac4753-1677590265"),
    }
    cache = Path("assets/kenney-cache").resolve()
    os.environ["CINECODE_SOUNDS_CACHE"] = str(cache)
    spec = importlib.util.spec_from_file_location("native_sounds", Path("tools/sounds.py").resolve())
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    # Only request the four packs relevant to this film.
    native.PACKS = {k: native.PACKS[k] for k in packs}
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "mirror"
        try:
            run("git","init","--quiet",clone)
            run("git","-C",clone,"fetch","--depth=1",mirror,revision)
            run("git","-C",clone,"checkout","--quiet","--detach","FETCH_HEAD")
        except subprocess.CalledProcessError as exc:
            print(f"Mirror unavailable: {exc}; trying original Kenney archives", flush=True)
        for prefix,(slug,version) in packs.items():
            dest = cache / "kenney" / slug
            dest.mkdir(parents=True,exist_ok=True)
            src = clone / "audio" / slug
            for f in sorted(src.rglob("*")):
                if f.suffix.lower() in (".ogg",".wav") and not f.stem.lower().startswith("preview"):
                    shutil.copy2(f,dest/f.name)
            if not any(dest.glob("*.ogg")) and not any(dest.glob("*.wav")):
                url = f"https://kenney.nl/media/pages/assets/{slug}/{version}/kenney_{slug}.zip"
                try:
                    req=urllib.request.Request(url,headers={"User-Agent":"NeoSaniye/1.0"})
                    with urllib.request.urlopen(req,timeout=45) as response:
                        archive=response.read()
                    with zipfile.ZipFile(io.BytesIO(archive)) as z:
                        for item in z.namelist():
                            name=Path(item).name
                            if Path(name).suffix.lower() in (".ogg",".wav") and not name.lower().startswith("preview"):
                                (dest/name).write_bytes(z.read(item))
                except Exception as exc:
                    print(f"Pack {slug} unavailable: {exc}",flush=True)
    library=native.library(fetch=False)
    if len(library)<12:
        raise RuntimeError(f"Audio preflight: only {len(library)} licensed sound files; need 12")
    print(f"Audio preflight: {len(library)} CC0 assets available",flush=True)
    # Disable network lookups after preflight, without modifying upstream scripts.
    native.PACKS={k:v for k,v in native.PACKS.items() if any(x.startswith(k+"/") for x in library)}
    preferences=[("scifi",("engine","thruster")),("interface",("click",)),
                 ("digital",("tone","power")),("interface",("switch","click")),
                 ("impact",("metal","impact")),("interface",("click",)),
                 ("scifi",("thruster","engine")),("interface",("toggle","click")),
                 ("scifi",("engine","thruster")),("interface",("select","click")),
                 ("digital",("tone","power")),("interface",("confirmation","click"))]
    selected=[]; used=set()
    for pack,terms in preferences:
        candidates=[sid for sid in library if sid not in used and sid.startswith(pack+"/")]
        if not candidates:
            candidates=[sid for sid in library if sid not in used]
        sid=min(candidates,key=lambda x:(-sum(term in x.lower() for term in terms),x))
        native.get(Namespace(id=sid,dest="assets/sound",licenses="LICENSES.csv"))
        name=f"assets/sound/{sid.replace('/','-')}.wav"
        if not Path(name).is_file(): raise RuntimeError(f"Missing converted effect: {name}")
        used.add(sid)
        selected.append((sid,name))
    return selected

def main():
    dest = Path(sys.argv[1]).resolve()
    if dest.exists(): raise SystemExit("Choose a new film directory")
    run(sys.executable,NATIVE,"init",dest,"--title","What If Earth Suddenly Stopped Spinning?")
    import os
    os.chdir(dest)
    shutil.copy2(HERE/"scene.html","engine/scene.html")
    shots=[]; start=0
    for i,d in enumerate(DURATIONS):
        shots.append(dict(id=f"S{i+1:02}",start=start,end=start+d*24,
          location=f"orbital view {i+1}",description=ACTIONS[i],action=ACTIONS[i],
          reads=[dict(t=[0,d],read=TITLES[i])],
          camera=dict(size=SIZES[i],angle="eye",lens_mm=LENSES[i],move=dict(
          type="orbit" if i!=2 else "push-in",line=f"{'orbit' if i!=2 else 'push-in'}, {d} s, slow ease-in-out, toward Earth",moving_at_start=True)),
          action_from_frame_1=True,vo=WORDS[i],text_on_screen=[dict(text=TITLES[i],t=[0,d])],
          sound="Narration, original low drone, transition pulse",transition="cut",status="planned"))
        start+=d*24
    film=dict(title="What If Earth Suddenly Stopped Spinning?",fps=24,width=1080,height=1920,duration_frames=start,seed=8,look="custom orbital shader",shots=shots)
    Path("shots.json").write_text(json.dumps(film,indent=2))
    Path("STATE.md").write_text("# State: What If Earth Suddenly Stopped Spinning?\n- **Phase:** Draft for review\n- **Approved gates:** none; awaiting human review\n- **Format:** 45 s, 9:16, 1080x1920, 24 fps\n- **Medium:** procedural 3D motion design\n- **Look:** custom orbital shader, illustrative geography\n- **Music:** none, original sound design\n- **Subtitles:** separate SRT\n")
    # This episode uses its own shader, not the stock Three.js starter.
    Path("LICENSES.csv").write_text("file,title,author,source_url,licence,licence_url,attribution_text,modifications,downloaded_at,used_in,notes\n")
    Path("SCRIPT.md").write_text("# Narration\n\n"+"\n\n".join(WORDS)+"\n")
    Path("ROADMAP.md").write_text("# Draft roadmap\n\nSix orbit views: hook, speed, sudden halt, atmosphere, oceans, conclusion.\n45 seconds. Review before final. No paid APIs.\n")
    Path("INTERVIEW.md").write_text("# Brief\nEnglish science Short, native Film mode, 45 seconds, vertical.\n")
    Path("research/facts.md").write_text("# Fact sources\n- Equatorial speed approximately 1670 km/h: NASA Imagine the Universe, https://imagine.gsfc.nasa.gov/ask_astro/earth.html\n- Atmospheric inertia and physical impossibility: Smithsonian, https://howthingsfly.si.edu/ask-an-explainer/if-earth-stopped-rotating-its-axis-what-would-happen and https://www.smithsonianmag.com/history/what-happen-earth-stopped-rotating-180970312/\n- Oceans retain initial momentum by inertia; procedural globe is illustrative, not geographical data or fluid simulation.\n")
    run(sys.executable,"tools/validate_shots.py","shots.json")
    selected=prepare_effects()
    flags=["--flags","--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader"]
    Path("review/stills").mkdir(exist_ok=True)
    for i,d in enumerate(DURATIONS):
        sid=f"S{i+1:02}"
        run("node","tools/capture.mjs","--url","engine/scene.html","--out",f"review/{sid}",
            "--frames",str(d*12),"--params",f"w=540&h=960&shot={i+1}",*flags)
        still=next(Path(f"review/{sid}").glob("*.png"))
        shutil.copy2(still,f"review/stills/{sid}.png")
    # Original offline TTS, one line per shot with measured duration.
    layers=[]; offset=0; captions=[]
    for i,(d,words) in enumerate(zip(DURATIONS,WORDS)):
        name=f"audio/vo-{i+1}.wav"
        run("espeak-ng","-v","en-us","-s","155","-w",name,words)
        with wave.open(name) as f: length=f.getnframes()/f.getframerate()
        if length>d-.4: raise RuntimeError(f"Voice exceeds shot {i+1}: {length}")
        layers.append(dict(file=name,at=offset+.15,gain_db=0,bus="dialogue"))
        captions.append((offset+.15,offset+.15+length,words))
        offset+=d
    def stamp(t):
        ms=round(t*1000);return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
    Path("captions.srt").write_text("\n\n".join(f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{c}" for i,(a,b,c) in enumerate(captions))+"\n")
    plan=dict(duration=45,out="audio/temp_vo.wav",shots="shots.json",layers=layers)
    Path("audio/temp.json").write_text(json.dumps(plan))
    run(sys.executable,"tools/mix.py","audio/temp.json")
    run(sys.executable,"tools/animatic.py","shots.json","--out","renders/animatic-v1.mp4","--stills","review/stills","--vo","audio/temp_vo.wav")
    wav("audio/bed.wav",45,"bed")
    layers.append(dict(file="audio/bed.wav",at=0,bus="ambience",gain_db=-12))
    # Use the native CC0 library, not synthesized substitutes or fake license rows.
    # The cues are editorial accents, not sound propagating through outer space.
    import runpy
    qc = runpy.run_path(str(Path('tools/make.py').resolve()))
    at=0; audit=[]
    for i,d in enumerate(DURATIONS):
        for j,(relative,event) in enumerate([(0,ACTIONS[i]),(2,"Callout line reveals")]):
            sid,name=selected[2*i+j]
            # Measure and trim source lead-in with the same native QC detector.
            # Preserve the planned picture-event time instead of shifting the cue.
            lead=qc["lead_silence"](Path(name))
            duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",name],text=True).strip())
            stop=min(duration,lead+1.5,d-relative+lead)
            if stop<=lead:
                raise RuntimeError(f"Empty effect after onset trim: {name}")
            layer=dict(file=name,at=at+relative,bus="sfx",gain_db=-13 if relative else -10,trim=[lead,stop],fade_out=min(.12,(stop-lead)/4))
            layers.append(layer)
            audit.append(f"{at+relative}s | {event} | {sid} (CC0 editorial accent; lead trim {lead:.3f}s)")
            print(f"Sound cue {name}: source lead {lead:.3f}s, event {at+relative:.2f}s",flush=True)
        at+=d
    Path("review/sound-audit.md").write_text("\n".join(audit)+"\nevents 12 · sounded 12 · silent by choice 0\n")
    Path("audio/mix.json").write_text(json.dumps(dict(duration=45,out="audio/mix-v1.wav",shots="shots.json",layers=layers),indent=2))
    issue=qc["sound_sync_line"]({"layers":layers})
    if issue:
        raise RuntimeError(f"Audio preflight: {issue}")
    print("Native sound onset preflight: PASS",flush=True)
    run(sys.executable,"tools/mix.py","audio/mix.json")
    # Native per-shot captures; keep draft resolution until user approval.
    for i,d in enumerate(DURATIONS):
        run("node","tools/capture.mjs","--url","engine/scene.html","--video",f"renders/S{i+1:02}.mp4",
            "--params",f"w=540&h=960&shot={i+1}","--workers","2","--format","jpeg","--quality","0.92",*flags)
    Path("renders/concat.txt").write_text("".join(f"file 'S{i+1:02}.mp4'\n" for i in range(6)))
    run("ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","renders/concat.txt","-c","copy","renders/picture.mp4")
    run(sys.executable,"tools/master_audio.py","audio/mix-v1.wav","renders/draft-v1.mp4","--video","renders/picture.mp4","--limit")
    # Do not suppress a failed QC gate. CI uploads the held draft for revision.
    run(sys.executable,"tools/make.py","check","renders/draft-v1.mp4")

if __name__=="__main__":
    main()
