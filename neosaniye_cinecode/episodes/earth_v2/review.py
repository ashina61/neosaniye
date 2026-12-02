#!/usr/bin/env python3
"""Native CineCode style-frame and neural voice auditions; no final render."""
import argparse, shutil, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
NATIVE=HERE.parents[1]/"native.py"
TEXT="The ground can stop, but momentum does not disappear."

def run(*args, **kw):
    subprocess.run([str(x) for x in args],check=True,**kw)

def init(dest):
    run(sys.executable,NATIVE,"init",dest,"--title","Earth stops: visual development")
    (dest/"STATE.md").write_text("# Earth stops: revision 2\n- **Phase:** visual and voice audition, no final approved\n- **Format:** 45 s, 9:16, 1080x1920, 24 fps\n- **Purpose:** cinematic science explanation\n- **Medium:** 3D illustrative documentary\n- **Look:** native cinematic-realistic preset, provisional\n- **Music:** undecided\n- **Approved gates:** none\n")

def setup_visual(dest):
    import csv
    engine=dest/"engine"
    run("npm","install","--no-audit","--no-fund","--no-save","three@0.186.1","postprocessing@6.39.5",cwd=engine)
    shutil.copy2(HERE/"world.mjs",engine/"world.mjs")
    assets=engine/"assets"; assets.mkdir(exist_ok=True)
    url="https://upload.wikimedia.org/wikipedia/commons/archive/9/91/20170416020821%21Land_shallow_topo_2048.jpg"
    run("curl","--fail","--location","--retry","3","--user-agent","NeoSaniyeFilm/1.0 (educational illustration)","--output",assets/"earth.jpg",url)
    run("ffprobe","-v","error",assets/"earth.jpg")
    # Keep the actual upstream scene framework, including looks, type, motion blur
    # and capture contract. Replace only the authored world and shot duration.
    p=engine/"scene.html"; s=p.read_text()
    start=s.index("// ---------------------------------------------------------------- world")
    end=s.index("// The film's type by role",start)
    s=s[:start]+"""// Native CineCode world replacement; original look and finishing below.
const setTime = await buildWorld({scene,camera,look,shot:Number(q.get('shot')||1),duration:DURATION});
"""+s[end:]
    s=s.replace("import * as THREE from 'three';","import * as THREE from 'three';\nimport {buildWorld} from './world.mjs';")
    s=s.replace("const FPS = look.render.fps, DURATION = 4,","const FPS = 24, DURATION = Number(q.get('duration')||4),")
    s=s.replace("https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.js","./node_modules/three/build/three.module.js").replace("https://cdn.jsdelivr.net/npm/three@0.186.1/examples/jsm/","./node_modules/three/examples/jsm/").replace("https://cdn.jsdelivr.net/npm/postprocessing@6.39.5/build/index.js","./node_modules/postprocessing/build/index.js")
    p.write_text(s)
    with (dest/"LICENSES.csv").open("a",newline="") as f:
        csv.writer(f).writerow(["engine/assets/earth.jpg","Blue Marble land and shallow water","NASA GSFC / Reto Stockli and team","https://commons.wikimedia.org/wiki/File:Land_shallow_topo_2048.jpg","public domain","https://www.nasa.gov/nasa-brand-center/images-and-media/","NASA Earth Observatory","mapped to sphere","","orbit shot","source: NASA"])

def visual(dest):
    setup_visual(dest)
    flags=["--flags","--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader"]
    review=dest/"review"
    for i,name in enumerate(["01-orbit","02-street","03-coast"],1):
        out=review/name
        run("node","tools/capture.mjs","--url","engine/scene.html","--out",out,"--frames","24,60","--params",f"look=cinematic-realistic&w=1080&h=1920&shot={i}&samples=1",*flags,cwd=dest)
        run("node","tools/capture.mjs","--url","engine/scene.html","--video",review/(name+".mp4"),"--params",f"look=cinematic-realistic&w=540&h=960&shot={i}&samples=1","--workers","2","--format","jpeg",*flags,cwd=dest)
    print("Visual previews only. No final film or visual approval.")

def voice(dest):
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline
    import torch
    torch.set_num_threads(2)
    pipeline=KPipeline(lang_code="a")
    raw=dest/"review"/"voice-raw"; raw.mkdir(exist_ok=True)
    out=dest/"review"/"voice-treated"; out.mkdir(exist_ok=True)
    for name in ["am_michael","am_fenrir","af_heart"]:
        parts=[audio.detach().cpu().numpy() if hasattr(audio,"detach") else np.asarray(audio) for _,_,audio in pipeline(TEXT,voice=name,speed=.96)]
        if not parts: raise RuntimeError(f"No neural audio: {name}")
        f=raw/(name+".wav");sf.write(f,np.concatenate(parts),24000)
        run(sys.executable,"tools/voice_treat.py","apply",f,"--medium","clean","--space","dry","--out",out,cwd=dest)
    (out/"README.txt").write_text("Same narration line, three Kokoro-82M neural voice candidates. Native CineCode clean/dry treatment. Select by listening. No voice approved.\nModel: https://huggingface.co/hexgrad/Kokoro-82M (Apache 2.0).\n")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("phase",choices=["visual","voice"])
    ap.add_argument("directory",type=Path)
    a=ap.parse_args();dest=a.directory.resolve()
    init(dest)
    (visual if a.phase=="visual" else voice)(dest)

if __name__=="__main__": main()
