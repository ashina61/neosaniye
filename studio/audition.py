"""Create free English voice auditions only. No cloud inference or automatic selection."""
from pathlib import Path
import json
import subprocess
import numpy as np
import soundfile as sf
from kokoro import KPipeline

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "productions" / "voice-auditions"
TEXT = "The Moon seems to change shape every night. So where does the missing part go? Sunlight illuminates half the Moon."
VOICES = ("af_heart", "am_adam", "am_michael")

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M", device="cpu")
    manifest = {"text": TEXT, "model": "hexgrad/Kokoro-82M", "license": "Apache-2.0", "selected": None, "voices": []}
    for voice in VOICES:
        parts = [np.asarray(audio, dtype=np.float32) for _, _, audio in pipeline(TEXT, voice=voice, speed=1.0) if audio is not None]
        if not parts:
            raise RuntimeError(f"No audio for {voice}")
        samples = np.concatenate(parts)
        if not np.isfinite(samples).all() or np.max(np.abs(samples)) < 0.001:
            raise RuntimeError(f"Invalid or silent audio for {voice}")
        seconds = len(samples) / 24000
        if not 3 <= seconds <= 20:
            raise RuntimeError(f"Unexpected duration for {voice}: {seconds:.2f}s")
        path = OUT / f"{voice}.wav"
        sf.write(path, samples, 24000, subtype="PCM_16")
        # Auditions are level matched to compare delivery, not final masters.
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-af", "loudnorm=I=-18:TP=-2:LRA=7", "-ar", "24000", "-ac", "1", str(OUT / f"{voice}-listen.wav")], check=True)
        manifest["voices"].append({"voice": voice, "file": f"{voice}-listen.wav", "raw": path.name, "duration_s": round(seconds, 3)})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (OUT / "README.txt").write_text("Listen to the three *-listen.wav files. Select one by ear; none has been approved. Model: https://huggingface.co/hexgrad/Kokoro-82M (Apache-2.0). Raw files are included for comparison.\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    main()
