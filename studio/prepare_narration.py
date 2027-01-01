"""Prepare provisional English narration for the native CineCode Quick draft."""
from pathlib import Path
import csv
import json
import subprocess
import sys
import numpy as np
import soundfile as sf
from kokoro import KPipeline

ROOT = Path(__file__).resolve().parents[1]
FILM = ROOT / "productions" / "moon-phases"
VOICE = "am_michael"  # provisional draft only; no listening approval claimed
# Separate short clauses provide actual measured phrase captions, not invented word timings.
BEATS = [
    (0.15, 5.85, ["The Moon seems to change shape.", "Where does the missing part go?"]),
    (6.15, 12.85, ["Sunlight illuminates half the Moon.", "The other half is dark."]),
    (13.15, 21.85, ["As the Moon orbits Earth,", "we see different amounts of its sunlit side."]),
    (22.15, 27.85, ["A crescent grows to a full Moon.", "Then it shrinks again."]),
    (28.15, 35.40, ["The Moon stays round.", "Only our view of its lit half changes."]),
]

def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)], text=True))

def stamp(t):
    ms = round(t * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def main(duration_seconds=36, align=None):
    html = FILM / "film.html"
    if not html.is_file():
        raise SystemExit("Run studio/prepare_pilot.py first")
    raw, treated = FILM / "audio/vo", FILM / "audio/vo-t"
    raw.mkdir(parents=True, exist_ok=True)
    treated.mkdir(parents=True, exist_ok=True)
    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M", device="cpu")
    cues, layers, captions = [], [{"file":"audio/film.wav","at":0,"gain_db":-4,"bus":"music"}], []
    idx = 0
    for start, end, phrases in BEATS:
        files = []
        for speed in (1.0, 1.08, 1.16):
            files = []
            for n, phrase in enumerate(phrases, 1):
                ident = f"VO{idx+n:02d}"
                parts = [np.asarray(a, dtype=np.float32) for _, _, a in pipeline(phrase, voice=VOICE, speed=speed) if a is not None]
                if not parts:
                    raise RuntimeError(f"Missing voice output: {ident}")
                audio = np.concatenate(parts)
                if not np.isfinite(audio).all() or np.max(np.abs(audio)) < 0.001:
                    raise RuntimeError(f"Invalid speech: {ident}")
                p = raw / f"{ident}.wav"
                sf.write(p, audio, 24000, subtype="PCM_16")
                files.append(p)
            # Original CineCode treatment: close, dry documentary voice, no raw TTS in the cut.
            subprocess.run([sys.executable, "tools/voice_treat.py", "apply", *[str(p) for p in files],
                            "--medium", "close", "--space", "dry", "--out", "audio/vo-t"], cwd=FILM, check=True)
            ds = [duration(treated / p.name) for p in files]
            if sum(ds) + 0.12*(len(ds)-1) <= end-start:
                break
        else:
            raise RuntimeError(f"Narration does not fit {start}-{end}; rewrite the beat, never truncate speech")
        at = start
        for phrase,p,d in zip(phrases, files, ds):
            cues.append({"id":p.stem,"at":round(at,3),"dur":round(d,3)})
            layers.append({"file":f"audio/vo-t/{p.name}","at":round(at,3),"gain_db":0,"bus":"dialogue","pan":0})
            captions.append({"text":phrase,"start":round(at,3),"end":round(at+d,3)})
            at += d+0.12
        idx += len(phrases)
    cuts = align(cues, layers, captions) if align else None
    source = html.read_text(encoding="utf-8")
    for marker, replacement in [
        ("const VO = [];", "const VO = "+json.dumps(cues)+";"),
        ("const NS_SPEECH = [];", "const NS_SPEECH = "+json.dumps(captions)+";")
    ]:
        if source.count(marker)!=1:
            raise RuntimeError(f"Expected exactly one marker: {marker}")
        source=source.replace(marker,replacement,1)
    if cuts:
        marker = "const SCENES = episode.beats"
        if source.count(marker) != 1:
            raise RuntimeError("Missing science timeline")
        source = source.replace(marker, "episode.cuts = " + json.dumps(cuts) + ";\n" + marker)
        (FILM/"audio/cuts.json").write_text(json.dumps(cuts))
    html.write_text(source,encoding="utf-8")
    (FILM/"audio/mix.json").write_text(json.dumps({"duration":duration_seconds,"out":"audio/mix.wav","layers":layers},indent=2),encoding="utf-8")
    (FILM/"audio/narration-timing.json").write_text(json.dumps({"voice":VOICE,"approval":"provisional","cues":cues,"captions":captions},indent=2),encoding="utf-8")
    srt="\n\n".join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i,c in enumerate(captions,1))
    (FILM/"English.srt").write_text(srt+"\n",encoding="utf-8")
    with (FILM/"LICENSES.csv").open("a",encoding="utf-8",newline="") as f:
        csv.writer(f).writerow(["audio/vo-t/","Kokoro-82M generated narration","hexgrad","https://huggingface.co/hexgrad/Kokoro-82M","Apache-2.0","https://www.apache.org/licenses/LICENSE-2.0","Kokoro-82M","CineCode voice treatment","","narration","Generated speech; model licence, not a third-party recording"])
    print(json.dumps(cues,indent=2))

if __name__ == "__main__":
    main()
